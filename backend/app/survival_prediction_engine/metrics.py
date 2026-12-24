"""ARFEZ AI v7.1 — Survival Metrics Beyond Harrell's C (Stage 3 Research Prototype).

Includes:
  - Harrell's C-index (reference only; explicitly flagged censoring-biased).
  - Uno's C-index (IPCW) using strictly IS-fit censoring survival G_IS(t-).
  - Time-dependent IPCW AUC (td-AUC) per event k & horizon h.
  - Competing-risks IPCW Brier Score & Integrated Brier Score (IBS).
  - CIF Calibration (predicted mean CIF vs empirical OOS Aalen-Johansen CIF + ECE bins).
  - RMST MAE / RMSE (IPCW-weighted horizon-capped time error).
  - Date-clustered bootstrap 95% CI for incremental ΔIPCW-Brier lift vs AJ baseline.
  - Rank movement diagnostic (pure mathematical measure; NOT claiming parity with Novartis.md).
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from datetime import date as _date
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.app.survival_prediction_engine.contracts import SurvivalDataValidationError
from backend.app.survival_prediction_engine.estimators import StepCurveResult, fit_aalen_johansen


def _safe_g(g_curve: StepCurveResult, t: float, *, left: bool, min_g: float) -> Tuple[float, bool]:
    raw = g_curve.survival_left(t) if left else g_curve.survival_at(t)
    if raw < min_g:
        return min_g, True
    return raw, False


def harrell_c_index(
    durations: Sequence[int],
    events: Sequence[int],
    risk_scores: Sequence[float],
    *,
    target_event: Optional[int] = None,
) -> Optional[float]:
    """Reference Harrell's C-index (censoring-biased; NEVER use alone)."""
    n = len(durations)
    concordant = 0.0
    comparable = 0.0
    for i in range(n):
        ti, ei, ri = durations[i], events[i], risk_scores[i]
        is_case = (ei > 0) if target_event is None else (ei == target_event)
        if not is_case:
            continue
        for j in range(n):
            if i == j:
                continue
            tj, ej, rj = durations[j], events[j], risk_scores[j]
            if tj > ti:
                comparable += 1.0
                if ri > rj:
                    concordant += 1.0
                elif ri == rj:
                    concordant += 0.5
    if comparable <= 0:
        return None
    return round(concordant / comparable, 6)


