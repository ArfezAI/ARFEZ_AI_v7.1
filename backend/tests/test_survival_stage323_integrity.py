"""ARFEZ AI v7.1 — Stage 3.2.3 Final Data Integrity & CBB Uniformity Tests.

Covers the 3 validation gaps flagged after Stage 3.2.2:
  1. Fail-closed trading calendar coverage (CALENDAR_COVERAGE_ERROR & EMPTY_ENTRY_DATE).
  2. Fail-closed bootstrap input length validation (INPUT_LENGTH_MISMATCH, zero silent zip truncation).
  3. Independent Circular Block Bootstrap (CBB) empirical inclusion-frequency verification
     against closed-form analytical expectation/variance + NON_CIRCULAR negative control.
"""
from __future__ import annotations

import math
import random
import unittest
from datetime import date, timedelta

from backend.app.survival_prediction_engine.contracts import (
    DECISION_AUTHORITY,
    LIVE_EXECUTION_ALLOWED,
    MODULE_VERSION,
    NOVARTIS_V25_PARITY_STATUS,
    RESEARCH_ONLY,
    SurvivalDataValidationError,
)
from backend.app.survival_prediction_engine.metrics import (
    _draw_block_spans,
    compare_bootstrap_methods,
    date_clustered_brier_delta_ci,
    moving_block_brier_delta_ci,
)


def _business_days(start: date, count: int) -> list[str]:
    out: list[str] = []
    cur = start
    while len(out) < count:
        if cur.weekday() < 5:
            out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


class TestStage323CalendarCoverageFailClosed(unittest.TestCase):
    """Verify moving_block_brier_delta_ci & compare_bootstrap_methods never silently drop dates."""

    def setUp(self) -> None:
        self.cal = _business_days(date(2024, 1, 2), 60)
        self.n = len(self.cal)
        self.mc = [0.02 + 0.001 * (i % 5) for i in range(self.n)]
        self.bc = [0.04 + 0.001 * (i % 3) for i in range(self.n)]
        self.w = [1.0] * self.n

    def test_missing_interior_date_raises_calendar_coverage_error(self) -> None:
        missing_date = self.cal[15]
        cal_with_hole = [d for d in self.cal if d != missing_date]
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            moving_block_brier_delta_ci(
                self.cal,
                self.mc,
                self.bc,
                self.w,
                block_length=5,
                n_boot=200,
                trading_calendar=cal_with_hole,
            )
        msg = str(ctx.exception)
        self.assertIn("CALENDAR_COVERAGE_ERROR", msg)
        self.assertIn("missing_count=1", msg)
        self.assertIn(missing_date, msg)

    def test_observed_date_before_calendar_start_raises(self) -> None:
        cal_trimmed = self.cal[3:]
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            moving_block_brier_delta_ci(
                self.cal,
                self.mc,
                self.bc,
                self.w,
                block_length=5,
                n_boot=200,
                trading_calendar=cal_trimmed,
            )
        self.assertIn("CALENDAR_COVERAGE_ERROR", str(ctx.exception))
        self.assertIn("missing_count=3", str(ctx.exception))

    def test_observed_date_after_calendar_end_raises(self) -> None:
        cal_trimmed = self.cal[:-2]
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            moving_block_brier_delta_ci(
                self.cal,
                self.mc,
                self.bc,
                self.w,
                block_length=5,
                n_boot=200,
                trading_calendar=cal_trimmed,
            )
        self.assertIn("CALENDAR_COVERAGE_ERROR", str(ctx.exception))
        self.assertIn("missing_count=2", str(ctx.exception))

    def test_empty_trading_calendar_with_observations_raises(self) -> None:
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            moving_block_brier_delta_ci(
                self.cal,
                self.mc,
                self.bc,
                self.w,
                block_length=5,
                n_boot=200,
                trading_calendar=[],
            )
        self.assertIn("CALENDAR_COVERAGE_ERROR", str(ctx.exception))
        self.assertIn("empty_trading_calendar", str(ctx.exception))

    def test_full_coverage_sets_calendar_aligned_true(self) -> None:
        # Leave some calendar days unobserved (subset) -> valid, padded with (0, 0)
        keep_idx = [i for i in range(self.n) if i % 4 != 2]
        obs_dates = [self.cal[i] for i in keep_idx]
        obs_mc = [self.mc[i] for i in keep_idx]
        obs_bc = [self.bc[i] for i in keep_idx]
        obs_w = [self.w[i] for i in keep_idx]
        res = moving_block_brier_delta_ci(
            obs_dates,
            obs_mc,
            obs_bc,
            obs_w,
            block_length=5,
            n_boot=200,
            trading_calendar=self.cal,
        )
        self.assertTrue(res["calendar_aligned"])
        self.assertEqual(res["uncovered_observed_dates_count"], 0)
        self.assertGreater(res["missing_calendar_dates_count"], 0)
        self.assertEqual(res["resampled_length_exact"], res["n_calendar_slots"])

    def test_none_calendar_reports_calendar_aligned_false(self) -> None:
        res = moving_block_brier_delta_ci(
            self.cal,
            self.mc,
            self.bc,
            self.w,
            block_length=5,
            n_boot=100,
            trading_calendar=None,
        )
        self.assertFalse(res["calendar_aligned"])
        self.assertEqual(res["uncovered_observed_dates_count"], 0)

    def test_empty_observations_with_empty_calendar_not_aligned_true(self) -> None:
        res = moving_block_brier_delta_ci(
            [],
            [],
            [],
            [],
            block_length=5,
            n_boot=100,
            trading_calendar=[],
        )
        self.assertFalse(res["calendar_aligned"])
        self.assertEqual(res["n_calendar_slots"], 0)
        self.assertEqual(res["reliability_status"], "INSUFFICIENT_BLOCKS_UNRELIABLE")

    def test_compare_bootstrap_methods_propagates_calendar_coverage_error(self) -> None:
        cal_with_hole = self.cal[:10] + self.cal[11:]
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            compare_bootstrap_methods(
                self.cal,
                self.mc,
                self.bc,
                self.w,
                block_lengths=(5, 10),
                n_boot=100,
                trading_calendar=cal_with_hole,
            )
        self.assertIn("CALENDAR_COVERAGE_ERROR", str(ctx.exception))

    def test_blank_entry_date_raises_empty_entry_date(self) -> None:
        bad_dates = list(self.cal)
        bad_dates[7] = "   "
        with self.assertRaises(SurvivalDataValidationError) as ctx:
            moving_block_brier_delta_ci(
                bad_dates,
                self.mc,
                self.bc,
                self.w,
                block_length=5,
                n_boot=100,
                trading_calendar=self.cal,
            )
        self.assertIn("EMPTY_ENTRY_DATE", str(ctx.exception))


