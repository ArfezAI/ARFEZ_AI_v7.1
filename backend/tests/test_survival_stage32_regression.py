"""ARFEZ AI v7.1 — Stage 3.2 Adversarial Regression Test Suite.

Covers every defect identified in Stage 3.1 independent audit:
  - F-01: uno_ipcw_c_index tied risk-score weighted half-credit (0.5 * w)
  - F-02: label_forward_path fail-closed OHLC / NaN / Inf / price / feature validation
  - F-03: CompetingRisksGroupedCox fail-closed IS/OOS validation & unconverged model guard
  - F-04: integrated_brier_score strict missing-horizon refusal
  - F-05: cif_calibration_summary effective-n & censoring reliability flags
  - F-06: Wolbers-Gerds competing-risks IPCW weight 1/(G(ti-)*G(tj-)) proof & reference match
  - F-07: Corporate-action / merger classification (6 explicit unfrozen scenarios)
  - MBB: Moving Block Bootstrap determinism, cluster preservation, L=10/20/40 sensitivity & guards
  - End-to-end invariants: isolation, zero decision authority, PIT, simplex, mutation invariance
"""
from __future__ import annotations

import ast
import dataclasses
import math
import pathlib
import random
import unittest
from typing import Any, Dict, List

from backend.app.survival_prediction_engine import (
    MODULE_VERSION,
    CompetingRisksGroupedCox,
    ModelConvergenceError,
    SurvivalShadowStore,
    SurvivalDataValidationError,
    SurvivalEvent,
    SurvivalObservation,
    SurvivalWalkForwardRunner,
    TiePolicy,
    TrendBreakdownConfig,
    TrendBreakdownRule,
    classify_merger_exit,
    compare_bootstrap_methods,
    compute_jackknife_pseudo_observations,
    fit_aalen_johansen,
    fit_censoring_km,
    integrated_brier_score,
    integrated_brier_score_detailed,
    label_forward_path,
    moving_block_brier_delta_ci,
    uno_ipcw_c_index,
)
from backend.app.survival_prediction_engine.contracts import (
    NOVARTIS_V25_PARITY_STATUS,
    RESEARCH_ONLY,
    assert_no_decision_output,
)
from backend.app.survival_prediction_engine.estimators import StepCurveResult
from backend.tests.test_survival_prediction_engine import _build_synthetic_raw_entries

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
MOD_DIR = REPO_ROOT / "backend" / "app" / "survival_prediction_engine"


def _make_base_entry(**overrides: Any) -> Dict[str, Any]:
    base: Dict[str, Any] = {
        "obs_id": "OBS-1",
        "symbol": "TEST",
        "security_id": "SEC-1",
        "entry_date": "2024-01-02",
        "decision_time": "2024-01-02T21:00:00+00:00",
        "available_at": "2024-01-02T20:00:00+00:00",
        "revision_no": 1,
        "group_key": "G_MID_VOL",
        "regime": "NORMAL",
        "features": {"x1": 0.5, "x2": -0.3},
        "entry_price": 100.0,
        "tp_price": 110.0,
        "sl_price": 95.0,
        "prior_closes": [99.0, 99.5, 100.0],
        "forward_bars": [
            {"bar_date": "2024-01-03", "open": 100.0, "high": 102.0, "low": 99.0, "close": 101.0},
            {"bar_date": "2024-01-04", "open": 101.0, "high": 103.0, "low": 100.0, "close": 102.0},
        ],
    }
    base.update(overrides)
    return base


