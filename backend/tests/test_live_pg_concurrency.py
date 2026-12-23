"""ARFEZ AI v7.1 — P0-1 Live PostgreSQL 15+ & Multi-Worker SKIP LOCKED Suite.

HONESTY GUARANTEE:
  These tests require a REAL PostgreSQL 15+ instance (ARFEZ_TEST_POSTGRES_URL)
  and psycopg[binary,pool] v3 installed. When absent, every test is explicitly
  SKIPPED (NOT_VERIFIED — never reported as PASS).
"""
from __future__ import annotations

import os
import sys
import threading
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
ARFEZ_REPO_PATH = REPO_ROOT / "arfez_repo"
if str(ARFEZ_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(ARFEZ_REPO_PATH))

from backend.app.db.adapter import DEFAULT_MIGRATIONS_DIR, PostgresAdapter
from backend.app.db.config import resolve_database_config
from backend.app.db.repository import PostgresPortfolioRepository
from backend.app.ops.scheduler import JobScheduler, ScheduledJobSpec
from backend.app.ops.worker import JobWorker

try:
    import psycopg  # type: ignore[import-not-found]
    import psycopg_pool  # type: ignore[import-not-found]

    HAS_PSYCOPG = True
except ImportError:
    HAS_PSYCOPG = False

LIVE_PG_URL = os.environ.get("ARFEZ_TEST_POSTGRES_URL", "").strip()
CAN_RUN_LIVE_PG = HAS_PSYCOPG and LIVE_PG_URL.startswith(("postgresql://", "postgres://"))


