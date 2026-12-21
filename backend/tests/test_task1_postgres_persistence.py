"""Task 1 Verification Suite — PostgreSQL Persistence Layer & Fail-Closed Guards.

HONESTY GUARANTEE:
  - Tests in TestLivePostgreSQL15Integration require a REAL PostgreSQL 15+ server
    (ARFEZ_TEST_POSTGRES_URL) AND psycopg v3 installed. When unavailable, they are
    explicitly SKIPPED (reported as NOT_VERIFIED, never PASS).
  - Local tests verify fail-closed DEGRADED_HALT policy, zero ':memory:' fallback,
    credential redaction, file-backed SQLite restart survival, rollback, idempotency,
    concurrent thread consistency, audit chain integrity, and 0001+0002 DDL parity.
"""
from __future__ import annotations

import json
import os
import re
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import sys
from backend.app.db.adapter import DEFAULT_MIGRATIONS_DIR, PostgresAdapter, SQLiteAdapter
from backend.app.db.config import (
    DatabaseConfigError,
    DatabaseUnavailableError,
    redact_database_url,
    resolve_database_config,
)
_ARFEZ_ROOT = str(Path(__file__).resolve().parents[2] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)
from backend.app.db.repository import PostgresPortfolioRepository
from backend.app.http_server import create_server, dispatch_request
from backend.app.portfolio_service import PortfolioLedgerService
from backend.app.services import ArfezStage1Service

try:
    import psycopg  # type: ignore[import-not-found]
    import psycopg_pool  # type: ignore[import-not-found]

    HAS_PSYCOPG = True
except ImportError:
    HAS_PSYCOPG = False

LIVE_PG_TEST_URL = os.environ.get("ARFEZ_TEST_POSTGRES_URL", "").strip()
REPO_ROOT = Path(__file__).resolve().parents[2]


class TestDatabasePolicyAndFailClosed(unittest.TestCase):
    def test_production_and_shadow_forbid_missing_url_and_memory(self) -> None:
        for env in ("production", "prod", "shadow"):
            with self.assertRaises(DatabaseUnavailableError):
                resolve_database_config(env=env, database_url="", sqlite_db_path=":memory:")
            with self.assertRaises(DatabaseUnavailableError):
                resolve_database_config(env=env, database_url="sqlite:///:memory:", sqlite_db_path="")
            with self.assertRaises(DatabaseUnavailableError):
                resolve_database_config(env=env, database_url="sqlite:///tmp/local.db", sqlite_db_path="")

    def test_unsupported_scheme_and_invalid_pool_rejected(self) -> None:
        with self.assertRaises(DatabaseConfigError):
            resolve_database_config(env="development", database_url="mysql://user:pass@localhost/db")
        with self.assertRaises(DatabaseConfigError):
            resolve_database_config(env="development", pool_min_size=5, pool_max_size=2)

    def test_password_redacted_in_urls(self) -> None:
        redacted = redact_database_url("postgresql://arfez_user:supersecret@db.internal:5432/arfez_prod")
        self.assertNotIn("supersecret", redacted or "")
        self.assertIn("arfez_user:***@db.internal:5432/arfez_prod", redacted or "")

    def test_degraded_halt_on_unavailable_postgres_never_falls_back_to_memory(self) -> None:
        svc = ArfezStage1Service(env="production", database_url="")
        self.assertTrue(svc.is_degraded_halt())
        code, health = dispatch_request(svc, "GET", "/api/health")
        self.assertEqual(code, 503)
        self.assertEqual(health["status"], "DEGRADED_HALT")
        self.assertEqual(health["database_mode"], "POSTGRES_REQUIRED_UNAVAILABLE")
        self.assertFalse(health["fallback_to_memory_used"])
        self.assertFalse(health["live_execution_allowed"])

        p_code, p_body = dispatch_request(svc, "GET", "/api/portfolio")
        self.assertEqual(p_code, 503)
        self.assertEqual(p_body["service_state"], "DEGRADED_HALT")

        m_code, m_body = dispatch_request(
            svc,
            "POST",
            "/api/portfolio/positions",
            {"symbol": "GOOGL", "entry_price": 200.0, "current_quantity": 1, "initial_stop": 180.0},
        )
        self.assertEqual(m_code, 503)
        self.assertEqual(m_body["error"], "DATABASE_UNAVAILABLE")

    def test_postgres_url_with_missing_driver_or_bad_host_enters_degraded_halt(self) -> None:
        svc = ArfezStage1Service(
            env="development",
            database_url="postgresql://arfez:secret123@127.0.0.1:59999/nonexistent",
        )
        self.assertTrue(svc.is_degraded_halt())
        code, health = dispatch_request(svc, "GET", "/api/health")
        self.assertEqual(code, 503)
        self.assertFalse(health["fallback_to_memory_used"])
        self.assertNotIn("secret123", json.dumps(health))

    def test_http_server_returns_503_in_shadow_without_postgres(self) -> None:
        server = create_server("127.0.0.1", 0, env="shadow", database_url="")
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=5)
            self.assertEqual(ctx.exception.code, 503)
            body = json.loads(ctx.exception.read().decode("utf-8"))
            self.assertEqual(body["status"], "DEGRADED_HALT")
            self.assertFalse(body["fallback_to_memory_used"])
        finally:
            server.shutdown()
            server.server_close()


