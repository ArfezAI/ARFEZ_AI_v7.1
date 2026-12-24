"""ARFEZ AI v7.1 — Isolated Purged Walk-Forward Survival Runner (Stage 3 Research Prototype).

Reuses EXISTING read-only components without modifying them:
  - backend.app.validation.walk_forward.PurgedEmbargoSplitter
  - backend.app.validation.pit_enforcer.verify_slice_pit

Hard Guarantees:
  - label_horizon_bars >= max(horizons) AND embargo_bars >= max(horizons).
  - All Aalen-Johansen baselines, Grouped Cox parameters, censoring G_IS(t), and
    Jackknife RMST pseudo-observations are fitted STRICTLY inside each IS_TRAIN fold.
  - OOS labels/outcomes are NEVER passed to feature extraction, model fitting,
    pseudo-observation calculation, or censoring G(t) estimation.
  - Emits ZERO trading decisions (BUY/SELL/HOLD/TRIM/EXIT forbidden).
  - Supports 3-way AMBIGUOUS_INTRABAR_TIE sensitivity execution cleanly.
"""
from __future__ import annotations

import hashlib
import json
from collections import defaultdict
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.app.survival_prediction_engine.contracts import (
    COMPETING_EVENTS,
    DECISION_AUTHORITY,
    DEFAULT_HORIZONS,
    EVENT_NAMES,
    LIVE_EXECUTION_ALLOWED,
    MODULE_VERSION,
    NOVARTIS_V25_PARITY_STATUS,
    RESEARCH_ONLY,
    HorizonForecast,
    SurvivalEvent,
    SurvivalObservation,
    TiePolicy,
    assert_no_decision_output,
)
from backend.app.survival_prediction_engine.estimators import (
    CompetingRisksGroupedCox,
    compute_jackknife_pseudo_observations,
    fit_aalen_johansen,
    fit_censoring_km,
    predict_aalen_johansen_multi_horizon,
)
from backend.app.survival_prediction_engine.metrics import (
    cif_calibration_summary,
    compare_bootstrap_methods,
    compute_rank_movement,
    date_clustered_brier_delta_ci,
    harrell_c_index,
    integrated_brier_score,
    integrated_brier_score_detailed,
    ipcw_brier_score,
    ipcw_brier_scores_vector,
    ipcw_rmst_time_error,
    ipcw_time_dependent_auc,
    uno_ipcw_c_index,
)
from backend.app.validation.pit_enforcer import verify_slice_pit
from backend.app.validation.walk_forward import PurgedEmbargoSplitter


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _obs_to_splitter_row(obs: SurvivalObservation) -> Dict[str, Any]:
    """Minimal PIT row for PurgedEmbargoSplitter + verify_slice_pit (keeps outcome keys separate)."""
    return {
        "obs_id": obs.obs_id,
        "date": obs.entry_date,
        "asof_date": obs.entry_date,
        "symbol": obs.symbol,
        "security_id": obs.security_id,
        "decision_time": obs.decision_time,
        "published_at": obs.published_at,
        "available_at": obs.available_at,
        "retrieved_at": obs.retrieved_at,
        "revision_no": obs.revision_no,
        "label_end_date": obs.label_end_date,
    }


def _extract_causal_predict_input(obs: SurvivalObservation) -> Tuple[Dict[str, float], str]:
    """Strictly copy ONLY causal scalar features + group_key for OOS predict()."""
    return {str(k): float(v) for k, v in obs.features.items()}, str(obs.group_key)