@unittest.skipUnless(
    CAN_RUN_LIVE_PG,
    "NOT_VERIFIED: Live PostgreSQL 15+ (ARFEZ_TEST_POSTGRES_URL) and psycopg v3 required.",
)
class TestLivePostgreSQL15ConcurrencyAndDurability(unittest.TestCase):
    def _new_adapter(self) -> PostgresAdapter:
        cfg = resolve_database_config(env="shadow", database_url=LIVE_PG_URL)
        return PostgresAdapter(cfg)

    def test_01_migrations_0001_to_0005_idempotent(self) -> None:
        adapter = self._new_adapter()
        try:
            first = adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            second = adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            self.assertGreaterEqual(len(first), 5)
            self.assertTrue(all(row["status"] in ("APPLIED", "ALREADY_APPLIED") for row in first))
            self.assertTrue(all(row["status"] == "ALREADY_APPLIED" for row in second))
        finally:
            adapter.close()

    def test_02_canonical_snapshot_restart_rollback_and_audit_chain(self) -> None:
        from backend.app.contracts import CanonicalSnapshot

        snap_id = f"pg-live-snap-{uuid.uuid4().hex[:8]}"
        pos_id = f"pg-live-pos-{uuid.uuid4().hex[:8]}"
        adapter = self._new_adapter()
        try:
            adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            repo = PostgresPortfolioRepository(adapter, auto_migrate=False)
            snap = CanonicalSnapshot.from_payload(
                {
                    "snapshot_id": snap_id,
                    "asof_date": "2026-12-21",
                    "records": [
                        {
                            "symbol": "AAPL",
                            "currency": "USD",
                            "price_basis": "LAST_CLOSE",
                            "value": 240.0,
                            "asof_date": "2026-12-21",
                            "published_at": "2026-12-21T21:00:00Z",
                            "available_at": "2026-12-21T21:01:00Z",
                            "revision_no": 1,
                            "source": "PG_LIVE_TEST",
                            "data_type": "DIRECT",
                            "quality_status": "VERIFIED",
                        }
                    ],
                }
            )
            saved = repo.save_canonical_snapshot(snap)
            self.assertIn(saved["status"], ("SNAPSHOT_SAVED", "ALREADY_EXISTS"))

            repo.open_position_manual(
                {
                    "position_id": pos_id,
                    "symbol": "AAPL",
                    "entry_price": 100.0,
                    "initial_quantity": 20,
                    "current_quantity": 20,
                    "initial_stop": 90.0,
                    "current_stop": 90.0,
                    "status": "HOLD",
                    "entry_time": "2026-12-21T15:00:00Z",
                }
            )

            # Force transaction rollback check
            with self.assertRaises(RuntimeError):
                with adapter.transaction() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            "UPDATE positions SET current_quantity = 999 WHERE position_id = %s",
                            (pos_id,),
                        )
                    raise RuntimeError("INTENTIONAL_ROLLBACK")
        finally:
            adapter.close()

        # Re-open fresh connection pool (simulates process restart)
        adapter2 = self._new_adapter()
        try:
            with adapter2.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT current_quantity FROM positions WHERE position_id = %s", (pos_id,))
                    row = cur.fetchone()
                    self.assertIsNotNone(row)
                    self.assertEqual(int(row[0]), 20)
            repo2 = PostgresPortfolioRepository(adapter2, auto_migrate=False)
            audit = repo2.verify_audit_chain()
            self.assertTrue(audit["valid"])
        finally:
            adapter2.close()

    def test_03_live_corrected_and_busted_fill_reconciliation(self) -> None:
        from arfez.core.config_loader import load_thresholds
        from arfez.core.rotation_engine import RotationEngine
        from arfez.core.sell_engine import SellEngine

        cfg = load_thresholds(ARFEZ_REPO_PATH / "config" / "thresholds.yaml").raw
        sell_eng = SellEngine(cfg)
        rot_eng = RotationEngine(cfg)
        tag = uuid.uuid4().hex[:8]
        pos_id = f"pg-adj-pos-{tag}"
        int_id = f"pg-adj-int-{tag}"

        adapter = self._new_adapter()
        try:
            adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            repo = PostgresPortfolioRepository(adapter, auto_migrate=False)
            repo.open_position_manual(
                {
                    "position_id": pos_id,
                    "symbol": "MSFT",
                    "entry_price": 100.0,
                    "initial_quantity": 10,
                    "current_quantity": 10,
                    "initial_stop": 90.0,
                    "current_stop": 90.0,
                    "status": "HOLD",
                    "entry_time": "2026-12-21T15:00:00Z",
                }
            )
            repo.register_order_intent(
                {
                    "order_intent_id": int_id,
                    "position_id": pos_id,
                    "symbol": "MSFT",
                    "action": "TRIM_50",
                    "intended_qty": 10,
                    "status": "PENDING_FILL_CONFIRMATION",
                }
            )
            r1 = repo.apply_fill(
                {
                    "fill_event": {
                        "fill_id": f"fill-1-{tag}",
                        "order_intent_id": int_id,
                        "position_id": pos_id,
                        "symbol": "MSFT",
                        "action": "TRIM_50",
                        "fill_status": "PARTIAL",
                        "fill_qty": 4,
                        "fill_price": 120.0,
                        "commission": 1.0,
                        "broker_event_seq": 1,
                    },
                    "now_utc": "2026-12-21T16:00:00Z",
                },
                sell_engine=sell_eng,
                rot_engine=rot_eng,
            )
            self.assertEqual(r1["position"]["current_quantity"], 6)

            r_corr = repo.apply_fill(
                {
                    "fill_event": {
                        "fill_id": f"fill-2-{tag}",
                        "parent_fill_id": f"fill-1-{tag}",
                        "order_intent_id": int_id,
                        "position_id": pos_id,
                        "symbol": "MSFT",
                        "action": "TRIM_50",
                        "fill_status": "CORRECTED",
                        "fill_qty": 6,
                        "fill_price": 125.0,
                        "commission": 2.0,
                        "broker_event_seq": 2,
                    },
                    "now_utc": "2026-12-21T16:05:00Z",
                },
                sell_engine=sell_eng,
                rot_engine=rot_eng,
            )
            self.assertEqual(r_corr["position"]["current_quantity"], 4)
            self.assertAlmostEqual(r_corr["cash_delta_recorded"], 269.0, places=6)

            r_bust = repo.apply_fill(
                {
                    "fill_event": {
                        "fill_id": f"fill-3-{tag}",
                        "parent_fill_id": f"fill-2-{tag}",
                        "order_intent_id": int_id,
                        "position_id": pos_id,
                        "symbol": "MSFT",
                        "action": "TRIM_50",
                        "fill_status": "BUSTED",
                        "broker_event_seq": 3,
                    },
                    "now_utc": "2026-12-21T16:10:00Z",
                },
                sell_engine=sell_eng,
                rot_engine=rot_eng,
            )
            self.assertEqual(r_bust["position"]["current_quantity"], 10)
            self.assertAlmostEqual(r_bust["position"]["realized_pnl"], 0.0, places=6)
        finally:
            adapter.close()

    def test_04_multi_worker_skip_locked_single_claim(self) -> None:
        tag = uuid.uuid4().hex[:8]
        adapter = self._new_adapter()
        try:
            adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            sched = JobScheduler(db_adapter=adapter)
            now = datetime(2026, 12, 21, 15, 0, tzinfo=timezone.utc)
            job_keys: List[str] = []
            for i in range(6):
                spec = ScheduledJobSpec(
                    job_name=f"pg_skip_{tag}_{i}",
                    job_type="HEALTH_HEARTBEAT",
                    cron_label="MANUAL",
                    market_hours_only=False,
                )
                out = sched.enqueue_job(spec, run_at_utc=now, payload={"idx": i})
                job_keys.append(out["job_key"])

            seen_lock = threading.Lock()
            executed_keys: List[str] = []

            def _run_worker(worker_id: str) -> int:
                w = JobWorker(
                    worker_id=worker_id,
                    db_adapter=adapter,
                    handlers={
                        "HEALTH_HEARTBEAT": lambda job: (
                            seen_lock.acquire(),
                            executed_keys.append(job["job_key"]),
                            seen_lock.release(),
                            {"ok": True},
                        )[-1]
                    },
                )
                processed = 0
                for _ in range(10):
                    res = w.run_once(now_utc=now)
                    if res.get("status") == "IDLE":
                        break
                    processed += 1
                return processed

            with ThreadPoolExecutor(max_workers=2) as pool:
                f1 = pool.submit(_run_worker, f"worker-a-{tag}")
                f2 = pool.submit(_run_worker, f"worker-b-{tag}")
                _ = f1.result() + f2.result()

            matching = [k for k in executed_keys if k in job_keys]
            self.assertEqual(len(matching), len(set(matching)))
            self.assertEqual(set(matching), set(job_keys))
        finally:
            adapter.close()

    def test_05_two_worker_halt_race_and_rollback(self) -> None:
        """Real PostgreSQL 15+ test: Worker A claims -> Worker B triggers HALT -> ABORTED_BY_HALT (never SUCCEEDED), no post-HALT claim, rollback holds."""
        from backend.app.ops.watchdog import get_ops_halt_state, set_ops_halt, verify_ops_halt_audit_chain

        tag = uuid.uuid4().hex[:8]
        adapter_a = self._new_adapter()
        adapter_b = self._new_adapter()
        try:
            adapter_a.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            sched = JobScheduler(adapter_a)
            now = datetime(2026, 12, 23, 12, 0, tzinfo=timezone.utc)
            key_mid = f"pg:halt:mid:{tag}"
            key_after = f"pg:halt:after:{tag}"
            sched.enqueue_one(f"pg_mid_{tag}", "UNIFIED_CYCLE_DRY_RUN", job_key=key_mid, payload={"snapshot": {"x": 1}}, now_utc=now)
            sched.enqueue_one(f"pg_after_{tag}", "UNIFIED_CYCLE_DRY_RUN", job_key=key_after, payload={"snapshot": {"x": 2}}, now_utc=now)

            # Force clean RUNNING gate before sub-test (without touching real prod data)
            with adapter_a.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute("UPDATE ops_halt_state SET halted = FALSE, status = 'RUNNING' WHERE gate_id = 'GLOBAL'")

            # Worker A runs handler; Worker B triggers global HALT concurrently in another connection
            def _mid_handler(_payload: Dict[str, Any]) -> Dict[str, Any]:
                set_ops_halt(adapter_b, reason=f"PG_RACE_HALT_{tag}", source="WORKER_B", now_utc=now)
                return {"status": "OK"}

            worker_a = JobWorker(adapter_a, {"UNIFIED_CYCLE_DRY_RUN": _mid_handler}, worker_id=f"pg-wa-{tag}")
            out_mid = worker_a.run_once(now_utc=now)
            self.assertEqual(out_mid["status"], "ABORTED_BY_HALT")
            self.assertTrue(get_ops_halt_state(adapter_a)["halted"])

            # Post-HALT job MUST NOT be claimed
            out_after = worker_a.run_once(now_utc=now)
            self.assertEqual(out_after["status"], "HALTED")

            with adapter_a.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT status FROM job_runs WHERE job_key = %s", (key_mid,))
                    self.assertEqual(cur.fetchone()[0], "ABORTED_BY_HALT")
                    cur.execute("SELECT status, attempts FROM job_runs WHERE job_key = %s", (key_after,))
                    row_after = cur.fetchone()
                    self.assertEqual(row_after[0], "PENDING")
                    self.assertEqual(int(row_after[1]), 0)

            self.assertTrue(verify_ops_halt_audit_chain(adapter_a)["ok"])

            # Transaction rollback check on ops_halt_state
            with self.assertRaises(RuntimeError):
                with adapter_a.transaction() as conn:
                    with conn.cursor() as cur:
                        cur.execute("UPDATE ops_halt_state SET halted = FALSE, status = 'RUNNING' WHERE gate_id = 'GLOBAL'")
                    raise RuntimeError("FORCE_HALT_ROLLBACK")
            self.assertTrue(get_ops_halt_state(adapter_a)["halted"])
        finally:
            adapter_b.close()
            adapter_a.close()


if __name__ == "__main__":
    unittest.main()
