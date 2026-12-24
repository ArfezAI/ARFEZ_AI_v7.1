"""ARFEZ AI v7.1 — Pure-Python Exact Survival Estimators (Stage 3 CPU Baseline).

Implements with ZERO external ML dependencies (works identically on offline Python 3.11+):
  1. Kaplan-Meier survival S(t) and censoring survival G(t) (left-continuous G(t-) for IPCW).
  2. Aalen-Johansen Competing-Risks Cumulative Incidence Functions F_k(t), k in {TP, SL, TIMEOUT, TREND_BREAKDOWN}.
  3. Penalized Grouped Cox PH (cause-specific L2 ridge, group-stratified Breslow baselines,
     Newton-Raphson + Armijo backtracking, product-integral CIF guaranteeing S + sum(F_k) = 1.0).
  4. Exact Train-Only Jackknife RMST / RMTL / CIF Pseudo-Observations with strict leakage guard.
  5. Multi-Horizon Projection across (1, 3, 5, 10, 20) trading days.

NOTE: Standard Jackknife pseudo-observations assume censoring is independent of covariates (C _|_ X).
      In markets with informative/regime-dependent censoring, interpret alongside Uno-IPCW metrics.
      NumPy/SciPy are unavailable in this offline container; pure Python stdlib yields exact identical math.
"""
from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.app.survival_prediction_engine.contracts import (
    COMPETING_EVENTS,
    DEFAULT_HORIZONS,
    ModelConvergenceError,
    SurvivalDataValidationError,
    SurvivalEvent,
    SurvivalObservation,
)

_EVENT_INTS: Tuple[int, ...] = tuple(int(e) for e in COMPETING_EVENTS)
_ETA_CLIP = 20.0


def _solve_linear_system(a_mat: List[List[float]], b_vec: List[float]) -> Optional[List[float]]:
    """Gaussian elimination with partial pivoting for small p x p linear systems."""
    p = len(b_vec)
    if p == 0:
        return []
    aug = [list(a_mat[i]) + [b_vec[i]] for i in range(p)]
    for col in range(p):
        pivot_row = max(range(col, p), key=lambda r: abs(aug[r][col]))
        pivot_val = aug[pivot_row][col]
        if not math.isfinite(pivot_val) or abs(pivot_val) < 1e-14:
            return None
        if pivot_row != col:
            aug[col], aug[pivot_row] = aug[pivot_row], aug[col]
        inv_p = 1.0 / aug[col][col]
        for j in range(col, p + 1):
            aug[col][j] *= inv_p
        for r in range(p):
            if r == col:
                continue
            factor = aug[r][col]
            if factor == 0.0:
                continue
            for j in range(col, p + 1):
                aug[r][j] -= factor * aug[col][j]
    sol = [aug[i][p] for i in range(p)]
    if not all(math.isfinite(x) for x in sol):
        return None
    return sol


@dataclass(frozen=True)
class StepCurveResult:
    """Discrete-time KM + Aalen-Johansen curve over sorted unique event times."""

    times: Tuple[int, ...]
    survival_at_t: Tuple[float, ...]
    cif_at_t: Dict[int, Tuple[float, ...]]
    n_obs: int

    def survival_at(self, t: float) -> float:
        s = 1.0
        for tk, sv in zip(self.times, self.survival_at_t):
            if tk <= t:
                s = sv
            else:
                break
        return s

    def survival_left(self, t: float) -> float:
        """Left-continuous S(t-) = lim_{u -> t^-} S(u) for exact IPCW weighting."""
        s = 1.0
        for tk, sv in zip(self.times, self.survival_at_t):
            if tk < t:
                s = sv
            else:
                break
        return s

    def cif_at(self, event_code: int, t: float) -> float:
        vals = self.cif_at_t.get(event_code)
        if not vals:
            return 0.0
        f = 0.0
        for tk, fv in zip(self.times, vals):
            if tk <= t:
                f = fv
            else:
                break
        return f

    def rmst(self, tau: float) -> float:
        """Exact integral int_0^tau S(u) du for right-continuous step function."""
        if tau <= 0:
            return 0.0
        area = 0.0
        prev_t = 0.0
        prev_s = 1.0
        for tk, sv in zip(self.times, self.survival_at_t):
            if tk >= tau:
                break
            if tk > prev_t:
                area += prev_s * (tk - prev_t)
                prev_t = float(tk)
            prev_s = sv
        if tau > prev_t:
            area += prev_s * (tau - prev_t)
        return area

    def rmtl(self, event_code: int, tau: float) -> float:
        """Exact integral int_0^tau F_k(u) du for right-continuous step function."""
        if tau <= 0:
            return 0.0
        vals = self.cif_at_t.get(event_code)
        if not vals:
            return 0.0
        area = 0.0
        prev_t = 0.0
        prev_f = 0.0
        for tk, fv in zip(self.times, vals):
            if tk >= tau:
                break
            if tk > prev_t:
                area += prev_f * (tk - prev_t)
                prev_t = float(tk)
            prev_f = fv
        if tau > prev_t:
            area += prev_f * (tau - prev_t)
        return area


