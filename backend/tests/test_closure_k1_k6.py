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
        from backend.app.ops.watchdog import (
            clear_ops_halt,
            get_ops_halt_state,
            issue_halt_clear_auth_context,
            verify_ops_halt_audit_chain,
        )
        from backend.app.security import SecurityConfig

        admin_tok = "unit-test-admin-token-0123456789abcdef"
        op_tok = "unit-test-operator-token-0123456789ab"
        sec_cfg = SecurityConfig(
            env="test",
            read_token="unit-test-reader-token-0123456789abcd",
            api_token=op_tok,
            admin_token=admin_tok,
            allowed_origins=(),
            rate_limit_per_min=120,
        )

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

            # 4. Unconfirmed clear or wrong token MUST fail closed
            auth_ctx = issue_halt_clear_auth_context(
                authorization_header=f"Bearer {admin_tok}",
                actor_id="owner@arfez.local",
                approval_ticket_id="INC-2026-0042",
                security_config=sec_cfg,
                now_utc=t0,
            )
            with self.assertRaises(PermissionError):
                clear_ops_halt(
                    adapter2,
                    auth_context=auth_ctx,
                    approval_reason="auto",
                    manual_approval_confirmed=False,
                    security_config=sec_cfg,
                )
            with self.assertRaises(PermissionError):
                issue_halt_clear_auth_context(
                    authorization_header=f"Bearer {op_tok}",
                    actor_id="op@arfez.local",
                    approval_ticket_id="INC-2026-0043",
                    security_config=sec_cfg,
                    now_utc=t0,
                )
            self.assertTrue(get_ops_halt_state(adapter2)["halted"])

            # 5. Server-verified ADMIN OpsAuthContext clears HALT and records hash-chained audit trail
            cleared = clear_ops_halt(
                adapter2,
                auth_context=auth_ctx,
                approval_reason="Verified locks restored",
                manual_approval_confirmed=True,
                security_config=sec_cfg,
                now_utc=t0,
            )
            self.assertFalse(cleared["halted"])
            self.assertEqual(cleared["role"], "ADMIN")
            self.assertEqual(cleared["approval_ticket_id"], "INC-2026-0042")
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
            audit_rows = adapter2.conn.execute("SELECT event_type FROM ops_halt_audit ORDER BY event_seq ASC").fetchall()
            event_types = [r[0] for r in audit_rows]
            self.assertEqual(event_types.count("HALT_TRIGGERED"), 2)
            self.assertEqual(event_types.count("HALT_CLEARED"), 1)
            self.assertTrue(verify_ops_halt_audit_chain(adapter2)["ok"])
            adapter2.close()

    def test_round4_2_p0_1_halt_clear_blocks_spoofing_and_verifies_audit_chain(self) -> None:
        import tempfile
        from backend.app.db.adapter import SQLiteAdapter
        from backend.app.db.config import resolve_database_config
        from backend.app.ops.watchdog import (
            OpsAuthContext,
            clear_ops_halt,
            get_ops_halt_state,
            issue_halt_clear_auth_context,
            set_ops_halt,
            verify_ops_halt_audit_chain,
        )
        from backend.app.security import SecurityConfig

        admin_tok = "r42-admin-secret-token-9876543210abcd"
        op_tok = "r42-operator-secret-token-9876543210"
        rd_tok = "r42-reader-secret-token-9876543210ab"
        sec_cfg = SecurityConfig(
            env="development",
            read_token=rd_tok,
            api_token=op_tok,
            admin_token=admin_tok,
            allowed_origins=(),
            rate_limit_per_min=120,
        )
        no_admin_cfg = SecurityConfig(
            env="development",
            read_token=rd_tok,
            api_token=op_tok,
            admin_token=None,
            allowed_origins=(),
            rate_limit_per_min=120,
        )

        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "r42_auth.db")
            cfg = resolve_database_config(env="development", sqlite_db_path=db_path)
            adapter = SQLiteAdapter(cfg)
            t0 = datetime(2026, 12, 23, 10, 0, tzinfo=timezone.utc)
            set_ops_halt(adapter, reason="WATCHDOG_TEST", source="WATCHDOG", now_utc=t0)
            self.assertTrue(get_ops_halt_state(adapter)["halted"])

            # 1. Old spoofable actor_role / approved_by params are rejected by signature
            with self.assertRaises(TypeError):
                clear_ops_halt(  # type: ignore[call-arg]
                    adapter,
                    approved_by="fake-owner@arfez.local",
                    actor_role="PROJECT_OWNER",
                    approval_reason="spoof",
                    manual_approval_confirmed=True,
                )
            with self.assertRaises(TypeError):
                clear_ops_halt(  # type: ignore[call-arg]
                    adapter,
                    approval_reason="missing-auth-context",
                    manual_approval_confirmed=True,
                )

            # 2. Missing ARFEZ_ADMIN_TOKEN fails closed even in development / DEV_UNAUTHENTICATED
            with self.assertRaises(PermissionError):
                issue_halt_clear_auth_context(
                    authorization_header=f"Bearer {admin_tok}",
                    actor_id="owner",
                    approval_ticket_id="INC-1",
                    security_config=no_admin_cfg,
                )

            # 3. READER / OPERATOR / missing header tokens cannot mint OpsAuthContext
            for bad_hdr in (None, "", "Basic abc", f"Bearer {rd_tok}", f"Bearer {op_tok}", "Bearer wrong"):
                with self.assertRaises(PermissionError):
                    issue_halt_clear_auth_context(
                        authorization_header=bad_hdr,
                        actor_id="attacker",
                        approval_ticket_id="INC-2",
                        security_config=sec_cfg,
                    )

            # 4. Forged OpsAuthContext (fake role or forged HMAC) fails closed
            forged = OpsAuthContext(
                actor_id="attacker",
                role="ADMIN",
                approval_ticket_id="INC-FAKE",
                issued_at_utc=t0.isoformat(),
                verification_hmac="0" * 64,
            )
            with self.assertRaises(PermissionError):
                clear_ops_halt(
                    adapter,
                    auth_context=forged,
                    approval_reason="forged",
                    manual_approval_confirmed=True,
                    security_config=sec_cfg,
                )
            # Also non-OpsAuthContext object rejected
            with self.assertRaises(PermissionError):
                clear_ops_halt(
                    adapter,
                    auth_context={"role": "ADMIN"},  # type: ignore[arg-type]
                    approval_reason="dict-spoof",
                    manual_approval_confirmed=True,
                    security_config=sec_cfg,
                )
            self.assertTrue(get_ops_halt_state(adapter)["halted"])

            # 5. Valid ADMIN token clears halt; hash chain verifies; tampering is detected
            valid_ctx = issue_halt_clear_auth_context(
                authorization_header=f"Bearer {admin_tok}",
                actor_id="admin@arfez.local",
                approval_ticket_id="INC-REAL-9",
                security_config=sec_cfg,
                now_utc=t0,
            )
            # Even valid OpsAuthContext rejected if server admin_token is removed
            with self.assertRaises(PermissionError):
                clear_ops_halt(
                    adapter,
                    auth_context=valid_ctx,
                    approval_reason="no-secret",
                    manual_approval_confirmed=True,
                    security_config=no_admin_cfg,
                )
            cleared = clear_ops_halt(
                adapter,
                auth_context=valid_ctx,
                approval_reason="Approved after audit",
                manual_approval_confirmed=True,
                security_config=sec_cfg,
                now_utc=t0 + timedelta(seconds=5),
            )
            self.assertFalse(cleared["halted"])
            chain_ok = verify_ops_halt_audit_chain(adapter)
            self.assertTrue(chain_ok["ok"])
            self.assertEqual(chain_ok["event_count"], 2)

            # Tampering with persisted audit record breaks chain verification
            adapter.conn.execute("UPDATE ops_halt_audit SET reason = 'TAMPERED' WHERE event_type = 'HALT_CLEARED'")
            adapter.conn.commit()
            chain_bad = verify_ops_halt_audit_chain(adapter)
            self.assertFalse(chain_bad["ok"])
            self.assertEqual(chain_bad["reason"], "RECORD_HASH_MISMATCH")
            adapter.close()

    def test_round4_2_p0_2_worker_claim_then_halt_race_and_mid_handler_halt(self) -> None:
        import tempfile
        from backend.app.db.adapter import SQLiteAdapter
        from backend.app.db.config import resolve_database_config
        from backend.app.ops.watchdog import get_ops_halt_state, set_ops_halt

        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "r42_race.db")
            cfg = resolve_database_config(env="development", sqlite_db_path=db_path)
            adapter_a = SQLiteAdapter(cfg)
            adapter_b = SQLiteAdapter(cfg)
            sched = JobScheduler(adapter_a)
            t0 = datetime(2026, 12, 23, 11, 0, tzinfo=timezone.utc)

            # Case A: Worker A claims job, Worker B triggers global HALT before handler runs -> handler MUST NOT execute
            sched.enqueue_one("race_pre", "UNIFIED_CYCLE_DRY_RUN", job_key="race:pre:1", payload={"snapshot": {"k": 1}}, now_utc=t0)
            executed_a = []

            class _ClaimThenHaltWorker(JobWorker):
                def _claim_next(self, now: datetime):
                    job = super()._claim_next(now)
                    if job is not None:
                        # Worker B triggers global HALT right after Worker A claimed the row
                        set_ops_halt(adapter_b, reason="WORKER_B_HALT_AFTER_CLAIM", source="WATCHDOG_B", now_utc=now)
                    return job

            worker_a = _ClaimThenHaltWorker(
                adapter_a,
                {"UNIFIED_CYCLE_DRY_RUN": lambda _p: (executed_a.append(1) or {"status": "OK"})},
                worker_id="worker-a",
            )
            out_a = worker_a.run_once(now_utc=t0)
            self.assertEqual(out_a["status"], "ABORTED_BY_HALT")
            self.assertEqual(out_a["db_status"], "ABORTED_BY_HALT")
            self.assertFalse(out_a["handler_executed"])
            self.assertEqual(executed_a, [])
            row_a = adapter_a.conn.execute("SELECT status FROM job_runs WHERE job_key='race:pre:1'").fetchone()
            self.assertEqual(row_a[0], "ABORTED_BY_HALT")
            self.assertTrue(get_ops_halt_state(adapter_a)["halted"])

            # Reset halt state directly in test DB to run Case B (isolated sub-scenario)
            adapter_a.conn.execute("UPDATE ops_halt_state SET halted = 0, status = 'RUNNING' WHERE gate_id = 'GLOBAL'")
            adapter_a.conn.commit()

            # Case B: Mid-handler HALT by Worker B -> atomic _finish_success() MUST refuse SUCCEEDED and keep ABORTED_BY_HALT
            sched.enqueue_one("race_mid", "UNIFIED_CYCLE_DRY_RUN", job_key="race:mid:1", payload={"snapshot": {"k": 2}}, now_utc=t0)
            executed_b = []

            def _mid_handler(_payload):
                executed_b.append(1)
                res_h = set_ops_halt(adapter_b, reason="WORKER_B_MID_HANDLER_HALT", source="WATCHDOG_B", now_utc=t0)
                self.assertGreaterEqual(res_h["aborted_running_jobs"], 1)
                return {"status": "OK", "computed": True}

            worker_mid = JobWorker(adapter_a, {"UNIFIED_CYCLE_DRY_RUN": _mid_handler}, worker_id="worker-mid")
            out_mid = worker_mid.run_once(now_utc=t0)
            self.assertEqual(executed_b, [1])
            self.assertEqual(out_mid["status"], "ABORTED_BY_HALT")
            self.assertEqual(out_mid["db_status"], "ABORTED_BY_HALT")
            row_b = adapter_a.conn.execute("SELECT status FROM job_runs WHERE job_key='race:mid:1'").fetchone()
            self.assertEqual(row_b[0], "ABORTED_BY_HALT")

            # Case C: Mid-handler exception during concurrent HALT -> ABORTED_BY_HALT (never re-queued PENDING)
            adapter_a.conn.execute("UPDATE ops_halt_state SET halted = 0, status = 'RUNNING' WHERE gate_id = 'GLOBAL'")
            adapter_a.conn.commit()
            sched.enqueue_one("race_exc", "UNIFIED_CYCLE_DRY_RUN", job_key="race:exc:1", payload={"snapshot": {"k": 3}}, now_utc=t0)

            def _exc_handler(_payload):
                set_ops_halt(adapter_b, reason="WORKER_B_EXC_HALT", source="WATCHDOG_B", now_utc=t0)
                raise RuntimeError("interrupted")

            worker_exc = JobWorker(adapter_a, {"UNIFIED_CYCLE_DRY_RUN": _exc_handler}, worker_id="worker-exc")
            out_exc = worker_exc.run_once(now_utc=t0)
            self.assertEqual(out_exc["status"], "ABORTED_BY_HALT")
            row_c = adapter_a.conn.execute("SELECT status FROM job_runs WHERE job_key='race:exc:1'").fetchone()
            self.assertEqual(row_c[0], "ABORTED_BY_HALT")

            # Case D: Fresh adapter restart still observes HALT
            adapter_restart = SQLiteAdapter(cfg)
            self.assertTrue(get_ops_halt_state(adapter_restart)["halted"])
            adapter_restart.close()
            adapter_b.close()
            adapter_a.close()

    def test_round4_3_http_ops_halt_endpoints_security_and_no_secret_leak(self) -> None:
        import json
        import tempfile
        import threading
        import urllib.error
        import urllib.request
        from http.server import ThreadingHTTPServer
        from backend.app.http_server import make_handler
        from backend.app.ops.watchdog import get_ops_halt_state, set_ops_halt
        from backend.app.security import SecurityConfig

        admin_tok = "r43-http-admin-token-0123456789abcdef"
        op_tok = "r43-http-operator-token-0123456789abc"
        rd_tok = "r43-http-reader-token-0123456789abcde"
        sec_cfg = SecurityConfig(
            env="development",
            read_token=rd_tok,
            api_token=op_tok,
            admin_token=admin_tok,
            allowed_origins=("http://localhost:3000",),
            rate_limit_per_min=300,
        )
        no_admin_cfg = SecurityConfig(
            env="development",
            read_token=None,
            api_token=None,
            admin_token=None,
            allowed_origins=("http://localhost:3000",),
            rate_limit_per_min=300,
        )

        def _http_call(base_url: str, method: str, path: str, body: dict | None = None, auth_header: str | None = None):
            data = json.dumps(body).encode("utf-8") if body is not None else None
            headers = {"Content-Type": "application/json"}
            if auth_header is not None:
                headers["Authorization"] = auth_header
            req = urllib.request.Request(f"{base_url}{path}", data=data, headers=headers, method=method)
            try:
                with urllib.request.urlopen(req, timeout=5) as resp:
                    raw = resp.read().decode("utf-8")
                    return resp.status, json.loads(raw), raw
            except urllib.error.HTTPError as err:
                raw = err.read().decode("utf-8")
                return err.code, json.loads(raw), raw

        with tempfile.TemporaryDirectory() as td:
            db_path = str(Path(td) / "r43_http_halt.db")
            svc = ArfezStage1Service(env="development", sqlite_db_path=db_path)
            adapter = svc._require_portfolio().adapter
            set_ops_halt(adapter, reason="HTTP_TEST_HALT", source="WATCHDOG")
            self.assertTrue(get_ops_halt_state(adapter)["halted"])

            # 1. Server with NO ARFEZ_ADMIN_TOKEN in development mode MUST fail closed (503)
            srv_no_admin = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(svc, security_config=no_admin_cfg))
            t_no = threading.Thread(target=srv_no_admin.serve_forever, daemon=True)
            t_no.start()
            try:
                url_no = f"http://127.0.0.1:{srv_no_admin.server_port}"
                code, data, raw = _http_call(
                    url_no,
                    "POST",
                    "/api/ops/halt/clear",
                    {
                        "actor_id": "owner",
                        "approval_ticket_id": "INC-43-0",
                        "approval_reason": "no token env",
                        "manual_approval_confirmed": True,
                    },
                )
                self.assertEqual(code, 503)
                self.assertEqual(data["error"], "ADMIN_TOKEN_NOT_CONFIGURED")
                self.assertTrue(get_ops_halt_state(adapter)["halted"])
            finally:
                srv_no_admin.shutdown()
                srv_no_admin.server_close()

            # 2. Server with real ADMIN/OPERATOR/READER tokens
            srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(svc, security_config=sec_cfg))
            t = threading.Thread(target=srv.serve_forever, daemon=True)
            t.start()
            try:
                url = f"http://127.0.0.1:{srv.server_port}"
                valid_body = {
                    "actor_id": "ops-lead@arfez.local",
                    "approval_ticket_id": "INC-2026-4301",
                    "approval_reason": "Verified locks and hashes restored",
                    "manual_approval_confirmed": True,
                }

                # Missing / malformed / invalid token -> 401
                for hdr in (None, "Basic xyz", "Bearer wrong-token"):
                    code, _d, raw = _http_call(url, "POST", "/api/ops/halt/clear", valid_body, auth_header=hdr)
                    self.assertEqual(code, 401)
                    self.assertNotIn(admin_tok, raw)
                    self.assertNotIn("wrong-token", raw)
                    self.assertTrue(get_ops_halt_state(adapter)["halted"])

                # READER / OPERATOR tokens -> 403
                for tok in (rd_tok, op_tok):
                    code, _d, raw = _http_call(url, "POST", "/api/ops/halt/clear", valid_body, auth_header=f"Bearer {tok}")
                    self.assertEqual(code, 403)
                    self.assertNotIn(tok, raw)
                    self.assertNotIn(admin_tok, raw)
                    self.assertTrue(get_ops_halt_state(adapter)["halted"])

                # Spoofed role/identity/hmac fields in body -> 400 (even with valid ADMIN token!)
                for spoof_patch in (
                    {"actor_role": "PROJECT_OWNER"},
                    {"approved_by": "owner@arfez.local"},
                    {"role": "ADMIN"},
                    {"verification_hmac": "0" * 64},
                    {"auth_context": {"role": "ADMIN"}},
                    {"admin_token": admin_tok},
                ):
                    spoof_body = dict(valid_body, **spoof_patch)
                    code, data, raw = _http_call(url, "POST", "/api/ops/halt/clear", spoof_body, auth_header=f"Bearer {admin_tok}")
                    self.assertEqual(code, 400)
                    self.assertIn("SPOOFED_AUTH_FIELDS_REJECTED", data.get("detail", ""))
                    self.assertNotIn(admin_tok, raw)
                    self.assertTrue(get_ops_halt_state(adapter)["halted"])

                # Unconfirmed manual approval (False or string "true") -> 400
                for bad_confirm in (False, "true", 1):
                    code, _d, _raw = _http_call(
                        url,
                        "POST",
                        "/api/ops/halt/clear",
                        dict(valid_body, manual_approval_confirmed=bad_confirm),
                        auth_header=f"Bearer {admin_tok}",
                    )
                    self.assertEqual(code, 400)
                    self.assertTrue(get_ops_halt_state(adapter)["halted"])

                # Authorized ADMIN clear -> 200 and zero secrets/HMAC in response
                code, cleared, raw = _http_call(url, "POST", "/api/ops/halt/clear", valid_body, auth_header=f"Bearer {admin_tok}")
                self.assertEqual(code, 200)
                self.assertFalse(cleared["halted"])
                self.assertEqual(cleared["status"], "RUNNING")
                self.assertEqual(cleared["role"], "ADMIN")
                self.assertEqual(cleared["approval_ticket_id"], "INC-2026-4301")
                for secret_val in (admin_tok, op_tok, rd_tok, "verification_hmac", "Bearer"):
                    self.assertNotIn(secret_val, raw)
                self.assertFalse(get_ops_halt_state(adapter)["halted"])

                # GET /api/ops/halt with READER token -> 200, audit_chain valid
                code_get, status_body, raw_get = _http_call(url, "GET", "/api/ops/halt", auth_header=f"Bearer {rd_tok}")
                self.assertEqual(code_get, 200)
                self.assertFalse(status_body["halted"])
                self.assertTrue(status_body["audit_chain"]["ok"])
                self.assertEqual(status_body["audit_chain"]["event_count"], 2)
                self.assertNotIn(admin_tok, raw_get)
                self.assertNotIn("verification_hmac", raw_get)

                # Tampering audit row surfaces as audit_chain.ok=False
                adapter.conn.execute("UPDATE ops_halt_audit SET reason = 'FORGED' WHERE event_type = 'HALT_CLEARED'")
                adapter.conn.commit()
                code_tamper, tamper_body, _ = _http_call(url, "GET", "/api/ops/halt", auth_header=f"Bearer {rd_tok}")
                self.assertEqual(code_tamper, 200)
                self.assertFalse(tamper_body["audit_chain"]["ok"])
                self.assertEqual(tamper_body["audit_chain"]["reason"], "RECORD_HASH_MISMATCH")
            finally:
                srv.shutdown()
                srv.server_close()
                svc.close()


if __name__ == "__main__":
    unittest.main()
