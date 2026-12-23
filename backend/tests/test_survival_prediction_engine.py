"""ARFEZ AI v7.1 — Stage 3 Tests for Isolated Survival Prediction Engine.

Tests verify:
  1. Event C (explicit TIMEOUT rule) vs right-CENSORED (window end) strict separation.
  2. Adverse delisting/bankruptcy mapped to loss event (SL), NOT informative censoring.
  3. AMBIGUOUS_INTRABAR_TIE detection and all 3 mandatory tie policies.
  4. Event D (Trend Breakdown) independence from SellEngine + alternative definition sensitivity.
  5. Exact Aalen-Johansen CIF & RMTL conservation laws (analytical hand check).
  6. Exact Jackknife RMST/RMTL/CIF pseudo-observations vs brute-force leave-one-out loop.
  7. Strict IS_TRAIN leakage guards on Jackknife, censoring G(t), and Grouped Cox.
  8. Penalized Grouped Cox convergence, L2 shrinkage monotonicity, group stratification & simplex.
  9. Uno-IPCW C-index, td-AUC, IPCW Brier/IBS, CIF calibration & RMST error.
  10. Full purged+embargoed walk-forward (purge>=20, embargo>=20) on SYNTHETIC demo panel +
      adversarial OOS-label mutation invariance test (zero leakage proof).
  11. Shadow store isolation (allows ONLY 3 shadow tables; blocks all core ARFEZ tables).
  12. Decision output ban (BUY/SELL/HOLD/TRIM/EXIT rejected).
  13. Migration 0006 static SQL safety & zero core imports mutating arfez_repo.
"""
from __future__ import annotations

import ast
import copy
import math
import random
import re
import unittest
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict, List

from backend.app.survival_prediction_engine import (
    DEFAULT_HORIZONS,
    FORBIDDEN_WRITE_TABLES,
    NOVARTIS_V25_PARITY_STATUS,
    CompetingRisksGroupedCox,
    SurvivalEvent,
    SurvivalObservation,
    SurvivalShadowStore,
    SurvivalWalkForwardRunner,
    TiePolicy,
    TrendBreakdownConfig,
    TrendBreakdownRule,
    assert_no_decision_output,
    compute_jackknife_pseudo_observations,
    compute_rank_movement,
    fit_aalen_johansen,
    fit_censoring_km,
    fit_kaplan_meier,
    harrell_c_index,
    integrated_brier_score,
    ipcw_brier_score,
    ipcw_time_dependent_auc,
    label_forward_path,
    predict_aalen_johansen_multi_horizon,
    run_tie_ambiguity_sensitivity,
    run_trend_breakdown_sensitivity,
    uno_ipcw_c_index,
)

REPO_ROOT = Path(__file__).resolve().parents[2]
PKG_DIR = REPO_ROOT / "backend" / "app" / "survival_prediction_engine"
MIG_0006 = REPO_ROOT / "backend" / "migrations" / "0006_arfez_v71_survival_shadow_tables.sql"


def _trading_dates(start: date, count: int) -> List[str]:
    out: List[str] = []
    cur = start
    while len(out) < count:
        if cur.weekday() < 5:
            out.append(cur.isoformat())
        cur += timedelta(days=1)
    return out