def fit_kaplan_meier(durations: Sequence[int], events: Sequence[int]) -> StepCurveResult:
    """Standard Kaplan-Meier estimator (any event_code > 0 counts as an event)."""
    n = len(durations)
    if n == 0 or n != len(events):
        raise ValueError("durations and events must be non-empty and equal length")

    ev_by_t: Dict[int, int] = defaultdict(int)
    cens_by_t: Dict[int, int] = defaultdict(int)
    for t, e in zip(durations, events):
        ti = int(t)
        if ti <= 0:
            raise ValueError(f"duration must be >= 1, got {ti}")
        if int(e) > 0:
            ev_by_t[ti] += 1
        else:
            cens_by_t[ti] += 1

    unique_t = sorted(set(ev_by_t.keys()) | set(cens_by_t.keys()))
    at_risk = n
    s_curr = 1.0
    times_out: List[int] = []
    s_out: List[float] = []
    for t in unique_t:
        d = ev_by_t.get(t, 0)
        c = cens_by_t.get(t, 0)
        if d > 0 and at_risk > 0:
            s_curr *= 1.0 - (d / float(at_risk))
            times_out.append(t)
            s_out.append(max(0.0, s_curr))
        at_risk -= d + c
    return StepCurveResult(
        times=tuple(times_out),
        survival_at_t=tuple(s_out),
        cif_at_t={},
        n_obs=n,
    )


def fit_censoring_km(
    durations: Sequence[int],
    events: Sequence[int],
    *,
    split_role: str = "IS_TRAIN",
    tie_convention: str = "EVENT_BEFORE_CENSORING",
) -> StepCurveResult:
    """Fit censoring survival G(t) = P(C > t) strictly on IS_TRAIN observations.

    Exact discrete-time tie convention (EVENT_BEFORE_CENSORING):
      At integer day t, failure/competing events occur strictly BEFORE censoring.
      Thus observe (T*, delta*) when T* <= C, and (C, 0) when C < T*.
      Therefore:
        - P(T = t, delta = 0) = P(C = t) * P(T* > t)
        - Risk set for censoring at t MUST exclude events at t:
            n_cens_risk(t) = #{m : T_m > t OR (T_m == t AND delta_m == 0)} = at_risk(t) - d(t)
        - Exact hazard: h_C(t) = c(t) / n_cens_risk(t)
        - G(t)  = P(C > t)  (right-continuous)
        - G(t-) = P(C >= t) (left-continuous)
    (Under CONTINUOUS_NO_TIES, d(t) and c(t) never coincide so both formulas agree.)
    """
    if split_role != "IS_TRAIN":
        raise ValueError(f"LEAKAGE_GUARD_IPCW_G_MUST_BE_IS_TRAIN: got {split_role!r}")
    if tie_convention not in ("EVENT_BEFORE_CENSORING", "STANDARD_FLIPPED_KM"):
        raise ValueError(f"Unsupported tie_convention: {tie_convention!r}")
    if tie_convention == "STANDARD_FLIPPED_KM":
        flipped = [1 if int(e) == 0 else 0 for e in events]
        return fit_kaplan_meier(durations, flipped)

    n = len(durations)
    if n == 0 or n != len(events):
        raise ValueError("durations and events must be non-empty and equal length")

    ev_by_t: Dict[int, int] = defaultdict(int)
    cens_by_t: Dict[int, int] = defaultdict(int)
    for t, e in zip(durations, events):
        ti = int(t)
        if ti <= 0:
            raise ValueError(f"duration must be >= 1, got {ti}")
        if int(e) > 0:
            ev_by_t[ti] += 1
        else:
            cens_by_t[ti] += 1

    unique_t = sorted(set(ev_by_t.keys()) | set(cens_by_t.keys()))
    at_risk = n
    g_curr = 1.0
    times_out: List[int] = []
    g_out: List[float] = []
    for t in unique_t:
        d = ev_by_t.get(t, 0)
        c = cens_by_t.get(t, 0)
        cens_risk = at_risk - d
        if c > 0 and cens_risk > 0:
            g_curr *= 1.0 - (c / float(cens_risk))
            times_out.append(t)
            g_out.append(max(0.0, g_curr))
        at_risk -= d + c
    return StepCurveResult(
        times=tuple(times_out),
        survival_at_t=tuple(g_out),
        cif_at_t={},
        n_obs=n,
    )