def uno_ipcw_c_index(
    durations: Sequence[int],
    events: Sequence[int],
    risk_scores: Sequence[float],
    *,
    g_is_curve: StepCurveResult,
    target_event: Optional[int] = None,
    tau: Optional[int] = None,
    min_g: float = 0.05,
    tie_convention: str = "EVENT_BEFORE_CENSORING",
) -> Dict[str, Any]:
    """Uno / Wolbers-Gerds IPCW C-index using strictly IS-fit censoring survival G_IS.

    Estimand (Wolbers et al. 2014, Biostatistics 15(3):526-539):
      C_k(tau) = P(r_i > r_j | delta_i = k, T_i <= tau,
                               [T_j > T_i  OR  (delta_j > 0, delta_j != k, T_j <= T_i)])

    Exact discrete-time IPCW weights under EVENT_BEFORE_CENSORING (observe event if T* <= C):
      - Type-1 pair (T_j > T_i):
            P(C_i >= T_i, C_j > T_i) = G_IS(T_i-) * G_IS(T_i)   => w_ij = 1 / (G_IS(T_i-) * G_IS(T_i))
      - Type-2 pair (delta_j > 0, delta_j != k, T_j <= T_i):
            P(C_i >= T_i, C_j >= T_j) = G_IS(T_i-) * G_IS(T_j-) => w_ij = 1 / (G_IS(T_i-) * G_IS(T_j-))
    (Under CONTINUOUS_LEFT, Type-1 uses 1 / G_IS(T_i-)^2; identical when G has no jump at T_i.)
    Tied risk scores receive exact weighted half-credit: 0.5 * w_ij (F-01 fix).
    """
    if tie_convention not in ("EVENT_BEFORE_CENSORING", "CONTINUOUS_LEFT"):
        raise ValueError(f"Unsupported tie_convention: {tie_convention!r}")
    n = len(durations)
    num = 0.0
    den = 0.0
    trunc_hits = 0
    type1_pairs = 0
    type2_pairs = 0
    for i in range(n):
        ti, ei, ri = durations[i], events[i], risk_scores[i]
        if tau is not None and ti > tau:
            continue
        is_case = (ei > 0) if target_event is None else (ei == target_event)
        if not is_case:
            continue
        gi_left, trunc_i = _safe_g(g_is_curve, ti, left=True, min_g=min_g)
        gi_right, trunc_ir = (
            _safe_g(g_is_curve, ti, left=False, min_g=min_g)
            if tie_convention == "EVENT_BEFORE_CENSORING"
            else (gi_left, trunc_i)
        )
        for j in range(n):
            if i == j:
                continue
            tj, ej, rj = durations[j], events[j], risk_scores[j]
            is_type1 = tj > ti
            is_type2 = target_event is not None and ej > 0 and ej != target_event and tj <= ti
            if not (is_type1 or is_type2):
                continue
            if is_type1:
                w = 1.0 / (gi_left * gi_right)
                type1_pairs += 1
                if trunc_i or trunc_ir:
                    trunc_hits += 1
            else:
                gj_left, trunc_j = _safe_g(g_is_curve, tj, left=True, min_g=min_g)
                w = 1.0 / (gi_left * gj_left)
                type2_pairs += 1
                if trunc_i or trunc_j:
                    trunc_hits += 1
            den += w
            if ri > rj:
                num += w
            elif ri == rj:
                num += 0.5 * w
    t1_formula = (
        "1/(G_IS(ti-)*G_IS(ti))"
        if tie_convention == "EVENT_BEFORE_CENSORING"
        else "1/G_IS(ti-)^2"
    )
    return {
        "uno_c": round(num / den, 6) if den > 0 else None,
        "estimand": "WOLBERS_GERDS_COMPETING_RISKS_C_K_TAU" if target_event is not None else "UNO_OVERALL_C_TAU",
        "g_definition": "EXACT_DISCRETE_CENSORING_KM_IS_TRAIN" if tie_convention == "EVENT_BEFORE_CENSORING" else "KM_CENSORING_SURVIVAL_IS_TRAIN_LEFT_CONTINUOUS",
        "tie_convention": tie_convention,
        "type1_weight_formula": t1_formula,
        "type2_weight_formula": "1/(G_IS(ti-)*G_IS(tj-))",
        "type1_pairs": type1_pairs,
        "type2_pairs": type2_pairs,
        "weight_sum": round(den, 4),
        "truncated_g_count": trunc_hits,
    }


def ipcw_time_dependent_auc(
    durations: Sequence[int],
    events: Sequence[int],
    pred_probs: Sequence[float],
    *,
    event_code: int,
    horizon: int,
    g_is_curve: StepCurveResult,
    min_g: float = 0.05,
) -> Optional[float]:
    """IPCW cumulative/dynamic td-AUC for event k by horizon h."""
    cases: List[Tuple[float, float]] = []
    controls: List[Tuple[float, float]] = []
    for t, e, p in zip(durations, events, pred_probs):
        if t <= horizon and e == event_code:
            gi, _ = _safe_g(g_is_curve, t, left=True, min_g=min_g)
            cases.append((float(p), 1.0 / gi))
        elif t > horizon:
            gh, _ = _safe_g(g_is_curve, horizon, left=False, min_g=min_g)
            controls.append((float(p), 1.0 / gh))
        elif t <= horizon and e > 0 and e != event_code:
            # Competing event counts as control for cause-k cumulative incidence
            gi, _ = _safe_g(g_is_curve, t, left=True, min_g=min_g)
            controls.append((float(p), 1.0 / gi))

    if not cases or not controls:
        return None
    num = 0.0
    den = 0.0
    for pc, wc in cases:
        for pn, wn in controls:
            w = wc * wn
            den += w
            if pc > pn:
                num += w
            elif pc == pn:
                num += 0.5 * w
    return round(num / den, 6) if den > 0 else None


