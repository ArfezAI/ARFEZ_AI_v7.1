"""Executable Stage 3 verification suite (BuyScannerService, SellEngine & UnifiedCycleService)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request

from backend.app.http_server import create_server


def _snapshot_payload(symbol: str = "GOOGL", value: float = 200.0, quality_status: str = "VERIFIED"):
    return {
        "snapshot_id": f"snap-s3-{symbol.lower()}",
        "asof_date": "2026-12-18",
        "records": [
            {
                "symbol": symbol,
                "currency": "USD",
                "instrument_class": "CLASS_A",
                "price_basis": "LAST_CLOSE",
                "value": value,
                "asof_date": "2026-12-18",
                "published_at": "2026-12-18T21:00:00Z",
                "available_at": "2026-12-18T21:05:00Z",
                "revision_no": 1,
                "source": "STAGE3_UNIT_FIXTURE",
                "data_type": "DIRECT",
                "quality_status": quality_status,
            }
        ],
    }


def _strong_bullish_factors():
    return {
        "S_trend_mom": 0.8,
        "S_volume_liq": 0.7,
        "S_volatility": 0.6,
        "S_fund_growth": 0.8,
        "S_fund_health": 0.7,
        "S_macro_regime": 0.5,
        "S_cross_asset": 0.5,
        "S_sector_rel": 0.6,
        "S_news_sentiment": 0.6,
    }


def _bullish_candidate(spread_pct=0.001, target_price=240.0):
    data = {
        "factors": _strong_bullish_factors(),
        "forecast": {
            "dir_prob": 72.0,
            "ret_prob": 70.0,
            "class_probability": {"BULLISH": 72.0, "NEUTRAL": 18.0, "BEARISH": 10.0},
        },
        "atr14": 4.0,
        "higher_low": 195.0,
        "target_price": target_price,
    }
    if spread_pct is not None:
        data["spread_pct"] = spread_pct
    return data


def _valid_sat_md(close_val: float = 999.0):
    return {
        "quality_status": "VALID",
        "macro_quality_status": "VALID",
        "close": close_val,  # Intentionally divergent to prove CanonicalSnapshot overrides it
        "high": 202.0,
        "highs": [198.0, 200.0, 202.0],
        "atr14": 4.0,
        "ema20": 196.0,
        "sma50": 190.0,
        "sma200": 175.0,
        "adx14": 25.0,
        "plus_di": 28.0,
        "minus_di": 15.0,
        "adx14_prev": 23.0,
        "plus_di_prev": 26.0,
        "beta_rs": 0.001,
        "rs_curr": 1.1,
        "rs_sma50": 1.0,
        "regime": "RISK_ON",
        "vix": 16.0,
        "sp500_below_sma50": False,
        "nh_nl_negative": False,
        "dxy_spike_2sigma": False,
        "available_at": "2026-12-18T21:05:00Z",
        "field_quality": {
            "close": "VALID",
            "high": "VALID",
            "atr14": "VALID",
            "ema20": "VALID",
            "sma50": "VALID",
            "sma200": "VALID",
            "adx14": "VALID",
            "plus_di": "VALID",
            "minus_di": "VALID",
            "adx14_prev": "VALID",
            "plus_di_prev": "VALID",
            "beta_rs": "VALID",
            "rs_curr": "VALID",
            "rs_sma50": "VALID",
            "regime": "VALID",
            "vix": "VALID",
            "sp500_below_sma50": "VALID",
            "nh_nl_negative": "VALID",
            "dxy_spike_2sigma": "VALID",
        },
    }


class TestStage3BuyScannerAndUnifiedCycle(unittest.TestCase):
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

    def test_buy_scanner_respects_locked_odr15_and_computes_sizing(self) -> None:
        code, body = self._post(
            "/api/scanner/buy",
            {
                "snapshot": _snapshot_payload("GOOGL", 200.0),
                "candidates_by_symbol": {"GOOGL": _bullish_candidate()},
                "equity_usd": 100000.0,
            },
        )
        self.assertEqual(code, 200)
        self.assertFalse(body["live_execution_allowed"])
        self.assertFalse(body["auto_order_sent"])
        self.assertIsNone(body["edge_classic_policy"])
        res = body["results"][0]
        self.assertEqual(res["canonical_price"], 200.0)
        self.assertEqual(res["gates"]["directional_score"]["status"], "OK")
        self.assertEqual(res["gates"]["entry_gate"]["decision"], "BUY_CANDIDATE")
        self.assertEqual(res["gates"]["stop_engine"]["status"], "OK")
        self.assertFalse(res["gates"]["stop_engine"]["asymmetric_active"])
        # Fail-closed ODR-15 lock preserved
        self.assertEqual(res["gates"]["edge_gate"]["reason_code"], "ODR_15_EDGE_CLASSIC_POLICY_LOCKED")
        self.assertEqual(res["al_action"], "WAIT")
        self.assertIsNotNone(res["sizing"])
        self.assertGreater(res["sizing"]["q_final"], 0)

    def test_buy_scanner_blocks_quarantined_missing_spread_and_missing_factor(self) -> None:
        code_q, q_body = self._post(
            "/api/scanner/buy",
            {
                "snapshot": _snapshot_payload("NVDA", 120.0, quality_status="QUARANTINED"),
                "candidates_by_symbol": {"NVDA": _bullish_candidate()},
            },
        )
        self.assertEqual(code_q, 200)
        self.assertEqual(q_body["results"][0]["al_action"], "WAIT")
        self.assertIn("CANONICAL_PRICE_BLOCKED", q_body["results"][0]["reason_codes"])

        # Missing NBBO spread -> ODR-16 fail-closed
        code_s, s_body = self._post(
            "/api/scanner/buy",
            {
                "snapshot": _snapshot_payload("GOOGL", 200.0),
                "candidates_by_symbol": {"GOOGL": _bullish_candidate(spread_pct=None)},
            },
        )
        self.assertEqual(code_s, 200)
        self.assertEqual(s_body["results"][0]["gates"]["edge_gate"]["reason_code"], "NBBO_SPREAD_MISSING_ODR16_LOCKED")

        # Missing mandatory factor -> DATA_QUALITY
        bad_cand = _bullish_candidate()
        del bad_cand["factors"]["S_macro_regime"]
        code_f, f_body = self._post(
            "/api/scanner/buy",
            {
                "snapshot": _snapshot_payload("GOOGL", 200.0),
                "candidates_by_symbol": {"GOOGL": bad_cand},
            },
        )
        self.assertEqual(code_f, 200)
        self.assertEqual(f_body["results"][0]["gates"]["directional_score"]["reason_code"], "DATA_QUALITY")
        self.assertEqual(f_body["results"][0]["al_action"], "WAIT")

    def test_buy_scanner_blocks_when_kill_switch_restricted_or_latched(self) -> None:
        code, body = self._post(
            "/api/scanner/buy",
            {
                "snapshot": _snapshot_payload("GOOGL", 200.0),
                "candidates_by_symbol": {"GOOGL": _bullish_candidate()},
                "kill_switch_state": "LATCHED",
            },
        )
        self.assertEqual(code, 200)
        res = body["results"][0]
        self.assertEqual(res["al_action"], "WAIT")
        self.assertIn("KILL_SWITCH_LATCHED_BLOCKS_NEW_BUY", res["reason_codes"])

    def test_unified_cycle_shares_single_snapshot_and_enforces_sat_priority(self) -> None:
        # Canonical price is 180.0 (below open position stop 185.0!)
        # Market data intentionally supplies close=999.0 to prove SAT uses CanonicalSnapshot 180.0 -> EXIT!
        code, body = self._post(
            "/api/pipeline/run-cycle",
            {
                "snapshot": _snapshot_payload("GOOGL", 180.0),
                "candidates_by_symbol": {"GOOGL": _bullish_candidate()},
                "positions_by_symbol": {
                    "GOOGL": {
                        "position_id": "pos-20261201-GOOGL-001",
                        "entry_price": 190.0,
                        "entry_time": "2026-12-01T15:00:00Z",
                        "initial_quantity": 100,
                        "current_quantity": 100,
                        "initial_stop": 185.0,
                        "current_stop": 185.0,
                        "highest_high_since_entry": 198.0,
                    }
                },
                "market_data_by_symbol": {"GOOGL": _valid_sat_md(close_val=999.0)},
                "kill_switch_state": "NORMAL",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(body["execution_mode"], "DRY_RUN_RECOMMENDATION_ONLY")
        self.assertFalse(body["live_execution_allowed"])
        self.assertFalse(body["auto_order_sent"])
        dec = body["decisions"][0]
        self.assertEqual(dec["sat"]["action"], "EXIT")
        self.assertIn("HARD_STOP_BREACHED", dec["sat"]["reason_codes"])
        self.assertEqual(dec["coordinated_action"], "EXIT")

        env = dec["decision_snapshot"]
        self.assertEqual(env["data_snapshot_sha256"], body["data_snapshot_sha256"])
        self.assertEqual(env["config_hash"], body["config_hash"])
        self.assertFalse(env["active_locks"]["LIVE_EXECUTION_ALLOWED"])
        self.assertFalse(env["active_locks"]["ENABLE_PYRAMIDING"])

    def test_unified_cycle_open_position_missing_quality_fails_closed(self) -> None:
        md_no_q = _valid_sat_md(close_val=200.0)
        del md_no_q["quality_status"]
        code, body = self._post(
            "/api/pipeline/run-cycle",
            {
                "snapshot": _snapshot_payload("GOOGL", 200.0),
                "positions_by_symbol": {
                    "GOOGL": {
                        "position_id": "pos-20261201-GOOGL-002",
                        "entry_price": 190.0,
                        "current_quantity": 50,
                        "initial_stop": 180.0,
                        "current_stop": 180.0,
                    }
                },
                "market_data_by_symbol": {"GOOGL": md_no_q},
            },
        )
        self.assertEqual(code, 200)
        dec = body["decisions"][0]
        self.assertEqual(dec["sat"]["action"], "HOLD")
        self.assertIn("GLOBAL_QUALITY_MISSING", dec["sat"]["reason_codes"])

    def test_stage3_error_handling_400_and_422(self) -> None:
        code_400, _ = self._post("/api/scanner/buy", {"candidates_by_symbol": {}})
        self.assertEqual(code_400, 400)

        bad_pit_snap = _snapshot_payload("GOOGL", 200.0)
        bad_pit_snap["records"][0]["available_at"] = "2026-12-18T20:00:00Z"  # before published_at 21:00
        code_422, _ = self._post("/api/pipeline/run-cycle", {"snapshot": bad_pit_snap})
        self.assertEqual(code_422, 422)


if __name__ == "__main__":
    unittest.main()