def _aalen_johansen_from_counts(
    unique_t: Sequence[int],
    d_by_t: Sequence[Dict[int, int]],
    total_at_risk_by_t: Sequence[int],
    n_obs: int,
) -> StepCurveResult:
    s_curr = 1.0
    cifs: Dict[int, List[float]] = {k: [] for k in _EVENT_INTS}
    running_cif: Dict[int, float] = {k: 0.0 for k in _EVENT_INTS}
    times_out: List[int] = []
    s_out: List[float] = []
    for t, dk_map, n_j in zip(unique_t, d_by_t, total_at_risk_by_t):
        d_tot = sum(dk_map.values())
        if d_tot <= 0 or n_j <= 0:
            continue
        for k in _EVENT_INTS:
            dk = dk_map.get(k, 0)
            if dk > 0:
                running_cif[k] += s_curr * (dk / float(n_j))
            cifs[k].append(running_cif[k])
        s_curr *= 1.0 - (d_tot / float(n_j))
        s_curr = max(0.0, s_curr)
        times_out.append(int(t))
        s_out.append(s_curr)
    return StepCurveResult(
        times=tuple(times_out),
        survival_at_t=tuple(s_out),
        cif_at_t={k: tuple(v) for k, v in cifs.items()},
        n_obs=n_obs,
    )


def fit_aalen_johansen(durations: Sequence[int], events: Sequence[int]) -> StepCurveResult:
    """Exact Aalen-Johansen competing-risks CIF ensuring S(t) + sum_k F_k(t) = 1.0."""
    n = len(durations)
    if n == 0 or n != len(events):
        raise ValueError("durations and events must be non-empty and equal length")

    ev_by_t: Dict[int, Dict[int, int]] = defaultdict(lambda: defaultdict(int))
    cens_by_t: Dict[int, int] = defaultdict(int)
    for t, e in zip(durations, events):
        ti = int(t)
        ei = int(e)
        if ti <= 0:
            raise ValueError(f"duration must be >= 1, got {ti}")
        if ei == 0:
            cens_by_t[ti] += 1
        else:
            if ei not in _EVENT_INTS:
                raise ValueError(f"Unknown event code: {ei}")
            ev_by_t[ti][ei] += 1

    unique_t = sorted(set(ev_by_t.keys()) | set(cens_by_t.keys()))
    at_risk = n
    d_list: List[Dict[int, int]] = []
    n_list: List[int] = []
    t_list: List[int] = []
    for t in unique_t:
        d_map = ev_by_t.get(t, {})
        d_tot = sum(d_map.values())
        c = cens_by_t.get(t, 0)
        if d_tot > 0:
            t_list.append(t)
            d_list.append(dict(d_map))
            n_list.append(at_risk)
        at_risk -= d_tot + c
    return _aalen_johansen_from_counts(t_list, d_list, n_list, n)