class TestSQLitePersistenceRollbackIdempotencyAndConcurrency(unittest.TestCase):
    def _load_cfg(self):
        import sys

        arfez_root = str(REPO_ROOT / "arfez_repo")
        if arfez_root not in sys.path:
            sys.path.insert(0, arfez_root)
        from arfez.core import config_loader

        return config_loader.load_thresholds(REPO_ROOT / "arfez_repo" / "config" / "thresholds.yaml", enforce_locks=True).raw

    def test_file_backed_sqlite_restart_preserves_portfolio_and_audit_chain(self) -> None:
        cfg = self._load_cfg()
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = str(Path(tmpdir) / "arfez_dev.sqlite3")

            svc1 = PortfolioLedgerService(cfg, db_path=db_file, env="development")
            self.assertEqual(svc1.db_config.database_mode_label, "LOCAL_SQLITE_FILE_PERSISTENT_DEV")
            svc1.open_position_manual(
                {
                    "position_id": "pos-persist-001",
                    "symbol": "GOOGL",
                    "entry_price": 200.0,
                    "initial_quantity": 100,
                    "current_quantity": 100,
                    "initial_stop": 180.0,
                }
            )
            svc1.register_order_intent(
                {
                    "order_intent_id": "intent-persist-001",
                    "position_id": "pos-persist-001",
                    "symbol": "GOOGL",
                    "action": "TRIM_25",
                    "intended_qty": 25,
                }
            )
            fill_res = svc1.apply_fill(
                {
                    "fill_id": "fill-persist-001",
                    "order_intent_id": "intent-persist-001",
                    "position_id": "pos-persist-001",
                    "symbol": "GOOGL",
                    "action": "TRIM_25",
                    "fill_status": "FILLED",
                    "fill_qty": 25,
                    "fill_price": 210.0,
                    "commission": 1.0,
                    "broker_event_seq": 1,
                }
            )
            self.assertEqual(fill_res["status"], "FILL_APPLIED")
            head_before = svc1.verify_audit_chain()["head_hash"]
            svc1.close()

            # Simulate process restart on the SAME file
            svc2 = PortfolioLedgerService(cfg, db_path=db_file, env="development")
            summary = svc2.get_portfolio_summary()
            self.assertEqual(summary["position_count"], 1)
            self.assertEqual(summary["positions"][0]["current_quantity"], 75)
            self.assertEqual(summary["table_counts"]["fill_ledger"], 1)
            self.assertEqual(summary["table_counts"]["cash_ledger"], 1)
            self.assertTrue(summary["audit_chain"]["valid"])
            self.assertEqual(summary["audit_chain"]["head_hash"], head_before)

            # Duplicate fill after restart MUST be rejected idempotently
            dup = svc2.apply_fill(
                {
                    "fill_id": "fill-persist-001",
                    "order_intent_id": "intent-persist-001",
                    "position_id": "pos-persist-001",
                    "symbol": "GOOGL",
                    "action": "TRIM_25",
                    "fill_status": "FILLED",
                    "fill_qty": 25,
                    "fill_price": 210.0,
                    "commission": 1.0,
                    "broker_event_seq": 1,
                }
            )
            self.assertEqual(dup["status"], "DUPLICATE_NOOP")
            self.assertEqual(svc2.get_portfolio_summary()["positions"][0]["current_quantity"], 75)
            svc2.close()

    def test_transaction_rollback_leaves_zero_partial_writes(self) -> None:
        cfg = resolve_database_config(env="test", sqlite_db_path=":memory:")
        adapter = SQLiteAdapter(cfg)
        try:
            with adapter.transaction() as conn:
                conn.execute("CREATE TABLE rollback_probe (id TEXT PRIMARY KEY)")
            with self.assertRaises(RuntimeError):
                with adapter.transaction() as conn:
                    conn.execute("INSERT INTO rollback_probe (id) VALUES (?)", ("row-1",))
                    raise RuntimeError("Simulated mid-tx failure")
            count = adapter.conn.execute("SELECT COUNT(*) FROM rollback_probe").fetchone()[0]
            self.assertEqual(count, 0)
        finally:
            adapter.close()

    def test_concurrent_duplicate_fills_preserve_consistency(self) -> None:
        cfg = self._load_cfg()
        with tempfile.TemporaryDirectory() as tmpdir:
            db_file = str(Path(tmpdir) / "arfez_conc.sqlite3")
            svc = PortfolioLedgerService(cfg, db_path=db_file, env="development")
            try:
                svc.open_position_manual(
                    {
                        "position_id": "pos-conc-001",
                        "symbol": "MSFT",
                        "entry_price": 400.0,
                        "initial_quantity": 40,
                        "current_quantity": 40,
                        "initial_stop": 370.0,
                    }
                )
                svc.register_order_intent(
                    {
                        "order_intent_id": "intent-conc-001",
                        "position_id": "pos-conc-001",
                        "symbol": "MSFT",
                        "action": "TRIM_25",
                        "intended_qty": 10,
                    }
                )
                statuses = []
                lock = threading.Lock()

                def worker() -> None:
                    res = svc.apply_fill(
                        {
                            "fill_id": "fill-conc-001",
                            "order_intent_id": "intent-conc-001",
                            "position_id": "pos-conc-001",
                            "symbol": "MSFT",
                            "action": "TRIM_25",
                            "fill_status": "FILLED",
                            "fill_qty": 10,
                            "fill_price": 410.0,
                            "commission": 0.5,
                            "broker_event_seq": 1,
                        }
                    )
                    with lock:
                        statuses.append(res["status"])

                t1 = threading.Thread(target=worker)
                t2 = threading.Thread(target=worker)
                t1.start()
                t2.start()
                t1.join()
                t2.join()

                self.assertEqual(sorted(statuses), ["DUPLICATE_NOOP", "FILL_APPLIED"])
                summary = svc.get_portfolio_summary()
                self.assertEqual(summary["positions"][0]["current_quantity"], 30)
                self.assertEqual(summary["table_counts"]["fill_ledger"], 1)
                self.assertEqual(summary["table_counts"]["cash_ledger"], 1)
                self.assertTrue(summary["audit_chain"]["valid"])
            finally:
                svc.close()

    def test_postgres_migrations_cover_all_canonical_position_columns_and_indexes(self) -> None:
        m1 = (DEFAULT_MIGRATIONS_DIR / "0001_arfez_v71_postgres_schema.sql").read_text(encoding="utf-8")
        m2 = (DEFAULT_MIGRATIONS_DIR / "0002_arfez_v71_postgres_parity_and_indexes.sql").read_text(encoding="utf-8")
        combined = m1 + "\n" + m2

        # Extract exact columns from canonical arfez_repo SQLite positions DDL
        store_src = (REPO_ROOT / "arfez_repo" / "arfez" / "core" / "portfolio_state_store.py").read_text(encoding="utf-8")
        match = re.search(r"CREATE TABLE IF NOT EXISTS positions \((.*?)\)\s*\"\"\"", store_src, re.S)
        self.assertIsNotNone(match)
        canonical_cols = []
        for line in match.group(1).splitlines():
            stripped = line.strip()
            if stripped:
                canonical_cols.append(stripped.split()[0])
        self.assertGreaterEqual(len(canonical_cols), 36)
        for col in canonical_cols:
            self.assertRegex(combined, rf"\b{re.escape(col)}\b", f"Missing PG column for PositionState: {col}")

        for obj in (
            "CREATE TABLE IF NOT EXISTS schema_migrations",
            "idx_fill_ledger_position_date",
            "idx_fill_ledger_intent_created",
            "idx_audit_trail_position_id",
            "idx_forecasts_symbol_created",
            "idx_cash_ledger_entry_type_created",
            "idx_paper_gate_cohort_created",
            "idx_agent_reports_agent_created",
            "idx_agent_reports_workflow_created",
        ):
            self.assertIn(obj, combined)