def ipcw_brier_scores_vector(
    durations: Sequence[int],
    events: Sequence[int],
    pred_probs: Sequence[float],
    *,
    event_code: int,
    horizon: int,
    g_is_curve: StepCurveResult,
    min_g: float = 0.05,
) -> Tuple[List[float], List[float], int]:
    """Return per-observation weighted squared error contributions for competing-risks IPCW Brier."""
    contrib: List[float] = []
    weights: List[float] = []
    trunc_hits = 0
    for t, e, p in zip(durations, events, pred_probs):
        if t <= horizon and e == 0:
            contrib.append(0.0)
            weights.append(0.0)
            continue
        if t <= horizon and e > 0:
            gi, tr = _safe_g(g_is_curve, t, left=True, min_g=min_g)
            y = 1.0 if e == event_code else 0.0
            w = 1.0 / gi
        else:
            gh, tr = _safe_g(g_is_curve, horizon, left=False, min_g=min_g)
            y = 0.0
            w = 1.0 / gh
        if tr:
            trunc_hits += 1
        err2 = (y - float(p)) ** 2
        contrib.append(w * err2)
        weights.append(w)
    return contrib, weights, trunc_hits


def ipcw_brier_score(
    durations: Sequence[int],
    events: Sequence[int],
    pred_probs: Sequence[float],
    *,
    event_code: int,
    horizon: int,
    g_is_curve: StepCurveResult,
    min_g: float = 0.05,
) -> Dict[str, Any]:
    """Compute BOTH Hájek self-normalized and standard Graf IPCW Brier scores.

    - brier_hajek = sum(w_i * e_i^2) / sum(w_i)  [bounded in [0,1]; NOT standard Graf]
    - brier_graf  = sum(w_i * e_i^2) / n         [Graf et al. 1999; may exceed 1 under clipping/shift]
    - weight_sum_over_n = sum(w_i) / n           [diagnostic; ~1.0 under well-specified independent G]
    """
    contrib, weights, trunc_hits = ipcw_brier_scores_vector(
        durations, events, pred_probs,
        event_code=event_code, horizon=horizon,
        g_is_curve=g_is_curve, min_g=min_g,
    )
    n = len(durations)
    w_sum = sum(weights)
    c_sum = sum(contrib)
    bs_hajek = (c_sum / w_sum) if w_sum > 0 else None
    bs_graf = (c_sum / float(n)) if n > 0 else None
    return {
        "brier": round(bs_hajek, 6) if bs_hajek is not None else None,
        "brier_hajek": round(bs_hajek, 6) if bs_hajek is not None else None,
        "brier_graf": round(bs_graf, 6) if bs_graf is not None else None,
        "estimator": "HAJEK_NORMALIZED_IPCW_BRIER",
        "primary_field_note": "brier aliases brier_hajek (NOT standard Graf); compare Graf values via brier_graf.",
        "n_total": n,
        "weight_sum": round(w_sum, 4),
        "weight_sum_over_n": round(w_sum / float(n), 6) if n > 0 else None,
        "truncated_g_count": trunc_hits,
    }


def integrated_brier_score_detailed(
    horizons: Sequence[int],
    brier_by_h: Dict[int, Optional[float]],
) -> Dict[str, Any]:
    """Strict trapezoidal IBS refusing to silently drop missing/None horizons (F-04 fix)."""
    expected = sorted({int(h) for h in horizons})
    if not expected:
        return {
            "ibs": None,
            "status": "INVALID_EMPTY_HORIZONS",
            "expected_horizons": [],
            "missing_horizons": [],
            "horizon_span": None,
        }
    missing: List[int] = []
    pts: List[Tuple[int, float]] = []
    for h in expected:
        raw = brier_by_h.get(h)
        if raw is None or isinstance(raw, bool) or not math.isfinite(float(raw)):
            missing.append(h)
        else:
            pts.append((h, float(raw)))
    if missing:
        return {
            "ibs": None,
            "status": "INVALID_MISSING_HORIZONS",
            "expected_horizons": expected,
            "missing_horizons": missing,
            "horizon_span": [expected[0], expected[-1]],
        }
    if len(pts) == 1:
        return {
            "ibs": round(pts[0][1], 6),
            "status": "OK_SINGLE_HORIZON",
            "expected_horizons": expected,
            "missing_horizons": [],
            "horizon_span": [expected[0], expected[-1]],
        }
    span = float(pts[-1][0] - pts[0][0])
    area = 0.0
    for (h0, b0), (h1, b1) in zip(pts[:-1], pts[1:]):
        area += 0.5 * (b0 + b1) * float(h1 - h0)
    return {
        "ibs": round(area / span, 6),
        "status": "OK",
        "expected_horizons": expected,
        "missing_horizons": [],
        "horizon_span": [expected[0], expected[-1]],
    }