class SurvivalWalkForwardRunner:
    """Executes PIT-enforced, purged & embargoed competing-risks walk-forward validation."""

    def __init__(
        self,
        *,
        is_window: int = 189,
        oos_window: int = 63,
        horizons: Sequence[int] = DEFAULT_HORIZONS,
        purge_bars: Optional[int] = None,
        embargo_bars: Optional[int] = None,
        l2_penalty: float = 2.0,
        min_group_events: int = 3,
        min_g_ipcw: float = 0.05,
        bootstrap_n: int = 400,
        seed: int = 42,
    ) -> None:
        self.horizons: Tuple[int, ...] = tuple(sorted(int(h) for h in horizons))
        if not self.horizons or any(h <= 0 for h in self.horizons):
            raise ValueError("horizons must contain positive integers")
        max_h = max(self.horizons)
        eff_purge = max_h if purge_bars is None else int(purge_bars)
        eff_embargo = max_h if embargo_bars is None else int(embargo_bars)
        if eff_purge < max_h:
            raise ValueError(f"purge_bars ({eff_purge}) must be >= max(horizons) ({max_h}) to prevent label overlap")
        if eff_embargo < max_h:
            raise ValueError(f"embargo_bars ({eff_embargo}) must be >= max(horizons) ({max_h}) to prevent leakage")

        self.is_window = int(is_window)
        self.oos_window = int(oos_window)
        self.purge_bars = eff_purge
        self.embargo_bars = eff_embargo
        self.l2_penalty = float(l2_penalty)
        self.min_group_events = int(min_group_events)
        self.min_g_ipcw = float(min_g_ipcw)
        self.bootstrap_n = int(bootstrap_n)
        self.seed = int(seed)
        self._splitter = PurgedEmbargoSplitter(
            is_window=self.is_window,
            oos_window=self.oos_window,
            label_horizon_bars=self.purge_bars,
            embargo_bars=self.embargo_bars,
            mode="rolling",
        )

    def run(
        self,
        observations: Sequence[SurvivalObservation],
        *,
        data_mode: str = "SYNTHETIC_DEMO",
        tie_policy: TiePolicy = TiePolicy.CONSERVATIVE_SL_FIRST,
        trend_rule_id: str = "NONE",
        trend_rule_approval: str = "RESEARCH_HYPOTHESIS_UNFROZEN",
    ) -> Dict[str, Any]:
        if not observations:
            raise ValueError("observations must not be empty")

        ambiguous_total = sum(1 for o in observations if o.tie_status == "AMBIGUOUS_INTRABAR_TIE")
        excluded_for_data_obs = [o for o in observations if o.is_excluded_for_data]
        excluded_for_data_count = len(excluded_for_data_obs)
        excluded_for_data_breakdown: Dict[str, int] = defaultdict(int)
        for xo in excluded_for_data_obs:
            excluded_for_data_breakdown[str(xo.data_status)] += 1
        remaining_after_data = [o for o in observations if not o.is_excluded_for_data]
        if tie_policy == TiePolicy.EXCLUDE_AMBIGUOUS:
            active_obs = [o for o in remaining_after_data if not o.is_excluded_for_tie]
        else:
            active_obs = list(remaining_after_data)
        excluded_count = len(remaining_after_data) - len(active_obs)

        obs_map = {o.obs_id: o for o in active_obs}
        if len(obs_map) != len(active_obs):
            raise ValueError("Duplicate obs_id detected in survival observations")

        # Full observed trading calendar across ALL input observations (preserves excluded-date gaps!)
        input_trading_calendar = sorted({o.entry_date for o in observations})

        # Count tie distribution across raw splitter boundary only as metadata (F-09)
        tie_ids = {o.obs_id for o in remaining_after_data if o.is_excluded_for_tie}

        splitter_rows = [_obs_to_splitter_row(o) for o in active_obs]
        folds = self._splitter.split(splitter_rows)

        fold_reports: List[Dict[str, Any]] = []
        oos_forecasts_cox: List[HorizonForecast] = []
        oos_forecasts_aj: List[HorizonForecast] = []

        # Aggregate OOS predictions & labels strictly per (fold, obs) for honest evaluation
        # IPCW weights use the EXACT fold's IS-only G_IS(t-) estimator!
        oos_eval_entries: List[Dict[str, Any]] = []
        all_purged_clean = True
        all_embargo_clean = True

        # Per-fold evaluation collectors for pooled IPCW scoring
        pooled_by_h_cox: Dict[int, Dict[int, List[float]]] = {
            h: {int(e): [] for e in COMPETING_EVENTS} for h in self.horizons
        }
        pooled_by_h_aj: Dict[int, Dict[int, List[float]]] = {
            h: {int(e): [] for e in COMPETING_EVENTS} for h in self.horizons
        }
        pooled_rmst_cox: Dict[int, List[float]] = {h: [] for h in self.horizons}
        pooled_rmst_aj: Dict[int, List[float]] = {h: [] for h in self.horizons}
        pooled_durs: List[int] = []
        pooled_evts: List[int] = []
        pooled_dates: List[str] = []
        pooled_regimes: List[str] = []
        pooled_brier_cox: Dict[int, Dict[int, Tuple[List[float], List[float]]]] = {
            h: {int(e): ([], []) for e in COMPETING_EVENTS} for h in self.horizons
        }
        pooled_brier_aj: Dict[int, Dict[int, Tuple[List[float], List[float]]]] = {
            h: {int(e): ([], []) for e in COMPETING_EVENTS} for h in self.horizons
        }
        pooled_trunc_g = 0

        for f in folds:
            if not f["overlap_free"]:
                all_purged_clean = False
            if not f["embargo_free"]:
                all_embargo_clean = False

            oos_cut_dt = datetime.fromisoformat(f"{f['oos_start']}T00:00:00+00:00")
            verify_slice_pit(f["train_rows"], cutoff_decision_time=oos_cut_dt, stage="FIT")
            verify_slice_pit(f["test_rows"], cutoff_decision_time=None, stage="PREDICT", require_decision_time=True)

            train_obs = [obs_map[r["obs_id"]] for r in f["train_rows"]]
            test_obs = [obs_map[r["obs_id"]] for r in f["test_rows"]]
            if not train_obs or not test_obs:
                continue

            train_durs = [o.duration_days for o in train_obs]
            train_evts = [o.event_code for o in train_obs]

            # === STRICTLY IS_TRAIN FITS (ZERO OOS ACCESS) ===
            aj_is = fit_aalen_johansen(train_durs, train_evts)
            g_is = fit_censoring_km(train_durs, train_evts, split_role="IS_TRAIN")
            jk_is = compute_jackknife_pseudo_observations(
                train_durs, train_evts, horizons=self.horizons, split_role="IS_TRAIN"
            )
            cox_model = CompetingRisksGroupedCox(
                l2_penalty=self.l2_penalty,
                min_group_events=self.min_group_events,
            ).fit(train_obs, split_role="IS_TRAIN")

            aj_pred_map = predict_aalen_johansen_multi_horizon(aj_is, horizons=self.horizons)

            # === OOS PREDICT (CAUSAL FEATURES + GROUP_KEY ONLY!) ===
            fold_cox_brier_tp_max: List[float] = []
            fold_aj_brier_tp_max: List[float] = []
            fold_w_tp_max: List[float] = []
            fold_dates: List[str] = []
            fold_durs: List[int] = []
            fold_evts: List[int] = []
            fold_p_tp_max: List[float] = []

            for obs in test_obs:
                x_causal, g_key = _extract_causal_predict_input(obs)
                cox_pred_map = cox_model.predict_multi_horizon(x_causal, g_key, horizons=self.horizons)

                # Store outputs in immutable HorizonForecast objects (zero trading decisions)
                for h in self.horizons:
                    cp = cox_pred_map[h]
                    ap = aj_pred_map[h]
                    oos_forecasts_cox.append(
                        HorizonForecast(
                            obs_id=obs.obs_id,
                            symbol=obs.symbol,
                            entry_date=obs.entry_date,
                            horizon_days=h,
                            p_tp=cp["p_tp"],
                            p_sl=cp["p_sl"],
                            p_timeout=cp["p_timeout"],
                            p_trend_breakdown=cp["p_trend_breakdown"],
                            p_survival=cp["p_survival"],
                            rmst_days=cp["rmst_days"],
                            rmtl_tp_days=cp["rmtl_tp_days"],
                            rmtl_sl_days=cp["rmtl_sl_days"],
                            rmtl_timeout_days=cp["rmtl_timeout_days"],
                            rmtl_trend_breakdown_days=cp["rmtl_trend_breakdown_days"],
                            model_id="GROUPED_COX_L2",
                            group_key=g_key,
                            tie_policy=tie_policy.value,
                        )
                    )
                    oos_forecasts_aj.append(
                        HorizonForecast(
                            obs_id=obs.obs_id,
                            symbol=obs.symbol,
                            entry_date=obs.entry_date,
                            horizon_days=h,
                            p_tp=ap["p_tp"],
                            p_sl=ap["p_sl"],
                            p_timeout=ap["p_timeout"],
                            p_trend_breakdown=ap["p_trend_breakdown"],
                            p_survival=ap["p_survival"],
                            rmst_days=ap["rmst_days"],
                            rmtl_tp_days=ap["rmtl_tp_days"],
                            rmtl_sl_days=ap["rmtl_sl_days"],
                            rmtl_timeout_days=ap["rmtl_timeout_days"],
                            rmtl_trend_breakdown_days=ap["rmtl_trend_breakdown_days"],
                            model_id="AALEN_JOHANSEN_BASE",
                            group_key=g_key,
                            tie_policy=tie_policy.value,
                        )
                    )

                    for e in COMPETING_EVENTS:
                        ei = int(e)
                        key = f"p_{EVENT_NAMES[ei].lower()}"
                        pooled_by_h_cox[h][ei].append(cp[key])
                        pooled_by_h_aj[h][ei].append(ap[key])
                    pooled_rmst_cox[h].append(cp["rmst_days"])
                    pooled_rmst_aj[h].append(ap["rmst_days"])

                # Per-fold IPCW Brier contributions computed strictly with THIS fold's G_IS(t-)
                for h in self.horizons:
                    cp = cox_pred_map[h]
                    ap = aj_pred_map[h]
                    for e in COMPETING_EVENTS:
                        ei = int(e)
                        key = f"p_{EVENT_NAMES[ei].lower()}"
                        cc, ww, tr_c = ipcw_brier_scores_vector(
                            [obs.duration_days], [obs.event_code], [cp[key]],
                            event_code=ei, horizon=h, g_is_curve=g_is, min_g=self.min_g_ipcw,
                        )
                        ca, _, _ = ipcw_brier_scores_vector(
                            [obs.duration_days], [obs.event_code], [ap[key]],
                            event_code=ei, horizon=h, g_is_curve=g_is, min_g=self.min_g_ipcw,
                        )
                        pooled_brier_cox[h][ei][0].extend(cc)
                        pooled_brier_cox[h][ei][1].extend(ww)
                        pooled_brier_aj[h][ei][0].extend(ca)
                        pooled_brier_aj[h][ei][1].extend(ww)
                        pooled_trunc_g += tr_c

                max_h = max(self.horizons)
                fold_durs.append(obs.duration_days)
                fold_evts.append(obs.event_code)
                fold_p_tp_max.append(cox_pred_map[max_h]["p_tp"])
                cc_m, ww_m, _ = ipcw_brier_scores_vector(
                    [obs.duration_days], [obs.event_code], [cox_pred_map[max_h]["p_tp"]],
                    event_code=int(SurvivalEvent.TP), horizon=max_h, g_is_curve=g_is, min_g=self.min_g_ipcw,
                )
                ca_m, _, _ = ipcw_brier_scores_vector(
                    [obs.duration_days], [obs.event_code], [aj_pred_map[max_h]["p_tp"]],
                    event_code=int(SurvivalEvent.TP), horizon=max_h, g_is_curve=g_is, min_g=self.min_g_ipcw,
                )
                fold_cox_brier_tp_max.extend(cc_m)
                fold_aj_brier_tp_max.extend(ca_m)
                fold_w_tp_max.extend(ww_m)

                fold_dates.append(obs.entry_date)
                pooled_durs.append(obs.duration_days)
                pooled_evts.append(obs.event_code)
                pooled_dates.append(obs.entry_date)
                pooled_regimes.append(obs.regime)
                oos_eval_entries.append({"obs_id": obs.obs_id, "fold": f["fold"], "g_is": g_is})

            fn_oos = len(fold_w_tp_max)
            fw = sum(fold_w_tp_max)
            fold_bs_cox_hajek = (sum(fold_cox_brier_tp_max) / fw) if fw > 0 else None
            fold_bs_aj_hajek = (sum(fold_aj_brier_tp_max) / fw) if fw > 0 else None
            fold_bs_cox_graf = (sum(fold_cox_brier_tp_max) / float(fn_oos)) if fn_oos > 0 else None
            fold_bs_aj_graf = (sum(fold_aj_brier_tp_max) / float(fn_oos)) if fn_oos > 0 else None
            fold_cal = [d for d in input_trading_calendar if f["oos_start"] <= d <= f["oos_end"]]
            fold_boot = compare_bootstrap_methods(
                fold_dates,
                fold_cox_brier_tp_max,
                fold_aj_brier_tp_max,
                fold_w_tp_max,
                block_lengths=(10, 20),
                n_boot=self.bootstrap_n,
                seed=self.seed + int(f["fold"]) * 37,
                block_mode="CIRCULAR",
                trading_calendar=fold_cal,
            )
            fold_reports.append(
                {
                    "fold": f["fold"],
                    "is_start": f["is_start"],
                    "is_end": f["is_end"],
                    "oos_start": f["oos_start"],
                    "oos_end": f["oos_end"],
                    "train_count": len(train_obs),
                    "oos_count": len(test_obs),
                    "purged_count": f["purged_count"],
                    "embargo_removed_count": f["embargo_removed_count"],
                    "overlap_free": f["overlap_free"],
                    "embargo_free": f["embargo_free"],
                    "jackknife_assumption_warning": jk_is["assumption_warning"],
                    "jackknife_censor_rate_is": jk_is["censor_rate"],
                    "cox_param_sha256": cox_model.parameter_sha256(),
                    "cox_learned_parameters": cox_model.get_learned_parameters(),
                    "cox_converged": {EVENT_NAMES[k]: m.converged for k, m in cox_model.models.items()},
                    "fold_tp_max_h_ipcw_brier_cox": round(fold_bs_cox_hajek, 6) if fold_bs_cox_hajek is not None else None,
                    "fold_tp_max_h_ipcw_brier_cox_hajek": round(fold_bs_cox_hajek, 6) if fold_bs_cox_hajek is not None else None,
                    "fold_tp_max_h_ipcw_brier_cox_graf": round(fold_bs_cox_graf, 6) if fold_bs_cox_graf is not None else None,
                    "fold_tp_max_h_ipcw_brier_aj": round(fold_bs_aj_hajek, 6) if fold_bs_aj_hajek is not None else None,
                    "fold_tp_max_h_ipcw_brier_aj_hajek": round(fold_bs_aj_hajek, 6) if fold_bs_aj_hajek is not None else None,
                    "fold_tp_max_h_ipcw_brier_aj_graf": round(fold_bs_aj_graf, 6) if fold_bs_aj_graf is not None else None,
                    "fold_tp_max_h_weight_sum_over_n": round(fw / float(fn_oos), 6) if fn_oos > 0 else None,
                    "fold_tp_max_h_bootstrap": fold_boot,
                    "fold_tp_max_h_harrell_c_ref": harrell_c_index(
                        fold_durs, fold_evts, fold_p_tp_max, target_event=int(SurvivalEvent.TP)
                    ),
                    "fold_tp_max_h_uno_c": uno_ipcw_c_index(
                        fold_durs, fold_evts, fold_p_tp_max,
                        g_is_curve=g_is, target_event=int(SurvivalEvent.TP),
                        tau=max(self.horizons), min_g=self.min_g_ipcw,
                    ),
                }
            )

        # Pooled OOS metrics (using each fold's strictly IS-fitted G_IS for IPCW Brier!)
        # For td-AUC / Uno-C / RMST error across pooled OOS, fit a conservative summary G_ref strictly on
        # fold-1..last IS-only or evaluate per-fold averages to avoid ANY OOS G estimation!
        # Here we compute pooled Brier directly from per-fold IS-only contributions, and report fold-mean Uno-C
        # plus calibration and IBS honestly.
        brier_cox_by_evt_h: Dict[str, Dict[int, Optional[float]]] = {}
        brier_aj_by_evt_h: Dict[str, Dict[int, Optional[float]]] = {}
        brier_cox_graf_by_evt_h: Dict[str, Dict[int, Optional[float]]] = {}
        brier_aj_graf_by_evt_h: Dict[str, Dict[int, Optional[float]]] = {}
        weight_sum_over_n_by_evt_h: Dict[str, Dict[int, Optional[float]]] = {}
        ibs_cox: Dict[str, Optional[float]] = {}
        ibs_aj: Dict[str, Optional[float]] = {}
        ibs_cox_graf: Dict[str, Optional[float]] = {}
        ibs_aj_graf: Dict[str, Optional[float]] = {}
        ibs_cox_detailed: Dict[str, Dict[str, Any]] = {}
        ibs_aj_detailed: Dict[str, Dict[str, Any]] = {}
        ibs_cox_graf_detailed: Dict[str, Dict[str, Any]] = {}
        ibs_aj_graf_detailed: Dict[str, Dict[str, Any]] = {}
        cal_cox: Dict[str, Dict[int, Dict[str, Any]]] = {}
        lift_delta_ci: Dict[str, Dict[int, Dict[str, Any]]] = {}
        mbb_by_evt_h: Dict[str, Dict[int, Dict[str, Any]]] = {}

        for e in COMPETING_EVENTS:
            ei = int(e)
            ename = EVENT_NAMES[ei]
            brier_cox_by_evt_h[ename] = {}
            brier_aj_by_evt_h[ename] = {}
            brier_cox_graf_by_evt_h[ename] = {}
            brier_aj_graf_by_evt_h[ename] = {}
            weight_sum_over_n_by_evt_h[ename] = {}
            cal_cox[ename] = {}
            lift_delta_ci[ename] = {}
            mbb_by_evt_h[ename] = {}
            for h in self.horizons:
                cc, ww = pooled_brier_cox[h][ei]
                ca, _ = pooled_brier_aj[h][ei]
                ws = sum(ww)
                n_obs_h = len(ww)
                bs_c = (sum(cc) / ws) if ws > 0 else None
                bs_a = (sum(ca) / ws) if ws > 0 else None
                bs_c_g = (sum(cc) / float(n_obs_h)) if n_obs_h > 0 else None
                bs_a_g = (sum(ca) / float(n_obs_h)) if n_obs_h > 0 else None
                brier_cox_by_evt_h[ename][h] = round(bs_c, 6) if bs_c is not None else None
                brier_aj_by_evt_h[ename][h] = round(bs_a, 6) if bs_a is not None else None
                brier_cox_graf_by_evt_h[ename][h] = round(bs_c_g, 6) if bs_c_g is not None else None
                brier_aj_graf_by_evt_h[ename][h] = round(bs_a_g, 6) if bs_a_g is not None else None
                weight_sum_over_n_by_evt_h[ename][h] = round(ws / float(n_obs_h), 6) if n_obs_h > 0 else None
                cal_cox[ename][h] = cif_calibration_summary(
                    pooled_durs, pooled_evts, pooled_by_h_cox[h][ei],
                    event_code=ei, horizon=h,
                )
                b_cmp = compare_bootstrap_methods(
                    pooled_dates, cc, ca, ww,
                    block_lengths=(10, 20, 40),
                    n_boot=self.bootstrap_n,
                    seed=self.seed + ei * 101 + h,
                    block_mode="CIRCULAR",
                    trading_calendar=input_trading_calendar,
                )
                lift_delta_ci[ename][h] = {
                    **b_cmp["iid_date_bootstrap"],
                    "circular_block_bootstrap": b_cmp["moving_block_bootstrap"],
                    "pooling_warning": "POOLED_ROLLING_FOLDS_SHARE_IS_DATA_NOT_STATIONARY",
                }
                mbb_by_evt_h[ename][h] = b_cmp
            d_c = integrated_brier_score_detailed(self.horizons, brier_cox_by_evt_h[ename])
            d_a = integrated_brier_score_detailed(self.horizons, brier_aj_by_evt_h[ename])
            dg_c = integrated_brier_score_detailed(self.horizons, brier_cox_graf_by_evt_h[ename])
            dg_a = integrated_brier_score_detailed(self.horizons, brier_aj_graf_by_evt_h[ename])
            ibs_cox_detailed[ename] = d_c
            ibs_aj_detailed[ename] = d_a
            ibs_cox_graf_detailed[ename] = dg_c
            ibs_aj_graf_detailed[ename] = dg_a
            ibs_cox[ename] = d_c["ibs"]
            ibs_aj[ename] = d_a["ibs"]
            ibs_cox_graf[ename] = dg_c["ibs"]
            ibs_aj_graf[ename] = dg_a["ibs"]

        # Fold-mean Uno-C & Harrell-C (zero OOS G fitting!)
        uno_vals = [fr["fold_tp_max_h_uno_c"]["uno_c"] for fr in fold_reports if fr["fold_tp_max_h_uno_c"]["uno_c"] is not None]
        har_vals = [fr["fold_tp_max_h_harrell_c_ref"] for fr in fold_reports if fr["fold_tp_max_h_harrell_c_ref"] is not None]

        # Regime breakdown at max horizon for TP
        max_h = max(self.horizons)
        regime_breakdown: Dict[str, Dict[str, Any]] = {}
        reg_idx: Dict[str, List[int]] = defaultdict(list)
        for i, reg in enumerate(pooled_regimes):
            reg_idx[reg].append(i)
        tp_i = int(SurvivalEvent.TP)
        for reg, idxs in sorted(reg_idx.items()):
            cc_r = [pooled_brier_cox[max_h][tp_i][0][i] for i in idxs]
            ca_r = [pooled_brier_aj[max_h][tp_i][0][i] for i in idxs]
            ww_r = [pooled_brier_cox[max_h][tp_i][1][i] for i in idxs]
            wr = sum(ww_r)
            nr = len(idxs)
            regime_breakdown[reg] = {
                "n_obs": nr,
                "cox_ipcw_brier_tp_max_h": round(sum(cc_r) / wr, 6) if wr > 0 else None,
                "cox_ipcw_brier_graf_tp_max_h": round(sum(cc_r) / float(nr), 6) if nr > 0 else None,
                "aj_ipcw_brier_tp_max_h": round(sum(ca_r) / wr, 6) if wr > 0 else None,
                "aj_ipcw_brier_graf_tp_max_h": round(sum(ca_r) / float(nr), 6) if nr > 0 else None,
                "delta_brier": round((sum(cc_r) - sum(ca_r)) / wr, 6) if wr > 0 else None,
                "estimator": "HAJEK_NORMALIZED_IPCW_BRIER",
            }

        mbb_comparison_tp_max_h = {
            **mbb_by_evt_h["TP"][max_h],
            "pooling_warning": "POOLED_ROLLING_FOLDS_SHARE_IS_DATA_NOT_STATIONARY",
        }
        bootstrap_comparison_by_fold = [
            {
                "fold": fr["fold"],
                "oos_start": fr["oos_start"],
                "oos_end": fr["oos_end"],
                "bootstrap": fr["fold_tp_max_h_bootstrap"],
            }
            for fr in fold_reports
        ]

        # Rank-movement diagnostic comparing Cox vs feature-free AJ baseline (all AJ scores tied -> pure diagnostic)
        rank_diag = compute_rank_movement(
            pooled_by_h_cox[max_h][tp_i],
            pooled_by_h_aj[max_h][tp_i],
        )

        # Time-dependent AUC & RMST error per horizon using fold-1..last IS-only average via per-fold metrics
        # Compute simple unbiased per-fold averages for td-AUC(TP) & RMST MAE/RMSE at max_h
        td_auc_tp_by_h: Dict[int, Optional[float]] = {}
        rmst_err_cox_by_h: Dict[int, Dict[str, Optional[float]]] = {}
        for h in self.horizons:
            auc_folds: List[float] = []
            mae_folds: List[float] = []
            rmse_folds: List[float] = []
            offset = 0
            for fr in fold_reports:
                k_cnt = fr["oos_count"]
                slice_d = pooled_durs[offset : offset + k_cnt]
                slice_e = pooled_evts[offset : offset + k_cnt]
                slice_p = pooled_by_h_cox[h][tp_i][offset : offset + k_cnt]
                slice_r = pooled_rmst_cox[h][offset : offset + k_cnt]
                g_fold = oos_eval_entries[offset]["g_is"]
                offset += k_cnt
                av = ipcw_time_dependent_auc(
                    slice_d, slice_e, slice_p,
                    event_code=tp_i, horizon=h, g_is_curve=g_fold, min_g=self.min_g_ipcw,
                )
                if av is not None:
                    auc_folds.append(av)
                re = ipcw_rmst_time_error(
                    slice_d, slice_e, slice_r,
                    horizon=h, g_is_curve=g_fold, min_g=self.min_g_ipcw,
                )
                if re["mae_days"] is not None:
                    mae_folds.append(re["mae_days"])
                if re["rmse_days"] is not None:
                    rmse_folds.append(re["rmse_days"])
            td_auc_tp_by_h[h] = round(sum(auc_folds) / len(auc_folds), 6) if auc_folds else None
            rmst_err_cox_by_h[h] = {
                "mae_days": round(sum(mae_folds) / len(mae_folds), 4) if mae_folds else None,
                "rmse_days": round(sum(rmse_folds) / len(rmse_folds), 4) if rmse_folds else None,
            }

        event_counts = {EVENT_NAMES[k]: 0 for k in range(5)}
        for ev in pooled_evts:
            event_counts[EVENT_NAMES[int(ev)]] += 1

        oos_windows = [(fr["oos_start"], fr["oos_end"]) for fr in fold_reports]
        excluded_for_tie_in_oos_window = sum(
            1
            for o in remaining_after_data
            if o.is_excluded_for_tie and any(s <= o.entry_date <= e for s, e in oos_windows)
        ) if tie_policy == TiePolicy.EXCLUDE_AMBIGUOUS else 0

        report: Dict[str, Any] = {
            "module_version": MODULE_VERSION,
            "research_only": RESEARCH_ONLY,
            "decision_authority": DECISION_AUTHORITY,
            "live_execution_allowed": LIVE_EXECUTION_ALLOWED,
            "novartis_v25_parity": NOVARTIS_V25_PARITY_STATUS,
            "real_market_data_verified": False,
            "postgres_verified": False,
            "data_mode": data_mode,
            "owner_decisions_pending": ["EVENT_D_DEFINITION", "MERGER_CLASSIFICATION_RULES"],
            "tie_policy": tie_policy.value,
            "ambiguous_tie_count": ambiguous_total,
            "excluded_for_data_count": excluded_for_data_count,
            "excluded_for_data_breakdown": dict(sorted(excluded_for_data_breakdown.items())),
            "excluded_for_tie_count": excluded_count,
            "excluded_for_tie_total_in_dataset": len(tie_ids),
            "excluded_for_tie_in_oos_window": excluded_for_tie_in_oos_window,
            "trend_rule_id": trend_rule_id,
            "trend_rule_approval": trend_rule_approval,
            "horizons": list(self.horizons),
            "is_window": self.is_window,
            "oos_window": self.oos_window,
            "purge_bars": self.purge_bars,
            "embargo_bars": self.embargo_bars,
            "all_purged_clean": all_purged_clean,
            "all_embargo_clean": all_embargo_clean,
            "fold_count": len(fold_reports),
            "oos_observation_count": len(pooled_durs),
            "oos_event_counts": event_counts,
            "metrics": {
                "ipcw_brier_estimator_default": "HAJEK_NORMALIZED_IPCW_BRIER",
                "tp_max_h_harrell_c_ref_mean": round(sum(har_vals) / len(har_vals), 6) if har_vals else None,
                "tp_max_h_uno_c_ipcw_mean": round(sum(uno_vals) / len(uno_vals), 6) if uno_vals else None,
                "td_auc_tp_by_horizon": td_auc_tp_by_h,
                "ipcw_brier_cox": brier_cox_by_evt_h,
                "ipcw_brier_cox_hajek": brier_cox_by_evt_h,
                "ipcw_brier_cox_graf": brier_cox_graf_by_evt_h,
                "ipcw_brier_aalen_johansen": brier_aj_by_evt_h,
                "ipcw_brier_aalen_johansen_hajek": brier_aj_by_evt_h,
                "ipcw_brier_aalen_johansen_graf": brier_aj_graf_by_evt_h,
                "ipcw_weight_sum_over_n": weight_sum_over_n_by_evt_h,
                "ibs_cox": ibs_cox,
                "ibs_cox_hajek": ibs_cox,
                "ibs_cox_graf": ibs_cox_graf,
                "ibs_aalen_johansen": ibs_aj,
                "ibs_aalen_johansen_hajek": ibs_aj,
                "ibs_aalen_johansen_graf": ibs_aj_graf,
                "ibs_cox_detailed": ibs_cox_detailed,
                "ibs_aalen_johansen_detailed": ibs_aj_detailed,
                "ibs_cox_graf_detailed": ibs_cox_graf_detailed,
                "ibs_aalen_johansen_graf_detailed": ibs_aj_graf_detailed,
                "cif_calibration_cox": cal_cox,
                "lift_delta_brier_ci_cox_vs_aj": lift_delta_ci,
                "bootstrap_comparison_tp_max_h": mbb_comparison_tp_max_h,
                "bootstrap_comparison_by_fold": bootstrap_comparison_by_fold,
                "rmst_error_cox_by_horizon": rmst_err_cox_by_h,
                "regime_breakdown_tp_max_h": regime_breakdown,
                "rank_movement_cox_vs_aj_diag": rank_diag,
                "ipcw_g_truncation_events": pooled_trunc_g,
            },
            "folds": fold_reports,
            "forecast_count_cox": len(oos_forecasts_cox),
            "forecast_count_aj": len(oos_forecasts_aj),
        }
        assert_no_decision_output(report)
        report["run_sha256"] = _sha256_canonical(report)
        return {
            "report": report,
            "forecasts_cox": oos_forecasts_cox,
            "forecasts_aj": oos_forecasts_aj,
        }


def run_tie_ambiguity_sensitivity(
    raw_entries: Sequence[Dict[str, Any]],
    *,
    label_fn: Any,
    runner: SurvivalWalkForwardRunner,
    data_mode: str = "SYNTHETIC_DEMO",
    trend_rule_id: str = "NONE",
) -> Dict[str, Dict[str, Any]]:
    """Run identical walk-forward pipeline separately across all 3 mandatory tie policies."""
    out: Dict[str, Dict[str, Any]] = {}
    for policy in (
        TiePolicy.CONSERVATIVE_SL_FIRST,
        TiePolicy.OPTIMISTIC_TP_FIRST,
        TiePolicy.EXCLUDE_AMBIGUOUS,
    ):
        obs_list = [label_fn(**entry, tie_policy=policy) for entry in raw_entries]
        out[policy.value] = runner.run(
            obs_list,
            data_mode=data_mode,
            tie_policy=policy,
            trend_rule_id=trend_rule_id,
        )
    return out
