"""ARFEZ AI v7.1 — P1-6 SPY Total Return & Equal-Weight Universe Benchmarks (Section 81.4)."""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence


def _annualized_sharpe(returns: Sequence[float], periods_per_year: float = 252.0) -> float:
    n = len(returns)
    if n < 2:
        return 0.0
    mean_r = sum(returns) / n
    var = sum((r - mean_r) ** 2 for r in returns) / (n - 1)
    std = math.sqrt(var)
    return (mean_r / std) * math.sqrt(periods_per_year) if std > 1e-12 else 0.0


def _annualized_sortino(returns: Sequence[float], periods_per_year: float = 252.0) -> float:
    n = len(returns)
    if n < 2:
        return 0.0
    mean_r = sum(returns) / n
    downside = [min(0.0, r) ** 2 for r in returns]
    dd_var = sum(downside) / n
    dd_std = math.sqrt(dd_var)
    return (mean_r / dd_std) * math.sqrt(periods_per_year) if dd_std > 1e-12 else 0.0


def _cumulative_return(returns: Sequence[float]) -> float:
    eq = 1.0
    for r in returns:
        eq *= 1.0 + float(r)
    return eq - 1.0


def _max_drawdown(returns: Sequence[float]) -> float:
    eq = 1.0
    peak = 1.0
    max_dd = 0.0
    for r in returns:
        eq *= 1.0 + float(r)
        if eq > peak:
            peak = eq
        dd = (eq - peak) / peak if peak > 0 else 0.0
        if dd < max_dd:
            max_dd = dd
    return max_dd


def _metrics_for_series(returns: Sequence[float], status: str = "OK") -> Dict[str, Any]:
    return {
        "status": status,
        "observation_count": len(returns),
        "net_cumulative_return": round(_cumulative_return(returns), 6),
        "sharpe_annualized": round(_annualized_sharpe(returns), 4),
        "sortino_annualized": round(_annualized_sortino(returns), 4),
        "max_drawdown": round(_max_drawdown(returns), 4),
    }


def evaluate_spy_benchmark(
    spy_daily_total_returns: Sequence[Dict[str, Any]],
    *,
    oos_dates: Sequence[str],
    cost_rate_per_rebalance: float = 0.0005,
) -> Dict[str, Any]:
    """Evaluate SPY Total Return net of initial entry/exit cost over exact OOS dates."""
    by_date = {str(r["date"]): float(r["total_return"]) for r in spy_daily_total_returns if r.get("total_return") is not None}
    aligned: List[float] = []
    missing = 0
    for idx, d in enumerate(oos_dates):
        if d not in by_date:
            missing += 1
            continue
        r = by_date[d]
        if idx == 0 or idx == len(oos_dates) - 1:
            r -= float(cost_rate_per_rebalance)
        aligned.append(r)
    if not aligned:
        return {"status": "BENCHMARK_LIMITED_DATA", "missing_dates": missing, "net_cumulative_return": None}
    status = "BENCHMARK_LIMITED_DATA" if missing > 0 else "OK"
    out = _metrics_for_series(aligned, status=status)
    out["missing_dates"] = missing
    return out


def evaluate_equal_weight_benchmark(
    bars_by_date: Dict[str, List[Dict[str, Any]]],
    *,
    oos_dates: Sequence[str],
    cost_rate_per_side: float = 0.0005,
) -> Dict[str, Any]:
    """Monthly-rebalanced equal-weight active-universe net benchmark (Section 81.4).

    Expects each item in bars_by_date[d] to have {"symbol": ..., "total_return": float}.
    Delisted stocks remain in the month with their final recorded return and roll out next rebalance.
    """
    ordered_dates = sorted(oos_dates)
    if not ordered_dates:
        return {"status": "BENCHMARK_LIMITED_DATA", "net_cumulative_return": None}

    active_weights: Dict[str, float] = {}
    prev_month: Optional[str] = None
    daily_returns: List[float] = []
    missing_days = 0

    for d in ordered_dates:
        month_key = d[:7]
        day_rows = {str(r["symbol"]): float(r["total_return"]) for r in bars_by_date.get(d, []) if r.get("total_return") is not None}
        if not day_rows:
            missing_days += 1
            continue

        rebalance_cost = 0.0
        if month_key != prev_month or not active_weights:
            target_n = len(day_rows)
            new_weights = {sym: 1.0 / target_n for sym in day_rows.keys()}
            all_syms = set(active_weights.keys()) | set(new_weights.keys())
            turnover = 0.5 * sum(abs(new_weights.get(s, 0.0) - active_weights.get(s, 0.0)) for s in all_syms)
            rebalance_cost = turnover * (2.0 * float(cost_rate_per_side)) if active_weights else float(cost_rate_per_side)
            active_weights = new_weights
            prev_month = month_key

        port_r = sum(w * day_rows.get(sym, 0.0) for sym, w in active_weights.items()) - rebalance_cost
        daily_returns.append(port_r)

        # Drift weights by realized returns (delisted symbol without next-day quote stays at 0.0 until rebalance)
        gross_end = {sym: w * (1.0 + day_rows.get(sym, 0.0)) for sym, w in active_weights.items()}
        total_eq = sum(gross_end.values())
        if total_eq > 0:
            active_weights = {sym: v / total_eq for sym, v in gross_end.items()}

    if not daily_returns:
        return {"status": "BENCHMARK_LIMITED_DATA", "missing_dates": missing_days, "net_cumulative_return": None}
    status = "BENCHMARK_LIMITED_DATA" if missing_days > 0 else "OK"
    out = _metrics_for_series(daily_returns, status=status)
    out["missing_dates"] = missing_days
    out["rebalance_frequency"] = "MONTHLY_FIRST_TRADING_DAY"
    return out


def compare_strategy_to_benchmarks(
    strategy_returns: Sequence[float],
    *,
    spy_result: Dict[str, Any],
    equal_weight_result: Dict[str, Any],
) -> Dict[str, Any]:
    """Compare strategy net return & Sortino against both SPY and Equal-Weight benchmarks."""
    strat = _metrics_for_series(strategy_returns, status="OK")
    spy_ret = spy_result.get("net_cumulative_return")
    spy_sor = spy_result.get("sortino_annualized")
    eqw_ret = equal_weight_result.get("net_cumulative_return")
    eqw_sor = equal_weight_result.get("sortino_annualized")

    beats_spy = (
        spy_ret is not None
        and spy_sor is not None
        and strat["net_cumulative_return"] > spy_ret
        and strat["sortino_annualized"] > spy_sor
    )
    beats_eqw = (
        eqw_ret is not None
        and eqw_sor is not None
        and strat["net_cumulative_return"] > eqw_ret
        and strat["sortino_annualized"] > eqw_sor
    )
    return {
        "strategy": strat,
        "spy": spy_result,
        "equal_weight": equal_weight_result,
        "excess_return_vs_spy": round(strat["net_cumulative_return"] - spy_ret, 6) if spy_ret is not None else None,
        "excess_sortino_vs_spy": round(strat["sortino_annualized"] - spy_sor, 4) if spy_sor is not None else None,
        "excess_return_vs_eqw": round(strat["net_cumulative_return"] - eqw_ret, 6) if eqw_ret is not None else None,
        "excess_sortino_vs_eqw": round(strat["sortino_annualized"] - eqw_sor, 4) if eqw_sor is not None else None,
        "beats_spy": beats_spy,
        "beats_equal_weight": beats_eqw,
        "beats_both_benchmarks": beats_spy and beats_eqw,
    }
