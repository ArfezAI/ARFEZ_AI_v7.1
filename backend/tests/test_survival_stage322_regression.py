"""ARFEZ AI v7.1 — Stage 3.2.2 Mathematical & Economic Repair Regression Suite.

Covers every item approved in the Stage 3.2.1 independent audit:
  1. IPCW Brier: explicit separation of Hajek vs standard Graf + weight_sum_over_n diagnostic.
  2. MBB/CBB: exact length truncation to n_slots, circular 1:1 inclusion parity,
     trading_calendar gap preservation, automatic gap warning, per-fold evaluation,
     and all (event, horizon) bootstrap outputs in SurvivalWalkForwardRunner.
  3. Merger & Bankruptcy: Risk A (negative-return forced merger excluded from ordinary censoring),
     Risk B (no silent close-price imputation on bankruptcy), MERGER_STOCK vs MERGER_MIXED
     verification symmetry, and total_return_pct populated on normal realized exits.
  4. Uno-IPCW & censoring KM: exact analytical discrete-time E[w * obs] = 1.000000 proof under
     EVENT_BEFORE_CENSORING for both Type-1 and Type-2 pairs and tied-day censoring KM risk set.
"""
from __future__ import annotations

import math
import random
import unittest
from datetime import date, timedelta
from typing import Dict, List

from backend.app.survival_prediction_engine import (
    MODULE_VERSION,
    SurvivalEvent,
    SurvivalWalkForwardRunner,
    TiePolicy,
    classify_merger_exit,
    compare_bootstrap_methods,
    fit_censoring_km,
    ipcw_brier_score,
    label_forward_path,
    moving_block_brier_delta_ci,
    uno_ipcw_c_index,
)
from backend.app.survival_prediction_engine.estimators import StepCurveResult
from backend.tests.test_survival_prediction_engine import _build_synthetic_raw_entries