def integrated_brier_score(horizons: Sequence[int], brier_by_h: Dict[int, Optional[float]]) -> Optional[float]:
    """Return IBS only when the full expected horizon grid is present; else None (F-04 fix)."""
    return integrated_brier_score_detailed(horizons, brier_by_h)["ibs"]


def cif_calibration_summary(
    durations: Sequence[int],
    events: Sequence[int],
    pred_probs: Sequence[float],
    *,
    event_code: int,
    horizon: int,
    n_bins: int = 5,
    min_bin_effective_n: int = 20,
    max_bin_censor_rate: float = 0.50,
) -> Dict[str, Any]:
    """Compare mean predicted CIF_k(h) against empirical OOS Aalen-Johansen CIF_k(h).

    F-05 reliability controls:
      - min_bin_effective_n=20: worst-case binomial SE at p=0.5 is sqrt(0.25/20) ~= 0.112;
        smaller bins yield extreme jump estimates (e.g. 0.0 or 1.0) unsuitable for ECE claims.
      - max_bin_censor_rate=0.50: beyond 50% right-censoring inside a calibration bin,
        empirical AJ variance expands sharply.
    """
    n_total = len(durations)
    thresholds_used = {
        "min_bin_effective_n": int(min_bin_effective_n),
        "max_bin_censor_rate": float(max_bin_censor_rate),
        "rationale": "At n_eff=20, binomial SE(p=0.5)~=0.112; censoring>50% destabilizes AJ tail variance.",
    }
    if n_total == 0:
        return {
            "calibration_status": "INSUFFICIENT_DATA_EMPTY",
            "mean_pred_cif": None,
            "empirical_aj_cif": None,
            "abs_cal_error": None,
            "overall_censor_rate": None,
            "ece": None,
            "ece_raw_unverified": None,
            "reliable_bin_count": 0,
            "total_bin_count": 0,
            "bins": [],
            "thresholds_used": thresholds_used,
        }

    overall_cens = sum(1 for t, e in zip(durations, events) if t <= horizon and e == 0) / float(n_total)
    aj_oos = fit_aalen_johansen(durations, events)
    emp_cif = aj_oos.cif_at(event_code, horizon)
    mean_pred = sum(pred_probs) / float(n_total)

    pairs = sorted(zip(pred_probs, durations, events), key=lambda x: x[0])
    bins_out: List[Dict[str, Any]] = []
    ece_raw = 0.0
    ece_rel_num = 0.0
    ece_rel_den = 0
    reliable_bins = 0

    eff_n_bins = max(1, min(n_bins, n_total))
    step = n_total / float(eff_n_bins)
    for bi in range(eff_n_bins):
        lo = int(round(bi * step))
        hi = int(round((bi + 1) * step)) if bi + 1 < eff_n_bins else n_total
        chunk = pairs[lo:hi]
        if not chunk:
            continue
        cn = len(chunk)
        bp = sum(x[0] for x in chunk) / float(cn)
        bt = [x[1] for x in chunk]
        be = [x[2] for x in chunk]
        bcens_cnt = sum(1 for t, e in zip(bt, be) if t <= horizon and e == 0)
        bcens_rate = bcens_cnt / float(cn)
        beff_n = cn - bcens_cnt
        bcif = fit_aalen_johansen(bt, be).cif_at(event_code, horizon)
        b_err = abs(bp - bcif)
        ece_raw += (cn / float(n_total)) * b_err

        if beff_n < min_bin_effective_n:
            b_status = "UNRELIABLE_SMALL_EFFECTIVE_N"
            b_rel = False
        elif bcens_rate > max_bin_censor_rate:
            b_status = "UNRELIABLE_HIGH_CENSORING"
            b_rel = False
        else:
            b_status = "OK"
            b_rel = True
            reliable_bins += 1
            ece_rel_num += cn * b_err
            ece_rel_den += cn

        bins_out.append(
            {
                "n": cn,
                "effective_n": beff_n,
                "censor_rate": round(bcens_rate, 4),
                "pred": round(bp, 4),
                "obs_aj": round(bcif, 4),
                "reliable": b_rel,
                "status": b_status,
            }
        )

    if reliable_bins == 0:
        cal_status = "INSUFFICIENT_DATA_UNRELIABLE"
        ece_out = None
    elif reliable_bins < len(bins_out):
        cal_status = "PARTIAL_UNRELIABLE_BINS"
        ece_out = round(ece_rel_num / float(ece_rel_den), 6) if ece_rel_den > 0 else None
    else:
        cal_status = "OK"
        ece_out = round(ece_rel_num / float(ece_rel_den), 6) if ece_rel_den > 0 else None

    return {
        "calibration_status": cal_status,
        "mean_pred_cif": round(mean_pred, 6),
        "empirical_aj_cif": round(emp_cif, 6),
        "abs_cal_error": round(abs(mean_pred - emp_cif), 6),
        "overall_censor_rate": round(overall_cens, 6),
        "ece": ece_out,
        "ece_raw_unverified": round(ece_raw, 6),
        "reliable_bin_count": reliable_bins,
        "total_bin_count": len(bins_out),
        "bins": bins_out,
        "thresholds_used": thresholds_used,
    }