def compute_jackknife_pseudo_observations(
    durations: Sequence[int],
    events: Sequence[int],
    horizons: Sequence[int] = DEFAULT_HORIZONS,
    *,
    split_role: str,
) -> Dict[str, Any]:
    """Exact leave-one-out Jackknife RMST, RMTL_k, and CIF_k pseudo-observations.

    STRICT LEAKAGE GUARD:
      split_role MUST equal 'IS_TRAIN'. Any OOS/VAL/TEST/MIXED call fails closed.

    Formula:
      theta_i(tau) = n * theta_full(tau) - (n - 1) * theta_{-i}(tau)

    Uses discrete-time bin aggregation for O(n * |unique_t|) EXACT computation
    (mathematically identical to brute-force leaving out observation i).
    """
    if split_role != "IS_TRAIN":
        raise ValueError(f"LEAKAGE_GUARD_JACKKNIFE_MUST_BE_TRAIN_ONLY: got {split_role!r}")
    n = len(durations)
    if n < 2 or n != len(events):
        raise ValueError("Need at least 2 observations for Jackknife pseudo-observations")

    int_durs = [int(t) for t in durations]
    int_evts = [int(e) for e in events]
    hzs = tuple(sorted(int(h) for h in horizons))
    if any(h <= 0 for h in hzs):
        raise ValueError("All horizons must be positive integers")

    # Build discrete bin summary once
    ev_by_t: Dict[int, Dict[int, int]] = defaultdict(lambda: defaultdict(int))
    cens_by_t: Dict[int, int] = defaultdict(int)
    for t, e in zip(int_durs, int_evts):
        if t <= 0:
            raise ValueError(f"duration must be >= 1, got {t}")
        if e == 0:
            cens_by_t[t] += 1
        else:
            ev_by_t[t][e] += 1

    unique_t = sorted(set(ev_by_t.keys()) | set(cens_by_t.keys()))
    n_by_t: List[int] = []
    d_by_t: List[Dict[int, int]] = []
    at_risk = n
    for t in unique_t:
        d_map = dict(ev_by_t.get(t, {}))
        d_tot = sum(d_map.values())
        c = cens_by_t.get(t, 0)
        n_by_t.append(at_risk)
        d_by_t.append(d_map)
        at_risk -= d_tot + c

    full_curve = _aalen_johansen_from_counts(unique_t, d_by_t, n_by_t, n)
    full_rmst = {h: full_curve.rmst(h) for h in hzs}
    full_rmtl = {h: {k: full_curve.rmtl(k, h) for k in _EVENT_INTS} for h in hzs}
    full_cif = {h: {k: full_curve.cif_at(k, h) for k in _EVENT_INTS} for h in hzs}

    # Memoize by (duration, event_code) -> exact & dramatically faster for discrete daily panels!
    loo_cache: Dict[Tuple[int, int], Tuple[Dict[int, float], Dict[int, Dict[int, float]], Dict[int, Dict[int, float]]]] = {}
    rmst_po: Dict[int, List[float]] = {h: [] for h in hzs}
    rmtl_po: Dict[int, Dict[int, List[float]]] = {h: {k: [] for k in _EVENT_INTS} for h in hzs}
    cif_po: Dict[int, Dict[int, List[float]]] = {h: {k: [] for k in _EVENT_INTS} for h in hzs}

    for t_i, e_i in zip(int_durs, int_evts):
        key = (t_i, e_i)
        if key not in loo_cache:
            adj_n: List[int] = []
            adj_d: List[Dict[int, int]] = []
            for t, n_j, d_map in zip(unique_t, n_by_t, d_by_t):
                nj_loo = n_j - 1 if t <= t_i else n_j
                if t == t_i and e_i > 0:
                    dm_loo = dict(d_map)
                    dm_loo[e_i] = max(0, dm_loo.get(e_i, 0) - 1)
                else:
                    dm_loo = d_map
                adj_n.append(nj_loo)
                adj_d.append(dm_loo)
            loo_curve = _aalen_johansen_from_counts(unique_t, adj_d, adj_n, n - 1)
            loo_rmst = {h: n * full_rmst[h] - (n - 1) * loo_curve.rmst(h) for h in hzs}
            loo_rmtl = {
                h: {k: n * full_rmtl[h][k] - (n - 1) * loo_curve.rmtl(k, h) for k in _EVENT_INTS}
                for h in hzs
            }
            loo_cif = {
                h: {k: n * full_cif[h][k] - (n - 1) * loo_curve.cif_at(k, h) for k in _EVENT_INTS}
                for h in hzs
            }
            loo_cache[key] = (loo_rmst, loo_rmtl, loo_cif)
        p_rmst, p_rmtl, p_cif = loo_cache[key]
        for h in hzs:
            rmst_po[h].append(p_rmst[h])
            for k in _EVENT_INTS:
                rmtl_po[h][k].append(p_rmtl[h][k])
                cif_po[h][k].append(p_cif[h][k])

    censor_rate = sum(1 for e in int_evts if e == 0) / float(n)
    return {
        "split_role": "IS_TRAIN",
        "n_train": n,
        "horizons": list(hzs),
        "full_rmst": {str(h): round(full_rmst[h], 8) for h in hzs},
        "full_cif": {str(h): {str(k): round(full_cif[h][k], 8) for k in _EVENT_INTS} for h in hzs},
        "rmst_pseudo_obs": rmst_po,
        "rmtl_pseudo_obs": rmtl_po,
        "cif_pseudo_obs": cif_po,
        "censor_rate": round(censor_rate, 6),
        "assumption_warning": (
            "STANDARD_JACKKNIFE_ASSUMES_INDEPENDENT_CENSORING_C_IND_X"
            + (";HIGH_CENSOR_RATE_GT_40PCT" if censor_rate > 0.40 else "")
        ),
    }


@dataclass(frozen=True)
class CauseSpecificCoxModel:
    """Single cause-specific L2-penalized group-stratified Cox PH sub-model."""

    event_code: int
    feature_names: Tuple[str, ...]
    feature_means: Tuple[float, ...]
    feature_stds: Tuple[float, ...]
    beta: Tuple[float, ...]
    l2_penalty: float
    converged: bool
    iterations: int
    group_baselines: Dict[str, Tuple[Tuple[int, float], ...]]
    global_baseline: Tuple[Tuple[int, float], ...]
    min_group_events: int

    def _linear_predictor(self, features: Dict[str, float]) -> float:
        eta = 0.0
        for name, mu, sd, b in zip(self.feature_names, self.feature_means, self.feature_stds, self.beta):
            if name not in features:
                raise SurvivalDataValidationError(f"COX_PREDICT_MISSING_FEATURE:{name}")
            raw_val = features[name]
            if raw_val is None or isinstance(raw_val, bool):
                raise SurvivalDataValidationError(f"COX_PREDICT_INVALID_FEATURE:{name}={raw_val!r}")
            try:
                val = float(raw_val)
            except (TypeError, ValueError) as exc:
                raise SurvivalDataValidationError(f"COX_PREDICT_NON_NUMERIC_FEATURE:{name}={raw_val!r}") from exc
            if not math.isfinite(val):
                raise SurvivalDataValidationError(f"COX_PREDICT_NON_FINITE_FEATURE:{name}={val!r}")
            z = (val - mu) / sd
            eta += b * z
        if not math.isfinite(eta):
            raise SurvivalDataValidationError(f"COX_PREDICT_NON_FINITE_ETA:event={self.event_code}")
        return max(-_ETA_CLIP, min(_ETA_CLIP, eta))

    def baseline_increments(self, group_key: str) -> Tuple[Tuple[Tuple[int, float], ...], bool]:
        if group_key in self.group_baselines:
            return self.group_baselines[group_key], False
        return self.global_baseline, True


