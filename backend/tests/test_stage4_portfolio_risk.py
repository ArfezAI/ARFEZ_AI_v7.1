"""Executable Stage 4 verification suite (5-table reconciliation, Golden Rule, VaR/ES ODR-14 & KillSwitch)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from backend.app.http_server import create_server


class TestStage4PortfolioAndRisk(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path: str):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_postgres_migration_sql_exists_with_all_core_tables(self) -> None:
        ddl_path = Path(__file__).resolve().parents[1] / "migrations" / "0001_arfez_v71_postgres_schema.sql"
        self.assertTrue(ddl_path.exists())
        sql = ddl_path.read_text(encoding="utf-8")
        for table in (
            "canonical_snapshots",
            "canonical_market_records",
            "forecasts",
            "decision_snapshots",
            "positions",
            "order_intents",
            "fill_ledger",
            "cash_ledger",
            "audit_trail",
            "auth_nonces",
            "paper_gate_signals",
            "agent_reports",
        ):
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", sql)

    def test_golden_rule_no_fill_no_position_or_cash_change_and_idempotent_fills(self) -> None:
        # 1. Seed manual paper position
        code, opened = self._post(
            "/api/portfolio/positions",
            {
                "position_id": "pos-s4-googl-001",
                "symbol": "GOOGL",
                "entry_price": 200.0,
                "initial_quantity": 100,
                "current_quantity": 100,
                "initial_stop": 185.0,
                "current_stop": 185.0,
                "entry_time": "2026-12-01T15:00:00Z",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(opened["position"]["current_quantity"], 100)

        # 2. Register order intent -> MUST NOT mutate position or cash
        code, intent_res = self._post(
            "/api/portfolio/order-intents",
            {
                "order_intent_id": "intent-s4-001",
                "position_id": "pos-s4-googl-001",
                "symbol": "GOOGL",
                "action": "TRIM_25",
                "intended_qty": 25,
                "limit_or_ref_price": 210.0,
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(intent_res["status"], "PENDING_FILL_CONFIRMATION")
        self.assertFalse(intent_res["position_mutated"])
        self.assertFalse(intent_res["cash_mutated"])

        code, mid = self._get("/api/portfolio")
        self.assertEqual(code, 200)
        self.assertEqual(mid["positions"][0]["current_quantity"], 100)
        self.assertEqual(mid["cash_ledger_balance_usd"], 0.0)
        self.assertEqual(mid["table_counts"]["order_intents"], 1)
        self.assertEqual(mid["table_counts"]["fill_ledger"], 0)
        self.assertEqual(mid["table_counts"]["cash_ledger"], 0)

        # 3. Record a forecast entry (reconciliation table #1)
        code, fc = self._post(
            "/api/portfolio/forecasts",
            {
                "snapshot_id": "snap-s4-001",
                "symbol": "GOOGL",
                "horizon_days": 5,
                "dir_prob": 71.0,
                "ret_prob": 68.0,
                "class_probability": {"BULLISH": 71.0, "NEUTRAL": 19.0, "BEARISH": 10.0},
                "arfez_score": 74.5,
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(fc["status"], "FORECAST_RECORDED")

        # 4. Apply verified fill -> NOW position and cash_ledger update
        fill_payload = {
            "fill_event": {
                "fill_id": "fill-s4-001",
                "order_intent_id": "intent-s4-001",
                "position_id": "pos-s4-googl-001",
                "symbol": "GOOGL",
                "action": "TRIM_25",
                "fill_status": "FILLED",
                "fill_qty": 25,
                "fill_price": 210.0,
                "commission": 1.0,
                "broker_event_seq": 1,
            },
            "market_data": {"regime": "RISK_ON", "close": 210.0, "atr14": 4.0},
            "now_utc": "2026-12-18T21:10:00Z",
        }
        code, f1 = self._post("/api/portfolio/fills", fill_payload)
        self.assertEqual(code, 200)
        self.assertEqual(f1["status"], "FILL_APPLIED")
        self.assertEqual(f1["position"]["current_quantity"], 75)
        self.assertGreater(f1["cash_delta_recorded"], 5000.0)
        self.assertIsNotNone(f1["cash_entry_id"])

        # 5. Replay identical fill_id -> DUPLICATE_NOOP, zero double counting
        code, f_dup = self._post("/api/portfolio/fills", fill_payload)
        self.assertEqual(code, 200)
        self.assertEqual(f_dup["status"], "DUPLICATE_NOOP")
        self.assertIsNone(f_dup["cash_entry_id"])

        # 6. Verify reconciliation snapshot
        code, rec = self._get("/api/portfolio/reconciliation")
        self.assertEqual(code, 200)
        self.assertEqual(rec["database_mode"], "LOCAL_SQLITE_DEV_LEDGER_PG_DDL_READY")
        self.assertEqual(rec["positions"][0]["current_quantity"], 75)
        self.assertEqual(rec["table_counts"]["forecasts"], 1)
        self.assertEqual(rec["table_counts"]["fill_ledger"], 1)
        self.assertEqual(rec["table_counts"]["cash_ledger"], 1)
        self.assertTrue(rec["audit_chain"]["valid"])
        self.assertAlmostEqual(rec["cash_ledger_balance_usd"], f1["cash_delta_recorded"], places=4)

        # 7. Unknown order_intent_id fails closed
        code, bad_fill = self._post(
            "/api/portfolio/fills",
            {
                "fill_event": {
                    "fill_id": "fill-s4-bad",
                    "order_intent_id": "intent-does-not-exist",
                    "position_id": "pos-s4-googl-001",
                    "symbol": "GOOGL",
                    "action": "TRIM_25",
                    "fill_status": "FILLED",
                    "fill_qty": 10,
                    "fill_price": 210.0,
                    "broker_event_seq": 1,
                }
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(bad_fill["status"], "ORDER_INTENT_NOT_FOUND")

    def test_var_es_respects_odr14_lock_and_computes_historical_when_confirmed(self) -> None:
        losses = [0.001 * (i % 30) for i in range(252)]
        # Default (ODR-14 null -> LOCKED)
        code, locked = self._post("/api/risk/var-es", {"daily_losses": losses})
        self.assertEqual(code, 200)
        self.assertTrue(locked["odr14_config_lock"])
        self.assertEqual(locked["status"], "INVALID_CONTRACT")
        self.assertEqual(locked["reason_code"], "ODR_14_V04_SIGN_CONVENTION_REQUIRED")
        self.assertTrue(locked["var_breach"])  # fail-closed

        # Explicitly supplied convention for evaluation
        code, ok = self._post(
            "/api/risk/var-es",
            {"daily_losses": losses, "loss_sign_convention": "POSITIVE_LOSS"},
        )
        self.assertEqual(code, 200)
        self.assertEqual(ok["status"], "OK")
        self.assertFalse(ok["parametric_var_included_in_trigger"])
        self.assertIsNotNone(ok["var_95"])
        self.assertIsNotNone(ok["es_95"])

    def test_kill_switch_latched_never_resets_on_new_calendar_week(self) -> None:
        code, latch = self._post(
            "/api/risk/kill-switch",
            {
                "daily_pnl_pct": -0.07,
                "drawdown_pct": -0.08,
                "weekly_pnl_pct": -0.07,
                "measurement_week_id": "2026-W50",
                "now_utc": "2026-12-18T18:00:00Z",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(latch["status"], "LATCHED")
        self.assertFalse(latch["calendar_reset"])

        # Advance to next week with normal PnL -> MUST remain LATCHED
        code, next_wk = self._post(
            "/api/risk/kill-switch",
            {
                "state": latch,
                "daily_pnl_pct": 0.01,
                "drawdown_pct": -0.02,
                "weekly_pnl_pct": 0.01,
                "measurement_week_id": "2026-W51",
                "now_utc": "2026-12-21T15:00:00Z",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(next_wk["status"], "LATCHED")
        self.assertEqual(next_wk["last_reason"], "LATCHED_HELD_CALENDAR_RESET_FALSE")


if __name__ == "__main__":
    unittest.main()