class TestStage323InputLengthFailClosed(unittest.TestCase):
    """Verify all 4 mismatch permutations raise INPUT_LENGTH_MISMATCH on every bootstrap entry point."""

    def setUp(self) -> None:
        self.dates = _business_days(date(2024, 2, 1), 20)
        self.mc = [0.05] * 20
        self.bc = [0.06] * 20
        self.w = [1.0] * 20

    def _mismatch_cases(self) -> list[tuple[str, list[str], list[float], list[float], list[float]]]:
        return [
            ("entry_dates_shorter", self.dates[:-1], self.mc, self.bc, self.w),
            ("entry_dates_longer", self.dates + ["2024-03-15"], self.mc, self.bc, self.w),
            ("model_contrib_shorter", self.dates, self.mc[:-2], self.bc, self.w),
            ("base_contrib_shorter", self.dates, self.mc, self.bc[:-3], self.w),
            ("weights_shorter", self.dates, self.mc, self.bc, self.w[:-1]),
        ]

    def test_date_clustered_rejects_all_length_mismatches(self) -> None:
        for name, d, mc, bc, w in self._mismatch_cases():
            with self.subTest(case=name):
                with self.assertRaises(SurvivalDataValidationError) as ctx:
                    date_clustered_brier_delta_ci(d, mc, bc, w, n_boot=50)
                self.assertIn("INPUT_LENGTH_MISMATCH", str(ctx.exception))

    def test_moving_block_rejects_all_length_mismatches(self) -> None:
        for name, d, mc, bc, w in self._mismatch_cases():
            with self.subTest(case=name):
                with self.assertRaises(SurvivalDataValidationError) as ctx:
                    moving_block_brier_delta_ci(d, mc, bc, w, block_length=5, n_boot=50)
                self.assertIn("INPUT_LENGTH_MISMATCH", str(ctx.exception))

    def test_compare_bootstrap_methods_rejects_all_length_mismatches(self) -> None:
        for name, d, mc, bc, w in self._mismatch_cases():
            with self.subTest(case=name):
                with self.assertRaises(SurvivalDataValidationError) as ctx:
                    compare_bootstrap_methods(d, mc, bc, w, block_lengths=(5,), n_boot=50)
                self.assertIn("INPUT_LENGTH_MISMATCH", str(ctx.exception))