def _cox_objective_grad_hess(
    beta: Sequence[float],
    groups_data: Sequence[Dict[str, Any]],
    l2_penalty: float,
    p: int,
) -> Tuple[float, List[float], List[List[float]]]:
    """Exact Breslow penalized partial log-likelihood, gradient, and negative Hessian."""
    ll = -0.5 * l2_penalty * sum(b * b for b in beta)
    grad = [-l2_penalty * b for b in beta]
    # Negative Hessian (information matrix, positive definite when l2_penalty > 0)
    info = [[l2_penalty if i == j else 0.0 for j in range(p)] for i in range(p)]

    for gd in groups_data:
        z_rows: List[List[float]] = gd["z_rows"]
        times: List[int] = gd["times"]
        events: List[int] = gd["events"]
        event_times: List[int] = gd["event_times"]
        d_count: Dict[int, int] = gd["d_count"]
        d_sum_z: Dict[int, List[float]] = gd["d_sum_z"]
        n_g = len(z_rows)
        if n_g == 0 or not event_times:
            continue

        # Sort descending by time so risk set accumulates in O(n_g * p)
        order = gd["desc_order"]
        s0 = 0.0
        s1 = [0.0] * p
        s2 = [[0.0] * p for _ in range(p)]

        idx = 0
        # Walk distinct event times from largest to smallest
        for t_ev in reversed(event_times):
            while idx < n_g and times[order[idx]] >= t_ev:
                row_i = order[idx]
                zi = z_rows[row_i]
                eta = 0.0
                for j in range(p):
                    eta += beta[j] * zi[j]
                eta = max(-_ETA_CLIP, min(_ETA_CLIP, eta))
                w = math.exp(eta)
                s0 += w
                for j in range(p):
                    wz = w * zi[j]
                    s1[j] += wz
                    for m in range(j, p):
                        s2[j][m] += wz * zi[m]
                idx += 1

            d = d_count[t_ev]
            if d <= 0 or s0 <= 1e-30:
                continue
            sum_z = d_sum_z[t_ev]
            # Linear part of partial log-likelihood
            for j in range(p):
                ll += beta[j] * sum_z[j]
                grad[j] += sum_z[j] - d * (s1[j] / s0)
            ll -= d * math.log(s0)

            inv_s0 = 1.0 / s0
            mean_z = [s1[j] * inv_s0 for j in range(p)]
            for j in range(p):
                for m in range(j, p):
                    cov = s2[j][m] * inv_s0 - mean_z[j] * mean_z[m]
                    info[j][m] += d * cov
                    if m != j:
                        info[m][j] += d * cov

    return ll, grad, info


def _compute_breslow_increments(
    beta: Sequence[float],
    z_rows: Sequence[List[float]],
    times: Sequence[int],
    events: Sequence[int],
) -> Tuple[Tuple[int, float], ...]:
    """Compute discrete baseline cumulative hazard increments d_j / sum_{i in R(t_j)} exp(eta_i)."""
    n = len(z_rows)
    if n == 0:
        return ()
    order = sorted(range(n), key=lambda i: times[i], reverse=True)
    ev_counts: Dict[int, int] = defaultdict(int)
    for t, e in zip(times, events):
        if e == 1:
            ev_counts[int(t)] += 1
    if not ev_counts:
        return ()
    event_times = sorted(ev_counts.keys())

    s0 = 0.0
    idx = 0
    incs: List[Tuple[int, float]] = []
    for t_ev in reversed(event_times):
        while idx < n and times[order[idx]] >= t_ev:
            zi = z_rows[order[idx]]
            eta = max(-_ETA_CLIP, min(_ETA_CLIP, sum(b * z for b, z in zip(beta, zi))))
            s0 += math.exp(eta)
            idx += 1
        if s0 > 1e-30:
            incs.append((int(t_ev), ev_counts[t_ev] / s0))
    incs.reverse()
    return tuple(incs)