class TestStage32Regression(unittest.TestCase):
    # ------------------------------------------------------------------
    # F-01: Tied risk-score weighted half-credit in uno_ipcw_c_index
    # ------------------------------------------------------------------
    def test_f01_all_tied_scores_exact_half(self) -> None:
        g_curve = StepCurveResult(times=(2, 5, 10), survival_at_t=(0.90, 0.70, 0.50), cif_at_t={}, n_obs=10)
        durs = [2, 3, 5, 6, 8, 10, 12]
        evts = [1, 2, 1, 0, 2, 1, 0]
        scores = [0.42] * len(durs)
        res = uno_ipcw_c_index(durs, evts, scores, g_is_curve=g_curve, target_event=1, tau=20)
        self.assertEqual(res["uno_c"], 0.5)
        self.assertGreater(res["type1_pairs"], 0)
        self.assertGreater(res["type2_pairs"], 0)

    def test_f01_mixed_and_bucketed_scores_exact_reference(self) -> None:
        g_curve = StepCurveResult(times=(2, 4, 7), survival_at_t=(0.85, 0.60, 0.40), cif_at_t={}, n_obs=10)
        durs = [1, 2, 4, 5, 7, 8]
        evts = [1, 2, 1, 1, 0, 2]
        scores = [0.7, 0.3, 0.7, 0.3, 0.7, 0.7]
        res = uno_ipcw_c_index(durs, evts, scores, g_is_curve=g_curve, target_event=1, tau=10, min_g=0.05)

        # Independent brute-force Wolbers-Gerds reference
        num = 0.0
        den = 0.0
        for i in range(len(durs)):
            if evts[i] != 1 or durs[i] > 10:
                continue
            gi_l = max(0.05, g_curve.survival_left(durs[i]))
            gi_r = max(0.05, g_curve.survival_at(durs[i]))
            for j in range(len(durs)):
                if i == j:
                    continue
                if durs[j] > durs[i]:
                    w = 1.0 / (gi_l * gi_r)
                elif evts[j] > 0 and evts[j] != 1 and durs[j] <= durs[i]:
                    gj_l = max(0.05, g_curve.survival_left(durs[j]))
                    w = 1.0 / (gi_l * gj_l)
                else:
                    continue
                den += w
                if scores[i] > scores[j]:
                    num += w
                elif scores[i] == scores[j]:
                    num += 0.5 * w
        self.assertAlmostEqual(res["uno_c"], round(num / den, 6), places=6)

    # ------------------------------------------------------------------
    # F-06: Wolbers-Gerds competing-risks IPCW weight & metadata
    # ------------------------------------------------------------------
    def test_f06_competing_risks_weight_differs_from_old_gi_sq(self) -> None:
        g_curve = StepCurveResult(times=(2, 5), survival_at_t=(0.90, 0.45), cif_at_t={}, n_obs=10)
        # Single Type-2 pair: i=(t=6, e=1, r=0.9), j=(t=3, e=2, r=0.2) -> tj <= ti
        durs = [6, 3]
        evts = [1, 2]
        scores = [0.9, 0.2]
        res = uno_ipcw_c_index(durs, evts, scores, g_is_curve=g_curve, target_event=1, tau=10, min_g=0.05)
        gi = g_curve.survival_left(6)  # 0.45
        gj = g_curve.survival_left(3)  # 0.90
        expected_w = 1.0 / (gi * gj)
        old_wrong_w = 1.0 / (gi * gi)
        self.assertEqual(res["estimand"], "WOLBERS_GERDS_COMPETING_RISKS_C_K_TAU")
        self.assertEqual(res["g_definition"], "EXACT_DISCRETE_CENSORING_KM_IS_TRAIN")
        self.assertEqual(res["tie_convention"], "EVENT_BEFORE_CENSORING")
        self.assertEqual(res["type1_pairs"], 0)
        self.assertEqual(res["type2_pairs"], 1)
        self.assertAlmostEqual(res["weight_sum"], round(expected_w, 4), places=4)
        self.assertNotAlmostEqual(res["weight_sum"], round(old_wrong_w, 4), places=3)

    def test_f06_monte_carlo_bias_close_to_oracle(self) -> None:
        # Compact deterministic competing-risks MC check (12 sims, n=220)
        rng = random.Random(202632)
        oracle_vals: List[float] = []
        est_vals: List[float] = []
        tau = 20
        for _ in range(12):
            latent_t: List[int] = []
            latent_e: List[int] = []
            obs_t: List[int] = []
            obs_e: List[int] = []
            risks: List[float] = []
            for _i in range(220):
                z = rng.gauss(0.0, 1.0)
                r = 1.0 / (1.0 + math.exp(-0.9 * z))
                h1 = 0.055 * math.exp(0.9 * z)
                h2 = 0.045 * math.exp(-0.3 * z)
                c_p = 0.07
                t_star = 1
                e_star = 0
                for t in range(1, 35):
                    u1, u2 = rng.random(), rng.random()
                    if u1 < h1:
                        t_star, e_star = t, 1
                        break
                    if u1 < h1 + h2:
                        t_star, e_star = t, 2
                        break
                    if t == 34:
                        t_star, e_star = t, 0
                c_time = 34
                for t in range(1, 35):
                    if rng.random() < c_p:
                        c_time = t
                        break
                latent_t.append(t_star)
                latent_e.append(e_star)
                risks.append(r)
                if c_time <= t_star:
                    obs_t.append(c_time)
                    obs_e.append(0)
                else:
                    obs_t.append(t_star)
                    obs_e.append(e_star)
            # Oracle (no censoring)
            g_one = StepCurveResult(times=(1,), survival_at_t=(1.0,), cif_at_t={}, n_obs=220)
            orac = uno_ipcw_c_index(latent_t, latent_e, risks, g_is_curve=g_one, target_event=1, tau=tau)["uno_c"]
            # Estimate using independent censoring curve fit on first half
            g_hat = fit_censoring_km(obs_t, obs_e, split_role="IS_TRAIN")
            est = uno_ipcw_c_index(obs_t, obs_e, risks, g_is_curve=g_hat, target_event=1, tau=tau)["uno_c"]
            if orac is not None and est is not None:
                oracle_vals.append(orac)
                est_vals.append(est)
        mean_bias = abs(sum(est_vals) / len(est_vals) - sum(oracle_vals) / len(oracle_vals))
        self.assertLess(mean_bias, 0.025)

    # ------------------------------------------------------------------
    # F-02: OHLC & input corruption fail-closed validation
    # ------------------------------------------------------------------
    def test_f02_corrupt_ohlc_bars_raise_validation_error(self) -> None:
        bad_bars = [
            ("nan_close", {"bar_date": "2024-01-03", "open": 100.0, "high": 102.0, "low": 99.0, "close": float("nan")}),
            ("pos_inf_high", {"bar_date": "2024-01-03", "open": 100.0, "high": float("inf"), "low": 99.0, "close": 101.0}),
            ("neg_inf_low", {"bar_date": "2024-01-03", "open": 100.0, "high": 102.0, "low": float("-inf"), "close": 101.0}),
            ("high_lt_open", {"bar_date": "2024-01-03", "open": 105.0, "high": 102.0, "low": 99.0, "close": 101.0}),
            ("high_lt_close", {"bar_date": "2024-01-03", "open": 100.0, "high": 102.0, "low": 99.0, "close": 104.0}),
            ("low_gt_open", {"bar_date": "2024-01-03", "open": 98.0, "high": 102.0, "low": 99.0, "close": 101.0}),
            ("low_gt_close", {"bar_date": "2024-01-03", "open": 100.0, "high": 102.0, "low": 99.5, "close": 99.0}),
            ("high_lt_low", {"bar_date": "2024-01-03", "open": 100.0, "high": 98.0, "low": 101.0, "close": 99.0}),
            ("zero_price", {"bar_date": "2024-01-03", "open": 0.0, "high": 102.0, "low": 0.0, "close": 101.0}),
            ("negative_price", {"bar_date": "2024-01-03", "open": -1.0, "high": 102.0, "low": -2.0, "close": 101.0}),
            ("none_price", {"bar_date": "2024-01-03", "open": None, "high": 102.0, "low": 99.0, "close": 101.0}),
            ("bool_price", {"bar_date": "2024-01-03", "open": True, "high": 102.0, "low": 99.0, "close": 101.0}),
        ]
        for name, bar in bad_bars:
            with self.subTest(case=name):
                with self.assertRaises(SurvivalDataValidationError):
                    label_forward_path(**_make_base_entry(forward_bars=[bar]))

    def test_f02_corrupt_prior_closes_and_features_raise(self) -> None:
        with self.assertRaises(SurvivalDataValidationError):
            label_forward_path(**_make_base_entry(prior_closes=[100.0, float("nan")]))
        with self.assertRaises(SurvivalDataValidationError):
            label_forward_path(**_make_base_entry(features={"x1": float("inf"), "x2": 0.1}))
        with self.assertRaises(SurvivalDataValidationError):
            label_forward_path(**_make_base_entry(entry_price=float("nan")))
        # Valid bar still succeeds
        obs = label_forward_path(**_make_base_entry())
        self.assertEqual(obs.event_code, int(SurvivalEvent.CENSORED))
        self.assertFalse(obs.is_excluded_for_data)

    # ------------------------------------------------------------------
    # F-03: Grouped Cox fail-closed validation & convergence guard
    # ------------------------------------------------------------------
    def _small_train_obs(self, n: int = 40) -> List[SurvivalObservation]:
        rng = random.Random(101)
        out: List[SurvivalObservation] = []
        for i in range(n):
            x1 = rng.gauss(0.0, 1.0)
            x2 = rng.gauss(0.0, 1.0)
            evt = 1 if (i % 3 == 0) else (2 if i % 3 == 1 else 0)
            dur = 1 + (i % 10)
            out.append(
                SurvivalObservation(
                    obs_id=f"T-{i}",
                    symbol=f"S{i % 5}",
                    security_id=f"SEC-{i % 5}",
                    entry_date="2024-01-02",
                    decision_time="2024-01-02T21:00:00+00:00",
                    available_at="2024-01-02T20:00:00+00:00",
                    published_at=None,
                    retrieved_at=None,
                    revision_no=1,
                    group_key="G1",
                    regime="NORMAL",
                    features={"x1": x1, "x2": x2},
                    duration_days=dur,
                    event_code=evt,
                    label_end_date="2024-01-12",
                    tie_status="CLEAR",
                )
            )
        return out

    def test_f03_nan_inf_missing_is_train_features_raise(self) -> None:
        base = self._small_train_obs()
        for label, bad_val in [("nan", float("nan")), ("inf", float("inf")), ("ninf", float("-inf"))]:
            with self.subTest(case=label):
                ds = list(base)
                bad = SurvivalObservation(
                    **{**ds[0].__dict__, "features": {"x1": bad_val, "x2": 0.1}}
                )
                ds[0] = bad
                with self.assertRaises(SurvivalDataValidationError):
                    CompetingRisksGroupedCox(l2_penalty=1.0).fit(ds, split_role="IS_TRAIN")

        # Missing feature key in one IS_TRAIN row
        ds_miss = list(base)
        ds_miss[1] = SurvivalObservation(**{**ds_miss[1].__dict__, "features": {"x1": 0.2}})
        with self.assertRaises(SurvivalDataValidationError):
            CompetingRisksGroupedCox(l2_penalty=1.0).fit(ds_miss, split_role="IS_TRAIN")

    def test_f03_oos_bad_features_and_unconverged_model_raise(self) -> None:
        train = self._small_train_obs()
        model = CompetingRisksGroupedCox(l2_penalty=1.0).fit(train, split_role="IS_TRAIN")

        # OOS NaN/Inf/missing feature
        for bad_feat in [{"x1": float("nan"), "x2": 0.0}, {"x1": float("inf"), "x2": 0.0}, {"x1": 0.2}]:
            with self.assertRaises(SurvivalDataValidationError):
                model.predict_multi_horizon(bad_feat, "G1", horizons=(1, 5, 10))

        # Force unconverged flag -> must refuse prediction fail-closed
        model.models[int(SurvivalEvent.TP)] = dataclasses.replace(
            model.models[int(SurvivalEvent.TP)], converged=False
        )
        with self.assertRaises(ModelConvergenceError):
            model.predict_multi_horizon({"x1": 0.1, "x2": 0.1}, "G1", horizons=(1, 5, 10))

    def test_f03_zero_variance_collinear_and_max_iter_failure(self) -> None:
        base = self._small_train_obs(50)
        collinear = [
            SurvivalObservation(
                **{**o.__dict__, "features": {"x1": o.features["x1"], "x1_dup": o.features["x1"], "const": 5.0}}
            )
            for o in base
        ]
        m = CompetingRisksGroupedCox(l2_penalty=1.0).fit(collinear, split_role="IS_TRAIN")
        pred = m.predict_multi_horizon({"x1": 0.2, "x1_dup": 0.2, "const": 5.0}, "G1", horizons=(5,))
        self.assertTrue(math.isfinite(pred[5]["p_tp"]))

        # Artificially insufficient max_iter=1 should raise ModelConvergenceError
        with self.assertRaises(ModelConvergenceError):
            CompetingRisksGroupedCox(l2_penalty=1e-6, max_iter=1).fit(base, split_role="IS_TRAIN")

    # ------------------------------------------------------------------
    # F-04: Strict integrated Brier score
    # ------------------------------------------------------------------
    def test_f04_missing_or_nan_horizon_refused(self) -> None:
        grid = (1, 3, 5, 10, 20)
        bad_maps = [
            {1: 0.05, 3: 0.10, 5: 0.14, 10: 0.19, 20: None},
            {1: 0.05, 3: 0.10, 5: 0.14, 10: 0.19},
            {1: 0.05, 3: float("nan"), 5: 0.14, 10: 0.19, 20: 0.22},
        ]
        for mp in bad_maps:
            det = integrated_brier_score_detailed(grid, mp)
            self.assertIsNone(det["ibs"])
            self.assertEqual(det["status"], "INVALID_MISSING_HORIZONS")
            self.assertTrue(len(det["missing_horizons"]) >= 1)
            self.assertIsNone(integrated_brier_score(grid, mp))

        full = {1: 0.05, 3: 0.10, 5: 0.15, 10: 0.20, 20: 0.25}
        manual = (
            0.5 * (0.05 + 0.10) * 2
            + 0.5 * (0.10 + 0.15) * 2
            + 0.5 * (0.15 + 0.20) * 5
            + 0.5 * (0.20 + 0.25) * 10
        ) / 19.0
        det_ok = integrated_brier_score_detailed(grid, full)
        self.assertEqual(det_ok["status"], "OK")
        self.assertAlmostEqual(det_ok["ibs"], round(manual, 6), places=6)

    # ------------------------------------------------------------------
    # F-05: CIF calibration reliability gates
    # ------------------------------------------------------------------
    def test_f05_small_bins_and_high_censoring_flagged(self) -> None:
        from backend.app.survival_prediction_engine.metrics import cif_calibration_summary

        # Small sample (8 rows across 3 bins -> n_eff = 3, 2, 3 < 20)
        res_small = cif_calibration_summary(
            [2, 4, 6, 8, 10, 12, 14, 16],
            [1, 2, 1, 2, 1, 2, 1, 2],
            [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8],
            event_code=1,
            horizon=20,
            n_bins=3,
        )
        self.assertEqual(res_small["calibration_status"], "INSUFFICIENT_DATA_UNRELIABLE")
        self.assertIsNone(res_small["ece"])
        self.assertIsNotNone(res_small["ece_raw_unverified"])
        for b in res_small["bins"]:
            self.assertFalse(b["reliable"])
            self.assertEqual(b["status"], "UNRELIABLE_SMALL_EFFECTIVE_N")

        # High censoring (>50%) inside a large bin
        res_hc = cif_calibration_summary(
            [3] * 60 + [8] * 40,
            [0] * 60 + [1] * 40,
            [0.4] * 100,
            event_code=1,
            horizon=20,
            n_bins=1,
            min_bin_effective_n=20,
            max_bin_censor_rate=0.50,
        )
        self.assertEqual(res_hc["bins"][0]["status"], "UNRELIABLE_HIGH_CENSORING")
        self.assertEqual(res_hc["calibration_status"], "INSUFFICIENT_DATA_UNRELIABLE")
        self.assertIsNone(res_hc["ece"])

        # Large, well-populated uncensored bins -> OK with numeric ECE
        res_ok = cif_calibration_summary(
            [5] * 50 + [8] * 50,
            [1] * 30 + [2] * 20 + [1] * 10 + [2] * 40,
            [0.25] * 50 + [0.60] * 50,
            event_code=1,
            horizon=20,
            n_bins=2,
        )
        self.assertEqual(res_ok["calibration_status"], "OK")
        self.assertIsNotNone(res_ok["ece"])
        self.assertEqual(res_ok["reliable_bin_count"], 2)

    # ------------------------------------------------------------------
    # F-07: 6 explicit corporate-action / merger scenarios
    # ------------------------------------------------------------------
    def test_f07_all_six_merger_scenarios(self) -> None:
        # 1. MERGER_CASH hitting TP ($112 >= $110)
        m1 = classify_merger_exit(
            delisting_reason="MERGER_CASH", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            merger_terms={"cash_per_share": 112.0},
        )
        self.assertEqual(m1["event_code"], int(SurvivalEvent.TP))
        self.assertFalse(m1["is_excluded_for_data"])
        self.assertEqual(m1["details"]["approval_status"], "RESEARCH_HYPOTHESIS_UNFROZEN")

        # 2. MERGER_STOCK below SL (0.5 * $160 = $80 <= $95) -> SL (was silently event=0 in Stage 3.1!)
        obs_m2 = label_forward_path(
            **_make_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="MERGER_STOCK",
                merger_terms={"exchange_ratio": 0.5, "acquirer_close_px": 160.0},
            )
        )
        self.assertEqual(obs_m2.event_code, int(SurvivalEvent.SL))
        self.assertEqual(obs_m2.realized_exit_price, 80.0)
        self.assertTrue(obs_m2.gap_through_sl)
        self.assertAlmostEqual(obs_m2.total_return_pct, -0.2, places=6)
        self.assertEqual(obs_m2.corporate_action_details["approval_status"], "RESEARCH_HYPOTHESIS_UNFROZEN")

        # 3. MERGER_MIXED (cash $60 + 0.5 * $104 = $112 -> TP)
        m3 = classify_merger_exit(
            delisting_reason="MERGER_MIXED", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            merger_terms={"cash_per_share": 60.0, "exchange_ratio": 0.5, "acquirer_close_px": 104.0},
        )
        self.assertEqual(m3["event_code"], int(SurvivalEvent.TP))
        self.assertAlmostEqual(m3["realized_exit_price"], 112.0, places=6)

        # 4. Negative-return merger above SL ($97, -3%) -> separated from ordinary censoring (Risk A fix)
        m4 = classify_merger_exit(
            delisting_reason="MERGER_CASH", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            merger_terms={"cash_per_share": 97.0},
        )
        self.assertEqual(m4["event_code"], int(SurvivalEvent.CENSORED))
        self.assertTrue(m4["is_excluded_for_data"])
        self.assertEqual(m4["data_status"], "FORCED_MERGER_NEGATIVE_RETURN_UNFROZEN")
        self.assertTrue(m4["details"]["economic_loss_realized"])
        self.assertAlmostEqual(m4["total_return_pct"], -0.03, places=6)
        self.assertEqual(m4["details"]["classification"], "MERGER_CASH_NEGATIVE_RETURN_ABOVE_SL")

        # 5. Missing merger consideration -> UNKNOWN_MERGER_CONSIDERATION + excluded (NO fake TP/SL!)
        obs_m5 = label_forward_path(
            **_make_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="MERGER_STOCK",
                merger_terms={},
            )
        )
        self.assertEqual(obs_m5.event_code, int(SurvivalEvent.CENSORED))
        self.assertTrue(obs_m5.is_excluded_for_data)
        self.assertEqual(obs_m5.data_status, "UNKNOWN_MERGER_CONSIDERATION")
        self.assertIsNone(obs_m5.realized_exit_price)

        # 6. Pre-merger delisting -> PRE_MERGER_DELISTING_AMBIGUOUS + excluded
        obs_m6 = label_forward_path(
            **_make_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="PRE_MERGER_DELISTING",
            )
        )
        self.assertEqual(obs_m6.event_code, int(SurvivalEvent.CENSORED))
        self.assertTrue(obs_m6.is_excluded_for_data)
        self.assertEqual(obs_m6.data_status, "PRE_MERGER_DELISTING_AMBIGUOUS")
        self.assertIsNone(obs_m6.realized_exit_price)

    # ------------------------------------------------------------------
    # Moving Block Bootstrap
    # ------------------------------------------------------------------
    def test_mbb_determinism_cluster_preservation_and_guards(self) -> None:
        dates: List[str] = []
        mc: List[float] = []
        bc: List[float] = []
        ww: List[float] = []
        for t in range(180):
            d = f"2024-{(t // 22) + 1:02d}-{(t % 22) + 1:02d}"
            for s in range(3):
                dates.append(d)
                mc.append(0.15 + 0.01 * math.sin(t / 7.0) + 0.002 * s)
                bc.append(0.18 + 0.01 * math.sin(t / 7.0) + 0.002 * s)
                ww.append(1.0)

        cal = sorted(set(dates))
        r1 = moving_block_brier_delta_ci(dates, mc, bc, ww, block_length=20, n_boot=200, seed=77, trading_calendar=cal)
        r2 = moving_block_brier_delta_ci(dates, mc, bc, ww, block_length=20, n_boot=200, seed=77, trading_calendar=cal)
        self.assertEqual(r1, r2)
        self.assertEqual(r1["n_date_clusters"], 180)
        self.assertEqual(r1["resampled_length_exact"], 180)
        self.assertEqual(r1["reliability_status"], "OK")
        self.assertAlmostEqual(r1["delta_brier"], -0.03, places=5)

        # Permuting stock order within same dates leaves date-clustered CBB unchanged
        idx = list(range(len(dates)))
        idx_rev = list(reversed(idx))
        r_perm = moving_block_brier_delta_ci(
            [dates[i] for i in idx_rev],
            [mc[i] for i in idx_rev],
            [bc[i] for i in idx_rev],
            [ww[i] for i in idx_rev],
            block_length=20, n_boot=200, seed=77, trading_calendar=cal,
        )
        self.assertEqual(r1["ci95_low"], r_perm["ci95_low"])
        self.assertEqual(r1["ci95_high"], r_perm["ci95_high"])

        # Too few blocks guard (T=180, L=40 -> 4.5 < 8.0)
        cmp_res = compare_bootstrap_methods(dates, mc, bc, ww, block_lengths=(10, 20, 40), n_boot=150, seed=11, trading_calendar=cal)
        self.assertEqual(cmp_res["moving_block_bootstrap"]["L=10"]["reliability_status"], "OK")
        self.assertEqual(cmp_res["moving_block_bootstrap"]["L=20"]["reliability_status"], "OK")
        self.assertEqual(
            cmp_res["moving_block_bootstrap"]["L=40"]["reliability_status"],
            "INSUFFICIENT_BLOCKS_UNRELIABLE",
        )
        self.assertIsNone(cmp_res["moving_block_bootstrap"]["L=40"]["significant_improvement"])

        # Hard floor T < 2*L -> CI values None
        r_tiny = moving_block_brier_delta_ci(dates[:90], mc[:90], bc[:90], ww[:90], block_length=20, n_boot=100)
        self.assertEqual(r_tiny["reliability_status"], "INSUFFICIENT_BLOCKS_UNRELIABLE")
        self.assertIsNone(r_tiny["ci95_low"])

    # ------------------------------------------------------------------
    # End-to-end invariants & isolation
    # ------------------------------------------------------------------
    def test_end_to_end_stage32_report_invariants(self) -> None:
        raw_entries = _build_synthetic_raw_entries(n_dates=210, n_symbols=4, seed=42)
        obs = [label_forward_path(**e, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST) for e in raw_entries]
        # Inject one excluded merger observation and confirm it is filtered out & counted
        obs.append(
            label_forward_path(
                **_make_base_entry(
                    obs_id="EX-MERGER-UNK",
                    entry_date=raw_entries[-1]["entry_date"],
                    delisting_date="2024-01-03",
                    delisting_reason="MERGER_STOCK",
                    merger_terms={},
                )
            )
        )
        runner = SurvivalWalkForwardRunner(
            is_window=90, oos_window=30, purge_bars=20, embargo_bars=20, bootstrap_n=120, seed=9
        )
        out = runner.run(obs, data_mode="SYNTHETIC_DEMO", tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST)
        rep = out["report"]
        self.assertEqual(rep["module_version"], MODULE_VERSION)
        self.assertTrue(rep["research_only"])
        self.assertEqual(rep["novartis_v25_parity"], "NOT_VERIFIED")
        self.assertEqual(NOVARTIS_V25_PARITY_STATUS, "NOT_VERIFIED")
        self.assertTrue(RESEARCH_ONLY)
        self.assertEqual(rep["excluded_for_data_count"], 1)
        self.assertIn("EVENT_D_DEFINITION", rep["owner_decisions_pending"])
        self.assertIn("MERGER_CLASSIFICATION_RULES", rep["owner_decisions_pending"])
        self.assertIn("ibs_cox_detailed", rep["metrics"])
        self.assertIn("bootstrap_comparison_tp_max_h", rep["metrics"])
        self.assertTrue(rep["all_purged_clean"])
        self.assertTrue(rep["all_embargo_clean"])
        assert_no_decision_output(rep)

        # Simplex & finiteness on every Cox & AJ forecast
        for fc in out["forecasts_cox"] + out["forecasts_aj"]:
            s = fc.p_tp + fc.p_sl + fc.p_timeout + fc.p_trend_breakdown + fc.p_survival
            self.assertAlmostEqual(s, 1.0, places=5)
            self.assertTrue(math.isfinite(fc.rmst_days))

    def test_zero_core_imports_and_forbidden_tables_blocked(self) -> None:
        for py in MOD_DIR.glob("*.py"):
            tree = ast.parse(py.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertFalse(alias.name.startswith("arfez_repo"))
                elif isinstance(node, ast.ImportFrom) and node.module:
                    self.assertFalse(node.module.startswith("arfez_repo"))

        store = SurvivalShadowStore()
        try:
            for tbl in (
                "forecasts", "positions", "order_intents", "fill_ledger", "cash_ledger",
                "decision_snapshots", "audit_trail", "ops_halt_state", "ops_halt_audit",
                "paper_gate_signals",
            ):
                with self.assertRaises(PermissionError):
                    store._assert_table_allowed(tbl)
        finally:
            store.close()

    def test_oos_jackknife_and_censoring_km_guards(self) -> None:
        with self.assertRaises(ValueError):
            compute_jackknife_pseudo_observations([1, 2, 3], [1, 0, 2], horizons=(5,), split_role="OOS_TEST")
        with self.assertRaises(ValueError):
            fit_censoring_km([1, 2, 3], [1, 0, 2], split_role="OOS_TEST")


if __name__ == "__main__":
    unittest.main()
