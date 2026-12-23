"""ARFEZ AI v7.1 — Closure Plan Tests (K-1, K-3, K-4, K-6).

Verifies local SQLite behavior, mocked PostgreSQL SQL paths (honestly NOT live PG),
risk/decision persistence in UnifiedCycleService, Bearer/RBAC/CORS/rate-limit security,
and NYSE calendar-aware Scheduler + Worker + Watchdog.
"""
from __future__ import annotations

import sys
import unittest
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, List, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
ARFEZ_REPO_PATH = REPO_ROOT / "arfez_repo"
if str(ARFEZ_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(ARFEZ_REPO_PATH))

from backend.app.db.config import DatabaseRuntimeConfig
from backend.app.db.repository import PostgresPortfolioRepository
from backend.app.http_server import dispatch_request
from backend.app.ops.scheduler import (
    JobScheduler,
    ScheduledJobSpec,
    is_nyse_market_open,
    is_nyse_trading_day,
    validate_job_type,
)
from backend.app.ops.watchdog import check_security_locks, run_watchdog_report
from backend.app.ops.worker import JobWorker
from backend.app.security import (
    SlidingWindowRateLimiter,
    authenticate_and_authorize,
    load_security_config,
)
from backend.app.services import MANIFEST_PATH, PROMPTS_DIR, ArfezStage1Service


def _sample_snapshot_payload(snapshot_id: str = "snap-k1-001") -> dict[str, Any]:
    return {
        "snapshot_id": snapshot_id,
        "asof_date": "2026-12-21",
        "records": [
            {
                "symbol": "AAPL",
                "currency": "USD",
                "price_basis": "LAST_CLOSE",
                "value": 240.0,
                "asof_date": "2026-12-21",
                "published_at": "2026-12-21T16:00:00Z",
                "available_at": "2026-12-21T16:05:00Z",
                "revision_no": 1,
                "source": "UNIT_TEST",
                "data_type": "DIRECT",
                "quality_status": "VERIFIED",
            }
        ],
    }