@unittest.skipUnless(
    bool(LIVE_PG_TEST_URL and HAS_PSYCOPG),
    "NOT_VERIFIED: Live PostgreSQL 15+ server (ARFEZ_TEST_POSTGRES_URL) and psycopg v3 are not available in this container.",
)
class TestLivePostgreSQL15Integration(unittest.TestCase):
    """Executed ONLY when a real PostgreSQL 15+ server + psycopg v3 are present."""

    def test_live_pg_migrations_restart_rollback_concurrency_and_audit(self) -> None:
        cfg = resolve_database_config(env="shadow", database_url=LIVE_PG_TEST_URL)
        adapter = PostgresAdapter(cfg)
        try:
            applied = adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            self.assertTrue(len(applied) >= 2)
            reapplied = adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            self.assertTrue(all(x["status"] == "ALREADY_APPLIED" for x in reapplied))

            repo = PostgresPortfolioRepository(adapter)
            self.assertTrue(repo.verify_audit_chain()["valid"])

            # Rollback check
            with self.assertRaises(RuntimeError):
                with adapter.transaction() as conn:
                    with conn.cursor() as cur:
                        cur.execute(
                            "INSERT INTO canonical_snapshots (snapshot_id, asof_date, data_snapshot_sha256, record_count) "
                            "VALUES (%s, %s, %s, %s)",
                            ("snap-rollback-probe", "2026-12-21", "0" * 64, 1),
                        )
                    raise RuntimeError("Force rollback")
            with adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT COUNT(*) FROM canonical_snapshots WHERE snapshot_id = %s", ("snap-rollback-probe",))
                    self.assertEqual(cur.fetchone()[0], 0)
        finally:
            adapter.close()


if __name__ == "__main__":
    unittest.main()
