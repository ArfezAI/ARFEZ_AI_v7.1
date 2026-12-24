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
    SurvivalDataValidationError,
    SurvivalEvent,
    SurvivalObservation,
    TiePolicy,
    TrendBreakdownConfig,
    TrendBreakdownRule,
)

ADVERSE_DELIST_REASONS = frozenset({"BANKRUPTCY", "DELISTED_OTHER"})
MERGER_DELIST_REASONS = frozenset({"MERGER_CASH", "MERGER_STOCK", "MERGER_MIXED"})
PRE_MERGER_DELIST_REASONS = frozenset({"PRE_MERGER_DELISTING", "MERGER_PRE_DELIST"})


def _parse_finite_positive_price(raw: Any, field_name: str, obs_id: str, bar_date: str) -> float:
    if raw is None or isinstance(raw, bool):
        raise SurvivalDataValidationError(f"OHLC_INVALID_{field_name.upper()}:obs={obs_id}:date={bar_date}:val={raw!r}")
    try:
        val = float(raw)
    except (TypeError, ValueError) as exc:
        raise SurvivalDataValidationError(
            f"OHLC_NON_NUMERIC_{field_name.upper()}:obs={obs_id}:date={bar_date}:val={raw!r}"
        ) from exc
    if not math.isfinite(val) or val <= 0.0:
        raise SurvivalDataValidationError(
            f"OHLC_NON_FINITE_OR_NON_POSITIVE_{field_name.upper()}:obs={obs_id}:date={bar_date}:val={val!r}"
        )
    return val


def _validate_ohlc_bar(bar: Dict[str, Any], obs_id: str) -> Tuple[str, float, float, float, float]:
    bar_date = str(bar.get("bar_date") or bar.get("date") or "").strip()
    if not bar_date:
        raise SurvivalDataValidationError(f"OHLC_MISSING_BAR_DATE:obs={obs_id}")
    for key in ("open", "high", "low", "close"):
        if key not in bar:
            raise SurvivalDataValidationError(f"OHLC_MISSING_{key.upper()}:obs={obs_id}:date={bar_date}")
    o_px = _parse_finite_positive_price(bar["open"], "open", obs_id, bar_date)
    h_px = _parse_finite_positive_price(bar["high"], "high", obs_id, bar_date)
    l_px = _parse_finite_positive_price(bar["low"], "low", obs_id, bar_date)
    c_px = _parse_finite_positive_price(bar["close"], "close", obs_id, bar_date)

    if h_px < l_px:
        raise SurvivalDataValidationError(f"OHLC_HIGH_LT_LOW:obs={obs_id}:date={bar_date}:h={h_px}:l={l_px}")
    if h_px < max(o_px, c_px):
        raise SurvivalDataValidationError(
            f"OHLC_HIGH_LT_BODY:obs={obs_id}:date={bar_date}:h={h_px}:o={o_px}:c={c_px}"
        )
    if l_px > min(o_px, c_px):
        raise SurvivalDataValidationError(
            f"OHLC_LOW_GT_BODY:obs={obs_id}:date={bar_date}:l={l_px}:o={o_px}:c={c_px}"
        )
    return bar_date, o_px, h_px, l_px, c_px


def _validate_prior_closes(prior_closes: Sequence[float], obs_id: str) -> List[float]:
    out: List[float] = []
    for idx, c in enumerate(prior_closes):
        out.append(_parse_finite_positive_price(c, f"prior_close_{idx}", obs_id, "PRIOR"))
    return out


def _finite_nonneg_optional(raw: Any) -> Optional[float]:
    if raw is None or isinstance(raw, bool):
        return None
    try:
        v = float(raw)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v) or v < 0.0:
        return None
    return v