class TestClosureK1AndK3(unittest.TestCase):
    def setUp(self) -> None:
        self.svc = ArfezStage1Service(env="test", sqlite_db_path=":memory:")

    def tearDown(self) -> None:
        self.svc.close()

    def test_save_canonical_snapshot_idempotent_and_collision_guard(self) -> None:
        snap = _sample_snapshot_payload("snap-idem-01")
        code1, res1 = dispatch_request(self.svc, "POST", "/api/data/canonical/save", snap)
        self.assertEqual(code1, 200)
        self.assertEqual(res1["status"], "SNAPSHOT_SAVED")
        self.assertEqual(res1["record_count"], 1)

        code2, res2 = dispatch_request(self.svc, "POST", "/api/data/canonical/save", snap)
        self.assertEqual(code2, 200)
        self.assertEqual(res2["status"], "ALREADY_EXISTS")

        # Tampered snapshot reusing same snapshot_id must fail closed
        tampered = _sample_snapshot_payload("snap-idem-01")
        tampered["records"][0]["value"] = 241.0
        code3, _res3 = dispatch_request(self.svc, "POST", "/api/data/canonical/save", tampered)
        self.assertEqual(code3, 400)

    def test_cycle_wires_risk_engines_and_persists_decisions(self) -> None:
        payload = {
            "snapshot": _sample_snapshot_payload("snap-k3-01"),
            "candidates_by_symbol": {
                "AAPL": {
                    "price": 240.0,
                    "adv_usd_20d": 1_000_000_000,
                    "market_cap_usd": 3_000_000_000_000,
                    "expected_gross_return": 0.08,
                    "stop_loss_pct": 0.04,
                    "roundtrip_cost_pct": 0.002,
                    "arfez_score": 82.0,
                    "spread_bps": 1.0,
                    "nbbo_verified": True,
                }
            },
            "var_es": {"daily_losses": [0.005] * 30},
            "kill_switch": {
                "daily_pnl_pct": -0.04,
                "drawdown_pct": -0.10,
                "weekly_pnl_pct": -0.05,
                "now_utc": "2026-12-21T16:10:00Z",
            },
            "persist_decisions": True,
        }
        code, res = dispatch_request(self.svc, "POST", "/api/pipeline/run-cycle", payload)
        self.assertEqual(code, 200)
        self.assertIn("risk_evaluation", res)
        # ODR-14 lock remains enforced (VAR_LOSS_SIGN_CONVENTION is None -> INVALID_CONTRACT fail-closed)
        var_res = res["risk_evaluation"]["var_es"]
        self.assertTrue(var_res["odr14_config_lock"])
        self.assertEqual(var_res["status"], "INVALID_CONTRACT")
        # KillSwitch enforces calendar_reset == False
        ks_res = res["risk_evaluation"]["kill_switch"]
        self.assertFalse(ks_res["calendar_reset"])
        self.assertEqual(res["kill_switch_state"], ks_res["status"])
        # Snapshot & decision envelope persisted cleanly
        self.assertIn("persisted", res)
        self.assertEqual(res["persisted"]["snapshot"]["status"], "SNAPSHOT_SAVED")
        self.assertEqual(len(res["persisted"]["decision_ids"]), 1)

        summary = self.svc.get_portfolio()
        self.assertEqual(summary["table_counts"]["canonical_snapshots"], 1)
        self.assertEqual(summary["table_counts"]["decision_snapshots"], 1)

    def test_postgres_repository_busted_and_corrected_unit_contract(self) -> None:
        """Unit test on fake cursor (NOT a live PostgreSQL 15+ test)."""
        executed: List[Tuple[str, Any]] = []

        class _FakeCursor:
            def __init__(self, responses: List[Any]) -> None:
                self._responses = list(responses)
                self.rowcount = 1

            def execute(self, sql: str, params: Any = None) -> None:
                executed.append((sql, params))

            def fetchone(self) -> Any:
                return self._responses.pop(0) if self._responses else None

            def __enter__(self) -> "_FakeCursor":
                return self

            def __exit__(self, *_args: Any) -> bool:
                return False

        class _FakeConn:
            def __init__(self, responses: List[Any]) -> None:
                self._cur = _FakeCursor(responses)

            def cursor(self) -> _FakeCursor:
                return self._cur

        class _FakeAdapter:
            backend = "postgres"
            config = DatabaseRuntimeConfig(
                env="test",
                backend="postgres",
                database_url="postgresql://user@localhost:5432/test",
                sqlite_path=None,
                connect_timeout_sec=5,
                pool_min_size=1,
                pool_max_size=2,
            )

            def __init__(self, responses: List[Any]) -> None:
                self._responses = responses

            @contextmanager
            def transaction(self):
                yield _FakeConn(self._responses)

        # Responses for BUSTED fill:
        # 1. idempotency fill_id check -> None
        # 2. position SELECT FOR UPDATE -> (symbol, entry, curr_qty, init_qty, stop, status, realized_pnl)
        # 3. order_intent SELECT FOR UPDATE -> (intended_qty, filled_qty, status, last_seq)
        # 4. parent_fill SELECT FOR UPDATE -> (intent_id, pos_id, action, status, gross, net, cash_delta, pnl_delta)
        # 5. prev audit_trail hash -> None (genesis)
        busted_adapter = _FakeAdapter(
            [
                None,
                ("AAPL", 100.0, 0, 10, 90.0, "CLOSED", 199.0),
                (10, 10, "FILLED", 1),
                ("int-1", "pos-1", "EXIT", "FILLED", 10, 10, 1199.0, 199.0),
                None,
            ]
        )
        repo = PostgresPortfolioRepository(busted_adapter, auto_migrate=False)  # type: ignore[arg-type]
        from arfez.core.rotation_engine import RotationEngine
        from arfez.core.sell_engine import SellEngine

        cfg = self.svc._bundle.raw
        out = repo.apply_fill(
            {
                "fill_event": {
                    "fill_id": "fill-bust-1",
                    "parent_fill_id": "fill-orig-1",
                    "order_intent_id": "int-1",
                    "position_id": "pos-1",
                    "symbol": "AAPL",
                    "action": "EXIT",
                    "fill_status": "BUSTED",
                    "broker_event_seq": 2,
                },
                "now_utc": "2026-12-21T16:20:00Z",
            },
            sell_engine=SellEngine(cfg),
            rot_engine=RotationEngine(cfg),
        )
        self.assertEqual(out["status"], "FILL_ADJUSTMENT_APPLIED")
        self.assertTrue(out["reconciliation_required"])
        self.assertEqual(out["position"]["current_quantity"], 10)
        self.assertEqual(out["position"]["status"], "HOLD")
        self.assertEqual(out["cash_delta_recorded"], -1199.0)
        self.assertEqual(out["position"]["realized_pnl"], 0.0)
        # Confirm parameterized FILL_ADJUSTMENT value & advisory lock SQL were emitted
        joined_sql = "\n".join(s for s, _ in executed)
        all_params = [p for _, params in executed if params for p in params]
        self.assertIn("pg_advisory_xact_lock", joined_sql)
        self.assertIn("parent_fill_id", joined_sql)
        self.assertIn("FILL_ADJUSTMENT", all_params)

    def test_postgres_repository_corrected_branch_unit_contract(self) -> None:
        """Unit test on fake cursor covering the CORRECTED branch (NOT a live PostgreSQL 15+ test)."""
        executed: List[Tuple[str, Any]] = []

        class _FakeCursor:
            def __init__(self, responses: List[Any]) -> None:
                self._responses = list(responses)
                self.rowcount = 1

            def execute(self, sql: str, params: Any = None) -> None:
                executed.append((sql, params))

            def fetchone(self) -> Any:
                return self._responses.pop(0) if self._responses else None

            def __enter__(self) -> "_FakeCursor":
                return self

            def __exit__(self, *_args: Any) -> bool:
                return False

        class _FakeConn:
            def __init__(self, responses: List[Any]) -> None:
                self._cur = _FakeCursor(responses)

            def cursor(self) -> _FakeCursor:
                return self._cur

        class _FakeAdapter:
            backend = "postgres"
            config = DatabaseRuntimeConfig(
                env="test",
                backend="postgres",
                database_url="postgresql://user@localhost:5432/test",
                sqlite_path=None,
                connect_timeout_sec=5,
                pool_min_size=1,
                pool_max_size=2,
            )

            def __init__(self, responses: List[Any]) -> None:
                self._responses = responses

            @contextmanager
            def transaction(self):
                yield _FakeConn(self._responses)

        # Original fill: 4 @ 120.0, comm 1.0 -> cash_delta=479.0, pnl_delta=79.0 (entry=100.0)
        # Position currently has 6 left of 10, realized_pnl=79.0
        # OrderIntent intended=10, already_filled=4, status=PARTIALLY_FILLED, last_seq=1
        # CORRECTED fill: 6 @ 125.0, comm 2.0 -> new_cash=748.0 (delta=+269.0), new_pnl=148.0 (delta=+69.0), delta_qty=+2
        corr_adapter = _FakeAdapter(
            [
                None,
                ("AAPL", 100.0, 6, 10, 90.0, "TRIM_25", 79.0),
                (10, 4, "PARTIALLY_FILLED", 1),
                ("int-c1", "pos-c1", "TRIM_50", "PARTIAL", 4, 4, 479.0, 79.0),
                None,
            ]
        )
        repo = PostgresPortfolioRepository(corr_adapter, auto_migrate=False)  # type: ignore[arg-type]
        from arfez.core.rotation_engine import RotationEngine
        from arfez.core.sell_engine import SellEngine

        cfg = self.svc._bundle.raw
        out = repo.apply_fill(
            {
                "fill_event": {
                    "fill_id": "fill-corr-1",
                    "parent_fill_id": "fill-orig-c1",
                    "order_intent_id": "int-c1",
                    "position_id": "pos-c1",
                    "symbol": "AAPL",
                    "action": "TRIM_50",
                    "fill_status": "CORRECTED",
                    "fill_qty": 6,
                    "fill_price": 125.0,
                    "commission": 2.0,
                    "broker_event_seq": 2,
                },
                "now_utc": "2026-12-21T16:25:00Z",
            },
            sell_engine=SellEngine(cfg),
            rot_engine=RotationEngine(cfg),
        )
        self.assertEqual(out["status"], "FILL_ADJUSTMENT_APPLIED")
        self.assertTrue(out["reconciliation_required"])
        self.assertEqual(out["position"]["current_quantity"], 4)
        self.assertAlmostEqual(out["cash_delta_recorded"], 269.0, places=6)
        self.assertAlmostEqual(out["position"]["realized_pnl"], 148.0, places=6)
        joined_sql = "\n".join(s for s, _ in executed)
        all_params = [p for _, params in executed if params for p in params]
        self.assertIn("pg_advisory_xact_lock", joined_sql)
        self.assertIn("FILL_ADJUSTMENT", all_params)
        self.assertIn("CORRECTED", all_params)



