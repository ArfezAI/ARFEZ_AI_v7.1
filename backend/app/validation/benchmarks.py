"""ARFEZ AI v7.1 — P1-6 SPY Total Return & Equal-Weight Universe Benchmarks (Section 81.4).

No silent 0% return assumptions for missing/delisted holdings; SPY entry/exit costs
apply to the actual first and last aligned trading dates even when edge dates are missing.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Set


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
    """Evaluate SPY Total Return net of entry/exit cost on the actual first & last aligned dates."""
    by_date = {
        str(r["date"]): float(r["total_return"])
        for r in spy_daily_total_returns
        if r.get("total_return") is not None
    }
    aligned_dates: List[str] = []
    aligned_raw: List[float] = []
    missing_dates: List[str] = []

    for d in oos_dates:
        d_str = str(d)
        if d_str not in by_date:
            missing_dates.append(d_str)
            continue
        aligned_dates.append(d_str)
        aligned_raw.append(by_date[d_str])

    if not aligned_raw:
        return {
            "status": "BENCHMARK_LIMITED_DATA",
            "missing_dates": len(missing_dates),
            "missing_edge_dates": [d for d in (oos_dates[0], oos_dates[-1]) if d not in by_date] if oos_dates else [],
            "entry_cost_applied": False,
            "exit_cost_applied": False,
            "net_cumulative_return": None,
            "sharpe_annualized": None,
            "sortino_annualized": None,
            "max_drawdown": None,
        }

    # Always apply entry & exit costs to the actual first and last aligned bars (never skipped on missing edges).
    cost = float(cost_rate_per_rebalance)
    aligned = list(aligned_raw)
    aligned[0] -= cost
    aligned[-1] -= cost
    missing_edge_dates: List[str] = []
    if oos_dates:
        first_oos, last_oos = str(oos_dates[0]), str(oos_dates[-1])
        if first_oos not in by_date:
            missing_edge_dates.append(first_oos)
        if last_oos != first_oos and last_oos not in by_date:
            missing_edge_dates.append(last_oos)

    status = "BENCHMARK_LIMITED_DATA" if missing_dates else "OK"
    out = _metrics_for_series(aligned, status=status)
    out["missing_dates"] = len(missing_dates)
    out["missing_edge_dates"] = missing_edge_dates
    out["entry_cost_applied"] = True
    out["exit_cost_applied"] = True
    out["entry_cost_applied_date"] = aligned_dates[0]
    out["exit_cost_applied_date"] = aligned_dates[-1]
    return out


def evaluate_equal_weight_benchmark(
    bars_by_date: Dict[str, List[Dict[str, Any]]],
    *,
    oos_dates: Sequence[str],
    cost_rate_per_side: float = 0.0005,
) -> Dict[str, Any]:
    """Monthly-rebalanced equal-weight active-universe net benchmark (Section 81.4).

    Honesty guarantee:
      - If a held symbol provides an explicit settlement/delisting return (e.g. total_return=-1.0
        for bankruptcy, or `is_delisted: True` / `settled: True` with its final return), it exits cleanly
        at the next rebalance (or immediately at weight 0.0 if total_return <= -1.0).
      - If a held symbol disappears without an explicit final return, this function NEVER assumes
        a silent 0.0% return; it records the unresolved missing holding and reports
        status='DATA_INCOMPLETE_MISSING_DELISTING_RETURN' with verified metrics set to None.
    """
    ordered_dates = sorted(str(d) for d in oos_dates)
    if not ordered_dates:
        return {
            "status": "BENCHMARK_LIMITED_DATA",
            "net_cumulative_return": None,
            "sharpe_annualized": None,
            "sortino_annualized": None,
            "max_drawdown": None,
            "unresolved_missing_symbols": [],
            "delisting_returns_verified": False,
        }

    active_weights: Dict[str, float] = {}
    settled_delisted: Set[str] = set()
    prev_month: Optional[str] = None
    daily_returns: List[float] = []
    missing_days = 0
    unresolved_missing: List[Dict[str, Any]] = []

    for d in ordered_dates:
        month_key = d[:7]
        raw_day = bars_by_date.get(d, [])
        day_rows: Dict[str, float] = {}
        day_settled: Set[str] = set()
        for r in raw_day:
            if r.get("total_return") is None:
                continue
            sym = str(r["symbol"])
            tr = float(r["total_return"])
            day_rows[sym] = tr
            if bool(r.get("is_delisted")) or bool(r.get("settled")) or tr <= -1.0:
                day_settled.add(sym)

        if not day_rows:
            missing_days += 1
            continue

        # ALWAYS verify previously held, non-settled symbols BEFORE rebalancing/overwriting weights
        if active_weights:
            phase_label = "MONTH_REBALANCE" if month_key != prev_month else "INTRA_MONTH"
            for sym, w in list(active_weights.items()):
                if w > 0.0 and sym not in settled_delisted and sym not in day_rows:
                    unresolved_missing.append(
                        {
                            "date": d,
                            "symbol": sym,
                            "held_weight": round(w, 6),
                            "phase": phase_label,
                            "reason": "MISSING_BAR_OR_DELISTING_RETURN",
                        }
                    )

        rebalance_cost = 0.0
        if month_key != prev_month or not active_weights:
            target_n = len(day_rows)
            new_weights = {sym: 1.0 / target_n for sym in day_rows.keys()}
            all_syms = set(active_weights.keys()) | set(new_weights.keys())
            turnover = 0.5 * sum(abs(new_weights.get(s, 0.0) - active_weights.get(s, 0.0)) for s in all_syms)
            rebalance_cost = turnover * (2.0 * float(cost_rate_per_side)) if active_weights else float(cost_rate_per_side)
            active_weights = new_weights
            settled_delisted.clear()
            prev_month = month_key

        port_r = sum(
            w * day_rows[sym] for sym, w in active_weights.items() if sym in day_rows
        ) - rebalance_cost
        daily_returns.append(port_r)

        # Drift weights only for symbols with known returns; mark explicitly settled symbols exited
        settled_delisted.update(day_settled)
        gross_end: Dict[str, float] = {}
        for sym, w in active_weights.items():
            if sym in day_rows:
                val = w * (1.0 + day_rows[sym])
                if val > 0.0 and sym not in settled_delisted:
                    gross_end[sym] = val
            elif sym not in settled_delisted:
                gross_end[sym] = w
        total_eq = sum(gross_end.values())
        if total_eq > 0.0:
            active_weights = {sym: v / total_eq for sym, v in gross_end.items()}
        else:
            active_weights = {}

    if unresolved_missing:
        return {
            "status": "DATA_INCOMPLETE_MISSING_DELISTING_RETURN",
            "observation_count": len(daily_returns),
            "net_cumulative_return": None,
            "sharpe_annualized": None,
            "sortino_annualized": None,
            "max_drawdown": None,
            "missing_dates": missing_days,
            "unresolved_missing_symbols": unresolved_missing,
            "delisting_returns_verified": False,
            "rebalance_frequency": "MONTHLY_FIRST_TRADING_DAY",
        }

    if not daily_returns:
        return {
            "status": "BENCHMARK_LIMITED_DATA",
            "missing_dates": missing_days,
            "unresolved_missing_symbols": [],
            "delisting_returns_verified": False,
            "net_cumulative_return": None,
            "sharpe_annualized": None,
            "sortino_annualized": None,
            "max_drawdown": None,
        }

    status = "BENCHMARK_LIMITED_DATA" if missing_days > 0 else "OK"
    out = _metrics_for_series(daily_returns, status=status)
    out["missing_dates"] = missing_days
    out["unresolved_missing_symbols"] = []
    out["delisting_returns_verified"] = True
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
