"""ARFEZ AI v7.1 — P1 Verification Suite (189/63 Walk-Forward, Purge/Embargo, FoldStrategy, Cost/Gap, Benchmarks, HAC/DSR/PBO/Bootstrap & Dynamic lookahead_free)."""
from __future__ import annotations

import math
import random
import sys
import unittest
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List, Sequence

REPO_ROOT = Path(__file__).resolve().parents[2]
ARFEZ_REPO_PATH = REPO_ROOT / "arfez_repo"
if str(ARFEZ_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(ARFEZ_REPO_PATH))

from backend.app.validation.benchmarks import (
    compare_strategy_to_benchmarks,
    evaluate_equal_weight_benchmark,
    evaluate_spy_benchmark,
)
from backend.app.validation.cost_simulator import CostSimulator
from backend.app.validation.pit_contract_checks import PITViolationError
from backend.app.validation.pit_enforcer import run_canary_leakage_probe, verify_slice_pit
from backend.app.validation.statistics import (
    compute_cscv_pbo,
    compute_deflated_sharpe_ratio,
    compute_fdr_bh,
    compute_moving_block_bootstrap,
    compute_newey_west_hac,
)
from backend.app.validation.strategy_protocol import FoldStrategy
from backend.app.validation.walk_forward import (
    PurgedEmbargoSplitter,
    WalkForwardRunner,
    compute_lookahead_audit,
)


def _make_pit_series(n: int = 500, *, base_ret: float = 0.001, seed: int = 7) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    start = date(2024, 1, 2)
    rows: List[Dict[str, Any]] = []
    for i in range(n):
        d = start + timedelta(days=i)
        d_str = d.isoformat()
        lbl_end = (d + timedelta(days=5)).isoformat()
        r = base_ret + rng.gauss(0.0, 0.008)
        rows.append(
            {
                "date": d_str,
                "asof_date": d_str,
                "published_at": f"{d_str}T21:00:00Z",
                "available_at": f"{d_str}T21:05:00Z",
                "retrieved_at": f"{d_str}T21:10:00Z",
                "revision_no": 1,
                "label_end_date": lbl_end,
                "label_end_time": f"{lbl_end}T21:00:00Z",
                "raw_return": r,
            }
        )
    return rows


class _MeanSignFoldStrategy(FoldStrategy):
    def __init__(self) -> None:
        self.sign = 1.0
        self.fit_dates: List[str] = []

    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        self.fit_dates = [str(r["date"]) for r in train_rows]
        if any(d > is_cutoff_date for d in self.fit_dates):
            raise AssertionError("OOS leakage in fit()")
        avg = sum(float(r["raw_return"]) for r in train_rows) / len(train_rows)
        self.sign = 1.0 if avg >= 0 else -1.0

    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"date": r["date"], "net_return": self.sign * float(r["raw_return"])} for r in test_rows]

    def get_artifact_fingerprint(self) -> str:
        return f"sign:{self.sign}:n:{len(self.fit_dates)}"