class TestClosureK4Security(unittest.TestCase):
    def test_shadow_mode_fails_closed_without_tokens(self) -> None:
        cfg = load_security_config(env="shadow", read_token="", api_token="", admin_token="")
        allowed_health, status_h, _, _ = authenticate_and_authorize(cfg, "GET", "/api/health", None)
        self.assertTrue(allowed_health)
        self.assertEqual(status_h, 200)

        allowed_mut, status_m, code_m, _ = authenticate_and_authorize(cfg, "POST", "/api/portfolio/fills", None)
        self.assertFalse(allowed_mut)
        self.assertEqual(status_m, 503)
        self.assertEqual(code_m, "AUTH_NOT_CONFIGURED")

    def test_rbac_tokens_and_no_wildcard_cors(self) -> None:
        cfg = load_security_config(
            env="production",
            read_token="read-tok-x",
            api_token="op-tok-y",
            admin_token="adm-tok-z",
            allowed_origins="*,https://arfez.local",
        )
        # Wildcard '*' is stripped/ignored
        self.assertNotIn("*", cfg.allowed_origins)
        self.assertEqual(cfg.resolve_cors_origin("https://arfez.local"), "https://arfez.local")
        self.assertIsNone(cfg.resolve_cors_origin("https://evil.example"))

        # READER can read, cannot mutate
        self.assertTrue(authenticate_and_authorize(cfg, "GET", "/api/portfolio", "Bearer read-tok-x")[0])
        self.assertEqual(authenticate_and_authorize(cfg, "POST", "/api/portfolio/fills", "Bearer read-tok-x")[1], 403)
        # OPERATOR can mutate normal routes, cannot mutate ADMIN kill-switch route
        self.assertTrue(authenticate_and_authorize(cfg, "POST", "/api/portfolio/fills", "Bearer op-tok-y")[0])
        self.assertEqual(authenticate_and_authorize(cfg, "POST", "/api/risk/kill-switch", "Bearer op-tok-y")[1], 403)
        # ADMIN can access kill-switch route
        self.assertTrue(authenticate_and_authorize(cfg, "POST", "/api/risk/kill-switch", "Bearer adm-tok-z")[0])

    def test_rate_limiter_sliding_window(self) -> None:
        limiter = SlidingWindowRateLimiter(limit_per_minute=2, window_seconds=60.0)
        self.assertTrue(limiter.allow("10.0.0.1", now_monotonic=100.0)[0])
        self.assertTrue(limiter.allow("10.0.0.1", now_monotonic=110.0)[0])
        allowed, retry_after = limiter.allow("10.0.0.1", now_monotonic=120.0)
        self.assertFalse(allowed)
        self.assertGreaterEqual(retry_after, 1)
        # After 60s window expires from first request
        self.assertTrue(limiter.allow("10.0.0.1", now_monotonic=161.0)[0])