def ipcw_rmst_time_error(
    durations: Sequence[int],
    events: Sequence[int],
    pred_rmst: Sequence[float],
    *,
    horizon: int,
    g_is_curve: StepCurveResult,
    min_g: float = 0.05,
) -> Dict[str, Any]:
    """IPCW-weighted MAE/RMSE of predicted RMST(h) vs realized min(T, h)."""
    w_sum = 0.0
    mae_num = 0.0
    mse_num = 0.0
    for t, e, pr in zip(durations, events, pred_rmst):
        if t <= horizon and e == 0:
            continue
        if t <= horizon:
            gi, _ = _safe_g(g_is_curve, t, left=True, min_g=min_g)
            w = 1.0 / gi
        else:
            gh, _ = _safe_g(g_is_curve, horizon, left=False, min_g=min_g)
            w = 1.0 / gh
        y_cap = float(min(t, horizon))
        diff = y_cap - float(pr)
        w_sum += w
        mae_num += w * abs(diff)
        mse_num += w * diff * diff
    if w_sum <= 0:
        return {"mae_days": None, "rmse_days": None}
    return {
        "mae_days": round(mae_num / w_sum, 4),
        "rmse_days": round(math.sqrt(mse_num / w_sum), 4),
    }


def _validate_bootstrap_inputs(
    entry_dates: Sequence[str],
    model_contrib: Sequence[float],
    base_contrib: Sequence[float],
    weights: Sequence[float],
) -> None:
    """Fail-closed length validation preventing silent zip() truncation."""
    n_e = len(entry_dates)
    n_m = len(model_contrib)
    n_b = len(base_contrib)
    n_w = len(weights)
    if not (n_e == n_m == n_b == n_w):
        raise SurvivalDataValidationError(
            f"INPUT_LENGTH_MISMATCH:entry_dates={n_e}:model_contrib={n_m}:base_contrib={n_b}:weights={n_w}"
        )


def _draw_block_spans(
    n_slots: int,
    block_length: int,
    block_mode: str,
    rng: random.Random,
) -> List[Tuple[int, int]]:
    """Production block-span sampler returning exact-length (start, take) spans summing to n_slots."""
    n_avail = n_slots if block_mode == "CIRCULAR" else max(0, n_slots - block_length + 1)
    spans: List[Tuple[int, int]] = []
    taken = 0
    while taken < n_slots:
        start = rng.randrange(n_avail)
        take = min(block_length, n_slots - taken)
        spans.append((start, take))
        taken += take
    return spans