def _fit_single_grouped_cox(
    *,
    event_code: int,
    z_rows: List[List[float]],
    times: List[int],
    raw_events: List[int],
    groups: List[str],
    feature_names: Tuple[str, ...],
    feature_means: Tuple[float, ...],
    feature_stds: Tuple[float, ...],
    l2_penalty: float = 1.0,
    max_iter: int = 30,
    tol: float = 1e-7,
    min_group_events: int = 3,
) -> CauseSpecificCoxModel:
    p = len(feature_names)
    bin_events = [1 if int(e) == event_code else 0 for e in raw_events]
    total_events = sum(bin_events)

    if total_events == 0 or p == 0:
        zero_b = tuple(0.0 for _ in range(p))
        g_base = _compute_breslow_increments(zero_b, z_rows, times, bin_events)
        return CauseSpecificCoxModel(
            event_code=event_code,
            feature_names=feature_names,
            feature_means=feature_means,
            feature_stds=feature_stds,
            beta=zero_b,
            l2_penalty=l2_penalty,
            converged=True,
            iterations=0,
            group_baselines={},
            global_baseline=g_base,
            min_group_events=min_group_events,
        )

    by_group_idx: Dict[str, List[int]] = defaultdict(list)
    for idx, g in enumerate(groups):
        by_group_idx[g].append(idx)

    groups_data: List[Dict[str, Any]] = []
    for g_key, idxs in by_group_idx.items():
        g_z = [z_rows[i] for i in idxs]
        g_t = [times[i] for i in idxs]
        g_e = [bin_events[i] for i in idxs]
        d_count: Dict[int, int] = defaultdict(int)
        d_sum_z: Dict[int, List[float]] = defaultdict(lambda: [0.0] * p)
        for zi, ti, ei in zip(g_z, g_t, g_e):
            if ei == 1:
                d_count[ti] += 1
                sz = d_sum_z[ti]
                for j in range(p):
                    sz[j] += zi[j]
        ev_times = sorted(d_count.keys())
        desc_order = sorted(range(len(g_z)), key=lambda i: g_t[i], reverse=True)
        groups_data.append(
            {
                "group": g_key,
                "z_rows": g_z,
                "times": g_t,
                "events": g_e,
                "event_times": ev_times,
                "d_count": dict(d_count),
                "d_sum_z": dict(d_sum_z),
                "desc_order": desc_order,
            }
        )

    beta = [0.0] * p
    converged = False
    iters = 0
    for it in range(1, max_iter + 1):
        iters = it
        ll, grad, info = _cox_objective_grad_hess(beta, groups_data, l2_penalty, p)
        step = _solve_linear_system(info, grad)
        if step is None:
            break
        max_step = max(abs(s) for s in step)
        if max_step < tol:
            converged = True
            break
        # Backtracking Armijo line search
        slope = sum(g * s for g, s in zip(grad, step))
        alpha = 1.0
        accepted = False
        while alpha >= 1e-6:
            cand = [b + alpha * s for b, s in zip(beta, step)]
            if all(math.isfinite(x) for x in cand):
                cand_ll, _, _ = _cox_objective_grad_hess(cand, groups_data, l2_penalty, p)
                if math.isfinite(cand_ll) and cand_ll >= ll + 1e-4 * alpha * slope:
                    beta = cand
                    accepted = True
                    break
            alpha *= 0.5
        if not accepted:
            break
        if max(abs(alpha * s) for s in step) < tol:
            converged = True
            break

    # Compute group-stratified baselines (only groups with >= min_group_events; others fallback to global)
    group_baselines: Dict[str, Tuple[Tuple[int, float], ...]] = {}
    for gd in groups_data:
        if sum(gd["events"]) >= min_group_events:
            group_baselines[gd["group"]] = _compute_breslow_increments(
                beta, gd["z_rows"], gd["times"], gd["events"]
            )
    global_baseline = _compute_breslow_increments(beta, z_rows, times, bin_events)

    return CauseSpecificCoxModel(
        event_code=event_code,
        feature_names=feature_names,
        feature_means=feature_means,
        feature_stds=feature_stds,
        beta=tuple(round(b, 12) for b in beta),
        l2_penalty=l2_penalty,
        converged=converged,
        iterations=iters,
        group_baselines=group_baselines,
        global_baseline=global_baseline,
        min_group_events=min_group_events,
    )