def _base_entry(**overrides) -> Dict:
    base = {
        "obs_id": "S322-1",
        "symbol": "TEST",
        "security_id": "SEC-T",
        "entry_date": "2024-01-02",
        "decision_time": "2024-01-02T21:00:00+00:00",
        "available_at": "2024-01-02T20:00:00+00:00",
        "revision_no": 1,
        "group_key": "G1",
        "regime": "NORMAL",
        "features": {"x1": 0.2, "x2": -0.1},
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


def _weekdays(start: date, count: int) -> List[str]:
    out: List[str] = []
    cur = start
    while len(out) < count:
        if cur.weekday() < 5:
            out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


class TestStage322Regression(unittest.TestCase):
    # ------------------------------------------------------------------
    # 1. IPCW Brier: Hajek vs standard Graf explicit separation
    # ------------------------------------------------------------------
    def test_ipcw_brier_reports_both_hajek_and_graf_exact_hand_example(self) -> None:
        g = StepCurveResult(times=(3, 6, 10), survival_at_t=(0.8, 0.5, 0.2), cif_at_t={}, n_obs=50)
        res = ipcw_brier_score(
            [3, 5, 6, 12, 4], [1, 2, 1, 0, 0], [0.6, 0.2, 0.7, 0.3, 0.5],
            event_code=1, horizon=10, g_is_curve=g, min_g=0.05,
        )
        self.assertEqual(res["estimator"], "HAJEK_NORMALIZED_IPCW_BRIER")
        self.assertAlmostEqual(res["brier_hajek"], 0.090882, places=6)
        self.assertAlmostEqual(res["brier"], 0.090882, places=6)
        self.assertAlmostEqual(res["brier_graf"], 0.154500, places=6)
        self.assertAlmostEqual(res["weight_sum_over_n"], 1.7, places=6)

        # Under extreme clipping, Graf can exceed 1.0 while Hajek stays <= 1.0
        g_heavy = StepCurveResult(times=(2, 5, 10), survival_at_t=(0.5, 0.1, 0.01), cif_at_t={}, n_obs=100)
        res_clip = ipcw_brier_score(
            [12, 15, 2, 3], [0, 0, 0, 0], [0.9, 0.9, 0.5, 0.5],
            event_code=1, horizon=10, g_is_curve=g_heavy, min_g=0.05,
        )
        self.assertGreater(res_clip["brier_graf"], 1.0)
        self.assertLessEqual(res_clip["brier_hajek"], 1.0)
        self.assertAlmostEqual(res_clip["weight_sum_over_n"], 10.0, places=6)

    # ------------------------------------------------------------------
    # 2. Circular Block Bootstrap: exact length, calendar gaps, per-fold
    # ------------------------------------------------------------------
    def test_mbb_exact_length_truncation_and_circular_match_brute_force(self) -> None:
        cal = _weekdays(date(2023, 1, 2), 252)
        rng = random.Random(55)
        mc = [0.15 + rng.gauss(0.0, 0.03) for _ in cal]
        bc = [0.20 + rng.gauss(0.0, 0.03) for _ in cal]
        ww = [1.0] * len(cal)

        for L in (10, 20, 40):
            res = moving_block_brier_delta_ci(
                cal, mc, bc, ww, block_length=L, n_boot=300, seed=99,
                block_mode="CIRCULAR", trading_calendar=cal,
            )
            self.assertEqual(res["resampled_length_exact"], 252)
            self.assertEqual(res["n_calendar_slots"], 252)
            self.assertEqual(res["block_mode"], "CIRCULAR")

            # Independent brute-force circular exact-length reference
            series = [(mc[i] - bc[i], ww[i]) for i in range(252)]
            r_ref = random.Random(99)
            bvals: List[float] = []
            for _ in range(300):
                picked: List[int] = []
                while len(picked) < 252:
                    st = r_ref.randrange(252)
                    rem = 252 - len(picked)
                    for off in range(min(L, rem)):
                        picked.append((st + off) % 252)
                self.assertEqual(len(picked), 252)
                bd = sum(series[idx][0] for idx in picked)
                bw = sum(series[idx][1] for idx in picked)
                bvals.append(bd / bw)
            bvals.sort()
            lo = round(bvals[int(math.floor(0.025 * 299))], 6)
            hi = round(bvals[int(math.ceil(0.975 * 299))], 6)
            self.assertEqual(res["ci95_low"], lo)
            self.assertEqual(res["ci95_high"], hi)

    def test_mbb_calendar_gap_alignment_and_warning(self) -> None:
        full_cal = _weekdays(date(2024, 1, 2), 180)
        # Drop a 15-trading-day outage window from observed dates
        obs_dates = full_cal[:80] + full_cal[95:]
        mc = [0.14] * len(obs_dates)
        bc = [0.18] * len(obs_dates)
        ww = [1.0] * len(obs_dates)

        # Without calendar -> detects gap and warns!
        unaligned = moving_block_brier_delta_ci(obs_dates, mc, bc, ww, block_length=10, n_boot=100, seed=5)
        self.assertEqual(unaligned["calendar_continuity_status"], "GAPS_DETECTED")
        self.assertEqual(unaligned["reliability_status"], "CALENDAR_GAPS_UNALIGNED_WARNING")
        self.assertGreater(unaligned["gaps_gt_3_cal_days"], 0)

        # With explicit trading_calendar -> preserves exact 15 missing slots without adjacency collapse
        aligned = moving_block_brier_delta_ci(
            obs_dates, mc, bc, ww, block_length=10, n_boot=100, seed=5, trading_calendar=full_cal,
        )
        self.assertTrue(aligned["calendar_aligned"])
        self.assertEqual(aligned["missing_calendar_dates_count"], 15)
        self.assertEqual(aligned["n_calendar_slots"], 180)
        self.assertEqual(aligned["resampled_length_exact"], 180)
        self.assertEqual(aligned["reliability_status"], "OK")

    # ------------------------------------------------------------------
    # 3. Risk A (negative merger) & Risk B (bankruptcy close fallback)
    # ------------------------------------------------------------------
    def test_risk_a_negative_merger_excluded_from_ordinary_censoring(self) -> None:
        obs = label_forward_path(
            **_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="MERGER_CASH",
                merger_terms={"cash_per_share": 97.0},
            )
        )
        self.assertEqual(obs.event_code, int(SurvivalEvent.CENSORED))
        self.assertTrue(obs.is_excluded_for_data)
        self.assertEqual(obs.data_status, "FORCED_MERGER_NEGATIVE_RETURN_UNFROZEN")
        self.assertAlmostEqual(obs.total_return_pct, -0.03, places=6)
        self.assertEqual(obs.realized_exit_price, 97.0)
        self.assertTrue(obs.corporate_action_details["economic_loss_realized"])
        self.assertEqual(obs.corporate_action_details["approval_status"], "RESEARCH_HYPOTHESIS_UNFROZEN")

    def test_risk_b_bankruptcy_never_imputes_last_close_as_settlement(self) -> None:
        obs_miss = label_forward_path(
            **_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="BANKRUPTCY",
                final_settlement_px=None,
                forward_bars=[{"bar_date": "2024-01-03", "open": 98.0, "high": 99.0, "low": 97.0, "close": 97.5}],
            )
        )
        self.assertTrue(obs_miss.is_excluded_for_data)
        self.assertEqual(obs_miss.data_status, "UNVERIFIED_BANKRUPTCY_SETTLEMENT")
        self.assertIsNone(obs_miss.realized_exit_price)
        self.assertIsNone(obs_miss.total_return_pct)
        self.assertFalse(obs_miss.corporate_action_details["settlement_imputed"])
        self.assertFalse(obs_miss.corporate_action_details["settlement_verified"])
        self.assertEqual(obs_miss.corporate_action_details["last_observed_close_ref"], 97.5)

        # Explicit zero recovery IS accepted as verified total loss (-100%)
        obs_zero = label_forward_path(
            **_base_entry(
                delisting_date="2024-01-03",
                delisting_reason="BANKRUPTCY",
                final_settlement_px=0.0,
            )
        )
        self.assertFalse(obs_zero.is_excluded_for_data)
        self.assertEqual(obs_zero.data_status, "OK")
        self.assertEqual(obs_zero.realized_exit_price, 0.0)
        self.assertAlmostEqual(obs_zero.total_return_pct, -1.0, places=6)
        self.assertTrue(obs_zero.gap_through_sl)
        self.assertTrue(obs_zero.corporate_action_details["settlement_verified"])

    def test_merger_stock_mixed_verification_symmetry_and_normal_total_return(self) -> None:
        m_stk_unv = classify_merger_exit(
            delisting_reason="MERGER_STOCK", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            final_settlement_px=105.0, merger_terms={},
        )
        m_mix_unv = classify_merger_exit(
            delisting_reason="MERGER_MIXED", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            final_settlement_px=105.0, merger_terms={},
        )
        self.assertTrue(m_stk_unv["is_excluded_for_data"])
        self.assertEqual(m_stk_unv["data_status"], "UNKNOWN_MERGER_CONSIDERATION")
        self.assertTrue(m_mix_unv["is_excluded_for_data"])

        m_stk_ver = classify_merger_exit(
            delisting_reason="MERGER_STOCK", entry_price=100.0, tp_price=110.0, sl_price=95.0,
            final_settlement_px=105.0, merger_terms={"stock_total_verified": True},
        )
        self.assertFalse(m_stk_ver["is_excluded_for_data"])
        self.assertEqual(m_stk_ver["data_status"], "OK")

        # Normal TP exit populates total_return_pct
        norm_tp = label_forward_path(
            **_base_entry(forward_bars=[{"bar_date": "2024-01-03", "open": 100.0, "high": 111.0, "low": 99.0, "close": 108.0}])
        )
        self.assertEqual(norm_tp.event_code, int(SurvivalEvent.TP))
        self.assertAlmostEqual(norm_tp.total_return_pct, 0.10, places=6)

    # ------------------------------------------------------------------
    # 4. Exact analytical discrete-time IPCW proofs (E[w * obs] = 1.0)
    # ------------------------------------------------------------------
    def test_uno_ipcw_exact_discrete_expectation_unity(self) -> None:
        p_c = {1: 0.25, 2: 0.20, 3: 0.30, 4: 0.15, 5: 0.10}
        times = (1, 2, 3, 4, 5)
        g_vals = []
        cum = 1.0
        for t in times:
            cum -= p_c[t]
            g_vals.append(max(0.0, cum))
        g_exact = StepCurveResult(times=times, survival_at_t=tuple(g_vals), cif_at_t={}, n_obs=1000)

        for ti, ei, tj, ej in [(2, 1, 3, 2), (2, 1, 4, 0), (3, 1, 2, 2), (2, 1, 2, 2)]:
            exp_w = 0.0
            for ci, pci in p_c.items():
                oti, oei = (ti, ei) if ti <= ci else (ci, 0)
                for cj, pcj in p_c.items():
                    otj, oej = (tj, ej) if tj <= cj else (cj, 0)
                    res = uno_ipcw_c_index(
                        [oti, otj], [oei, oej], [0.9, 0.1],
                        g_is_curve=g_exact, target_event=1, tau=10, min_g=1e-9,
                        tie_convention="EVENT_BEFORE_CENSORING",
                    )
                    if res["uno_c"] is not None:
                        exp_w += pci * pcj * res["weight_sum"]
            self.assertAlmostEqual(exp_w, 1.0, places=4)

    def test_fit_censoring_km_exact_tied_day_hazard(self) -> None:
        # Exact population proportions under EVENT_BEFORE_CENSORING:
        # T*={1:0.2, 2:0.3, 3:0.5}, C={1:0.2, 2:0.25, 4:0.55}
        # True P(C=2 | C>=2) = 0.25 / 0.80 = 0.3125
        # True G(1)=0.80, G(2)=0.80*(1-0.3125)=0.55
        durs: List[int] = []
        evts: List[int] = []
        p_t = {1: 20, 2: 30, 3: 50}
        p_c = {1: 20, 2: 25, 4: 55}
        for ts, nt in p_t.items():
            for cs, nc in p_c.items():
                cnt = nt * nc
                if ts <= cs:
                    durs.extend([ts] * cnt)
                    evts.extend([1] * cnt)
                else:
                    durs.extend([cs] * cnt)
                    evts.extend([0] * cnt)
        g_exact = fit_censoring_km(durs, evts, split_role="IS_TRAIN", tie_convention="EVENT_BEFORE_CENSORING")
        self.assertAlmostEqual(g_exact.survival_at(1), 0.80, places=10)
        self.assertAlmostEqual(g_exact.survival_at(2), 0.55, places=10)
        # Old flipped KM is demonstrably biased at tied day t=2!
        g_old = fit_censoring_km(durs, evts, split_role="IS_TRAIN", tie_convention="STANDARD_FLIPPED_KM")
        self.assertNotAlmostEqual(g_old.survival_at(2), 0.55, places=2)

    # ------------------------------------------------------------------
    # 5. End-to-end WalkForwardRunner Stage 3.2.2 report contract
    # ------------------------------------------------------------------
    def test_walk_forward_runner_stage322_full_outputs(self) -> None:
        raw = _build_synthetic_raw_entries(n_dates=240, n_symbols=4, seed=2026)
        obs = [label_forward_path(**e, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST) for e in raw]
        # Inject one Risk A and one Risk B record
        obs.append(
            label_forward_path(
                **_base_entry(
                    obs_id="EX-RISK-A", entry_date=raw[-1]["entry_date"],
                    delisting_date="2024-01-03", delisting_reason="MERGER_CASH",
                    merger_terms={"cash_per_share": 97.0},
                )
            )
        )
        obs.append(
            label_forward_path(
                **_base_entry(
                    obs_id="EX-RISK-B", entry_date=raw[-2]["entry_date"],
                    delisting_date="2024-01-03", delisting_reason="BANKRUPTCY",
                    final_settlement_px=None,
                )
            )
        )
        runner = SurvivalWalkForwardRunner(
            is_window=120, oos_window=40, purge_bars=20, embargo_bars=20, bootstrap_n=80, seed=13
        )
        rep = runner.run(obs, data_mode="SYNTHETIC_DEMO", tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST)["report"]
        self.assertEqual(rep["module_version"], MODULE_VERSION)
        self.assertEqual(rep["excluded_for_data_count"], 2)
        self.assertEqual(rep["excluded_for_data_breakdown"]["FORCED_MERGER_NEGATIVE_RETURN_UNFROZEN"], 1)
        self.assertEqual(rep["excluded_for_data_breakdown"]["UNVERIFIED_BANKRUPTCY_SETTLEMENT"], 1)
        self.assertEqual(rep["metrics"]["ipcw_brier_estimator_default"], "HAJEK_NORMALIZED_IPCW_BRIER")
        self.assertIn("ipcw_brier_cox_graf", rep["metrics"])
        self.assertIn("ipcw_brier_cox_hajek", rep["metrics"])
        self.assertIn("ibs_cox_graf", rep["metrics"])
        self.assertIn("ipcw_weight_sum_over_n", rep["metrics"])
        self.assertEqual(len(rep["metrics"]["bootstrap_comparison_by_fold"]), rep["fold_count"])
        # Verify ALL (event, horizon) entries carry circular_block_bootstrap + pooling_warning
        for ename in ("TP", "SL", "TIMEOUT", "TREND_BREAKDOWN"):
            for h in (1, 3, 5, 10, 20):
                cell = rep["metrics"]["lift_delta_brier_ci_cox_vs_aj"][ename][h]
                self.assertIn("circular_block_bootstrap", cell)
                self.assertEqual(cell["pooling_warning"], "POOLED_ROLLING_FOLDS_SHARE_IS_DATA_NOT_STATIONARY")


if __name__ == "__main__":
    unittest.main()
