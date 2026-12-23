"""Executable Stage 5 verification suite (forecasts, walk-forward, reproducibility & PaperTradingGate)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from datetime import date, timedelta

from backend.app.http_server import create_server


class TestStage5EvaluationAndPaperGate(unittest.TestCase):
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

    def test_forecast_evaluation_metrics_ef_honesty_and_reproducibility(self) -> None:
        payload = {
            "pairs": [
                {
                    "symbol": "GOOGL",
                    "predicted_prob_up": 0.80,
                    "predicted_direction": "BULLISH",
                    "realized_return": 0.03,
                    "p_ref": 200.0,
                    "p_fill": 200.10,
                    "execution_mode": "PAPER",
                    "p_exec_t0": 200.0,
                    "atr_14_t0": 4.0,
                    "p_close_tk": 196.0,
                },
                {
                    "symbol": "MSFT",
                    "predicted_prob_up": 0.20,
                    "predicted_direction": "BEARISH",
                    "realized_return": -0.02,
                    "p_ref": 400.0,
                    "p_fill": 400.20,
                    "execution_mode": "SHADOW",
                    "spread_usd": 0.10,
                    "commission_usd": 0.01,
                },
            ]
        }
        code1, r1 = self._post("/api/evaluation/forecasts", payload)
        code2, r2 = self._post("/api/evaluation/forecasts", payload)
        self.assertEqual(code1, 200)
        self.assertEqual(code2, 200)
        self.assertEqual(r1["evaluation_sha256"], r2["evaluation_sha256"])
        self.assertAlmostEqual(r1["brier_score"], 0.04, places=6)
        self.assertEqual(r1["hit_rate"], 1.0)
        self.assertAlmostEqual(r1["avg_slippage_bp"], 5.0, places=3)
        self.assertFalse(r1["live_execution_allowed"])

        # PAPER mode never fabricates EF=1.0
        self.assertEqual(r1["results"][0]["execution_fidelity"]["ef_status"], "UNVERIFIED_PAPER_ONLY")
        self.assertIsNone(r1["results"][0]["execution_fidelity"]["ef_i"])
        self.assertEqual(r1["results"][0]["paper_signal_quality"]["status"], "FINALIZED")

        # SHADOW mode computes real EF
        self.assertEqual(r1["results"][1]["execution_fidelity"]["ef_status"], "FINALIZED")
        self.assertIsNotNone(r1["results"][1]["execution_fidelity"]["ef_i"])

        code_empty, _ = self._post("/api/evaluation/forecasts", {"pairs": []})
        self.assertEqual(code_empty, 400)

    def test_walk_forward_zero_lookahead_and_odr11_status(self) -> None:
        start = date(2025, 1, 2)
        obs = [
            {
                "date": (start + timedelta(days=i)).isoformat(),
                "strategy_return": 0.002 if i % 3 != 0 else -0.001,
            }
            for i in range(252)
        ]
        # Pass reversed order to prove chronological sorting prevents lookahead
        payload = {"observations": list(reversed(obs)), "is_window": 126, "oos_window": 63}
        code1, w1 = self._post("/api/evaluation/walk-forward", payload)
        code2, w2 = self._post("/api/evaluation/walk-forward", payload)
        self.assertEqual(code1, 200)
        self.assertEqual(code2, 200)
        self.assertEqual(w1["walk_forward_sha256"], w2["walk_forward_sha256"])
        self.assertEqual(w1["execution_engine"], "WalkForwardRunner_PrecomputedReplay")
        self.assertFalse(w1["lookahead_free"])
        self.assertFalse(w1["spec_compliant_189_63"])
        self.assertGreater(len(w1["pit_violations"]), 0)
        self.assertIn("retrained_per_fold", w1["lookahead_failure_reasons"])
        self.assertIn("purged_and_embargoed", w1["lookahead_failure_reasons"])
        self.assertIn("pit_check_passed", w1["lookahead_failure_reasons"])
        self.assertIn("survivorship_verified", w1["lookahead_failure_reasons"])
        self.assertIn("newey_west_hac", w1["statistics"])
        self.assertEqual(w1["fold_count"], 2)
        for f in w1["folds"]:
            self.assertLess(f["is_end"], f["oos_start"])
        self.assertEqual(w1["lo_compatibility"]["odr_11_status"], "OWNER_DECISION_REQUIRED")

        code_short, _ = self._post("/api/evaluation/walk-forward", {"observations": obs[:20], "is_window": 189, "oos_window": 63})
        self.assertEqual(code_short, 400)

    def test_persistent_paper_signal_idempotency_and_odr02_lock(self) -> None:
        sig_payload = {
            "signal_id": "psig-s5-001",
            "p_exec_t0": 200.0,
            "atr_14_t0": 4.0,
            "p_close_tk": 195.0,
            "execution_mode": "PAPER",
        }
        code, rec = self._post("/api/paper/signals", sig_payload)
        self.assertEqual(code, 200)
        self.assertEqual(rec["status"], "PAPER_SIGNAL_RECORDED")
        self.assertEqual(rec["ef_status"], "UNVERIFIED_PAPER_ONLY")
        self.assertFalse(rec["gate"]["can_unlock_live"])
        self.assertIn("OWNER_APPROVAL_PENDING_LOCKED", rec["gate"]["reason"])

        code_dup, dup = self._post("/api/paper/signals", sig_payload)
        self.assertEqual(code_dup, 200)
        self.assertEqual(dup["status"], "DUPLICATE_NOOP")
        self.assertEqual(dup["gate"]["signal_count"], 1)

        code_g, gate = self._get("/api/paper/gate")
        self.assertEqual(code_g, 200)
        self.assertEqual(gate["signal_count"], 1)
        self.assertFalse(gate["can_unlock_live"])
        self.assertFalse(gate["live_execution_allowed"])


if __name__ == "__main__":
    unittest.main()
