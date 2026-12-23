"""ARFEZ AI v7.1 — P1-7 Statistical Validation Suite (pure Python 3.11 stdlib, deterministic).

Implements:
  - Autocorrelation lags & Newey-West HAC SE / t-stat / 95% CI
  - Moving Block Bootstrap (B=10,000, L_block=20) with fast block prefix summaries
  - Benjamini-Hochberg FDR multiple-testing adjustment
  - Deflated Sharpe Ratio (Bailey & Lopez de Prado 2014)
  - Probability of Backtest Overfitting (CSCV PBO) with optional purge buffer
"""
from __future__ import annotations

import itertools
import math
import random
import statistics
from typing import Any, Dict, List, Optional, Sequence, Tuple

EULER_MASCHERONI = 0.5772156649015329


def _norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def _norm_ppf(p: float) -> float:
    """Acklam rational approximation to inverse standard normal CDF."""
    if p <= 0.0:
        return -8.0
    if p >= 1.0:
        return 8.0
    a = (-3.969683028665376e01, 2.209460984245205e02, -2.759285104469687e02, 1.383577518672690e02, -3.066479806614716e01, 2.506628277459239e00)
    b = (-5.447609879822406e01, 1.615858368580409e02, -1.556989798598866e02, 6.680131188771972e01, -1.328068155288572e01)
    c = (-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e00, -2.549732539343734e00, 4.374664141464968e00, 2.938163982698783e00)
    d = (7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e00, 3.754408661907416e00)
    plow = 0.02425
    phigh = 1.0 - plow
    if p < plow:
        q = math.sqrt(-2.0 * math.log(p))
        return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)
    if p <= phigh:
        q = p - 0.5
        r = q * q
        return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1.0)
    q = math.sqrt(-2.0 * math.log(1.0 - p))
    return -(((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1.0)


def _sample_moments(returns: Sequence[float]) -> Tuple[float, float, float, float]:
    """Return (mean, std_sample, skew, kurtosis_raw_normal_eq_3)."""
    n = len(returns)
    if n < 2:
        return 0.0, 0.0, 0.0, 3.0
    mean_r = sum(returns) / n
    devs = [r - mean_r for r in returns]
    m2 = sum(x * x for x in devs) / n
    var_s = sum(x * x for x in devs) / (n - 1)
    std_s = math.sqrt(var_s)
    if m2 <= 1e-18:
        return mean_r, 0.0, 0.0, 3.0
    m3 = sum(x ** 3 for x in devs) / n
    m4 = sum(x ** 4 for x in devs) / n
    skew = m3 / (m2 ** 1.5)
    kurt = m4 / (m2 ** 2.0)
    return mean_r, std_s, skew, kurt


def _annualized_sharpe(returns: Sequence[float], periods_per_year: float = 252.0) -> float:
    mean_r, std_s, _, _ = _sample_moments(returns)
    if std_s <= 1e-12:
        return 0.0
    return (mean_r / std_s) * math.sqrt(periods_per_year)


def compute_autocorrelations(returns: Sequence[float], max_lag: Optional[int] = None) -> List[float]:
    """Compute sample autocorrelations rho_1..rho_K for Bartlett/Newey-West lag selection."""
    n = len(returns)
    if n < 4:
        return []
    lag_k = max_lag if max_lag is not None else max(1, int(math.floor(4.0 * ((n / 100.0) ** (2.0 / 9.0)))))
    lag_k = max(1, min(lag_k, n - 2))
    mean_r = sum(returns) / n
    devs = [r - mean_r for r in returns]
    denom = sum(x * x for x in devs)
    if denom <= 1e-18:
        return [0.0] * lag_k
    lags: List[float] = []
    for k in range(1, lag_k + 1):
        num = sum(devs[t] * devs[t - k] for t in range(k, n))
        lags.append(round(num / denom, 6))
    return lags


def compute_newey_west_hac(
    returns: Sequence[float],
    *,
    max_lag: Optional[int] = None,
    periods_per_year: float = 252.0,
) -> Dict[str, Any]:
    """Compute Newey-West HAC long-run variance, effective sample size N_eff & Sharpe CI."""
    n = len(returns)
    if n < 4:
        return {"status": "INSUFFICIENT_SAMPLE", "n_obs": n}
    mean_r, std_s, _, _ = _sample_moments(returns)
    devs = [r - mean_r for r in returns]
    gamma_0 = sum(x * x for x in devs) / n
    lags = compute_autocorrelations(returns, max_lag=max_lag)
    k_max = len(lags)

    nw_sum = 0.0
    neff_sum = 0.0
    for idx, rho in enumerate(lags):
        k = idx + 1
        w = 1.0 - (k / (k_max + 1.0))
        gamma_k = sum(devs[t] * devs[t - k] for t in range(k, n)) / n
        nw_sum += 2.0 * w * gamma_k
        neff_sum += 2.0 * w * rho

    omega_raw = gamma_0 + nw_sum
    floored = omega_raw <= 1e-18
    omega = max(omega_raw, gamma_0 * 0.1, 1e-18) if floored else omega_raw
    se_mean = math.sqrt(omega / n)
    t_mean_hac = mean_r / se_mean if se_mean > 0 else 0.0

    n_eff = float(n) / max(1.0 + neff_sum, 1.0)
    years_t = n / float(periods_per_year)
    sr_ann = (mean_r / std_s) * math.sqrt(periods_per_year) if std_s > 1e-12 else 0.0
    lo_se = math.sqrt((1.0 + 0.5 * (sr_ann ** 2)) / max(years_t, 1e-6))
    hac_mult = math.sqrt(n / max(n_eff, 1.0))
    se_sharpe_hac = lo_se * hac_mult
    t_sharpe_hac = sr_ann / se_sharpe_hac if se_sharpe_hac > 0 else 0.0

    return {
        "status": "OK",
        "n_obs": n,
        "max_lag": k_max,
        "autocorr_lags": lags,
        "n_eff": round(n_eff, 2),
        "mean_daily": round(mean_r, 8),
        "se_mean_hac": round(se_mean, 8),
        "t_stat_mean_hac": round(t_mean_hac, 4),
        "sharpe_annualized": round(sr_ann, 4),
        "se_sharpe_iid_lo": round(lo_se, 4),
        "se_sharpe_hac": round(se_sharpe_hac, 4),
        "t_stat_sharpe_hac": round(t_sharpe_hac, 4),
        "ci_95_low_hac": round(sr_ann - 1.96 * se_sharpe_hac, 4),
        "ci_95_high_hac": round(sr_ann + 1.96 * se_sharpe_hac, 4),
        "variance_floored": floored,
    }


def compute_moving_block_bootstrap(
    returns: Sequence[float],
    *,
    block_length: int = 20,
    n_boot: int = 10000,
    seed: int = 42,
    periods_per_year: float = 252.0,
) -> Dict[str, Any]:
    """Deterministic zero-alpha Moving Block Bootstrap (B=10,000, L_block=20)."""
    n = len(returns)
    if n < 4 or n_boot < 10:
        return {"status": "INSUFFICIENT_SAMPLE", "n_obs": n}
    blk = max(1, min(int(block_length), n))
    mean_obs, _, _, _ = _sample_moments(returns)
    sr_obs = _annualized_sharpe(returns, periods_per_year=periods_per_year)
    sqrt_ppy = math.sqrt(periods_per_year)

    def _build_block_summaries(series: Sequence[float]) -> List[Tuple[float, float, int]]:
        out: List[Tuple[float, float, int]] = []
        for s in range(0, n - blk + 1):
            sl = series[s : s + blk]
            bsum = sum(sl)
            bsq = sum(x * x for x in sl)
            bpos = sum(1 for x in sl if x > 0)
            out.append((bsum, bsq, bpos))
        return out

    obs_blocks = _build_block_summaries(returns)
    centered = [r - mean_obs for r in returns]
    null_blocks = _build_block_summaries(centered)
    n_blocks_avail = len(obs_blocks)
    n_draws = max(1, int(math.ceil(n / blk)))
    eff_len = float(n_draws * blk)

    rng = random.Random(seed)
    boot_sharpes: List[float] = []
    boot_win_rates: List[float] = []
    null_ge_obs = 0

    for _ in range(n_boot):
        s_o = sq_o = p_o = 0.0
        s_n = sq_n = 0.0
        for _d in range(n_draws):
            idx = rng.randrange(n_blocks_avail)
            bo = obs_blocks[idx]
            bn = null_blocks[idx]
            s_o += bo[0]
            sq_o += bo[1]
            p_o += bo[2]
            s_n += bn[0]
            sq_n += bn[1]

        m_o = s_o / eff_len
        var_o = max(0.0, (sq_o / eff_len) - (m_o * m_o))
        sr_o = (m_o / math.sqrt(var_o)) * sqrt_ppy if var_o > 1e-18 else 0.0
        boot_sharpes.append(sr_o)
        boot_win_rates.append(p_o / eff_len)

        m_n = s_n / eff_len
        var_n = max(0.0, (sq_n / eff_len) - (m_n * m_n))
        sr_n = (m_n / math.sqrt(var_n)) * sqrt_ppy if var_n > 1e-18 else 0.0
        if sr_n >= sr_obs:
            null_ge_obs += 1

    boot_sharpes.sort()
    boot_win_rates.sort()
    lo_idx = max(0, int(0.025 * (n_boot - 1)))
    hi_idx = min(n_boot - 1, int(0.975 * (n_boot - 1)))
    p_val = (null_ge_obs + 1.0) / (n_boot + 1.0)

    return {
        "status": "OK",
        "n_obs": n,
        "block_length": blk,
        "n_boot": n_boot,
        "seed": seed,
        "observed_sharpe": round(sr_obs, 4),
        "p_value_null_alpha": round(p_val, 6),
        "sharpe_ci_95_low": round(boot_sharpes[lo_idx], 4),
        "sharpe_ci_95_high": round(boot_sharpes[hi_idx], 4),
        "win_rate_ci_95_low": round(boot_win_rates[lo_idx], 4),
        "win_rate_ci_95_high": round(boot_win_rates[hi_idx], 4),
    }


def compute_fdr_bh(p_values: Sequence[float]) -> List[float]:
    """Benjamini-Hochberg FDR adjustment preserving original order."""
    m = len(p_values)
    if m == 0:
        return []
    indexed = sorted(enumerate(float(p) for p in p_values), key=lambda x: x[1])
    adjusted = [0.0] * m
    running_min = 1.0
    for rank_rev in range(m - 1, -1, -1):
        orig_idx, p_val = indexed[rank_rev]
        rank = rank_rev + 1
        adj = min(running_min, p_val * m / rank)
        running_min = adj
        adjusted[orig_idx] = round(max(0.0, min(1.0, adj)), 6)
    return adjusted


def compute_deflated_sharpe_ratio(
    observed_sharpe_annual: float,
    *,
    n_obs: int,
    n_trials: int = 1,
    skew: float = 0.0,
    kurtosis: float = 3.0,
    n_eff: Optional[float] = None,
    periods_per_year: float = 252.0,
) -> Dict[str, Any]:
    """Bailey & Lopez de Prado (2014) Deflated Sharpe Ratio & spec SR_obs - E[max SR_random]."""
    n_used = float(n_eff if n_eff is not None and n_eff > 2 else n_obs)
    if n_used <= 2:
        return {"status": "INSUFFICIENT_SAMPLE", "dsr_prob": None, "sr_minus_emax_annual": None}

    sqrt_ppy = math.sqrt(periods_per_year)
    sr_daily = float(observed_sharpe_annual) / sqrt_ppy
    m_trials = max(1, int(n_trials))
    sr_std_daily = 1.0 / math.sqrt(max(n_used - 1.0, 1.0))

    if m_trials >= 2:
        z1 = _norm_ppf(1.0 - (1.0 / m_trials))
        z2 = _norm_ppf(1.0 - (1.0 / (m_trials * math.e)))
        e_max_sr_daily = sr_std_daily * ((1.0 - EULER_MASCHERONI) * z1 + EULER_MASCHERONI * z2)
    else:
        e_max_sr_daily = 0.0

    non_norm = 1.0 - float(skew) * sr_daily + ((float(kurtosis) - 1.0) / 4.0) * (sr_daily ** 2)
    denom = math.sqrt(max(non_norm, 1e-9))
    z_stat = ((sr_daily - e_max_sr_daily) * math.sqrt(max(n_used - 1.0, 1.0))) / denom
    dsr_prob = _norm_cdf(z_stat)
    sr_minus_emax_annual = float(observed_sharpe_annual) - (e_max_sr_daily * sqrt_ppy)

    return {
        "status": "OK",
        "n_obs": int(n_obs),
        "n_eff_used": round(n_used, 2),
        "n_trials": m_trials,
        "observed_sharpe_annual": round(float(observed_sharpe_annual), 4),
        "expected_max_random_sharpe_annual": round(e_max_sr_daily * sqrt_ppy, 4),
        "sr_minus_emax_annual": round(sr_minus_emax_annual, 4),
        "dsr_z_stat": round(z_stat, 4),
        "dsr_prob": round(dsr_prob, 6),
        "passes_dsr_min_0": sr_minus_emax_annual >= 0.0,
    }


def compute_cscv_pbo(
    strategy_returns_matrix: Sequence[Sequence[float]],
    *,
    n_slices: int = 16,
    purge_bars: int = 0,
    embargo_bars: Optional[int] = None,
    max_combinations: int = 252,
    seed: int = 42,
    periods_per_year: float = 252.0,
) -> Dict[str, Any]:
    """Lopez de Prado Combinatorially Symmetric Cross-Validation (CSCV) PBO with bidirectional purge & embargo."""
    m = len(strategy_returns_matrix)
    if m < 2:
        return {"status": "INSUFFICIENT_STRATEGIES", "pbo": None, "passes_pbo_lt_050": False}
    t_len = len(strategy_returns_matrix[0])
    if any(len(row) != t_len for row in strategy_returns_matrix):
        raise ValueError("All strategy return series in matrix must have equal length")

    s_even = int(n_slices)
    if s_even < 4 or s_even % 2 != 0:
        raise ValueError("n_slices must be an even integer >= 4")
    if purge_bars < 0:
        raise ValueError("purge_bars must be >= 0")
    eff_embargo = int(purge_bars) if embargo_bars is None else int(embargo_bars)
    if eff_embargo < 0:
        raise ValueError("embargo_bars must be >= 0")

    slice_len = t_len // s_even
    if slice_len < 2:
        return {"status": "INSUFFICIENT_SAMPLE", "pbo": None, "passes_pbo_lt_050": False}
    # Fail closed if purge+embargo would erase an IS slice adjacent to OOS on both sides
    if (purge_bars + eff_embargo) >= slice_len:
        return {
            "status": "INSUFFICIENT_SLICE_LENGTH_FOR_PURGE_EMBARGO",
            "slice_len": slice_len,
            "purge_bars": int(purge_bars),
            "embargo_bars": eff_embargo,
            "pbo": None,
            "passes_pbo_lt_050": False,
        }

    # Build slices (strategy -> slice_idx -> returns list)
    slices: List[List[Sequence[float]]] = []
    for row in strategy_returns_matrix:
        slices.append([row[i * slice_len : (i + 1) * slice_len] for i in range(s_even)])

    all_combos = list(itertools.combinations(range(s_even), s_even // 2))
    exact_cscv = len(all_combos) <= max_combinations
    if not exact_cscv:
        rng = random.Random(seed)
        combos = rng.sample(all_combos, max_combinations)
    else:
        combos = all_combos

    logits: List[float] = []
    underperform_count = 0
    purge_applied_segments = 0
    embargo_applied_segments = 0

    for is_idx in combos:
        is_set = set(is_idx)
        oos_idx = [i for i in range(s_even) if i not in is_set]

        is_sharpes: List[float] = []
        oos_sharpes: List[float] = []
        for s_i in range(m):
            is_vals: List[float] = []
            for bi in is_idx:
                seg = slices[s_i][bi]
                # Pre-OOS purge: trim tail of IS slice immediately before an OOS slice
                trim_tail = purge_bars if (purge_bars > 0 and (bi + 1) < s_even and (bi + 1) not in is_set) else 0
                # Post-OOS embargo: trim head of IS slice immediately after an OOS slice
                trim_head = eff_embargo if (eff_embargo > 0 and (bi - 1) >= 0 and (bi - 1) not in is_set) else 0
                if trim_tail > 0 and s_i == 0:
                    purge_applied_segments += 1
                if trim_head > 0 and s_i == 0:
                    embargo_applied_segments += 1
                end_pos = len(seg) - trim_tail if trim_tail > 0 else len(seg)
                seg_clean = seg[trim_head:end_pos]
                if not seg_clean:
                    raise ValueError(
                        f"CSCV slice {bi} became empty after purge={trim_tail}, embargo={trim_head}"
                    )
                is_vals.extend(seg_clean)
            oos_vals: List[float] = []
            for bo in oos_idx:
                oos_vals.extend(slices[s_i][bo])
            is_sharpes.append(_annualized_sharpe(is_vals, periods_per_year=periods_per_year))
            oos_sharpes.append(_annualized_sharpe(oos_vals, periods_per_year=periods_per_year))

        best_is_idx = max(range(m), key=lambda k: is_sharpes[k])
        oos_best = oos_sharpes[best_is_idx]
        # Rank of best IS strategy in OOS (average ties handled simply via count < + 0.5*eq)
        lt = sum(1 for v in oos_sharpes if v < oos_best)
        eq = sum(1 for v in oos_sharpes if v == oos_best)
        rank = lt + 0.5 * (eq - 1)
        w_bar = (rank + 1.0) / (m + 1.0)
        w_bar = max(1e-6, min(1.0 - 1e-6, w_bar))
        lam = math.log(w_bar / (1.0 - w_bar))
        logits.append(lam)
        if lam <= 0.0:
            underperform_count += 1

    pbo = underperform_count / len(logits)
    return {
        "status": "OK",
        "strategy_count": m,
        "n_slices": s_even,
        "slice_len": slice_len,
        "combinations_evaluated": len(logits),
        "exact_cscv": exact_cscv,
        "purge_bars": int(purge_bars),
        "embargo_bars": eff_embargo,
        "bidirectional_purge_embargo": (purge_bars > 0 and eff_embargo > 0),
        "purge_applied_segments": purge_applied_segments,
        "embargo_applied_segments": embargo_applied_segments,
        "pbo": round(pbo, 6),
        "median_logit": round(statistics.median(logits), 4),
        "passes_pbo_lt_050": pbo < 0.50,
    }


def evaluate_statistical_suite(
    returns: Sequence[float],
    *,
    n_trials: Optional[int] = None,
    trial_p_values: Optional[Sequence[float]] = None,
    observed_trial_index: int = 0,
    block_length: int = 20,
    n_boot: int = 10000,
    seed: int = 42,
    strategy_matrix: Optional[Sequence[Sequence[float]]] = None,
    pbo_slices: int = 10,
    purge_bars: int = 0,
    embargo_bars: Optional[int] = None,
) -> Dict[str, Any]:
    """Run HAC, Moving Block Bootstrap, real-vector BH FDR, DSR, and bidirectional-purge CSCV PBO.

    Fail-closed contract:
      - If both n_trials and trial_p_values are provided, n_trials MUST equal len(trial_p_values).
      - observed_trial_index MUST be within [0, len(trial_p_values)).
      - When n_trials > 1 and trial_p_values is missing, FDR is NOT fabricated and
        multiple_testing_verified is strictly False.
    """
    if n_trials is not None:
        if isinstance(n_trials, bool) or not isinstance(n_trials, int) or n_trials < 1:
            raise ValueError(f"n_trials must be a positive integer, got {n_trials!r}")

    validated_ps: Optional[List[float]] = None
    if trial_p_values is not None:
        if len(trial_p_values) == 0:
            raise ValueError("trial_p_values must not be empty when provided")
        validated_ps = []
        for idx, pv in enumerate(trial_p_values):
            val = float(pv)
            if not math.isfinite(val) or not (0.0 <= val <= 1.0):
                raise ValueError(f"trial_p_values[{idx}] out of [0, 1] range: {pv}")
            validated_ps.append(val)
        if not (0 <= observed_trial_index < len(validated_ps)):
            raise ValueError(
                f"observed_trial_index ({observed_trial_index}) out of bounds for {len(validated_ps)} trial_p_values"
            )
        if n_trials is not None and n_trials != len(validated_ps):
            raise ValueError(
                f"TRIAL_COUNT_MISMATCH: n_trials ({n_trials}) != len(trial_p_values) ({len(validated_ps)})"
            )
        eff_trials = len(validated_ps)
    else:
        eff_trials = n_trials if n_trials is not None else 1

    hac = compute_newey_west_hac(returns)
    boot = compute_moving_block_bootstrap(returns, block_length=block_length, n_boot=n_boot, seed=seed)
    _, _, skew, kurt = _sample_moments(returns)
    dsr = compute_deflated_sharpe_ratio(
        observed_sharpe_annual=hac.get("sharpe_annualized", 0.0) if hac.get("status") == "OK" else 0.0,
        n_obs=len(returns),
        n_trials=eff_trials,
        skew=skew,
        kurtosis=kurt,
        n_eff=hac.get("n_eff"),
    )

    p_raw = boot.get("p_value_null_alpha")
    fdr_status: str
    fdr_p_values: Optional[List[float]] = None
    fdr_adjusted_p_value: Optional[float] = None
    multiple_testing_verified = False
    dsr_reliability_status = "UNVERIFIED_MISSING_TRIAL_P_VALUES"

    if validated_ps is not None:
        fdr_p_values = compute_fdr_bh(validated_ps)
        fdr_adjusted_p_value = fdr_p_values[observed_trial_index]
        fdr_status = "COMPUTED_FROM_TRIAL_P_VALUES"
        multiple_testing_verified = True
        dsr_reliability_status = "TRIAL_COUNT_CONSISTENT"
    elif eff_trials == 1 and p_raw is not None:
        fdr_p_values = [round(float(p_raw), 6)]
        fdr_adjusted_p_value = fdr_p_values[0]
        fdr_status = "SINGLE_TRIAL_UNADJUSTED"
        multiple_testing_verified = True
        dsr_reliability_status = "SINGLE_TRIAL_DIAGNOSTIC"
    else:
        # Never duplicate [p_raw] * n_trials (that produces a mathematical no-op under BH FDR).
        fdr_status = "NOT_COMPUTED_MISSING_TRIAL_P_VALUES"
        multiple_testing_verified = False
        dsr_reliability_status = "UNVERIFIED_MISSING_TRIAL_P_VALUES"

    dsr_out = dict(dsr)
    dsr_out["reliability_status"] = dsr_reliability_status
    dsr_out["multiple_testing_verified"] = multiple_testing_verified

    pbo = (
        compute_cscv_pbo(
            strategy_matrix,
            n_slices=pbo_slices,
            purge_bars=purge_bars,
            embargo_bars=embargo_bars,
            seed=seed,
        )
        if strategy_matrix is not None and len(strategy_matrix) >= 2
        else {"status": "NOT_COMPUTED_SINGLE_STRATEGY", "pbo": None, "passes_pbo_lt_050": None}
    )
    return {
        "trial_count_used": eff_trials,
        "trial_count_consistent": True,
        "multiple_testing_verified": multiple_testing_verified,
        "newey_west_hac": hac,
        "block_bootstrap": boot,
        "fdr_status": fdr_status,
        "fdr_p_values": fdr_p_values,
        "fdr_adjusted_p_value": fdr_adjusted_p_value,
        "passes_permutation_p_lt_005": (fdr_adjusted_p_value < 0.05) if fdr_adjusted_p_value is not None else None,
        "dsr": dsr_out,
        "pbo": pbo,
        "odr_11_status": "OWNER_DECISION_REQUIRED",
    }