def classify_merger_exit(
    *,
    delisting_reason: str,
    entry_price: float,
    tp_price: float,
    sl_price: float,
    final_settlement_px: Optional[float] = None,
    merger_terms: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Unfrozen research classification for merger & pre-merger delisting exits (F-07).

    Evaluates total economic consideration (cash + exchange_ratio * acquirer_close_px).
    NEVER fabricates TP/SL when consideration is missing or pre-merger delisting is ambiguous.
    Requires explicit PROJECT_OWNER approval before freezing any corporate-action rule.
    """
    reason = str(delisting_reason or "").strip().upper()
    terms = merger_terms or {}
    base_meta: Dict[str, Any] = {
        "delisting_reason": reason,
        "approval_status": "RESEARCH_HYPOTHESIS_UNFROZEN",
    }

    if reason in PRE_MERGER_DELIST_REASONS:
        return {
            "event_code": int(SurvivalEvent.CENSORED),
            "data_status": "PRE_MERGER_DELISTING_AMBIGUOUS",
            "is_excluded_for_data": True,
            "realized_exit_price": None,
            "total_return_pct": None,
            "gap_through_sl": False,
            "details": {**base_meta, "classification": "PRE_MERGER_DELISTING_AMBIGUOUS"},
        }

    # Resolve consideration based on corporate-action type
    cash_px = _finite_nonneg_optional(terms.get("cash_per_share"))
    exch_ratio = _finite_nonneg_optional(terms.get("exchange_ratio"))
    acq_px = _finite_nonneg_optional(terms.get("acquirer_close_px"))
    settle_px = _finite_nonneg_optional(final_settlement_px)
    div_adj = _finite_nonneg_optional(terms.get("special_cash_dividend")) or 0.0

    consideration: Optional[float] = None
    basis = "MISSING"

    if reason == "MERGER_CASH":
        if cash_px is not None:
            consideration = cash_px + div_adj
            basis = "CASH_PER_SHARE"
        elif settle_px is not None:
            consideration = settle_px + div_adj
            basis = "FINAL_SETTLEMENT_PX"
    elif reason == "MERGER_STOCK":
        if exch_ratio is not None and acq_px is not None and exch_ratio > 0.0 and acq_px > 0.0:
            consideration = exch_ratio * acq_px + div_adj
            basis = "EXCHANGE_RATIO_X_ACQUIRER_CLOSE"
        elif settle_px is not None and terms.get("stock_total_verified") is True:
            consideration = settle_px + div_adj
            basis = "VERIFIED_FINAL_SETTLEMENT_PX"
    elif reason == "MERGER_MIXED":
        if (
            cash_px is not None
            and exch_ratio is not None
            and acq_px is not None
            and exch_ratio > 0.0
            and acq_px > 0.0
        ):
            consideration = cash_px + exch_ratio * acq_px + div_adj
            basis = "CASH_PLUS_STOCK_CONSIDERATION"
        elif settle_px is not None and terms.get("mixed_total_verified") is True:
            consideration = settle_px + div_adj
            basis = "VERIFIED_TOTAL_SETTLEMENT_PX"
    else:
        return {
            "event_code": int(SurvivalEvent.CENSORED),
            "data_status": "UNKNOWN_MERGER_CONSIDERATION",
            "is_excluded_for_data": True,
            "realized_exit_price": None,
            "total_return_pct": None,
            "gap_through_sl": False,
            "details": {**base_meta, "classification": "UNRECOGNIZED_MERGER_TYPE"},
        }

    if consideration is None or not math.isfinite(consideration):
        return {
            "event_code": int(SurvivalEvent.CENSORED),
            "data_status": "UNKNOWN_MERGER_CONSIDERATION",
            "is_excluded_for_data": True,
            "realized_exit_price": None,
            "total_return_pct": None,
            "gap_through_sl": False,
            "details": {**base_meta, "classification": "MISSING_MERGER_CONSIDERATION", "basis": basis},
        }

    tot_ret = (consideration - entry_price) / entry_price
    meta = {
        **base_meta,
        "basis": basis,
        "cash_per_share": cash_px,
        "exchange_ratio": exch_ratio,
        "acquirer_close_px": acq_px,
        "special_cash_dividend": div_adj,
        "economic_consideration": round(consideration, 6),
        "total_return_pct": round(tot_ret, 6),
    }

    if consideration >= tp_price:
        return {
            "event_code": int(SurvivalEvent.TP),
            "data_status": "OK",
            "is_excluded_for_data": False,
            "realized_exit_price": consideration,
            "total_return_pct": round(tot_ret, 6),
            "gap_through_sl": False,
            "details": {**meta, "classification": f"{reason}_HIT_TP"},
        }
    if consideration <= sl_price:
        return {
            "event_code": int(SurvivalEvent.SL),
            "data_status": "OK",
            "is_excluded_for_data": False,
            "realized_exit_price": consideration,
            "total_return_pct": round(tot_ret, 6),
            "gap_through_sl": consideration < sl_price,
            "details": {**meta, "classification": f"{reason}_NEGATIVE_STOP_BREACH"},
        }
    if tot_ret < 0.0:
        # Risk A fix: negative-return forced merger exit is a realized economic loss,
        # NOT ordinary independent right-censoring. Exclude from clean CIF/KM fitting
        # until PROJECT_OWNER freezes the corporate-action taxonomy.
        return {
            "event_code": int(SurvivalEvent.CENSORED),
            "data_status": "FORCED_MERGER_NEGATIVE_RETURN_UNFROZEN",
            "is_excluded_for_data": True,
            "realized_exit_price": consideration,
            "total_return_pct": round(tot_ret, 6),
            "gap_through_sl": False,
            "details": {
                **meta,
                "classification": f"{reason}_NEGATIVE_RETURN_ABOVE_SL",
                "economic_loss_realized": True,
                "excluded_reason": "FORCED_EXIT_NEGATIVE_RETURN_NOT_INDEPENDENT_CENSORING",
            },
        }
    return {
        "event_code": int(SurvivalEvent.CENSORED),
        "data_status": "OK",
        "is_excluded_for_data": False,
        "realized_exit_price": consideration,
        "total_return_pct": round(tot_ret, 6),
        "gap_through_sl": False,
        "details": {**meta, "classification": f"{reason}_NEUTRAL_OR_GAIN_ABOVE_SL"},
    }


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
    merger_terms: Optional[Dict[str, Any]] = None,
) -> SurvivalObservation:
    """Label a single trade hypothesis causally along forward daily OHLC bars.

    IMPORTANT:
      - Raises SurvivalDataValidationError on NaN/Inf/non-positive/inconsistent OHLC bars
        or non-finite feature values (fail-closed; NEVER silently censors corrupt bars).
      - If has_explicit_timeout_rule is False, reaching end of forward_bars yields
        SurvivalEvent.CENSORED (0) — NEVER Event C (TIMEOUT).
      - If has_explicit_timeout_rule is True and explicit_timeout_bars is reached
        before TP/SL/D, yields SurvivalEvent.TIMEOUT (3).
      - If forward_bars ends BEFORE explicit_timeout_bars, yields CENSORED (0).
    """
    if entry_price is None or isinstance(entry_price, bool) or not math.isfinite(entry_price) or entry_price <= 0:
        raise SurvivalDataValidationError(f"Invalid entry_price for {obs_id}: {entry_price!r}")
    if tp_price is None or isinstance(tp_price, bool) or not math.isfinite(tp_price) or tp_price <= entry_price:
        raise SurvivalDataValidationError(f"tp_price must exceed entry_price for {obs_id}")
    if sl_price is None or isinstance(sl_price, bool) or not math.isfinite(sl_price) or sl_price <= 0 or sl_price >= entry_price:
        raise SurvivalDataValidationError(f"sl_price must satisfy 0 < sl_price < entry_price for {obs_id}")
    if has_explicit_timeout_rule and (explicit_timeout_bars is None or explicit_timeout_bars <= 0):
        raise ValueError("explicit_timeout_bars must be a positive int when has_explicit_timeout_rule=True")
    if not forward_bars:
        raise SurvivalDataValidationError(f"forward_bars must not be empty for {obs_id}")

    t_cfg = trend_cfg or TrendBreakdownConfig(rule=TrendBreakdownRule.NONE)
    clean_features: Dict[str, float] = {}
    for k, v in features.items():
        if v is None or isinstance(v, bool):
            raise SurvivalDataValidationError(f"FEATURE_INVALID:obs={obs_id}:key={k}:val={v!r}")
        fv = float(v)
        if not math.isfinite(fv):
            raise SurvivalDataValidationError(f"FEATURE_NON_FINITE:obs={obs_id}:key={k}:val={v!r}")
        clean_features[str(k)] = fv

    closes_hist: List[float] = _validate_prior_closes(prior_closes, obs_id)
    streak_below_fast = 0
    reason_upper = str(delisting_reason or "ACTIVE").strip().upper()

    for step_idx, bar in enumerate(forward_bars, start=1):
        bar_date, o_px, h_px, l_px, c_px = _validate_ohlc_bar(bar, obs_id)

        # 1. Explicit adverse delisting or merger corporate-action on/before this bar
        if delisting_date and bar_date >= delisting_date and reason_upper in ADVERSE_DELIST_REASONS:
            settle = _finite_nonneg_optional(final_settlement_px)
            if settle is None:
                # Risk B fix: NEVER silently substitute last exchange close price as bankruptcy recovery!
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
                    is_excluded_for_data=True,
                    data_status="UNVERIFIED_BANKRUPTCY_SETTLEMENT",
                    total_return_pct=None,
                    corporate_action_details={
                        "delisting_reason": reason_upper,
                        "approval_status": "RESEARCH_HYPOTHESIS_UNFROZEN",
                        "settlement_verified": False,
                        "settlement_imputed": False,
                        "last_observed_close_ref": c_px,
                        "excluded_reason": "MISSING_VERIFIED_RECOVERY_SETTLEMENT_PRICE",
                    },
                    gap_through_sl=False,
                    realized_exit_price=None,
                )
            tot_ret = (settle - entry_price) / entry_price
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
                data_status="OK",
                total_return_pct=round(tot_ret, 6),
                corporate_action_details={
                    "delisting_reason": reason_upper,
                    "approval_status": "RESEARCH_HYPOTHESIS_UNFROZEN",
                    "settlement_verified": True,
                    "settlement_imputed": False,
                    "settlement_px": settle,
                },
                gap_through_sl=settle < sl_price,
                realized_exit_price=settle,
            )

        if delisting_date and bar_date >= delisting_date and (
            reason_upper in MERGER_DELIST_REASONS or reason_upper in PRE_MERGER_DELIST_REASONS
        ):
            m_res = classify_merger_exit(
                delisting_reason=reason_upper,
                entry_price=entry_price,
                tp_price=tp_price,
                sl_price=sl_price,
                final_settlement_px=final_settlement_px,
                merger_terms=merger_terms,
            )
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
                event_code=m_res["event_code"],
                label_end_date=bar_date,
                tie_status="CLEAR",
                delist_flag=True,
                timeout_rule_applied=False,
                trend_rule_id=t_cfg.rule.value,
                is_excluded_for_data=m_res["is_excluded_for_data"],
                data_status=m_res["data_status"],
                total_return_pct=m_res["total_return_pct"],
                corporate_action_details=m_res["details"],
                gap_through_sl=m_res["gap_through_sl"],
                realized_exit_price=m_res["realized_exit_price"],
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
                total_return_pct=round((o_px - entry_price) / entry_price, 6),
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
                total_return_pct=round((o_px - entry_price) / entry_price, 6),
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
                total_return_pct=(round((exit_px - entry_price) / entry_price, 6) if exit_px is not None else None),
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
                total_return_pct=round((sl_price - entry_price) / entry_price, 6),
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
                total_return_pct=round((tp_price - entry_price) / entry_price, 6),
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
                total_return_pct=round((c_px - entry_price) / entry_price, 6),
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
                total_return_pct=round((c_px - entry_price) / entry_price, 6),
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
