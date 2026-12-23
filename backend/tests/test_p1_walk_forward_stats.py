"""ARFEZ AI v7.1 — P1 Verification Suite (Round 2: FDR/DSR Consistency, Empirical Retrain Probes, Month-Rebalance Delisting, Verifiable Survivorship Evidence, 189/63 Walk-Forward, Embargo, Bidirectional CSCV, Strict PREDICT decision_time)."""
from __future__ import annotations

import hashlib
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
from backend.app.validation.pit_dataset import PitDatasetBuilder, verify_survivorship_evidence
from backend.app.validation.pit_enforcer import run_canary_leakage_probe, verify_slice_pit
from backend.app.validation.statistics import (
    compute_cscv_pbo,
    compute_deflated_sharpe_ratio,
    compute_fdr_bh,
    compute_moving_block_bootstrap,
    compute_newey_west_hac,
    evaluate_statistical_suite,
)
from backend.app.validation.strategy_protocol import FoldStrategy
from backend.app.validation.walk_forward import (
    PurgedEmbargoSplitter,
    WalkForwardRunner,
    compute_lookahead_audit,
)


def _verified_survivorship_fixture() -> Dict[str, Any]:
    """Traceable unit-test fixture representing a verified survivorship-free export."""
    return {
        "universe_status": "SURVIVORSHIP_FREE",
        "index_code": "SP500",
        "source": "UNIT_TEST_VERIFIED_ARCHIVE",
        "date_range": ["2024-01-02", "2025-05-15"],
        "membership_row_count": 503,
        "delisting_coverage_verified": True,
        "corporate_actions_verified": True,
        "provider_verification_status": "VERIFIED",
        "dataset_sha256": hashlib.sha256(b"sp500-verified-fixture-v1").hexdigest(),
    }


def _make_pit_series(
    n: int = 500,
    *,
    base_ret: float = 0.001,
    seed: int = 7,
    symbol: str | None = None,
    include_decision_time: bool = True,
) -> List[Dict[str, Any]]:
    rng = random.Random(seed)
    start = date(2024, 1, 2)
    rows: List[Dict[str, Any]] = []
    for i in range(n):
        d = start + timedelta(days=i)
        d_str = d.isoformat()
        lbl_end = (d + timedelta(days=5)).isoformat()
        r = base_ret + rng.gauss(0.0, 0.008)
        row: Dict[str, Any] = {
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
        if include_decision_time:
            row["decision_time"] = f"{d_str}T21:15:00Z"
        if symbol is not None:
            row["symbol"] = symbol
            row["security_id"] = f"SEC_{symbol}"
        rows.append(row)
    return rows


class _MeanSignFoldStrategy(FoldStrategy):
    def __init__(self) -> None:
        self.sign = 1.0
        self.fit_dates: List[str] = []
        self.cutoff = ""
        self.mean_ret = 0.0

    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        self.fit_dates = [str(r["date"]) for r in train_rows]
        self.cutoff = is_cutoff_date
        if any(d > is_cutoff_date for d in self.fit_dates):
            raise AssertionError("OOS leakage in fit()")
        self.mean_ret = sum(float(r["raw_return"]) for r in train_rows) / len(train_rows)
        self.sign = 1.0 if self.mean_ret >= 0 else -1.0

    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"date": r["date"], "net_return": self.sign * float(r["raw_return"])} for r in test_rows]

    def get_artifact_fingerprint(self) -> str:
        return f"sign:{self.sign}:mean:{self.mean_ret:.8f}:n:{len(self.fit_dates)}:cut:{self.cutoff}"


class _StaticFingerprintStrategy(FoldStrategy):
    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        pass

    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"date": r["date"], "net_return": float(r["raw_return"])} for r in test_rows]

    def get_artifact_fingerprint(self) -> str:
        return "CONSTANT_MODEL_WEIGHTS_V1"


class _CheatingCounterStrategy(FoldStrategy):
    """Adversarial strategy: never reads train_rows, returns incrementing fake nonce."""

    _counter = 0

    def __init__(self) -> None:
        _CheatingCounterStrategy._counter += 1
        self._id = _CheatingCounterStrategy._counter

    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        pass

    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"date": r["date"], "net_return": 0.001} for r in test_rows]

    def get_artifact_fingerprint(self) -> str:
        return f"fake-nonce-{self._id}"