def date_clustered_brier_delta_ci(
    entry_dates: Sequence[str],
    model_contrib: Sequence[float],
    base_contrib: Sequence[float],
    weights: Sequence[float],
    *,
    n_boot: int = 500,
    seed: int = 42,
) -> Dict[str, Any]:
    """Date-clustered bootstrap 95% CI for ΔBrier = Brier_model - Brier_baseline (negative = improvement)."""
    _validate_bootstrap_inputs(entry_dates, model_contrib, base_contrib, weights)
    by_date: Dict[str, Tuple[float, float]] = defaultdict(lambda: (0.0, 0.0))
    for d, mc, bc, w in zip(entry_dates, model_contrib, base_contrib, weights):
        prev_diff, prev_w = by_date[str(d)]
        by_date[str(d)] = (prev_diff + (mc - bc), prev_w + w)

    dates = sorted(by_date.keys())
    tot_w = sum(v[1] for v in by_date.values())
    if len(dates) < 3 or tot_w <= 0:
        return {"delta_brier": None, "ci95_low": None, "ci95_high": None, "n_date_clusters": len(dates)}

    point = sum(v[0] for v in by_date.values()) / tot_w
    rng = random.Random(seed)
    boot_vals: List[float] = []
    n_d = len(dates)
    for _ in range(n_boot):
        b_diff = 0.0
        b_w = 0.0
        for _j in range(n_d):
            dv, wv = by_date[dates[rng.randrange(n_d)]]
            b_diff += dv
            b_w += wv
        if b_w > 0:
            boot_vals.append(b_diff / b_w)
    boot_vals.sort()
    if not boot_vals:
        return {"delta_brier": round(point, 6), "ci95_low": None, "ci95_high": None, "n_date_clusters": n_d}
    lo_idx = max(0, int(math.floor(0.025 * (len(boot_vals) - 1))))
    hi_idx = min(len(boot_vals) - 1, int(math.ceil(0.975 * (len(boot_vals) - 1))))
    return {
        "delta_brier": round(point, 6),
        "ci95_low": round(boot_vals[lo_idx], 6),
        "ci95_high": round(boot_vals[hi_idx], 6),
        "significant_improvement": boot_vals[hi_idx] < 0.0,
        "n_date_clusters": n_d,
        "method": "IID_DATE_CLUSTER_BOOTSTRAP",
    }


def _detect_calendar_gaps(sorted_dates: Sequence[str]) -> Dict[str, Any]:
    if len(sorted_dates) < 2:
        return {"max_calendar_gap_days": 0, "gaps_gt_3_cal_days": 0, "calendar_continuity_status": "OK"}
    max_gap = 0
    gaps_gt3 = 0
    for i in range(1, len(sorted_dates)):
        try:
            d0 = _date.fromisoformat(sorted_dates[i - 1][:10])
            d1 = _date.fromisoformat(sorted_dates[i][:10])
            gap = (d1 - d0).days
            if gap > max_gap:
                max_gap = gap
            if gap > 3:
                gaps_gt3 += 1
        except ValueError:
            return {
                "max_calendar_gap_days": None,
                "gaps_gt_3_cal_days": None,
                "calendar_continuity_status": "UNPARSEABLE_DATES",
            }
    return {
        "max_calendar_gap_days": max_gap,
        "gaps_gt_3_cal_days": gaps_gt3,
        "calendar_continuity_status": "GAPS_DETECTED" if gaps_gt3 > 0 else "OK",
    }


