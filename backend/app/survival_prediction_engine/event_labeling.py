"""ARFEZ AI v7.1 — Isolated Competing-Risks Event Labeling & Tie Ambiguity Module.

Strictly separates:
  - Event A (TP): high >= tp_price
  - Event B (SL): open <= sl_price or low <= sl_price, OR adverse delisting/bankruptcy
  - Event C (TIMEOUT): ONLY when explicit time-based exit rule is enabled (never window truncation!)
  - Event D (TREND_BREAKDOWN): independent, deterministic, unfrozen research rule (zero SellEngine import)
  - Censored (0): observation window ends or active/non-adverse data truncation
  - AMBIGUOUS_INTRABAR_TIE: daily bar hits BOTH TP and SL -> evaluated separately across 3 policies.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.app.survival_prediction_engine.contracts import (
    SurvivalEvent,
    SurvivalObservation,
    TiePolicy,
    TrendBreakdownConfig,
    TrendBreakdownRule,
)

ADVERSE_DELIST_REASONS = frozenset({"BANKRUPTCY", "DELISTED_OTHER"})


def _sma(values: Sequence[float], end_idx: int, window: int) -> Optional[float]:
    if window <= 0 or end_idx + 1 < window:
        return None
    sub = values[end_idx + 1 - window : end_idx + 1]
    return sum(sub) / float(window)


def _check_trend_breakdown(
    *,
    bar_idx: int,
    closes: Sequence[float],
    entry_price: float,
    cfg: TrendBreakdownConfig,
    streak_below_fast: int,
) -> Tuple[bool, int]:
    """Deterministic research-only Event D check independent of arfez_repo SellEngine."""
    close_t = float(closes[bar_idx])
    if cfg.rule == TrendBreakdownRule.NONE:
        return False, 0

    if cfg.rule == TrendBreakdownRule.CLOSE_BELOW_SMA50:
        sma50 = _sma(closes, bar_idx, cfg.sma_slow_window)
        return (sma50 is not None and close_t < sma50), 0

    if cfg.rule == TrendBreakdownRule.CLOSE_BELOW_SMA20_2D:
        sma20 = _sma(closes, bar_idx, cfg.sma_fast_window)
        if sma20 is not None and close_t < sma20:
            new_streak = streak_below_fast + 1
            return (new_streak >= max(1, cfg.consecutive_bars)), new_streak
        return False, 0

    if cfg.rule == TrendBreakdownRule.DRAWDOWN_FROM_ENTRY_PCT:
        if entry_price <= 0:
            return False, 0
        dd = (entry_price - close_t) / entry_price
        return (dd >= cfg.drawdown_pct), 0

    raise ValueError(f"Unsupported TrendBreakdownRule: {cfg.rule}")


def label_forward_path(
    *,
    obs_id: str,
    symbol: str,
    security_id: str,
    entry_date: str,
    decision_time: str,
    available_at: str,
    revision_no: int,
    group_key: str,
    regime: str,
    features: Dict[str, float],
    entry_price: float,
    tp_price: float,
    sl_price: float,
    prior_closes: Sequence[float],
    forward_bars: Sequence[Dict[str, Any]],
    published_at: Optional[str] = None,
    retrieved_at: Optional[str] = None,
    tie_policy: TiePolicy = TiePolicy.CONSERVATIVE_SL_FIRST,
    has_explicit_timeout_rule: bool = False,
    explicit_timeout_bars: Optional[int] = None,
    trend_cfg: Optional[TrendBreakdownConfig] = None,
    delisting_date: Optional[str] = None,
    delisting_reason: str = "ACTIVE",
    final_settlement_px: Optional[float] = None,
) -> SurvivalObservation:
    """Label a single trade hypothesis causally along forward daily OHLC bars.

    IMPORTANT:
      - If has_explicit_timeout_rule is False, reaching end of forward_bars yields
        SurvivalEvent.CENSORED (0) — NEVER Event C (TIMEOUT).
      - If has_explicit_timeout_rule is True and explicit_timeout_bars is reached
        before TP/SL/D, yields SurvivalEvent.TIMEOUT (3).
      - If forward_bars ends BEFORE explicit_timeout_bars, yields CENSORED (0).
    """
    if entry_price <= 0 or not math.isfinite(entry_price):
        raise ValueError(f"Invalid entry_price for {obs_id}: {entry_price}")
    if tp_price <= entry_price or not math.isfinite(tp_price):
        raise ValueError(f"tp_price must exceed entry_price for {obs_id}")
    if sl_price <= 0 or sl_price >= entry_price or not math.isfinite(sl_price):
        raise ValueError(f"sl_price must satisfy 0 < sl_price < entry_price for {obs_id}")
    if has_explicit_timeout_rule and (explicit_timeout_bars is None or explicit_timeout_bars <= 0):
        raise ValueError("explicit_timeout_bars must be a positive int when has_explicit_timeout_rule=True")
    if not forward_bars:
        raise ValueError(f"forward_bars must not be empty for {obs_id}")

    t_cfg = trend_cfg or TrendBreakdownConfig(rule=TrendBreakdownRule.NONE)
    clean_features = {str(k): float(v) for k, v in features.items()}

    closes_hist: List[float] = [float(c) for c in prior_closes]
    streak_below_fast = 0
    reason_upper = str(delisting_reason or "ACTIVE").strip().upper()

    for step_idx, bar in enumerate(forward_bars, start=1):
        bar_date = str(bar.get("bar_date") or bar.get("date") or "").strip()
        o_px = float(bar["open"])
        h_px = float(bar["high"])
        l_px = float(bar["low"])
        c_px = float(bar["close"])
        if h_px < l_px or min(o_px, h_px, l_px, c_px) <= 0:
            raise ValueError(f"Invalid OHLC bar on {bar_date} for {obs_id}")

        # 1. Explicit adverse delisting on this date -> adverse loss event (NOT right censoring)
        if delisting_date and bar_date >= delisting_date and reason_upper in ADVERSE_DELIST_REASONS:
            settle = float(final_settlement_px) if final_settlement_px is not None else c_px
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.SL),
                label_end_date=bar_date,
                tie_status="CLEAR",
                delist_flag=True,
                timeout_rule_applied=False,
                trend_rule_id=t_cfg.rule.value,
                gap_through_sl=settle < sl_price,
                realized_exit_price=settle,
            )

        # 2. Check intrabar TP and SL hits
        # Opening gap beyond stop/TP is observable at bar open (not ambiguous!)
        open_sl = o_px <= sl_price
        open_tp = o_px >= tp_price
        if open_sl and not open_tp:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.SL),
                label_end_date=bar_date,
                tie_status="CLEAR",
                delist_flag=False,
                trend_rule_id=t_cfg.rule.value,
                gap_through_sl=True,
                realized_exit_price=o_px,
            )
        if open_tp and not open_sl:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.TP),
                label_end_date=bar_date,
                tie_status="CLEAR",
                delist_flag=False,
                trend_rule_id=t_cfg.rule.value,
                realized_exit_price=o_px,
            )

        tp_hit = h_px >= tp_price
        sl_hit = l_px <= sl_price

        if tp_hit and sl_hit:
            # Daily OHLC cannot order TP vs SL within the same bar!
            if tie_policy == TiePolicy.CONSERVATIVE_SL_FIRST:
                evt, exit_px, excluded = SurvivalEvent.SL, sl_price, False
            elif tie_policy == TiePolicy.OPTIMISTIC_TP_FIRST:
                evt, exit_px, excluded = SurvivalEvent.TP, tp_price, False
            elif tie_policy == TiePolicy.EXCLUDE_AMBIGUOUS:
                evt, exit_px, excluded = SurvivalEvent.CENSORED, None, True
            else:
                raise ValueError(f"Unsupported TiePolicy: {tie_policy}")
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(evt),
                label_end_date=bar_date,
                tie_status="AMBIGUOUS_INTRABAR_TIE",
                delist_flag=False,
                trend_rule_id=t_cfg.rule.value,
                is_excluded_for_tie=excluded,
                realized_exit_price=exit_px,
            )

        if sl_hit:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.SL),
                label_end_date=bar_date,
                tie_status="CLEAR",
                trend_rule_id=t_cfg.rule.value,
                gap_through_sl=False,
                realized_exit_price=sl_price,
            )

        if tp_hit:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.TP),
                label_end_date=bar_date,
                tie_status="CLEAR",
                trend_rule_id=t_cfg.rule.value,
                realized_exit_price=tp_price,
            )

        # 3. Close-based Event D: Trend Breakdown (independent research rule)
        closes_hist.append(c_px)
        tb_hit, streak_below_fast = _check_trend_breakdown(
            bar_idx=len(closes_hist) - 1,
            closes=closes_hist,
            entry_price=entry_price,
            cfg=t_cfg,
            streak_below_fast=streak_below_fast,
        )
        if tb_hit:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.TREND_BREAKDOWN),
                label_end_date=bar_date,
                tie_status="CLEAR",
                trend_rule_id=t_cfg.rule.value,
                realized_exit_price=c_px,
            )

        # 4. Explicit time-based exit rule (Event C) — ONLY if explicitly enabled!
        if has_explicit_timeout_rule and explicit_timeout_bars is not None and step_idx >= explicit_timeout_bars:
            return SurvivalObservation(
                obs_id=obs_id,
                symbol=symbol,
                security_id=security_id,
                entry_date=entry_date,
                decision_time=decision_time,
                available_at=available_at,
                published_at=published_at,
                retrieved_at=retrieved_at,
                revision_no=revision_no,
                group_key=group_key,
                regime=regime,
                features=clean_features,
                duration_days=step_idx,
                event_code=int(SurvivalEvent.TIMEOUT),
                label_end_date=bar_date,
                tie_status="CLEAR",
                timeout_rule_applied=True,
                trend_rule_id=t_cfg.rule.value,
                realized_exit_price=c_px,
            )

    # 5. End of observation window BEFORE explicit timeout or any event -> RIGHT CENSORED (0)
    last_bar = forward_bars[-1]
    last_date = str(last_bar.get("bar_date") or last_bar.get("date") or "").strip()
    delist_censor = bool(delisting_date and last_date >= delisting_date and reason_upper != "ACTIVE")
    return SurvivalObservation(
        obs_id=obs_id,
        symbol=symbol,
        security_id=security_id,
        entry_date=entry_date,
        decision_time=decision_time,
        available_at=available_at,
        published_at=published_at,
        retrieved_at=retrieved_at,
        revision_no=revision_no,
        group_key=group_key,
        regime=regime,
        features=clean_features,
        duration_days=len(forward_bars),
        event_code=int(SurvivalEvent.CENSORED),
        label_end_date=last_date,
        tie_status="CLEAR",
        delist_flag=delist_censor,
        timeout_rule_applied=False,
        trend_rule_id=t_cfg.rule.value,
        realized_exit_price=None,
    )


def run_trend_breakdown_sensitivity(
    raw_entries: Sequence[Dict[str, Any]],
    candidate_configs: Sequence[TrendBreakdownConfig],
    *,
    tie_policy: TiePolicy = TiePolicy.CONSERVATIVE_SL_FIRST,
) -> Dict[str, Dict[str, Any]]:
    """Compare event distributions across alternative unfrozen Event D definitions."""
    results: Dict[str, Dict[str, Any]] = {}
    for cfg in candidate_configs:
        counts = {0: 0, 1: 0, 2: 0, 3: 0, 4: 0}
        tie_count = 0
        durations: List[int] = []
        for entry in raw_entries:
            obs = label_forward_path(
                **entry,
                tie_policy=tie_policy,
                trend_cfg=cfg,
            )
            counts[obs.event_code] += 1
            if obs.tie_status == "AMBIGUOUS_INTRABAR_TIE":
                tie_count += 1
            durations.append(obs.duration_days)
        n = max(1, len(raw_entries))
        key = f"{cfg.rule.value}" if cfg.rule != TrendBreakdownRule.DRAWDOWN_FROM_ENTRY_PCT else f"{cfg.rule.value}_{cfg.drawdown_pct:.2f}"
        results[key] = {
            "approval_status": cfg.approval_status,
            "n_entries": len(raw_entries),
            "event_counts": {
                "CENSORED": counts[0],
                "TP": counts[1],
                "SL": counts[2],
                "TIMEOUT": counts[3],
                "TREND_BREAKDOWN": counts[4],
            },
            "event_rates": {
                "CENSORED": round(counts[0] / n, 6),
                "TP": round(counts[1] / n, 6),
                "SL": round(counts[2] / n, 6),
                "TIMEOUT": round(counts[3] / n, 6),
                "TREND_BREAKDOWN": round(counts[4] / n, 6),
            },
            "ambiguous_tie_count": tie_count,
            "mean_duration_days": round(sum(durations) / n, 4),
        }
    return results