class TestStage323CBBInclusionFrequencyIndependent(unittest.TestCase):
    """Independent empirical vs closed-form analytical inclusion-frequency verification.

    Analytical derivation for independent uniform circular starts with final block truncation:
      Let N = n_slots, L = block_length, m = N // L full blocks, r = N % L remainder slots.
      For every calendar slot j in {0, ..., N-1}:
        - Each full block hits j with probability L / N.
        - The truncated remainder block (if r > 0) hits j with probability r / N.
        - E[count(j)] = m*(L/N) + (r/N) = (m*L + r) / N = 1.0 exactly.
        - Var[count(j)] = m*(L/N)*(1 - L/N) + (r/N)*(1 - r/N).
      Tolerance is justified directly from analytical SE = sqrt(Var / B) using > 5-sigma
      Bonferroni-safe margin across all N slots (family-wise error < 1e-4).
    """

    @staticmethod
    def _analytical_var(n_slots: int, block_length: int) -> float:
        m = n_slots // block_length
        r = n_slots % block_length
        p_full = block_length / float(n_slots)
        p_rem = r / float(n_slots)
        return m * p_full * (1.0 - p_full) + p_rem * (1.0 - p_rem)

    @staticmethod
    def _measure_inclusion_counts(
        n_slots: int,
        block_length: int,
        block_mode: str,
        n_boot: int,
        seed: int,
    ) -> tuple[list[int], list[int]]:
        rng = random.Random(seed)
        total_counts = [0] * n_slots
        sum_sq = [0] * n_slots
        for _ in range(n_boot):
            spans = _draw_block_spans(n_slots, block_length, block_mode, rng)
            draw_total = 0
            draw_counts = [0] * n_slots
            for start, take in spans:
                draw_total += take
                for offset in range(take):
                    idx = (start + offset) % n_slots if block_mode == "CIRCULAR" else start + offset
                    draw_counts[idx] += 1
            if draw_total != n_slots:
                raise AssertionError(f"Non-exact draw length: {draw_total} != {n_slots}")
            for j, c in enumerate(draw_counts):
                total_counts[j] += c
                sum_sq[j] += c * c
        return total_counts, sum_sq

    def test_cbb_uniformity_n23_l7_exact_analytical_check(self) -> None:
        n_slots, block_length, n_boot = 23, 7, 20_000
        # m=3 full blocks of 7 + remainder r=2 truncated block -> Var = 378/529 = 0.7145557656
        theo_var = self._analytical_var(n_slots, block_length)
        self.assertAlmostEqual(theo_var, 378.0 / 529.0, places=12)
        se = math.sqrt(theo_var / float(n_boot))
        # se ~= 0.005977 -> tol=0.030 is > 5.01 * SE (2-sided single-slot p < 5.5e-7; FWER < 1.3e-5)
        mean_tol = 0.030
        self.assertGreater(mean_tol / se, 5.0)

        totals, sum_sq = self._measure_inclusion_counts(n_slots, block_length, "CIRCULAR", n_boot, seed=2026)
        emp_means = [c / float(n_boot) for c in totals]
        emp_vars = [
            (sq / float(n_boot)) - (m * m)
            for sq, m in zip(sum_sq, emp_means)
        ]

        # Global conservation law: exact draw length N implies mean over slots == 1.0 identically
        self.assertAlmostEqual(sum(emp_means) / float(n_slots), 1.0, places=12)

        # Every single slot (including circular wrap seam 0 and 22) matches E=1.0 and analytical Var
        max_mean_dev = max(abs(m - 1.0) for m in emp_means)
        max_var_dev = max(abs(v - theo_var) for v in emp_vars)
        self.assertLessEqual(
            max_mean_dev,
            mean_tol,
            f"max_mean_dev={max_mean_dev:.6f} exceeded tol={mean_tol:.6f} (SE={se:.6f})",
        )
        self.assertLessEqual(
            max_var_dev,
            0.06,
            f"max_var_dev={max_var_dev:.6f} exceeded 0.06 (theo_var={theo_var:.6f})",
        )

    def test_cbb_uniformity_n252_l40_trading_year(self) -> None:
        n_slots, block_length, n_boot = 252, 40, 10_000
        # m=6 full blocks of 40 + remainder r=12 truncated block
        theo_var = self._analytical_var(n_slots, block_length)
        se = math.sqrt(theo_var / float(n_boot))
        mean_tol = 5.0 * se  # ~= 0.0460; FWER across 252 slots < 1.5e-4

        totals, _ = self._measure_inclusion_counts(n_slots, block_length, "CIRCULAR", n_boot, seed=323)
        emp_means = [c / float(n_boot) for c in totals]
        self.assertAlmostEqual(sum(emp_means) / float(n_slots), 1.0, places=12)
        max_mean_dev = max(abs(m - 1.0) for m in emp_means)
        self.assertLessEqual(
            max_mean_dev,
            mean_tol,
            f"max_mean_dev={max_mean_dev:.6f} exceeded 5*SE={mean_tol:.6f}",
        )

    def test_non_circular_negative_control_fails_uniformity(self) -> None:
        n_slots, block_length, n_boot = 23, 7, 10_000
        totals, _ = self._measure_inclusion_counts(n_slots, block_length, "NON_CIRCULAR", n_boot, seed=2026)
        # Classical MBB severely under-samples boundary slots relative to interior slots
        self.assertLess(totals[0], 0.5 * totals[11])
        self.assertLess(totals[-1], 0.5 * totals[11])
        self.assertGreater(abs((totals[0] / float(n_boot)) - 1.0), 0.50)

    def test_end_to_end_moving_block_uses_circular_wrap_exact_length(self) -> None:
        # Place identical impulse at slot 0 and interior slot 11; under CIRCULAR both yield matching CI stats
        cal = _business_days(date(2024, 1, 2), 23)
        mc_edge = [-1.0 if i == 0 else 0.0 for i in range(23)]
        mc_mid = [-1.0 if i == 11 else 0.0 for i in range(23)]
        bc = [0.0] * 23
        w = [1.0] * 23
        res_edge = moving_block_brier_delta_ci(
            cal, mc_edge, bc, w, block_length=7, n_boot=2000, seed=77,
            block_mode="CIRCULAR", trading_calendar=cal,
        )
        res_mid = moving_block_brier_delta_ci(
            cal, mc_mid, bc, w, block_length=7, n_boot=2000, seed=77,
            block_mode="CIRCULAR", trading_calendar=cal,
        )
        self.assertEqual(res_edge["resampled_length_exact"], 23)
        self.assertEqual(res_mid["resampled_length_exact"], 23)
        self.assertAlmostEqual(res_edge["delta_brier"], res_mid["delta_brier"], places=6)
        self.assertAlmostEqual(res_edge["ci95_low"], res_mid["ci95_low"], places=6)
        self.assertAlmostEqual(res_edge["ci95_high"], res_mid["ci95_high"], places=6)
        self.assertTrue(res_edge["calendar_aligned"])
        self.assertTrue(res_mid["calendar_aligned"])


class TestStage323GovernanceBoundaries(unittest.TestCase):
    """Ensure Stage 3.2.3 keeps all immutable research-only boundaries intact."""

    def test_version_and_governance_flags(self) -> None:
        self.assertEqual(MODULE_VERSION, "0.2.2-stage323-integrity")
        self.assertTrue(RESEARCH_ONLY)
        self.assertFalse(DECISION_AUTHORITY)
        self.assertFalse(LIVE_EXECUTION_ALLOWED)
        self.assertEqual(NOVARTIS_V25_PARITY_STATUS, "NOT_VERIFIED")


if __name__ == "__main__":
    unittest.main()