def moving_block_brier_delta_ci(
    entry_dates: Sequence[str],
    model_contrib: Sequence[float],
    base_contrib: Sequence[float],
    weights: Sequence[float],
    *,
    block_length: int = 20,
    n_boot: int = 500,
    seed: int = 42,
    min_effective_blocks: float = 8.0,
    block_mode: str = "CIRCULAR",
    trading_calendar: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Date-clustered Moving/Circular Block Bootstrap %95 CI for Hájek ΔBrier.

    Stage 3.2.2 guarantees:
      - Same-date cross-sectional stocks are aggregated into a single date cluster.
      - Resampled series has EXACT length n_slots (final block is truncated to remaining slots).
      - Default block_mode='CIRCULAR' ensures equal 1:1 inclusion probability across dates.
      - Optional trading_calendar preserves missing trading days as empty (0, 0) slots so
        non-adjacent observed dates are NOT collapsed into false contiguous neighbors.
      - Flags reliability_status='INSUFFICIENT_BLOCKS_UNRELIABLE' when T/L < min_effective_blocks
        or T < 2*L.
    """
    if block_length <= 0:
        raise ValueError("block_length must be positive")
    if block_mode not in ("CIRCULAR", "NON_CIRCULAR"):
        raise ValueError(f"Unsupported block_mode: {block_mode!r}")

    _validate_bootstrap_inputs(entry_dates, model_contrib, base_contrib, weights)

    by_date: Dict[str, Tuple[float, float]] = defaultdict(lambda: (0.0, 0.0))
    for d, mc, bc, w in zip(entry_dates, model_contrib, base_contrib, weights):
        ds = str(d).strip()
        if not ds:
            raise SurvivalDataValidationError("EMPTY_ENTRY_DATE")
        prev_diff, prev_w = by_date[ds]
        by_date[ds] = (prev_diff + (mc - bc), prev_w + w)

    obs_dates = sorted(by_date.keys())
    gap_info = _detect_calendar_gaps(obs_dates)
    missing_cal_count = 0
    uncovered_dates: List[str] = []

    if trading_calendar is not None:
        cal_set = {str(d).strip() for d in trading_calendar if str(d).strip()}
        if obs_dates and not cal_set:
            raise SurvivalDataValidationError(
                f"CALENDAR_COVERAGE_ERROR:empty_trading_calendar:observed_count={len(obs_dates)}"
            )
        uncovered_dates = sorted(set(obs_dates) - cal_set)
        if uncovered_dates:
            raise SurvivalDataValidationError(
                f"CALENDAR_COVERAGE_ERROR:missing_count={len(uncovered_dates)}:sample={uncovered_dates[:5]}"
            )
        cal_dates = sorted(cal_set)
        if obs_dates:
            lo_d, hi_d = obs_dates[0], obs_dates[-1]
            cal_span = [d for d in cal_dates if lo_d <= d <= hi_d]
        else:
            cal_span = []
        dates = cal_span
        series: List[Tuple[float, float]] = []
        for d in dates:
            if d in by_date:
                series.append(by_date[d])
            else:
                series.append((0.0, 0.0))
                missing_cal_count += 1
        calendar_aligned = bool(obs_dates) and len(uncovered_dates) == 0
    else:
        dates = obs_dates
        series = [by_date[d] for d in dates]
        calendar_aligned = False

    n_slots = len(dates)
    n_obs_dates = len(obs_dates)
    tot_w = sum(v[1] for v in series)
    base_meta: Dict[str, Any] = {
        "method": "CIRCULAR_BLOCK_BOOTSTRAP" if block_mode == "CIRCULAR" else "MOVING_BLOCK_BOOTSTRAP",
        "block_mode": block_mode,
        "block_length": int(block_length),
        "n_date_clusters": n_obs_dates,
        "n_calendar_slots": n_slots,
        "calendar_aligned": calendar_aligned,
        "missing_calendar_dates_count": missing_cal_count,
        "uncovered_observed_dates_count": len(uncovered_dates),
        **gap_info,
    }
    if n_slots == 0 or tot_w <= 0:
        return {
            **base_meta,
            "delta_brier": None,
            "ci95_low": None,
            "ci95_high": None,
            "ci95_width": None,
            "resampled_length_exact": 0,
            "significant_improvement": None,
            "n_blocks_available": 0,
            "effective_independent_blocks": 0.0,
            "reliability_status": "INSUFFICIENT_BLOCKS_UNRELIABLE",
        }

    point = sum(v[0] for v in series) / tot_w
    eff_blocks = n_obs_dates / float(block_length)
    n_avail = n_slots if block_mode == "CIRCULAR" else max(0, n_slots - block_length + 1)
    if n_slots < 2 * block_length or n_avail < 2:
        return {
            **base_meta,
            "delta_brier": round(point, 6),
            "ci95_low": None,
            "ci95_high": None,
            "ci95_width": None,
            "resampled_length_exact": n_slots,
            "significant_improvement": None,
            "n_blocks_available": n_avail,
            "effective_independent_blocks": round(eff_blocks, 3),
            "reliability_status": "INSUFFICIENT_BLOCKS_UNRELIABLE",
        }

    rng = random.Random(seed)
    # Prefix sums over doubled series for O(1) exact truncated block draws
    if block_mode == "CIRCULAR":
        ext = series + series
    else:
        ext = series
    pref_d = [0.0] * (len(ext) + 1)
    pref_w = [0.0] * (len(ext) + 1)
    for i, (dv, wv) in enumerate(ext):
        pref_d[i + 1] = pref_d[i] + dv
        pref_w[i + 1] = pref_w[i] + wv

    boot_vals: List[float] = []
    for _ in range(n_boot):
        b_diff = 0.0
        b_w = 0.0
        for start, take in _draw_block_spans(n_slots, block_length, block_mode, rng):
            b_diff += pref_d[start + take] - pref_d[start]
            b_w += pref_w[start + take] - pref_w[start]
        if b_w > 0:
            boot_vals.append(b_diff / b_w)
    boot_vals.sort()
    if not boot_vals:
        return {
            **base_meta,
            "delta_brier": round(point, 6),
            "ci95_low": None,
            "ci95_high": None,
            "ci95_width": None,
            "resampled_length_exact": n_slots,
            "significant_improvement": None,
            "n_blocks_available": n_avail,
            "effective_independent_blocks": round(eff_blocks, 3),
            "reliability_status": "INSUFFICIENT_BLOCKS_UNRELIABLE",
        }
    lo_idx = max(0, int(math.floor(0.025 * (len(boot_vals) - 1))))
    hi_idx = min(len(boot_vals) - 1, int(math.ceil(0.975 * (len(boot_vals) - 1))))
    reliable = eff_blocks >= min_effective_blocks
    if not calendar_aligned and (gap_info.get("gaps_gt_3_cal_days") or 0) > 0:
        rel_status = "CALENDAR_GAPS_UNALIGNED_WARNING" if reliable else "INSUFFICIENT_BLOCKS_AND_CALENDAR_GAPS"
    else:
        rel_status = "OK" if reliable else "INSUFFICIENT_BLOCKS_UNRELIABLE"
    return {
        **base_meta,
        "delta_brier": round(point, 6),
        "ci95_low": round(boot_vals[lo_idx], 6),
        "ci95_high": round(boot_vals[hi_idx], 6),
        "ci95_width": round(boot_vals[hi_idx] - boot_vals[lo_idx], 6),
        "resampled_length_exact": n_slots,
        "significant_improvement": (boot_vals[hi_idx] < 0.0) if reliable else None,
        "significant_raw_unverified": boot_vals[hi_idx] < 0.0,
        "n_blocks_available": n_avail,
        "effective_independent_blocks": round(eff_blocks, 3),
        "reliability_status": rel_status,
    }


def compare_bootstrap_methods(
    entry_dates: Sequence[str],
    model_contrib: Sequence[float],
    base_contrib: Sequence[float],
    weights: Sequence[float],
    *,
    block_lengths: Sequence[int] = (10, 20, 40),
    n_boot: int = 500,
    seed: int = 42,
    block_mode: str = "CIRCULAR",
    trading_calendar: Optional[Sequence[str]] = None,
) -> Dict[str, Any]:
    """Compare i.i.d. date-clustered bootstrap against Circular/Moving Block Bootstrap."""
    iid = date_clustered_brier_delta_ci(
        entry_dates, model_contrib, base_contrib, weights, n_boot=n_boot, seed=seed
    )
    if iid.get("ci95_low") is not None and iid.get("ci95_high") is not None:
        iid["ci95_width"] = round(iid["ci95_high"] - iid["ci95_low"], 6)
    mbb: Dict[str, Dict[str, Any]] = {}
    for L in block_lengths:
        mbb[f"L={int(L)}"] = moving_block_brier_delta_ci(
            entry_dates, model_contrib, base_contrib, weights,
            block_length=int(L), n_boot=n_boot, seed=seed + int(L),
            block_mode=block_mode, trading_calendar=trading_calendar,
        )
    return {
        "estimator": "HAJEK_NORMALIZED_IPCW_BRIER_DELTA",
        "block_mode": block_mode,
        "iid_date_bootstrap": iid,
        "moving_block_bootstrap": mbb,
    }


def compute_rank_movement(scores_a: Sequence[float], scores_b: Sequence[float]) -> Dict[str, float]:
    """Pure mathematical rank-movement diagnostic between two score vectors.

    NOTE: Provided strictly for internal diagnostics. Does NOT claim equivalence
    to the unverified Rank Movement = 0.00000 metric in inaccessible Novartis.md.
    """
    n = len(scores_a)
    if n < 2 or n != len(scores_b):
        return {"mean_abs_rank_shift": 0.0, "moved_fraction": 0.0}

    def _ranks(vals: Sequence[float]) -> List[float]:
        indexed = sorted(enumerate(vals), key=lambda x: x[1])
        ranks = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_r = 0.5 * (i + j)
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = avg_r
            i = j + 1
        return ranks

    ra = _ranks(scores_a)
    rb = _ranks(scores_b)
    shifts = [abs(a - b) for a, b in zip(ra, rb)]
    moved = sum(1 for s in shifts if s > 0.0)
    return {
        "mean_abs_rank_shift": round(sum(shifts) / float(n), 6),
        "moved_fraction": round(moved / float(n), 6),
    }