class TestClosureK6Ops(unittest.TestCase):
    def setUp(self) -> None:
        self.svc = ArfezStage1Service(env="test", sqlite_db_path=":memory:")
        self.adapter = self.svc._require_portfolio().adapter

    def tearDown(self) -> None:
        self.svc.close()

    def test_nyse_calendar_and_forbidden_agent_chaining(self) -> None:
        # Saturday 2026-12-19
        self.assertFalse(is_nyse_trading_day(datetime(2026, 12, 19, 15, 0, tzinfo=timezone.utc)))
        # Christmas Day Friday 2026-12-25
        self.assertFalse(is_nyse_trading_day(datetime(2026, 12, 25, 15, 0, tzinfo=timezone.utc)))
        # Normal Monday 2026-12-21 15:00 UTC == 10:00 ET (market open)
        self.assertTrue(is_nyse_market_open(datetime(2026, 12, 21, 15, 0, tzinfo=timezone.utc)))
        # Normal Monday 2026-12-21 22:00 UTC == 17:00 ET (closed)
        self.assertFalse(is_nyse_market_open(datetime(2026, 12, 21, 22, 0, tzinfo=timezone.utc)))
        # Governance lock: forbids A0-A5 chaining or live order execution
        with self.assertRaises(ValueError):
            validate_job_type("A0_AUTO_ORCHESTRATE")
        with self.assertRaises(ValueError):
            validate_job_type("LIVE_ORDER")

    def test_scheduler_idempotency_worker_backoff_dead_letter_and_watchdog(self) -> None:
        scheduler = JobScheduler(
            self.adapter,
            specs=(ScheduledJobSpec("health_chk", "PROVIDER_HEALTH_CHECK", bucket_minutes=15, market_hours_only=False, max_attempts=2),),
        )
        t0 = datetime(2026, 12, 21, 15, 2, tzinfo=timezone.utc)
        first = scheduler.enqueue_due_jobs(now_utc=t0)
        second = scheduler.enqueue_due_jobs(now_utc=t0)
        self.assertEqual(len(first["enqueued"]), 1)
        self.assertEqual(len(second["enqueued"]), 0)
        self.assertEqual(second["skipped"][0]["reason"], "DUPLICATE_JOB_KEY")

        # Worker failing twice -> PENDING (backoff) -> DEAD_LETTER
        def _boom(_payload: dict[str, Any]) -> dict[str, Any]:
            raise RuntimeError("transient feed error")

        worker = JobWorker(self.adapter, {"PROVIDER_HEALTH_CHECK": _boom}, base_backoff_seconds=30)
        r1 = worker.run_once(now_utc=t0)
        self.assertEqual(r1["status"], "PENDING")
        # Not yet eligible before backoff expires
        self.assertEqual(worker.run_once(now_utc=datetime(2026, 12, 21, 15, 2, 10, tzinfo=timezone.utc))["status"], "IDLE")
        # Eligible after backoff -> exhausted max_attempts=2 -> DEAD_LETTER
        r2 = worker.run_once(now_utc=datetime(2026, 12, 21, 15, 3, 0, tzinfo=timezone.utc))
        self.assertEqual(r2["status"], "DEAD_LETTER")

        # Heartbeat & Watchdog integrity check
        worker.emit_heartbeat("arfez-worker", status="OK", now_utc=t0)
        locks = self.svc.get_locks_and_config()["immutable_security_locks"]
        wd = run_watchdog_report(
            locks=locks,
            prompts_dir=PROMPTS_DIR,
            manifest_path=MANIFEST_PATH,
            adapter=self.adapter,
            max_stale_seconds=60,
            now_utc=t0,
        )
        self.assertEqual(wd["status"], "OK")
        self.assertFalse(wd["auto_remediation_performed"])

        # Tampered lock must fail watchdog
        bad_locks = dict(locks)
        bad_locks["LIVE_EXECUTION_ALLOWED"] = True
        self.assertFalse(check_security_locks(bad_locks)["ok"])

    def test_round4_p0_4_persistent_watchdog_halt_blocks_jobs_restart_and_requires_manual_clear(self) -> None:
        import tempfile
        from backend.app.db.adapter import SQLiteAdapter
        from backend.app.db.config import resolve_database_config
        from backend.app.ops.watchdog import clear_ops_halt, get_ops_halt_state

        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "ops_halt_test.db")
            cfg = resolve_database_config(env="development", sqlite_db_path=db_path)
            adapter1 = SQLiteAdapter(cfg)
            sched1 = JobScheduler(adapter1)
            t0 = datetime(2026, 12, 22, 15, 0, tzinfo=timezone.utc)

            # 1. Handler returning DEGRADED_HALT JSON MUST NOT be marked SUCCEEDED and MUST persist global HALT
            sched1.enqueue_one("wd_halt", "WATCHDOG_INTEGRITY_CHECK", job_key="wd:halt:1", now_utc=t0)
            sched1.enqueue_one("cycle_after", "UNIFIED_CYCLE_DRY_RUN", job_key="cycle:after:1", payload={"snapshot": {"x": 1}}, now_utc=t0)
            w1 = JobWorker(
                adapter1,
                {
                    "WATCHDOG_INTEGRITY_CHECK": lambda _p: {"status": "DEGRADED_HALT", "locks_check": {"ok": False}},
                    "UNIFIED_CYCLE_DRY_RUN": lambda _p: {"status": "OK"},
                },
            )
            out1 = w1.run_once(now_utc=t0)
            self.assertEqual(out1["status"], "HALTED")
            self.assertEqual(out1["db_status"], "FAILED")
            row = adapter1.conn.execute("SELECT status FROM job_runs WHERE job_key='wd:halt:1'").fetchone()
            self.assertEqual(row[0], "FAILED")
            self.assertTrue(get_ops_halt_state(adapter1)["halted"])

            # 2. Subsequent analysis job MUST be refused (never claimed or executed)
            out2 = w1.run_once(now_utc=t0)
            self.assertEqual(out2["status"], "HALTED")
            row_after = adapter1.conn.execute("SELECT status, attempts FROM job_runs WHERE job_key='cycle:after:1'").fetchone()
            self.assertEqual(row_after[0], "PENDING")
            self.assertEqual(row_after[1], 0)
            adapter1.close()

            # 3. Simulated process restart: fresh adapter MUST still observe persistent DEGRADED_HALT
            adapter2 = SQLiteAdapter(cfg)
            self.assertTrue(get_ops_halt_state(adapter2)["halted"])
            w2 = JobWorker(adapter2, {"UNIFIED_CYCLE_DRY_RUN": lambda _p: {"status": "OK"}})
            self.assertEqual(w2.run_once(now_utc=t0)["status"], "HALTED")

            # 4. Unauthorized/unconfirmed clear attempts MUST fail closed
            with self.assertRaises(PermissionError):
                clear_ops_halt(adapter2, approved_by="bot", approval_reason="auto", actor_role="ADMIN", manual_approval_confirmed=False)
            with self.assertRaises(PermissionError):
                clear_ops_halt(adapter2, approved_by="op", approval_reason="try", actor_role="OPERATOR", manual_approval_confirmed=True)
            self.assertTrue(get_ops_halt_state(adapter2)["halted"])

            # 5. Authorized manual approval clears HALT and records audit trail
            cleared = clear_ops_halt(
                adapter2,
                approved_by="owner@arfez.local",
                approval_reason="Verified locks restored",
                actor_role="PROJECT_OWNER",
                manual_approval_confirmed=True,
                now_utc=t0,
            )
            self.assertFalse(cleared["halted"])
            self.assertFalse(get_ops_halt_state(adapter2)["halted"])

            # 6. After authorized manual clear, queued job resumes; then watchdog exception fails closed with persistent HALT & FAILED
            sched2 = JobScheduler(adapter2)
            sched2.enqueue_one("wd_boom", "WATCHDOG_INTEGRITY_CHECK", job_key="wd:boom:1", now_utc=t0 + timedelta(seconds=1))
            w_boom = JobWorker(
                adapter2,
                {
                    "UNIFIED_CYCLE_DRY_RUN": lambda _p: {"status": "OK"},
                    "WATCHDOG_INTEGRITY_CHECK": lambda _p: (_ for _ in ()).throw(RuntimeError("WATCHDOG_CRASH")),
                },
            )
            out_resume = w_boom.run_once(now_utc=t0 + timedelta(seconds=2))
            self.assertEqual(out_resume["status"], "SUCCEEDED")
            self.assertEqual(out_resume["job_key"], "cycle:after:1")

            out_boom = w_boom.run_once(now_utc=t0 + timedelta(seconds=2))
            self.assertEqual(out_boom["status"], "HALTED")
            self.assertEqual(out_boom["db_status"], "FAILED")
            self.assertEqual(out_boom["job_key"], "wd:boom:1")
            self.assertTrue(get_ops_halt_state(adapter2)["halted"])
            audit_rows = adapter2.conn.execute("SELECT event_type FROM ops_halt_audit ORDER BY created_at_utc ASC").fetchall()
            event_types = [r[0] for r in audit_rows]
            self.assertEqual(event_types.count("HALT_TRIGGERED"), 2)
            self.assertEqual(event_types.count("HALT_CLEARED"), 1)
            adapter2.close()


if __name__ == "__main__":
    unittest.main()