def _build_synthetic_raw_entries(
    *,
    n_dates: int = 340,
    n_symbols: int = 4,
    seed: int = 2026,
    inject_tie_prob: float = 0.06,
) -> List[Dict[str, Any]]:
    """Generate explicitly SYNTHETIC competing-risks OHLC paths (NOT real market data!)."""
    rng = random.Random(seed)
    # Extra 30 calendar days after entry for forward horizon bars
    all_dates = _trading_dates(date(2023, 1, 2), n_dates + 35)
    symbols = [f"SYN{i}" for i in range(n_symbols)]
    entries: List[Dict[str, Any]] = []

    for di in range(n_dates):
        entry_d = all_dates[di]
        dec_ts = f"{entry_d}T21:00:00+00:00"
        avail_ts = f"{entry_d}T20:00:00+00:00"
        regime = "RISK_ON" if (di // 45) % 2 == 0 else "HIGH_VOLATILITY"
        for si, sym in enumerate(symbols):
            # Latent causal features driving TP vs SL probabilities in synthetic world
            mom = rng.gauss(0.0, 1.0)
            vol = max(0.2, rng.gauss(1.0, 0.35))
            score_z = 0.8 * mom - 0.5 * (vol - 1.0) + rng.gauss(0.0, 0.5)
            entry_px = 100.0
            tp_px = 106.0
            sl_px = 95.5
            # Drift responds monotonically to mom so Grouped Cox has learnable signal
            drift = 0.0045 * mom - 0.002 * (1.0 if regime == "HIGH_VOLATILITY" else 0.0)
            sigma = 0.016 * vol

            prior_closes = [100.0 + rng.gauss(0.0, 0.5) for _ in range(55)]
            fwd_bars: List[Dict[str, Any]] = []
            px = entry_px
            # Randomly truncate last ~12% to create real right-censoring (NOT Timeout!)
            win_len = 24 if rng.random() > 0.12 else rng.randint(4, 14)
            for step in range(1, win_len + 1):
                bd = all_dates[di + step]
                if step == 3 and rng.random() < inject_tie_prob:
                    # Explicit same-bar TP+SL ambiguous tie bar
                    fwd_bars.append(
                        {"bar_date": bd, "open": 100.0, "high": 107.2, "low": 94.8, "close": 100.4}
                    )
                    px = 100.4
                    continue
                ret = drift + rng.gauss(0.0, sigma)
                o = px * (1.0 + rng.gauss(0.0, 0.002))
                c = max(10.0, px * (1.0 + ret))
                h = max(o, c) * (1.0 + abs(rng.gauss(0.0, sigma * 0.6)))
                l = max(5.0, min(o, c) * (1.0 - abs(rng.gauss(0.0, sigma * 0.6))))
                fwd_bars.append({"bar_date": bd, "open": o, "high": h, "low": l, "close": c})
                px = c

            entries.append(
                {
                    "obs_id": f"{entry_d}:{sym}",
                    "symbol": sym,
                    "security_id": f"SEC_{si}",
                    "entry_date": entry_d,
                    "decision_time": dec_ts,
                    "published_at": f"{entry_d}T19:45:00+00:00",
                    "available_at": avail_ts,
                    "retrieved_at": f"{entry_d}T20:05:00+00:00",
                    "revision_no": 1,
                    "group_key": regime,
                    "regime": regime,
                    "features": {
                        "mom_z": round(mom, 6),
                        "vol_z": round(vol, 6),
                        "score_z": round(score_z, 6),
                    },
                    "entry_price": entry_px,
                    "tp_price": tp_px,
                    "sl_price": sl_px,
                    "prior_closes": prior_closes,
                    "forward_bars": fwd_bars,
                    "has_explicit_timeout_rule": True,
                    "explicit_timeout_bars": 20,
                }
            )
    return entries


class TestSurvivalPredictionEngine(unittest.TestCase):
    def test_01_timeout_vs_right_censored_strict_separation(self) -> None:
        bars_10 = [
            {"bar_date": f"2024-01-{10 + i:02d}", "open": 100, "high": 101, "low": 99, "close": 100}
            for i in range(10)
        ]
        # No explicit timeout rule -> end of observation window MUST be CENSORED (0), never TIMEOUT (3)
        obs_c = label_forward_path(
            obs_id="t1", symbol="AAA", security_id="S1",
            entry_date="2024-01-09", decision_time="2024-01-09T21:00:00+00:00",
            available_at="2024-01-09T20:00:00+00:00", revision_no=1,
            group_key="RISK_ON", regime="RISK_ON", features={"x": 0.1},
            entry_price=100.0, tp_price=110.0, sl_price=95.0,
            prior_closes=[100.0] * 60, forward_bars=bars_10,
            has_explicit_timeout_rule=False,
        )
        self.assertEqual(obs_c.event_code, int(SurvivalEvent.CENSORED))
        self.assertFalse(obs_c.timeout_rule_applied)

        # Explicit timeout rule at 10 bars -> TIMEOUT (3)
        obs_to = label_forward_path(
            obs_id="t2", symbol="AAA", security_id="S1",
            entry_date="2024-01-09", decision_time="2024-01-09T21:00:00+00:00",
            available_at="2024-01-09T20:00:00+00:00", revision_no=1,
            group_key="RISK_ON", regime="RISK_ON", features={"x": 0.1},
            entry_price=100.0, tp_price=110.0, sl_price=95.0,
            prior_closes=[100.0] * 60, forward_bars=bars_10,
            has_explicit_timeout_rule=True, explicit_timeout_bars=10,
        )
        self.assertEqual(obs_to.event_code, int(SurvivalEvent.TIMEOUT))
        self.assertTrue(obs_to.timeout_rule_applied)

        # Window ends at 10 bars BEFORE explicit timeout at 20 -> CENSORED (0)
        obs_early_end = label_forward_path(
            obs_id="t3", symbol="AAA", security_id="S1",
            entry_date="2024-01-09", decision_time="2024-01-09T21:00:00+00:00",
            available_at="2024-01-09T20:00:00+00:00", revision_no=1,
            group_key="RISK_ON", regime="RISK_ON", features={"x": 0.1},
            entry_price=100.0, tp_price=110.0, sl_price=95.0,
            prior_closes=[100.0] * 60, forward_bars=bars_10,
            has_explicit_timeout_rule=True, explicit_timeout_bars=20,
        )
        self.assertEqual(obs_early_end.event_code, int(SurvivalEvent.CENSORED))
        self.assertFalse(obs_early_end.timeout_rule_applied)

    def test_02_adverse_delisting_is_loss_event_not_censoring(self) -> None:
        bars = [
            {"bar_date": "2024-02-01", "open": 100.0, "high": 101.0, "low": 98.0, "close": 99.0},
            {"bar_date": "2024-02-02", "open": 98.0, "high": 98.5, "low": 96.5, "close": 97.0},
        ]
        obs = label_forward_path(
            obs_id="d1", symbol="BUST", security_id="SB",
            entry_date="2024-01-31", decision_time="2024-01-31T21:00:00+00:00",
            available_at="2024-01-31T20:00:00+00:00", revision_no=1,
            group_key="RISK_OFF", regime="RISK_OFF", features={"x": -1.0},
            entry_price=100.0, tp_price=115.0, sl_price=90.0,
            prior_closes=[100.0] * 50, forward_bars=bars,
            delisting_date="2024-02-02", delisting_reason="BANKRUPTCY",
            final_settlement_px=0.10,
        )
        self.assertEqual(obs.event_code, int(SurvivalEvent.SL))
        self.assertTrue(obs.delist_flag)
        self.assertTrue(obs.gap_through_sl)
        self.assertEqual(obs.realized_exit_price, 0.10)

    def test_03_ambiguous_intrabar_tie_three_policies(self) -> None:
        bars = [{"bar_date": "2024-03-01", "open": 100.0, "high": 108.0, "low": 93.0, "close": 101.0}]
        common = dict(
            obs_id="tie1", symbol="TIE", security_id="ST",
            entry_date="2024-02-29", decision_time="2024-02-29T21:00:00+00:00",
            available_at="2024-02-29T20:00:00+00:00", revision_no=1,
            group_key="NEUTRAL", regime="NEUTRAL", features={"x": 0.0},
            entry_price=100.0, tp_price=106.0, sl_price=95.0,
            prior_closes=[100.0] * 50, forward_bars=bars,
        )
        o_cons = label_forward_path(**common, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST)
        o_opt = label_forward_path(**common, tie_policy=TiePolicy.OPTIMISTIC_TP_FIRST)
        o_exc = label_forward_path(**common, tie_policy=TiePolicy.EXCLUDE_AMBIGUOUS)

        for o in (o_cons, o_opt, o_exc):
            self.assertEqual(o.tie_status, "AMBIGUOUS_INTRABAR_TIE")
        self.assertEqual(o_cons.event_code, int(SurvivalEvent.SL))
        self.assertFalse(o_cons.is_excluded_for_tie)
        self.assertEqual(o_opt.event_code, int(SurvivalEvent.TP))
        self.assertFalse(o_opt.is_excluded_for_tie)
        self.assertEqual(o_exc.event_code, int(SurvivalEvent.CENSORED))
        self.assertTrue(o_exc.is_excluded_for_tie)

    def test_04_trend_breakdown_event_d_sensitivity(self) -> None:
        raw = _build_synthetic_raw_entries(n_dates=15, n_symbols=3, seed=77)
        res = run_trend_breakdown_sensitivity(
            raw,
            [
                TrendBreakdownConfig(rule=TrendBreakdownRule.NONE),
                TrendBreakdownConfig(rule=TrendBreakdownRule.CLOSE_BELOW_SMA50),
                TrendBreakdownConfig(rule=TrendBreakdownRule.CLOSE_BELOW_SMA20_2D),
                TrendBreakdownConfig(rule=TrendBreakdownRule.DRAWDOWN_FROM_ENTRY_PCT, drawdown_pct=0.03),
            ],
        )
        self.assertEqual(res["NONE"]["event_counts"]["TREND_BREAKDOWN"], 0)
        for k, v in res.items():
            self.assertEqual(v["approval_status"], "RESEARCH_HYPOTHESIS_UNFROZEN")
            self.assertAlmostEqual(sum(v["event_rates"].values()), 1.0, places=5)

    def test_05_aalen_johansen_exact_conservation_and_hand_values(self) -> None:
        # Hand example: n=4
        # t=1: 1 TP (d1=1, n=4) -> F_TP=0.25, S=0.75
        # t=2: 1 censored (n -> 2)
        # t=3: 1 SL (d2=1, n=2) -> F_SL=0.75*0.5=0.375, S=0.375
        # t=4: 1 TP (d1=1, n=1) -> F_TP=0.25 + 0.375 = 0.625, S=0.0
        durs = [1, 2, 3, 4]
        evts = [1, 0, 2, 1]
        aj = fit_aalen_johansen(durs, evts)
        self.assertAlmostEqual(aj.cif_at(1, 1), 0.25, places=12)
        self.assertAlmostEqual(aj.survival_at(1), 0.75, places=12)
        self.assertAlmostEqual(aj.cif_at(2, 3), 0.375, places=12)
        self.assertAlmostEqual(aj.survival_at(3), 0.375, places=12)
        self.assertAlmostEqual(aj.cif_at(1, 4), 0.625, places=12)
        self.assertAlmostEqual(aj.survival_at(4), 0.0, places=12)

        for tau in (1, 2, 3, 4, 5, 10):
            s_t = aj.survival_at(tau)
            f_sum = sum(aj.cif_at(k, tau) for k in (1, 2, 3, 4))
            self.assertAlmostEqual(s_t + f_sum, 1.0, places=12)
            # Integral conservation: RMST(tau) + sum(RMTL_k(tau)) == tau
            area_sum = aj.rmst(tau) + sum(aj.rmtl(k, tau) for k in (1, 2, 3, 4))
            self.assertAlmostEqual(area_sum, float(tau), places=12)

    def test_06_jackknife_matches_brute_force_and_blocks_oos_leakage(self) -> None:
        durs = [1, 2, 2, 3, 4, 5, 5, 7, 8, 10, 12, 15]
        evts = [1, 2, 0, 1, 3, 2, 1, 0, 1, 2, 0, 1]
        hzs = (1, 3, 5, 10)
        res = compute_jackknife_pseudo_observations(durs, evts, horizons=hzs, split_role="IS_TRAIN")

        # Verify against brute-force naive leave-one-out
        n = len(durs)
        full = fit_aalen_johansen(durs, evts)
        for i in range(n):
            loo_d = durs[:i] + durs[i + 1 :]
            loo_e = evts[:i] + evts[i + 1 :]
            loo = fit_aalen_johansen(loo_d, loo_e)
            for h in hzs:
                exp_rmst = n * full.rmst(h) - (n - 1) * loo.rmst(h)
                self.assertAlmostEqual(res["rmst_pseudo_obs"][h][i], exp_rmst, places=10)
                for k in (1, 2, 3, 4):
                    exp_cif = n * full.cif_at(k, h) - (n - 1) * loo.cif_at(k, h)
                    self.assertAlmostEqual(res["cif_pseudo_obs"][h][k][i], exp_cif, places=10)

        # Strict leakage guard: MUST fail on OOS/VAL/TEST/MIXED
        for bad_role in ("OOS", "VAL", "TEST", "MIXED", ""):
            with self.assertRaises(ValueError):
                compute_jackknife_pseudo_observations(durs, evts, horizons=hzs, split_role=bad_role)
            with self.assertRaises(ValueError):
                fit_censoring_km(durs, evts, split_role=bad_role)

    def test_07_grouped_cox_convergence_shrinkage_and_simplex(self) -> None:
        raw = _build_synthetic_raw_entries(n_dates=60, n_symbols=3, seed=123, inject_tie_prob=0.0)
        obs = [
            label_forward_path(**r, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST, trend_cfg=TrendBreakdownConfig(rule=TrendBreakdownRule.CLOSE_BELOW_SMA50))
            for r in raw
        ]
        m_low_l2 = CompetingRisksGroupedCox(l2_penalty=0.5).fit(obs, split_role="IS_TRAIN")
        m_high_l2 = CompetingRisksGroupedCox(l2_penalty=50.0).fit(obs, split_role="IS_TRAIN")

        for k, sub in m_low_l2.models.items():
            self.assertTrue(sub.converged, f"Cox sub-model {k} failed to converge")
            self.assertTrue(all(math.isfinite(b) for b in sub.beta))

        # Stronger L2 penalty must strictly shrink coefficient norm
        norm_low = sum(b * b for v in m_low_l2.get_learned_parameters().values() for b in v)
        norm_high = sum(b * b for v in m_high_l2.get_learned_parameters().values() for b in v)
        self.assertGreater(norm_low, norm_high)

        # Non-IS_TRAIN role MUST fail closed
        with self.assertRaises(ValueError):
            CompetingRisksGroupedCox().fit(obs, split_role="OOS")

        # Multi-horizon simplex, monotonicity & RMST integral check
        preds = m_low_l2.predict_multi_horizon(
            {"mom_z": 1.8, "vol_z": 0.9, "score_z": 1.4},
            group_key="RISK_ON",
            horizons=DEFAULT_HORIZONS,
        )
        prev_cifs = {"p_tp": 0.0, "p_sl": 0.0, "p_timeout": 0.0, "p_trend_breakdown": 0.0}
        prev_s = 1.0
        for h in DEFAULT_HORIZONS:
            ph = preds[h]
            tot = ph["p_tp"] + ph["p_sl"] + ph["p_timeout"] + ph["p_trend_breakdown"] + ph["p_survival"]
            self.assertAlmostEqual(tot, 1.0, places=11)
            area_tot = (
                ph["rmst_days"] + ph["rmtl_tp_days"] + ph["rmtl_sl_days"]
                + ph["rmtl_timeout_days"] + ph["rmtl_trend_breakdown_days"]
            )
            self.assertAlmostEqual(area_tot, float(h), places=11)
            for key in prev_cifs:
                self.assertGreaterEqual(ph[key], prev_cifs[key] - 1e-12)
                prev_cifs[key] = ph[key]
            self.assertLessEqual(ph["p_survival"], prev_s + 1e-12)
            prev_s = ph["p_survival"]

        # Positive momentum synthetic data should raise predicted TP probability vs negative momentum
        p_pos = m_low_l2.predict_multi_horizon({"mom_z": 2.0, "vol_z": 0.8, "score_z": 1.5}, "RISK_ON", (20,))[20]["p_tp"]
        p_neg = m_low_l2.predict_multi_horizon({"mom_z": -2.0, "vol_z": 0.8, "score_z": -1.5}, "RISK_ON", (20,))[20]["p_tp"]
        self.assertGreater(p_pos, p_neg)

    def test_08_walk_forward_full_oos_and_zero_leakage_mutation_invariance(self) -> None:
        raw = _build_synthetic_raw_entries(n_dates=330, n_symbols=3, seed=2026, inject_tie_prob=0.06)
        t_cfg = TrendBreakdownConfig(rule=TrendBreakdownRule.CLOSE_BELOW_SMA50)
        obs_base = [
            label_forward_path(**r, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST, trend_cfg=t_cfg)
            for r in raw
        ]
        runner = SurvivalWalkForwardRunner(
            is_window=189, oos_window=63, horizons=DEFAULT_HORIZONS,
            purge_bars=20, embargo_bars=20, l2_penalty=2.0, bootstrap_n=200, seed=42,
        )
        # Reject purge < max_h or embargo < max_h
        with self.assertRaises(ValueError):
            SurvivalWalkForwardRunner(horizons=(1, 5, 20), purge_bars=5, embargo_bars=20)
        with self.assertRaises(ValueError):
            SurvivalWalkForwardRunner(horizons=(1, 5, 20), purge_bars=20, embargo_bars=5)

        out1 = runner.run(obs_base, data_mode="SYNTHETIC_DEMO", tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST, trend_rule_id=t_cfg.rule.value)
        rep1 = out1["report"]
        self.assertTrue(rep1["all_purged_clean"])
        self.assertTrue(rep1["all_embargo_clean"])
        self.assertFalse(rep1["decision_authority"])
        self.assertFalse(rep1["live_execution_allowed"])
        self.assertEqual(rep1["novartis_v25_parity"], "NOT_VERIFIED")
        self.assertGreaterEqual(rep1["fold_count"], 2)
        self.assertEqual(rep1["purge_bars"], 20)
        self.assertEqual(rep1["embargo_bars"], 20)
        assert_no_decision_output(rep1)

        # ADVERSARIAL LEAKAGE TEST: radically invert ALL OOS labels (entry_date >= fold 1 oos_start)
        # Parameters & OOS predicted probabilities MUST remain BIT-FOR-BIT IDENTICAL!
        first_oos_start = rep1["folds"][0]["oos_start"]
        obs_mutated: List[SurvivalObservation] = []
        for o in obs_base:
            if o.entry_date >= first_oos_start:
                # Flip event code and duration wildly ONLY in OOS window
                flipped_evt = int(SurvivalEvent.SL) if o.event_code == int(SurvivalEvent.TP) else int(SurvivalEvent.TP)
                obs_mutated.append(
                    SurvivalObservation(
                        obs_id=o.obs_id, symbol=o.symbol, security_id=o.security_id,
                        entry_date=o.entry_date, decision_time=o.decision_time,
                        published_at=o.published_at, available_at=o.available_at,
                        retrieved_at=o.retrieved_at, revision_no=o.revision_no,
                        group_key=o.group_key, regime=o.regime, features=dict(o.features),
                        duration_days=1, event_code=flipped_evt,
                        label_end_date=o.label_end_date, tie_status=o.tie_status,
                    )
                )
            else:
                obs_mutated.append(o)

        out2 = runner.run(obs_mutated, data_mode="SYNTHETIC_DEMO", tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST, trend_rule_id=t_cfg.rule.value)
        # Fold 1 IS training set is completely disjoint from >= first_oos_start -> exact equality required!
        self.assertEqual(out1["report"]["folds"][0]["cox_param_sha256"], out2["report"]["folds"][0]["cox_param_sha256"])
        fc1 = [f.to_dict() for f in out1["forecasts_cox"] if f.entry_date >= first_oos_start and f.entry_date <= rep1["folds"][0]["oos_end"]]
        fc2 = [f.to_dict() for f in out2["forecasts_cox"] if f.entry_date >= first_oos_start and f.entry_date <= rep1["folds"][0]["oos_end"]]
        self.assertEqual(fc1, fc2)

        # 3-way tie ambiguity sensitivity test
        tie_bundle = run_tie_ambiguity_sensitivity(
            raw,
            label_fn=lambda **kw: label_forward_path(**kw, trend_cfg=t_cfg),
            runner=runner,
            data_mode="SYNTHETIC_DEMO",
            trend_rule_id=t_cfg.rule.value,
        )
        self.assertEqual(set(tie_bundle.keys()), {"CONSERVATIVE_SL_FIRST", "OPTIMISTIC_TP_FIRST", "EXCLUDE_AMBIGUOUS"})
        self.assertGreater(tie_bundle["EXCLUDE_AMBIGUOUS"]["report"]["excluded_for_tie_count"], 0)
        self.assertEqual(tie_bundle["CONSERVATIVE_SL_FIRST"]["report"]["excluded_for_tie_count"], 0)

    def test_09_shadow_store_isolation_and_decision_ban(self) -> None:
        store = SurvivalShadowStore(":memory:")
        try:
            # Core ARFEZ tables MUST be strictly blocked
            for core_tbl in FORBIDDEN_WRITE_TABLES:
                with self.assertRaises(PermissionError):
                    store.write_guarded_check(core_tbl)

            with self.assertRaises(PermissionError):
                store.write_guarded_check("unknown_table")

            # Decision labels MUST be blocked
            for bad_action in ("BUY", "SELL", "HOLD", "TRIM_25", "EXIT"):
                with self.assertRaises(PermissionError):
                    assert_no_decision_output({"action": bad_action})

            # Shadow tables work cleanly
            self.assertEqual(
                set(store.list_tables()),
                {"survival_eval_runs", "survival_forecasts_shadow", "survival_tie_sensitivity_runs"},
            )
            raw = _build_synthetic_raw_entries(n_dates=260, n_symbols=2, seed=9, inject_tie_prob=0.05)
            obs = [label_forward_path(**r, tie_policy=TiePolicy.CONSERVATIVE_SL_FIRST) for r in raw]
            runner = SurvivalWalkForwardRunner(is_window=189, oos_window=63, horizons=(1, 5, 20), bootstrap_n=50)
            res = runner.run(obs, data_mode="SYNTHETIC_DEMO")
            store.record_eval_run("run-test-1", res["report"])
            n_ins = store.record_forecasts("run-test-1", 1, res["forecasts_cox"][:15])
            store.record_tie_sensitivity(
                sensitivity_id="sens-1", parent_bundle_id="b-1",
                tie_policy="CONSERVATIVE_SL_FIRST",
                ambiguous_tie_count=res["report"]["ambiguous_tie_count"],
                excluded_count=0, run_id="run-test-1",
                summary={"ibs_cox": res["report"]["metrics"]["ibs_cox"]},
            )
            self.assertEqual(store.count_rows("survival_eval_runs"), 1)
            self.assertEqual(store.count_rows("survival_forecasts_shadow"), n_ins)
            self.assertEqual(store.count_rows("survival_tie_sensitivity_runs"), 1)
        finally:
            store.close()

    def test_10_metrics_smoke_and_rank_movement_diag(self) -> None:
        durs = [2, 3, 5, 6, 8, 10, 12, 15, 18, 20]
        evts = [1, 2, 1, 0, 1, 2, 0, 1, 2, 0]
        scores = [0.8, 0.2, 0.7, 0.5, 0.6, 0.3, 0.4, 0.65, 0.1, 0.35]
        g_is = fit_censoring_km(durs, evts, split_role="IS_TRAIN")
        hc = harrell_c_index(durs, evts, scores, target_event=1)
        uc = uno_ipcw_c_index(durs, evts, scores, g_is_curve=g_is, target_event=1, tau=20)
        auc = ipcw_time_dependent_auc(durs, evts, scores, event_code=1, horizon=10, g_is_curve=g_is)
        bs = ipcw_brier_score(durs, evts, scores, event_code=1, horizon=10, g_is_curve=g_is)
        self.assertIsNotNone(hc)
        self.assertIsNotNone(uc["uno_c"])
        self.assertIsNotNone(auc)
        self.assertTrue(0.0 <= bs["brier"] <= 1.0)
        self.assertIsNotNone(integrated_brier_score([5, 10, 20], {5: 0.20, 10: 0.18, 20: 0.22}))

        # Pure monotonic transform produces rank movement == 0.00000 (theoretical demo only)
        rm_mono = compute_rank_movement([1.0, 2.0, 3.0, 4.0], [10.0, 20.0, 30.0, 40.0])
        self.assertEqual(rm_mono["mean_abs_rank_shift"], 0.0)
        self.assertEqual(rm_mono["moved_fraction"], 0.0)
        self.assertEqual(NOVARTIS_V25_PARITY_STATUS, "NOT_VERIFIED")

    def test_11_static_isolation_no_arfez_repo_imports_and_safe_sql(self) -> None:
        # 1. Verify ZERO imports of arfez / sell_engine / risk_math_engines / portfolio_service in survival module
        forbidden_imports = ("arfez", "sell_engine", "risk_math_engines", "portfolio_service", "cycle_service", "buy_scanner")
        for py_file in sorted(PKG_DIR.glob("*.py")):
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        for f in forbidden_imports:
                            self.assertNotIn(f, alias.name, f"Forbidden import {alias.name} in {py_file.name}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    for f in forbidden_imports:
                        self.assertNotIn(f, node.module, f"Forbidden import {node.module} in {py_file.name}")

        # 2. Verify Migration 0006 is strictly additive (no ALTER/DROP/UPDATE/DELETE/INSERT on core tables)
        sql = MIG_0006.read_text(encoding="utf-8")
        # Strip comment lines before checking DDL/DML
        code_sql = "\n".join(line for line in sql.splitlines() if not line.strip().startswith("--"))
        self.assertNotRegex(code_sql, r"\b(ALTER|DROP|TRUNCATE|INSERT|UPDATE|DELETE)\s+TABLE\b|\bDELETE\s+FROM\b|\bUPDATE\s+\w+\s+SET\b", re.IGNORECASE)
        for tbl in FORBIDDEN_WRITE_TABLES:
            self.assertIsNone(re.search(rf"\bREFERENCES\s+{tbl}\b", code_sql, re.IGNORECASE))


if __name__ == "__main__":
    unittest.main()