class TestP1WalkForwardAndPit(unittest.TestCase):
    def test_189_63_walk_forward_purge_embargo_and_dynamic_lookahead_free(self) -> None:
        rows = _make_pit_series(500, base_ret=0.0015)
        splitter = PurgedEmbargoSplitter(is_window=189, oos_window=63, label_horizon_bars=5)
        folds = splitter.split(rows)
        self.assertEqual(len(folds), 4)
        for f in folds:
            self.assertGreater(f["purged_count"], 0)
            self.assertTrue(f["overlap_free"])
            oos_start = f["oos_start"]
            for tr in f["train_rows"]:
                self.assertLess(tr["label_end_date"], oos_start)

        runner = WalkForwardRunner(splitter=splitter)
        res_sf = runner.run(
            rows,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="SURVIVORSHIP_FREE",
            bootstrap_n=200,
        )
        self.assertTrue(res_sf["spec_compliant_189_63"])
        self.assertTrue(res_sf["min_oos_folds_met"])
        self.assertTrue(res_sf["lookahead_free"])
        self.assertEqual(res_sf["lookahead_failure_reasons"], [])
        self.assertIsNotNone(res_sf["lo_compatibility"]["n_eff"])

        # LIMITED_DATA flips lookahead_free False while tracking core_lookahead_free separately
        res_lim = runner.run(
            rows,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="LIMITED_DATA",
            bootstrap_n=200,
        )
        self.assertFalse(res_lim["lookahead_free"])
        self.assertTrue(res_lim["lookahead_free_with_limited_universe"])
        self.assertIn("survivorship_verified", res_lim["lookahead_failure_reasons"])

    def test_pit_enforcer_and_canary_leakage_probe(self) -> None:
        rows = _make_pit_series(10)
        ok = verify_slice_pit(rows, stage="FIT")
        self.assertTrue(ok["pit_check_passed"])
        probe = run_canary_leakage_probe(rows, lambda r: verify_slice_pit(r, stage="PREDICT"))
        self.assertTrue(probe["canary_detected"])

        # Single missing available_at fails closed
        bad = [dict(rows[0], available_at=None)]
        with self.assertRaises(PITViolationError):
            verify_slice_pit(bad, stage="FIT")

    def test_lookahead_audit_requires_all_five_checks(self) -> None:
        for missing_key in (
            "pit_check_passed",
            "chronological_strict",
            "purged_and_embargoed",
            "retrained_per_fold",
            "survivorship_verified",
        ):
            kwargs = {
                "pit_check_passed": True,
                "chronological_strict": True,
                "purged_and_embargoed": True,
                "retrained_per_fold": True,
                "survivorship_verified": True,
            }
            kwargs[missing_key] = False
            audit = compute_lookahead_audit(**kwargs)
            self.assertFalse(audit["lookahead_free"])
            self.assertIn(missing_key, audit["lookahead_failure_reasons"])