class _DateOnlyNoOpStrategy(FoldStrategy):
    """Adversarial strategy: ignores target values, hashes only is_cutoff_date (passes determinism, fails sensitivity)."""

    def __init__(self) -> None:
        self.cutoff = ""

    def fit(self, train_rows: Sequence[Dict[str, Any]], *, is_cutoff_date: str) -> None:
        self.cutoff = is_cutoff_date

    def predict(self, test_rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [{"date": r["date"], "net_return": 0.001} for r in test_rows]

    def get_artifact_fingerprint(self) -> str:
        return f"cutoff-only-{self.cutoff}"


class TestP1WalkForwardAndPit(unittest.TestCase):
    def test_189_63_walk_forward_purge_embargo_and_survivorship_evidence(self) -> None:
        rows = _make_pit_series(500, base_ret=0.0015)
        splitter = PurgedEmbargoSplitter(is_window=189, oos_window=63, label_horizon_bars=5, embargo_bars=10)
        folds = splitter.split(rows)
        self.assertEqual(len(folds), 4)

        seen_embargo: set[str] = set()
        for f in folds:
            self.assertGreater(f["purged_count"], 0)
            self.assertTrue(f["overlap_free"])
            self.assertTrue(f["embargo_free"])
            oos_start = f["oos_start"]
            for tr in f["train_rows"]:
                self.assertLess(tr["label_end_date"], oos_start)
                self.assertNotIn(tr["date"], seen_embargo)
            seen_embargo.update(f["embargo_window_dates"])

        self.assertEqual(folds[0]["embargo_removed_count"], 0)
        self.assertEqual(folds[2]["embargo_removed_count"], 10)
        self.assertEqual(folds[3]["embargo_removed_count"], 20)

        runner = WalkForwardRunner(splitter=splitter)

        # Bare string "SURVIVORSHIP_FREE" without traceable evidence MUST FAIL
        res_bare = runner.run(
            rows,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="SURVIVORSHIP_FREE",
            bootstrap_n=200,
        )
        self.assertFalse(res_bare["survivorship_audit"]["verified"])
        self.assertEqual(res_bare["survivorship_audit"]["status"], "NOT_VERIFIED_STRING_CLAIM_ONLY")
        self.assertFalse(res_bare["lookahead_free"])
        self.assertIn("survivorship_verified", res_bare["lookahead_failure_reasons"])

        # Complete verified survivorship evidence passes all 5 gates
        res_sf = runner.run(
            rows,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="SURVIVORSHIP_FREE",
            survivorship_evidence=_verified_survivorship_fixture(),
            bootstrap_n=200,
        )
        self.assertTrue(res_sf["spec_compliant_189_63"])
        self.assertTrue(res_sf["min_oos_folds_met"])
        self.assertTrue(res_sf["retrained_per_fold"])
        self.assertTrue(res_sf["retrain_evidence"]["all_deterministic_repeat"])
        self.assertTrue(res_sf["retrain_evidence"]["all_data_sensitive"])
        self.assertEqual(res_sf["retrain_evidence"]["proof_strength"], "EMPIRICAL_REPEATABILITY_AND_PERTURBATION_PROBE")
        self.assertTrue(res_sf["survivorship_audit"]["verified"])
        self.assertGreaterEqual(res_sf["total_embargo_rows_removed"], 30)
        self.assertTrue(res_sf["lookahead_free"])
        self.assertEqual(res_sf["lookahead_failure_reasons"], [])
        self.assertIsNotNone(res_sf["lo_compatibility"]["n_eff"])

        # Unverified provider or missing delisting evidence fails closed
        bad_ev = dict(_verified_survivorship_fixture(), delisting_coverage_verified=False, provider_verification_status="DATA_UNAVAILABLE")
        res_bad_ev = runner.run(
            rows,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="SURVIVORSHIP_FREE",
            survivorship_evidence=bad_ev,
            bootstrap_n=200,
        )
        self.assertFalse(res_bad_ev["survivorship_audit"]["verified"])
        self.assertEqual(res_bad_ev["survivorship_audit"]["status"], "DATA_UNAVAILABLE")
        self.assertFalse(res_bad_ev["lookahead_free"])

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

    def test_pit_dataset_builder_manifest_defaults_unverified(self) -> None:
        builder = PitDatasetBuilder()
        rows = [
            {
                "security_id": "SEC1",
                "symbol": "AAPL",
                "bar_date": "2026-01-05",
                "asof_date": "2026-01-05",
                "open": 99.0,
                "high": 101.0,
                "low": 98.0,
                "close": 100.0,
                "published_at": "2026-01-05T21:00:00Z",
                "available_at": "2026-01-05T21:05:00Z",
                "retrieved_at": "2026-01-05T21:10:00Z",
                "revision_no": 1,
                "source": "FIXTURE",
            }
        ]
        members = [
            {
                "index_code": "SP500",
                "security_id": "SEC1",
                "effective_from": "2025-01-01",
                "effective_to": None,
                "published_at": "2024-12-30T00:00:00Z",
                "available_at": "2025-01-01T00:00:00Z",
            }
        ]
        ds = builder.build(rows, index_code="SP500", membership_rows=members)
        self.assertEqual(ds.manifest["provider_verification_status"], "NOT_VERIFIED")
        self.assertFalse(ds.manifest["delisting_coverage_verified"])
        audit = verify_survivorship_evidence(universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ds.manifest)
        self.assertFalse(audit["verified"])

    def test_walk_forward_multi_asset_panel_and_strict_predict_decision_time(self) -> None:
        panel = _make_pit_series(400, symbol="AAPL", seed=11) + _make_pit_series(400, symbol="MSFT", seed=22)
        splitter = PurgedEmbargoSplitter(is_window=189, oos_window=63, label_horizon_bars=5, embargo_bars=10)
        runner = WalkForwardRunner(splitter=splitter)
        res = runner.run(
            panel,
            strategy_factory=_MeanSignFoldStrategy,
            universe_status="LIMITED_DATA",
            bootstrap_n=100,
        )
        self.assertEqual(res["panel_entity_count"], 2)
        self.assertTrue(res["checks"]["chronological_strict"])
        self.assertTrue(res["checks"]["pit_check_passed"])
        self.assertTrue(res["retrained_per_fold"])
        self.assertEqual(res["folds"][0]["oos_count"], 126)
        self.assertEqual(res["folds"][0]["oos_unique_dates"], 63)

        no_dt = _make_pit_series(300, include_decision_time=False)
        with self.assertRaises(PITViolationError) as ctx:
            runner.run(no_dt, strategy_factory=_MeanSignFoldStrategy, bootstrap_n=100)
        self.assertIn("decision_time", str(ctx.exception))

        with self.assertRaises(PITViolationError):
            runner.run(panel, strategy_factory=_MeanSignFoldStrategy, enforce_pit=False, bootstrap_n=100)

    def test_retrained_per_fold_blocks_singleton_static_cheating_and_date_only(self) -> None:
        rows = _make_pit_series(350, base_ret=0.001)
        splitter = PurgedEmbargoSplitter(is_window=189, oos_window=63, label_horizon_bars=5, embargo_bars=10)
        runner = WalkForwardRunner(splitter=splitter)
        ev = _verified_survivorship_fixture()

        # 1. Singleton reuse
        singleton = _MeanSignFoldStrategy()
        res_single = runner.run(rows, strategy_factory=lambda: singleton, universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ev, bootstrap_n=100)
        self.assertFalse(res_single["retrained_per_fold"])
        self.assertFalse(res_single["retrain_evidence"]["all_fresh_instances"])
        self.assertFalse(res_single["lookahead_free"])

        # 2. Constant/static fingerprint
        res_static = runner.run(rows, strategy_factory=_StaticFingerprintStrategy, universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ev, bootstrap_n=100)
        self.assertFalse(res_static["retrained_per_fold"])
        self.assertFalse(res_static["retrain_evidence"]["all_data_sensitive"])
        self.assertFalse(res_static["lookahead_free"])

        # 3. Adversarial CheatingCounterStrategy (fake nonce ignoring train_rows)
        res_cheat = runner.run(rows, strategy_factory=_CheatingCounterStrategy, universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ev, bootstrap_n=100)
        self.assertFalse(res_cheat["retrained_per_fold"])
        self.assertFalse(res_cheat["retrain_evidence"]["all_deterministic_repeat"])
        self.assertFalse(res_cheat["lookahead_free"])
        self.assertIn("retrained_per_fold", res_cheat["lookahead_failure_reasons"])

        # 4. Date-only no-op strategy (deterministic but ignores target values)
        res_dateonly = runner.run(rows, strategy_factory=_DateOnlyNoOpStrategy, universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ev, bootstrap_n=100)
        self.assertFalse(res_dateonly["retrained_per_fold"])
        self.assertTrue(res_dateonly["retrain_evidence"]["all_deterministic_repeat"])
        self.assertFalse(res_dateonly["retrain_evidence"]["all_data_sensitive"])
        self.assertFalse(res_dateonly["lookahead_free"])

        # 5. Precomputed replay MUST NEVER report retrained_per_fold=True
        replay_rows = [dict(r, strategy_return=r["raw_return"]) for r in rows]
        res_pre = runner.run(replay_rows, precomputed_mode=True, universe_status="SURVIVORSHIP_FREE", survivorship_evidence=ev, bootstrap_n=100)
        self.assertFalse(res_pre["retrained_per_fold"])
        self.assertEqual(res_pre["retrain_evidence"]["proof_strength"], "NONE_PRECOMPUTED_REPLAY")
        self.assertFalse(res_pre["lookahead_free"])

    def test_pit_enforcer_and_canary_leakage_probe(self) -> None:
        rows = _make_pit_series(10)
        ok = verify_slice_pit(rows, stage="FIT")
        self.assertTrue(ok["pit_check_passed"])
        ok_pred = verify_slice_pit(rows, stage="PREDICT", require_decision_time=True)
        self.assertTrue(ok_pred["pit_check_passed"])
        probe = run_canary_leakage_probe(rows, lambda r: verify_slice_pit(r, stage="PREDICT", require_decision_time=True))
        self.assertTrue(probe["canary_detected"])

        with self.assertRaises(PITViolationError):
            verify_slice_pit([dict(rows[0], available_at=None)], stage="FIT")

        with self.assertRaises(PITViolationError):
            verify_slice_pit([dict(rows[0], decision_time=None)], stage="PREDICT", require_decision_time=True)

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
        cost = sim.compute_round_trip_cost(ref_price=100.0, spread_pct=0.0004, commission_usd_per_share=0.005)
        self.assertAlmostEqual(cost["c_norm_usd"], 0.075, places=6)
        self.assertAlmostEqual(cost["c_round_trip_usd"], 0.150, places=6)
        self.assertTrue(cost["net_performance_verified"])

        miss = sim.compute_round_trip_cost(ref_price=100.0, spread_pct=None)
        self.assertEqual(miss["spread_status"], "SPREAD_DATA_MISSING")
        self.assertFalse(miss["net_performance_verified"])

        gap_fill = sim.simulate_exit_bar(
            bar_open=90.0, bar_high=92.0, bar_low=89.0, bar_close=91.0,
            stop_active=95.0, target_price=105.0, spread_pct=0.0004, stress_mult=3.0,
        )
        self.assertEqual(gap_fill.reason, "STOP_GAP_THROUGH")
        self.assertLess(gap_fill.fill_price, 90.0)

        both = sim.simulate_exit_bar(
            bar_open=100.0, bar_high=110.0, bar_low=94.0, bar_close=108.0,
            stop_active=95.0, target_price=105.0, spread_pct=0.0004,
        )
        self.assertEqual(both.reason, "STOP_INTRABAR_CONSERVATIVE")

    def test_spy_and_equal_weight_benchmarks_and_delisting_boundaries(self) -> None:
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
        self.assertEqual(eqw_res["status"], "OK")
        self.assertTrue(eqw_res["delisting_returns_verified"])
        comp_win = compare_strategy_to_benchmarks([0.02, -0.001, 0.015, 0.01], spy_result=spy_res, equal_weight_result=eqw_res)
        self.assertTrue(comp_win["beats_both_benchmarks"])
        comp_lose = compare_strategy_to_benchmarks([-0.01, -0.01, -0.01, -0.01], spy_result=spy_res, equal_weight_result=eqw_res)
        self.assertFalse(comp_lose["beats_both_benchmarks"])

        # Missing SPY edge dates MUST still deduct entry & exit costs on actual aligned edges
        spy_missing = evaluate_spy_benchmark(
            [{"date": "2026-01-05", "total_return": 0.01}, {"date": "2026-01-06", "total_return": 0.01}],
            oos_dates=["2026-01-02", "2026-01-05", "2026-01-06", "2026-01-07"],
            cost_rate_per_rebalance=0.001,
        )
        self.assertEqual(spy_missing["status"], "BENCHMARK_LIMITED_DATA")
        self.assertTrue(spy_missing["entry_cost_applied"])
        self.assertTrue(spy_missing["exit_cost_applied"])
        self.assertAlmostEqual(spy_missing["net_cumulative_return"], (1.009 * 1.009) - 1.0, places=6)

        # 1. Intra-month silent disappearance -> DATA_INCOMPLETE_MISSING_DELISTING_RETURN
        intra_miss = evaluate_equal_weight_benchmark(
            {
                "2026-01-02": [{"symbol": "A", "total_return": 0.0}, {"symbol": "D", "total_return": 0.0}],
                "2026-01-05": [{"symbol": "A", "total_return": 0.10}],
            },
            oos_dates=["2026-01-02", "2026-01-05"],
            cost_rate_per_side=0.0,
        )
        self.assertEqual(intra_miss["status"], "DATA_INCOMPLETE_MISSING_DELISTING_RETURN")
        self.assertIsNone(intra_miss["net_cumulative_return"])
        self.assertFalse(intra_miss["delisting_returns_verified"])
        self.assertEqual(intra_miss["unresolved_missing_symbols"][0]["phase"], "INTRA_MONTH")

        # 2. Month-boundary rebalance disappearance -> DATA_INCOMPLETE_MISSING_DELISTING_RETURN
        rebal_miss = evaluate_equal_weight_benchmark(
            {
                "2026-01-02": [{"symbol": "A", "total_return": 0.0}, {"symbol": "D", "total_return": 0.0}],
                "2026-02-02": [{"symbol": "A", "total_return": 0.10}],
            },
            oos_dates=["2026-01-02", "2026-02-02"],
            cost_rate_per_side=0.0,
        )
        self.assertEqual(rebal_miss["status"], "DATA_INCOMPLETE_MISSING_DELISTING_RETURN")
        self.assertIsNone(rebal_miss["net_cumulative_return"])
        self.assertFalse(rebal_miss["delisting_returns_verified"])
        self.assertEqual(rebal_miss["unresolved_missing_symbols"][0]["symbol"], "D")
        self.assertEqual(rebal_miss["unresolved_missing_symbols"][0]["phase"], "MONTH_REBALANCE")

        # 3. Explicit bankruptcy settlement (-1.0) exits cleanly across month boundary
        bankrupt = evaluate_equal_weight_benchmark(
            {
                "2026-01-02": [{"symbol": "A", "total_return": 0.0}, {"symbol": "D", "total_return": 0.0}],
                "2026-01-05": [{"symbol": "A", "total_return": 0.10}, {"symbol": "D", "total_return": -1.0}],
                "2026-01-06": [{"symbol": "A", "total_return": 0.10}],
                "2026-02-02": [{"symbol": "A", "total_return": 0.0}],
            },
            oos_dates=["2026-01-02", "2026-01-05", "2026-01-06", "2026-02-02"],
            cost_rate_per_side=0.0,
        )
        self.assertEqual(bankrupt["status"], "OK")
        self.assertTrue(bankrupt["delisting_returns_verified"])
        self.assertAlmostEqual(bankrupt["net_cumulative_return"], -0.395, places=6)

    def test_ar1_newey_west_hac_fdr_dsr_consistency_bidirectional_cscv_and_bootstrap(self) -> None:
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

        # Adversarial P0-1: n_trials=20 with 3 p-values MUST FAIL CLOSED
        with self.assertRaises(ValueError) as ctx:
            evaluate_statistical_suite(ar1, n_trials=20, trial_p_values=[0.005, 0.02, 0.03], n_boot=100, seed=42)
        self.assertIn("TRIAL_COUNT_MISMATCH", str(ctx.exception))

        # Out-of-bounds observed_trial_index MUST FAIL CLOSED
        with self.assertRaises(ValueError):
            evaluate_statistical_suite(ar1, trial_p_values=[0.01, 0.05], observed_trial_index=2, n_boot=100, seed=42)

        # Missing trial_p_values when n_trials > 1 marks BOTH FDR and DSR honestly unverified
        suite_missing = evaluate_statistical_suite(ar1, n_trials=10, n_boot=100, seed=42)
        self.assertEqual(suite_missing["fdr_status"], "NOT_COMPUTED_MISSING_TRIAL_P_VALUES")
        self.assertIsNone(suite_missing["fdr_adjusted_p_value"])
        self.assertIsNone(suite_missing["passes_permutation_p_lt_005"])
        self.assertFalse(suite_missing["multiple_testing_verified"])
        self.assertFalse(suite_missing["dsr"]["multiple_testing_verified"])
        self.assertEqual(suite_missing["dsr"]["reliability_status"], "UNVERIFIED_MISSING_TRIAL_P_VALUES")

        # Consistent n_trials == len(trial_p_values) works cleanly
        suite_real = evaluate_statistical_suite(
            ar1,
            n_trials=5,
            trial_p_values=[0.005, 0.03, 0.04, 0.20, 0.50],
            observed_trial_index=0,
            n_boot=100,
            seed=42,
        )
        self.assertTrue(suite_real["trial_count_consistent"])
        self.assertTrue(suite_real["multiple_testing_verified"])
        self.assertEqual(suite_real["trial_count_used"], 5)
        self.assertEqual(suite_real["fdr_status"], "COMPUTED_FROM_TRIAL_P_VALUES")
        self.assertAlmostEqual(suite_real["fdr_adjusted_p_value"], 0.025, places=6)
        self.assertTrue(suite_real["passes_permutation_p_lt_005"])

        dsr_1 = compute_deflated_sharpe_ratio(1.5, n_obs=300, n_trials=1, n_eff=hac["n_eff"])
        dsr_20 = compute_deflated_sharpe_ratio(1.5, n_obs=300, n_trials=20, n_eff=hac["n_eff"])
        self.assertGreater(dsr_20["expected_max_random_sharpe_annual"], dsr_1["expected_max_random_sharpe_annual"])
        self.assertLess(dsr_20["dsr_prob"], dsr_1["dsr_prob"])

        # CSCV PBO bidirectional purge & embargo verified
        rng2 = random.Random(99)
        noise_mat = [[rng2.gauss(0.0, 0.01) for _ in range(320)] for _ in range(6)]
        pbo_res = compute_cscv_pbo(noise_mat, n_slices=8, purge_bars=5, embargo_bars=4, seed=42)
        self.assertEqual(pbo_res["status"], "OK")
        self.assertTrue(pbo_res["bidirectional_purge_embargo"])
        self.assertGreater(pbo_res["purge_applied_segments"], 0)
        self.assertGreater(pbo_res["embargo_applied_segments"], 0)
        self.assertEqual(pbo_res["embargo_bars"], 4)
        self.assertTrue(pbo_res["exact_cscv"])

        tiny_mat = [[0.001] * 40 for _ in range(3)]
        pbo_short = compute_cscv_pbo(tiny_mat, n_slices=8, purge_bars=3, embargo_bars=3)
        self.assertEqual(pbo_short["status"], "INSUFFICIENT_SLICE_LENGTH_FOR_PURGE_EMBARGO")
        self.assertIsNone(pbo_short["pbo"])


if __name__ == "__main__":
    unittest.main()