class CompetingRisksGroupedCox:
    """Cause-specific L2-penalized group-stratified Cox competing-risks ensemble."""

    def __init__(
        self,
        *,
        l2_penalty: float = 2.0,
        max_iter: int = 30,
        min_group_events: int = 3,
    ) -> None:
        if l2_penalty <= 0:
            raise ValueError("l2_penalty must be > 0 for guaranteed convexity & numerical stability")
        self.l2_penalty = float(l2_penalty)
        self.max_iter = int(max_iter)
        self.min_group_events = int(min_group_events)
        self.feature_names: Tuple[str, ...] = ()
        self.feature_means: Tuple[float, ...] = ()
        self.feature_stds: Tuple[float, ...] = ()
        self.models: Dict[int, CauseSpecificCoxModel] = {}
        self.fitted_n: int = 0

    def fit(self, observations: Sequence[SurvivalObservation], *, split_role: str = "IS_TRAIN") -> "CompetingRisksGroupedCox":
        if split_role != "IS_TRAIN":
            raise ValueError(f"LEAKAGE_GUARD_COX_FIT_MUST_BE_IS_TRAIN: got {split_role!r}")
        if len(observations) < 5:
            raise ValueError("Need at least 5 IS_TRAIN observations to fit Grouped Cox")

        feat_names = tuple(sorted(observations[0].features.keys()))
        if not feat_names:
            raise ValueError("Observations must contain at least one causal scalar feature")

        n = len(observations)
        # Fail-closed validation on ALL IS_TRAIN feature values, durations & event codes (F-03)
        for o in observations:
            if o.duration_days is None or isinstance(o.duration_days, bool) or int(o.duration_days) <= 0:
                raise SurvivalDataValidationError(f"COX_FIT_INVALID_DURATION:obs={o.obs_id}:t={o.duration_days!r}")
            if int(o.event_code) not in (0, 1, 2, 3, 4):
                raise SurvivalDataValidationError(f"COX_FIT_INVALID_EVENT_CODE:obs={o.obs_id}:e={o.event_code!r}")
            for fn in feat_names:
                if fn not in o.features:
                    raise SurvivalDataValidationError(f"COX_FIT_MISSING_FEATURE:obs={o.obs_id}:feat={fn}")
                raw_v = o.features[fn]
                if raw_v is None or isinstance(raw_v, bool):
                    raise SurvivalDataValidationError(f"COX_FIT_INVALID_FEATURE:obs={o.obs_id}:feat={fn}:val={raw_v!r}")
                try:
                    fv = float(raw_v)
                except (TypeError, ValueError) as exc:
                    raise SurvivalDataValidationError(
                        f"COX_FIT_NON_NUMERIC_FEATURE:obs={o.obs_id}:feat={fn}:val={raw_v!r}"
                    ) from exc
                if not math.isfinite(fv):
                    raise SurvivalDataValidationError(
                        f"COX_FIT_NON_FINITE_FEATURE:obs={o.obs_id}:feat={fn}:val={fv!r}"
                    )

        means: List[float] = []
        stds: List[float] = []
        for fn in feat_names:
            vals = [float(o.features[fn]) for o in observations]
            mu = sum(vals) / float(n)
            var = sum((v - mu) ** 2 for v in vals) / max(1.0, float(n - 1))
            sd = math.sqrt(var)
            if not math.isfinite(mu) or not math.isfinite(sd):
                raise SurvivalDataValidationError(f"COX_FIT_NON_FINITE_SCALER:feat={fn}:mu={mu}:sd={sd}")
            means.append(mu)
            stds.append(sd if sd > 1e-8 else 1.0)

        z_rows: List[List[float]] = []
        times: List[int] = []
        raw_events: List[int] = []
        groups: List[str] = []
        for o in observations:
            z_row = [
                (float(o.features[fn]) - mu) / sd
                for fn, mu, sd in zip(feat_names, means, stds)
            ]
            if not all(math.isfinite(zv) for zv in z_row):
                raise SurvivalDataValidationError(f"COX_FIT_NON_FINITE_ZROW:obs={o.obs_id}")
            z_rows.append(z_row)
            times.append(int(o.duration_days))
            raw_events.append(int(o.event_code))
            groups.append(str(o.group_key))

        self.feature_names = feat_names
        self.feature_means = tuple(means)
        self.feature_stds = tuple(stds)
        self.fitted_n = n
        self.models = {}
        non_converged: List[int] = []
        for k in _EVENT_INTS:
            sub = _fit_single_grouped_cox(
                event_code=k,
                z_rows=z_rows,
                times=times,
                raw_events=raw_events,
                groups=groups,
                feature_names=self.feature_names,
                feature_means=self.feature_means,
                feature_stds=self.feature_stds,
                l2_penalty=self.l2_penalty,
                max_iter=self.max_iter,
                min_group_events=self.min_group_events,
            )
            self.models[k] = sub
            if not sub.converged or not all(math.isfinite(b) for b in sub.beta):
                non_converged.append(k)
        if non_converged:
            raise ModelConvergenceError(f"COX_FIT_FAILED_TO_CONVERGE:events={non_converged}:l2={self.l2_penalty}")
        return self

    def get_learned_parameters(self) -> Dict[str, Any]:
        """Expose auditable finite numeric parameters for leakage/retrain verification."""
        return {
            f"beta_event_{k}": list(m.beta) for k, m in sorted(self.models.items())
        }

    def parameter_sha256(self) -> str:
        raw = json.dumps(self.get_learned_parameters(), sort_keys=True).encode("utf-8")
        return hashlib.sha256(raw).hexdigest()

    def predict_multi_horizon(
        self,
        features: Dict[str, float],
        group_key: str,
        horizons: Sequence[int] = DEFAULT_HORIZONS,
    ) -> Dict[int, Dict[str, float]]:
        """Product-integral competing-risks CIF & exact RMST/RMTL across horizons.

        Mathematically guarantees at every horizon h:
          - 0 <= F_k(h), S(h) <= 1
          - S(h) + sum_k F_k(h) = 1.0 (to machine precision)
          - F_k(h1) <= F_k(h2) for h1 <= h2 (strict monotonicity)
          - RMST(h) + sum_k RMTL_k(h) = h
        """
        if not self.models:
            raise RuntimeError("CompetingRisksGroupedCox must be fitted before predict_multi_horizon")
        unconverged = [k for k, m in self.models.items() if not m.converged or not all(math.isfinite(b) for b in m.beta)]
        if unconverged:
            raise ModelConvergenceError(f"COX_PREDICT_BLOCKED_UNCONVERGED_MODEL:events={unconverged}")

        hzs = tuple(sorted(int(h) for h in horizons))
        max_h = max(hzs)

        # Gather discrete baseline increments up to max_h for each cause
        incs_by_t: Dict[int, Dict[int, float]] = defaultdict(dict)
        fallback_used = False
        for k in _EVENT_INTS:
            m = self.models[k]
            eta = m._linear_predictor(features)
            mult = math.exp(eta)
            base_incs, used_fb = m.baseline_increments(group_key)
            if used_fb:
                fallback_used = True
            for t_ev, d_lam in base_incs:
                if t_ev <= max_h and d_lam > 0.0:
                    incs_by_t[t_ev][k] = d_lam * mult

        # Step through integer days 1..max_h via product-integral
        s_curr = 1.0
        cif_curr: Dict[int, float] = {k: 0.0 for k in _EVENT_INTS}
        rmst_area = 0.0
        rmtl_area: Dict[int, float] = {k: 0.0 for k in _EVENT_INTS}

        out: Dict[int, Dict[str, float]] = {}
        hz_set = set(hzs)

        for day in range(1, max_h + 1):
            # Integral of right-continuous step function on [day-1, day) uses values at day-1
            rmst_area += s_curr
            for k in _EVENT_INTS:
                rmtl_area[k] += cif_curr[k]

            day_lams = incs_by_t.get(day)
            if day_lams:
                lam_tot = sum(day_lams.values())
                if lam_tot > 0.0:
                    jump_p = -math.expm1(-lam_tot)  # numerically accurate 1 - exp(-lam_tot)
                    for k, d_lam in day_lams.items():
                        cif_curr[k] += s_curr * jump_p * (d_lam / lam_tot)
                    s_curr *= math.exp(-lam_tot)

            if day in hz_set:
                out[day] = {
                    "p_tp": cif_curr[int(SurvivalEvent.TP)],
                    "p_sl": cif_curr[int(SurvivalEvent.SL)],
                    "p_timeout": cif_curr[int(SurvivalEvent.TIMEOUT)],
                    "p_trend_breakdown": cif_curr[int(SurvivalEvent.TREND_BREAKDOWN)],
                    "p_survival": s_curr,
                    "rmst_days": rmst_area,
                    "rmtl_tp_days": rmtl_area[int(SurvivalEvent.TP)],
                    "rmtl_sl_days": rmtl_area[int(SurvivalEvent.SL)],
                    "rmtl_timeout_days": rmtl_area[int(SurvivalEvent.TIMEOUT)],
                    "rmtl_trend_breakdown_days": rmtl_area[int(SurvivalEvent.TREND_BREAKDOWN)],
                    "group_fallback_used": 1.0 if fallback_used else 0.0,
                }
        return out