class TestP1CostsBenchmarksAndStatistics(unittest.TestCase):
    def test_ver09_round_trip_cost_and_gap_through_fill(self) -> None:
        sim = CostSimulator(slippage_bp=0.0005, commission_usd_per_share=0.005)
        # $100 price, spread 0.0004 ($0.04 -> half=$0.02), slippage=$0.05, comm=$0.005 => c_norm=$0.075, c_rt=$0.150
        cost = sim.compute_round_trip_cost(ref_price=100.0, spread_pct=0.0004, commission_usd_per_share=0.005)
        self.assertAlmostEqual(cost["c_norm_usd"], 0.075, places=6)
        self.assertAlmostEqual(cost["c_round_trip_usd"], 0.150, places=6)
        self.assertTrue(cost["net_performance_verified"])

        # Missing spread stays honestly unverified
        miss = sim.compute_round_trip_cost(ref_price=100.0, spread_pct=None)
        self.assertEqual(miss["spread_status"], "SPREAD_DATA_MISSING")
        self.assertFalse(miss["net_performance_verified"])

        # Overnight gap below stop fills below Open (never at Stop)
        gap_fill = sim.simulate_exit_bar(
            bar_open=90.0, bar_high=92.0, bar_low=89.0, bar_close=91.0,
            stop_active=95.0, target_price=105.0, spread_pct=0.0004, stress_mult=3.0,
        )
        self.assertEqual(gap_fill.reason, "STOP_GAP_THROUGH")
        self.assertLess(gap_fill.fill_price, 90.0)

        # Intrabar both stop & target hit -> conservative stop wins
        both = sim.simulate_exit_bar(
            bar_open=100.0, bar_high=110.0, bar_low=94.0, bar_close=108.0,
            stop_active=95.0, target_price=105.0, spread_pct=0.0004,
        )
        self.assertEqual(both.reason, "STOP_INTRABAR_CONSERVATIVE")

    def test_spy_and_equal_weight_benchmarks(self) -> None:
        oos_dates = ["2026-01-02", "2026-01-05", "2026-02-02", "2026-02-03"]
        spy_rows = [
            {"date": "2026-01-02", "total_return": 0.004},
            {"date": "2026-01-05", "total_return": -0.003},
            {"date": "2026-02-02", "total_return": 0.002},
            {"date": "2026-02-03", "total_return": -0.002},
        ]
        bars = {
            "2026-01-02": [{"symbol": "A", "total_return": 0.01}, {"symbol": "B", "total_return": -0.005}],
            "2026-01-05": [{"symbol": "A", "total_return": -0.004}, {"symbol": "B", "total_return": -0.002}],
            "2026-02-02": [{"symbol": "A", "total_return": 0.003}, {"symbol": "B", "total_return": 0.001}],
            "2026-02-03": [{"symbol": "A", "total_return": -0.002}, {"symbol": "B", "total_return": -0.001}],
        }
        spy_res = evaluate_spy_benchmark(spy_rows, oos_dates=oos_dates)
        eqw_res = evaluate_equal_weight_benchmark(bars, oos_dates=oos_dates)
        comp_win = compare_strategy_to_benchmarks([0.02, -0.001, 0.015, 0.01], spy_result=spy_res, equal_weight_result=eqw_res)
        self.assertTrue(comp_win["beats_both_benchmarks"])
        comp_lose = compare_strategy_to_benchmarks([-0.01, -0.01, -0.01, -0.01], spy_result=spy_res, equal_weight_result=eqw_res)
        self.assertFalse(comp_lose["beats_both_benchmarks"])

    def test_ar1_newey_west_hac_reduces_neff_and_dsr_pbo_bootstrap_deterministic(self) -> None:
        # Construct positively autocorrelated AR(1) series (rho=0.6)
        rng = random.Random(123)
        ar1: List[float] = []
        x = 0.0
        for _ in range(300):
            x = 0.6 * x + rng.gauss(0.0005, 0.01)
            ar1.append(x)
        hac = compute_newey_west_hac(ar1)
        self.assertEqual(hac["status"], "OK")
        self.assertLess(hac["n_eff"], hac["n_obs"])
        self.assertGreater(hac["se_sharpe_hac"], hac["se_sharpe_iid_lo"])

        b1 = compute_moving_block_bootstrap(ar1, block_length=20, n_boot=1000, seed=42)
        b2 = compute_moving_block_bootstrap(ar1, block_length=20, n_boot=1000, seed=42)
        self.assertEqual(b1, b2)

        fdr = compute_fdr_bh([0.01, 0.04, 0.20])
        self.assertEqual(len(fdr), 3)
        self.assertGreaterEqual(fdr[0], 0.01)
        self.assertLessEqual(fdr[2], 1.0)

        dsr_1 = compute_deflated_sharpe_ratio(1.5, n_obs=300, n_trials=1, n_eff=hac["n_eff"])
        dsr_20 = compute_deflated_sharpe_ratio(1.5, n_obs=300, n_trials=20, n_eff=hac["n_eff"])
        self.assertGreater(dsr_20["expected_max_random_sharpe_annual"], dsr_1["expected_max_random_sharpe_annual"])
        self.assertLess(dsr_20["dsr_prob"], dsr_1["dsr_prob"])

        # CSCV PBO on random noise matrix of 6 strategies x 320 bars
        rng2 = random.Random(99)
        noise_mat = [[rng2.gauss(0.0, 0.01) for _ in range(320)] for _ in range(6)]
        pbo_res = compute_cscv_pbo(noise_mat, n_slices=8, purge_bars=5, seed=42)
        self.assertEqual(pbo_res["status"], "OK")
        self.assertGreaterEqual(pbo_res["pbo"], 0.0)
        self.assertLessEqual(pbo_res["pbo"], 1.0)
        self.assertTrue(pbo_res["exact_cscv"])


if __name__ == "__main__":
    unittest.main()
