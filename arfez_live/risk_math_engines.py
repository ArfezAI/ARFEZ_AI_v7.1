"""Risk & Execution Math Engines: StopEngine, CostAndEdgeEngine, VarEsEngine & KillSwitchEngine (P0-08, P7-01..P7-06, ODR-13..ODR-17)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple


# ==============================================================================
# 1. StopEngine (Bölüm 79.1 / P0-08 / P7-T01..T02 / EK-O.2 #37)
# ==============================================================================


@dataclass(frozen=True)
class StopEvaluationResult:
    status: str  # OK, WAIT
    reason_code: str
    stop_atr: Optional[float]
    stop_struct: Optional[float]
    stop_active: Optional[float]
    k_atr_used: Optional[float]
    stop_buffer_usd: Optional[float] = None
    liquidity_confidence_level: str = "INFERRED"
    asymmetric_tpsl_partial: bool = False


class StopEngine:
    """Bölüm 79.1 classic & asymmetric Stop calculation + monotonic ratchet + gap-through fill model."""

    def __init__(self, stop_struct_break_mult: float = 1.5, slippage_bp: float = 0.0005):
        self.stop_struct_break_mult = float(stop_struct_break_mult)
        self.slippage_bp = float(slippage_bp)

    @staticmethod
    def select_k_atr(entry_price: float, atr_14: float) -> float:
        atr_pct = (atr_14 / entry_price) * 100.0
        if atr_pct < 2.0:
            return 1.5
        if atr_pct <= 5.0:
            return 2.0
        return 2.5

    def evaluate_entry_stop(
        self,
        entry_price: float,
        atr_14: Optional[float],
        higher_low: Optional[float],
        asymmetric_active: bool = False,
        wick_penetration_60d_pct: Optional[float] = None,
        spread_pct: Optional[float] = None,
        data_mode: str = "REALTIME",
        has_intraday_data: bool = True,
        k_wick: float = 1.0,
        k_spread: float = 1.0,
    ) -> StopEvaluationResult:
        # P7-T02 Fail-Closed checks on invalid ATR or Higher Low
        if (
            entry_price is None
            or not math.isfinite(entry_price)
            or entry_price <= 0
            or atr_14 is None
            or not math.isfinite(atr_14)
            or atr_14 <= 0
            or higher_low is None
            or not math.isfinite(higher_low)
            or higher_low <= 0
        ):
            return StopEvaluationResult(
                status="WAIT",
                reason_code="DATA_QUALITY",
                stop_atr=None,
                stop_struct=None,
                stop_active=None,
                k_atr_used=None,
            )

        k_atr = self.select_k_atr(entry_price, atr_14)
        stop_atr = entry_price - (k_atr * atr_14)
        d_atr = entry_price - stop_atr

        # Determine data degradation mode (79B.4)
        is_eod_no_intraday = (str(data_mode).upper() == "EOD") and (not has_intraday_data)
        liq_conf = "UNKNOWN" if is_eod_no_intraday else "INFERRED"
        partial = False

        if not asymmetric_active:
            # Classic v6.2.1 mode (P7-T01): higher_low - 0.005 * Entry
            stop_buffer_usd = 0.005 * entry_price
            stop_struct = higher_low - stop_buffer_usd
            d_struct = entry_price - stop_struct
            if stop_struct >= entry_price:
                return StopEvaluationResult("WAIT", "INVALID_STRUCTURAL_STOP_ABOVE_ENTRY", stop_atr, stop_struct, None, k_atr, stop_buffer_usd, liq_conf)
            if d_struct > self.stop_struct_break_mult * d_atr:
                return StopEvaluationResult("WAIT", "STOP_STRUCTURAL_BREAK", stop_atr, stop_struct, None, k_atr, stop_buffer_usd, liq_conf)
            stop_active = max(stop_atr, stop_struct)
            return StopEvaluationResult(
                status="OK",
                reason_code="STOP_CLASSIC_COMPUTED",
                stop_atr=round(stop_atr, 6),
                stop_struct=round(stop_struct, 6),
                stop_active=round(stop_active, 6),
                k_atr_used=k_atr,
                stop_buffer_usd=round(stop_buffer_usd, 6),
                liquidity_confidence_level=liq_conf,
                asymmetric_tpsl_partial=False,
            )

        # Asymmetric mode
        atr_buf = k_atr * atr_14
        if is_eod_no_intraday:
            stop_buffer_usd = atr_buf
            partial = True
        else:
            wick_usd = (float(wick_penetration_60d_pct) * higher_low) if wick_penetration_60d_pct is not None else 0.0
            spread_usd = (float(spread_pct) * entry_price) if spread_pct is not None else 0.0
            stop_buffer_usd = max(atr_buf, k_wick * wick_usd, k_spread * spread_usd)

        stop_struct = higher_low - stop_buffer_usd
        if stop_struct >= entry_price:
            return StopEvaluationResult("WAIT", "INVALID_STRUCTURAL_STOP_ABOVE_ENTRY", stop_atr, stop_struct, None, k_atr, stop_buffer_usd, liq_conf, partial)
        d_struct = entry_price - stop_struct
        if d_struct > self.stop_struct_break_mult * d_atr:
            return StopEvaluationResult("WAIT", "STOP_STRUCTURAL_BREAK", stop_atr, stop_struct, None, k_atr, stop_buffer_usd, liq_conf, partial)

        stop_active = min(stop_atr, stop_struct)
        return StopEvaluationResult(
            status="OK",
            reason_code="STOP_ASYMMETRIC_COMPUTED",
            stop_atr=round(stop_atr, 6),
            stop_struct=round(stop_struct, 6),
            stop_active=round(stop_active, 6),
            k_atr_used=k_atr,
            stop_buffer_usd=round(stop_buffer_usd, 6),
            liquidity_confidence_level=liq_conf,
            asymmetric_tpsl_partial=partial,
        )

    @staticmethod
    def enforce_monotonic_ratchet(prev_stop: float, *candidate_stops: Optional[float]) -> float:
        """Stop_t >= Stop_{t-1}: never loosens downward; ignores None/NaN/<=0 candidates (P7-T02)."""
        valid = [float(prev_stop)]
        for c in candidate_stops:
            if c is not None and math.isfinite(float(c)) and float(c) > 0:
                valid.append(float(c))
        return max(valid)

    def simulate_gap_through_fill_price(
        self,
        stop_active: float,
        bar_open_price: float,
        stress_mult: float = 3.0,
        half_spread_usd: float = 0.0,
        commission_usd_per_share: float = 0.0,
    ) -> float:
        """P0-08 Gap-Through model: executes at min(Open, Stop_active) minus slippage/cost (never guarantees Stop_active)."""
        exec_ref = min(float(bar_open_price), float(stop_active))
        slippage = self.slippage_bp * exec_ref * float(stress_mult)
        return round(exec_ref - slippage - float(half_spread_usd) - float(commission_usd_per_share), 6)


# ==============================================================================
# 2. CostAndEdgeEngine (Bölüm 79.2 / 79B.2 / P7-T07..T08 / EK-O.2 #32)
# ==============================================================================


@dataclass(frozen=True)
class EdgeDecisionResult:
    decision: str  # PASS, WAIT
    reason_code: str
    p50_net: float
    c_norm_usd: float
    c_round_trip_usd: float
    effective_rr_net: Optional[float]
    target_effective: float
    target_blended: float


class CostAndEdgeEngine:
    """Bölüm 79.2 & 79B.2 unified cost, position sizing & EDGE evaluation."""

    def __init__(self, slippage_bp: float = 0.0005, min_edge_safety_margin: float = 0.002, effective_rr_min: float = 1.5):
        self.slippage_bp = float(slippage_bp)
        self.min_edge_safety_margin = float(min_edge_safety_margin)
        self.effective_rr_min = float(effective_rr_min)

    def compute_unit_costs(
        self,
        ref_price: float,
        spread_pct: float,
        commission_usd_per_share: float = 0.005,
    ) -> Tuple[float, float, float]:
        spread_usd = float(spread_pct) * float(ref_price)
        c_norm_usd = (spread_usd / 2.0) + (self.slippage_bp * float(ref_price)) + float(commission_usd_per_share)
        c_round_trip_usd = 2.0 * c_norm_usd
        return round(spread_usd, 6), round(c_norm_usd, 6), round(c_round_trip_usd, 6)

    def compute_planned_and_gap_qty(
        self,
        equity_usd: float,
        entry_price: float,
        stop_active: float,
        spread_pct: float,
        commission_usd_per_share: float = 0.005,
        risk_pct: float = 0.01,
        stress_risk_pct: float = 0.015,
        abs_gap_99: float = 0.08,
    ) -> Dict[str, Any]:
        """Single round-trip deduction in Q_planned / Q_gap denominator (no double counting)."""
        _, c_norm_usd, c_rt_usd = self.compute_unit_costs(entry_price, spread_pct, commission_usd_per_share)
        risk_per_share = (entry_price - stop_active) + c_rt_usd
        if risk_per_share <= 0:
            raise ValueError("INVALID_STOP_AT_OR_ABOVE_ENTRY")
        q_planned = math.floor((equity_usd * risk_pct) / risk_per_share)
        gap_denom = (entry_price * abs_gap_99) + c_rt_usd
        q_gap = math.floor((equity_usd * stress_risk_pct) / gap_denom)
        return {
            "c_norm_usd": c_norm_usd,
            "c_round_trip_usd": c_rt_usd,
            "q_planned": q_planned,
            "q_gap": q_gap,
            "q_final": min(q_planned, q_gap),
        }

    def evaluate_edge_gate(
        self,
        entry_price: float,
        target_raw: float,
        stop_active: float,
        c_round_trip_usd: float,
        asymmetric_active: bool = False,
        tp_offset_usd: float = 0.0,
        f_front: float = 0.25,
        classic_threshold_policy: Optional[str] = None,  # None == ODR-15 LOCKED; "ZERO_NET" or "MIN_EDGE_002"
    ) -> EdgeDecisionResult:
        """Evaluates EDGE gate respecting ODR-15 classic conflict policy vs asymmetric priority."""
        if asymmetric_active:
            target_eff = target_raw - tp_offset_usd
            target_blended = f_front * target_eff + (1.0 - f_front) * target_raw
            p50_net = (target_eff - entry_price - c_round_trip_usd) / entry_price
            denom = (entry_price - stop_active) + c_round_trip_usd
            eff_rr = ((target_blended - entry_price - c_round_trip_usd) / denom) if denom > 0 else 0.0

            if p50_net < self.min_edge_safety_margin:
                return EdgeDecisionResult(
                    "WAIT", "ASYMMETRIC_EDGE_INSUFFICIENT", round(p50_net, 6),
                    round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), round(eff_rr, 6),
                    round(target_eff, 6), round(target_blended, 6),
                )
            if eff_rr < self.effective_rr_min:
                return EdgeDecisionResult(
                    "WAIT", "EFFECTIVE_RR_INSUFFICIENT", round(p50_net, 6),
                    round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), round(eff_rr, 6),
                    round(target_eff, 6), round(target_blended, 6),
                )
            return EdgeDecisionResult(
                "PASS", "ASYMMETRIC_EDGE_OK", round(p50_net, 6),
                round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), round(eff_rr, 6),
                round(target_eff, 6), round(target_blended, 6),
            )

        # Classic mode (ENABLE_ASYMMETRIC_TPSL = False)
        p50_net = (target_raw - entry_price - c_round_trip_usd) / entry_price
        if classic_threshold_policy is None:
            # Safe fail-closed lock when ODR-15 threshold choice is still null
            return EdgeDecisionResult(
                "WAIT", "ODR_15_EDGE_CLASSIC_POLICY_LOCKED", round(p50_net, 6),
                round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), None,
                round(target_raw, 6), round(target_raw, 6),
            )

        if classic_threshold_policy == "ZERO_NET":
            threshold = 0.0
        elif classic_threshold_policy == "MIN_EDGE_002":
            threshold = self.min_edge_safety_margin
        else:
            raise ValueError(f"UNKNOWN_EDGE_CLASSIC_POLICY: {classic_threshold_policy}")

        if p50_net < threshold:
            return EdgeDecisionResult(
                "WAIT", "EDGE_INSUFFICIENT", round(p50_net, 6),
                round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), None,
                round(target_raw, 6), round(target_raw, 6),
            )
        return EdgeDecisionResult(
            "PASS", "CLASSIC_EDGE_OK", round(p50_net, 6),
            round(c_round_trip_usd / 2.0, 6), round(c_round_trip_usd, 6), None,
            round(target_raw, 6), round(target_raw, 6),
        )


# ==============================================================================
# 3. VarEsEngine (Bölüm 76.4 / ODR-14 / P7-T03..T04)
# ==============================================================================


@dataclass(frozen=True)
class VarEsReport:
    status: str  # OK, INVALID_CONTRACT
    var_95: Optional[float]
    es_95: Optional[float]
    var_99: Optional[float]
    es_99: Optional[float]
    var_breach: bool
    parametric_var_included_in_trigger: bool
    small_sample_99_warning: Optional[str]
    tail_count_95: int = 0
    tail_count_99: int = 0
    parametric_var_95_info_only: Optional[float] = None
    book_breakdown: Optional[Dict[str, Dict[str, Any]]] = None
    reason_code: str = "OK"


class VarEsEngine:
    """252-day Historical Simulation VaR / Expected Shortfall (parametric normal strictly banned from gate)."""

    def __init__(self, window_days: int = 252, var_95_limit: float = 0.025, var_99_limit: float = 0.040):
        self.window_days = int(window_days)
        self.var_95_limit = float(var_95_limit)
        self.var_99_limit = float(var_99_limit)

    @staticmethod
    def _empirical_quantile_linear(sorted_losses: Sequence[float], alpha: float) -> float:
        n = len(sorted_losses)
        pos = alpha * (n - 1)
        lo = int(math.floor(pos))
        hi = int(math.ceil(pos))
        frac = pos - lo
        return sorted_losses[lo] * (1.0 - frac) + sorted_losses[hi] * frac

    def evaluate(
        self,
        daily_losses: Sequence[float],
        loss_sign_convention: Optional[str],  # "POSITIVE_LOSS" expected per V-04; None == ODR-14 LOCKED
        parametric_var_95_report_only: Optional[float] = None,
        book_losses: Optional[Dict[str, Sequence[float]]] = None,
        segmented_by_book: Optional[bool] = None,
    ) -> VarEsReport:
        # V-04 strict data contract check: without confirmed positive-loss sign convention, ES is undefined
        if loss_sign_convention != "POSITIVE_LOSS":
            return VarEsReport(
                status="INVALID_CONTRACT",
                var_95=None,
                es_95=None,
                var_99=None,
                es_99=None,
                var_breach=True,  # fail-closed
                parametric_var_included_in_trigger=False,
                small_sample_99_warning=None,
                reason_code="ODR_14_V04_SIGN_CONVENTION_REQUIRED",
            )

        clean = [float(x) for x in daily_losses if x is not None and math.isfinite(float(x))]
        if len(clean) < self.window_days:
            return VarEsReport(
                status="INVALID_CONTRACT",
                var_95=None,
                es_95=None,
                var_99=None,
                es_99=None,
                var_breach=True,
                parametric_var_included_in_trigger=False,
                small_sample_99_warning=None,
                reason_code="INSUFFICIENT_VAR_WINDOW_DAYS",
            )

        window = sorted(clean[-self.window_days:])
        var_95 = self._empirical_quantile_linear(window, 0.95)
        var_99 = self._empirical_quantile_linear(window, 0.99)

        tail_95 = [x for x in window if x >= var_95]
        tail_99 = [x for x in window if x >= var_99]
        es_95 = sum(tail_95) / len(tail_95)
        es_99 = sum(tail_99) / len(tail_99)

        # Canonical trigger: ONLY Historical Simulation (parametric normal STRICTLY excluded)
        breach = (var_95 > self.var_95_limit) or (var_99 > self.var_99_limit)

        # Mandatory statistical caveat at n=252 for 99% tail (~2-3 observations)
        warning_99 = (
            f"SMALL_SAMPLE_99_TAIL_WARNING: n={len(window)}, tail_obs={len(tail_99)} (~2-3 observations at 252d)"
            if len(window) <= 300
            else None
        )

        breakdown: Optional[Dict[str, Dict[str, Any]]] = None
        if segmented_by_book and book_losses:
            breakdown = {}
            for book_name, b_vals in book_losses.items():
                b_sorted = sorted(float(v) for v in b_vals[-self.window_days:])
                if len(b_sorted) >= 20:
                    bv95 = self._empirical_quantile_linear(b_sorted, 0.95)
                    bv99 = self._empirical_quantile_linear(b_sorted, 0.99)
                    bt95 = [x for x in b_sorted if x >= bv95]
                    bt99 = [x for x in b_sorted if x >= bv99]
                    breakdown[book_name] = {
                        "var_95": round(bv95, 6),
                        "es_95": round(sum(bt95) / len(bt95), 6),
                        "var_99": round(bv99, 6),
                        "es_99": round(sum(bt99) / len(bt99), 6),
                    }

        return VarEsReport(
            status="OK",
            var_95=round(var_95, 6),
            es_95=round(es_95, 6),
            var_99=round(var_99, 6),
            es_99=round(es_99, 6),
            var_breach=breach,
            parametric_var_included_in_trigger=False,
            small_sample_99_warning=warning_99,
            tail_count_95=len(tail_95),
            tail_count_99=len(tail_99),
            parametric_var_95_info_only=parametric_var_95_report_only,
            book_breakdown=breakdown,
            reason_code="VAR_BREACH_TRIGGERED" if breach else "VAR_WITHIN_LIMITS",
        )


# ==============================================================================
# 4. KillSwitchEngine (Bölüm 76.5 & 80 / ODR-17 / P7-T11..T12)
# ==============================================================================


@dataclass
class KillSwitchState:
    status: str = "NORMAL"  # NORMAL, RESTRICTED, TRIGGERED, LATCHED, RECOVERING
    latched_at: Optional[datetime] = None
    clean_consecutive_cycles: int = 0
    recovering_clean_days: int = 0
    measurement_week_id: Optional[str] = None
    last_reason: str = "INIT"


class KillSwitchEngine:
    """Bölüm 80 single state machine: LATCHED > TRIGGERED > RESTRICTED, CALENDAR_RESET=False."""

    SEVERITY_RANK = {"NORMAL": 0, "RECOVERING": 1, "RESTRICTED": 2, "TRIGGERED": 3, "LATCHED": 4}

    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        cfg = cfg or {}
        self.daily_l1 = float(cfg.get("DAILY_LOSS_L1", -0.02))
        self.daily_l2 = float(cfg.get("DAILY_LOSS_L2", -0.04))
        self.daily_l3 = float(cfg.get("DAILY_LOSS_L3", -0.06))
        self.dd_l1 = float(cfg.get("MAX_DRAWDOWN_L1", -0.08))
        self.dd_l2 = float(cfg.get("MAX_DRAWDOWN_L2", -0.12))
        self.dd_l3 = float(cfg.get("MAX_DRAWDOWN_L3", -0.15))
        self.weekly_structural = float(cfg.get("WEEKLY_LOSS_STRUCTURAL", -0.10))
        self.hysteresis_buffer = float(cfg.get("HYSTERESIS_BUFFER", 0.005))
        self.cooldown_hours = float(cfg.get("COOLDOWN_HOURS", 24.0))
        self.recovering_min_days = int(cfg.get("RECOVERING_MIN_DAYS", 5))
        self.calendar_reset = False  # Immutable canonical invariant

    def evaluate_cycle(
        self,
        state: KillSwitchState,
        now: datetime,
        daily_pnl_pct: float,
        drawdown_pct: float,
        weekly_pnl_pct: float,
        measurement_week_id: str,
        is_trading_day_open_after_latch: bool = False,
        portfolio_reconciled: bool = False,
        authorized_reset_approved: bool = False,
    ) -> KillSwitchState:
        """Evaluate 30-min cycle. New calendar/measurement week NEVER resets TRIGGERED/LATCHED."""
        state.measurement_week_id = measurement_week_id

        # 1. Check escalation triggers (LATCHED > TRIGGERED > RESTRICTED priority)
        candidate = "NORMAL"
        reason = "WITHIN_LIMITS"

        if daily_pnl_pct <= self.daily_l3 or drawdown_pct <= self.dd_l3:
            candidate = "LATCHED"
            reason = "L3_DAILY_OR_DD_LATCHED"
        elif daily_pnl_pct <= self.daily_l2 or drawdown_pct <= self.dd_l2 or weekly_pnl_pct <= self.weekly_structural:
            candidate = "TRIGGERED"
            reason = "WEEKLY_STRUCTURAL_TRIGGERED" if weekly_pnl_pct <= self.weekly_structural else "L2_TRIGGERED"
        elif daily_pnl_pct <= self.daily_l1 or drawdown_pct <= self.dd_l1:
            candidate = "RESTRICTED"
            reason = "L1_RESTRICTED"

        # Any escalation strictly increases or re-latches severity (LATCHED cannot skip straight to NORMAL)
        if self.SEVERITY_RANK[candidate] > self.SEVERITY_RANK[state.status]:
            state.status = candidate
            state.last_reason = reason
            state.clean_consecutive_cycles = 0
            if candidate == "LATCHED" and state.latched_at is None:
                state.latched_at = now
            return state

        # Re-trigger while RECOVERING -> back to LATCHED
        if state.status == "RECOVERING" and candidate != "NORMAL":
            state.status = "LATCHED"
            state.latched_at = now
            state.recovering_clean_days = 0
            state.clean_consecutive_cycles = 0
            state.last_reason = f"RECOVERING_RETRIGGERED:{reason}"
            return state

        # 2. Controlled de-escalation (strictly governed by Bölüm 80.1/80.2; CALENDAR_RESET=False)
        if state.status == "LATCHED":
            # LATCHED -> RECOVERING ONLY when cooldown, next business day, reconciliation, clean cycles & owner approval hold
            cooldown_elapsed = (
                state.latched_at is not None
                and (now - state.latched_at) >= timedelta(hours=self.cooldown_hours)
            )
            if candidate == "NORMAL":
                state.clean_consecutive_cycles += 1
            else:
                state.clean_consecutive_cycles = 0

            if (
                cooldown_elapsed
                and is_trading_day_open_after_latch
                and portfolio_reconciled
                and state.clean_consecutive_cycles >= 2
                and authorized_reset_approved
            ):
                state.status = "RECOVERING"
                state.recovering_clean_days = 0
                state.last_reason = "LATCHED_TO_RECOVERING_AUTHORIZED"
            else:
                state.last_reason = "LATCHED_HELD_CALENDAR_RESET_FALSE"
            return state

        if state.status == "TRIGGERED":
            # TRIGGERED can ONLY escalate to LATCHED or improve to RESTRICTED (never directly to NORMAL)
            if candidate in ("RESTRICTED", "NORMAL"):
                state.status = "RESTRICTED"
                state.clean_consecutive_cycles = 0
                state.last_reason = "TRIGGERED_IMPROVED_TO_RESTRICTED"
            return state

        if state.status == "RESTRICTED":
            # Return requires loss > -0.015 (daily_l1 + hysteresis_buffer) & 2 consecutive clean cycles
            recovery_threshold = self.daily_l1 + self.hysteresis_buffer  # -0.015
            if daily_pnl_pct > recovery_threshold and drawdown_pct > (self.dd_l1 + self.hysteresis_buffer):
                state.clean_consecutive_cycles += 1
                if state.clean_consecutive_cycles >= 2:
                    state.status = "NORMAL"
                    state.clean_consecutive_cycles = 0
                    state.last_reason = "RESTRICTED_TO_NORMAL_HYSTERESIS_MET"
            else:
                state.clean_consecutive_cycles = 0
            return state

        if state.status == "RECOVERING":
            if drawdown_pct > -0.05 and candidate == "NORMAL":
                state.recovering_clean_days += 1
                if state.recovering_clean_days >= self.recovering_min_days and authorized_reset_approved:
                    state.status = "NORMAL"
                    state.latched_at = None
                    state.last_reason = "RECOVERING_TO_NORMAL_AUTHORIZED"
            else:
                state.recovering_clean_days = 0
            return state

        state.last_reason = "NORMAL"
        return state