def predict_aalen_johansen_multi_horizon(
    curve: StepCurveResult,
    horizons: Sequence[int] = DEFAULT_HORIZONS,
) -> Dict[int, Dict[str, float]]:
    """Naive feature-free Aalen-Johansen baseline prediction across horizons."""
    out: Dict[int, Dict[str, float]] = {}
    for h in sorted(int(x) for x in horizons):
        out[h] = {
            "p_tp": curve.cif_at(int(SurvivalEvent.TP), h),
            "p_sl": curve.cif_at(int(SurvivalEvent.SL), h),
            "p_timeout": curve.cif_at(int(SurvivalEvent.TIMEOUT), h),
            "p_trend_breakdown": curve.cif_at(int(SurvivalEvent.TREND_BREAKDOWN), h),
            "p_survival": curve.survival_at(h),
            "rmst_days": curve.rmst(h),
            "rmtl_tp_days": curve.rmtl(int(SurvivalEvent.TP), h),
            "rmtl_sl_days": curve.rmtl(int(SurvivalEvent.SL), h),
            "rmtl_timeout_days": curve.rmtl(int(SurvivalEvent.TIMEOUT), h),
            "rmtl_trend_breakdown_days": curve.rmtl(int(SurvivalEvent.TREND_BREAKDOWN), h),
            "group_fallback_used": 0.0,
        }
    return out
