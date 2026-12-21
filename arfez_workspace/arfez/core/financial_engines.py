"""Financial calculation engines: W-2026-11-B Directional Score, Forecast Gate, Sector Valuation/DCF & Statistical Acceptance (P0-01/P0-03/P0-06/P0-10)."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from arfez.core import _compat as _np


# Canonical W-2026-11-B weight table (Bölüm 1 / Bölüm 78.8)
W_2026_11_B_WEIGHTS: Dict[str, Tuple[float, bool]] = {
    # factor: (weight, mandatory)
    "S_trend_mom": (0.20, True),
    "S_volume_liq": (0.12, True),
    "S_volatility": (0.04, True),
    "S_fund_growth": (0.13, True),
    "S_fund_health": (0.08, True),
    "S_macro_regime": (0.13, True),
    "S_cross_asset": (0.08, True),
    "S_sector_rel": (0.09, True),
    "S_news_sentiment": (0.08, True),
    "S_analyst_rev": (0.03, False),
    "S_options_flow": (0.02, False),
}


@dataclass(frozen=True)
class DirectionalScoreResult:
    status: str  # OK, WAIT
    reason_code: str
    signed_score: Optional[float]
    arfez_score: Optional[float]
    band: Optional[str]
    active_weight_sum: float
    normalized_weights: Dict[str, float]


def compute_directional_score_w2026_11b(factors: Dict[str, Optional[float]]) -> DirectionalScoreResult:
    """Deterministic W-2026-11-B directional scoring (incl. remaining 43% factors & optional renorm)."""
    active_weights: Dict[str, float] = {}
    for key, (weight, mandatory) in W_2026_11_B_WEIGHTS.items():
        val = factors.get(key)
        if val is None or (isinstance(val, float) and math.isnan(val)):
            if mandatory:
                return DirectionalScoreResult(
                    status="WAIT",
                    reason_code="DATA_QUALITY",
                    signed_score=None,
                    arfez_score=None,
                    band=None,
                    active_weight_sum=0.0,
                    normalized_weights={},
                )
            continue
        active_weights[key] = weight

    w_sum = sum(active_weights.values())
    if w_sum <= 0:
        return DirectionalScoreResult("WAIT", "DATA_QUALITY", None, None, None, 0.0, {})

    norm_weights = {k: w / w_sum for k, w in active_weights.items()}
    signed = sum(norm_weights[k] * _np.clip(float(factors[k]), -1.0, 1.0) for k in norm_weights)  # type: ignore[arg-type]
    arfez = round(50.0 * (1.0 + signed), 2)

    if arfez >= 75.0:
        band = "STRONG_BULLISH"
    elif arfez >= 60.0:
        band = "WEAK_BULLISH"
    elif arfez > 40.0:
        band = "NEUTRAL"
    elif arfez >= 25.0:
        band = "WEAK_BEARISH"
    else:
        band = "STRONG_BEARISH"

    return DirectionalScoreResult(
        status="OK",
        reason_code="SCORED_W_2026_11_B",
        signed_score=round(signed, 6),
        arfez_score=arfez,
        band=band,
        active_weight_sum=round(w_sum, 6),
        normalized_weights=norm_weights,
    )


@dataclass(frozen=True)
class BuyEntryGateResult:
    decision: str  # BUY_CANDIDATE or WAIT
    reason_code: str
    position_multiplier: float
    dominant_class: str


def evaluate_buy_entry_gate(
    dir_prob: float,
    ret_prob: float,
    arfez_score: float,
    class_probability: Dict[str, float],
    cfg: Optional[Dict[str, Any]] = None,
) -> BuyEntryGateResult:
    """Bölüm 76.3 & 78.5 forecast entry gate (strictly requires BULLISH argmax & P_BULLISH >= 65)."""
    cfg = cfg or {}
    dir_min = float(cfg.get("DIR_CONF_WAIT", 60))
    ret_min = float(cfg.get("RET_CONF_WAIT", 55))
    cls_min = float(cfg.get("CLS_CONF_WAIT", 65))

    p_bull = float(class_probability.get("BULLISH", 0.0))
    p_bear = float(class_probability.get("BEARISH", 0.0))
    p_neut = float(class_probability.get("NEUTRAL", 0.0))
    total = p_bull + p_bear + p_neut
    if abs(total - 100.0) > 1e-3 and abs(total - 1.0) > 1e-3:
        return BuyEntryGateResult("WAIT", "DATA_QUALITY", 0.0, "INVALID")

    # Normalize if 0..1 scale supplied
    scale = 100.0 if abs(total - 1.0) <= 1e-3 else 1.0
    p_bull_pct, p_bear_pct, p_neut_pct = p_bull * scale, p_bear * scale, p_neut * scale

    dominant = max(
        [("BULLISH", p_bull_pct), ("BEARISH", p_bear_pct), ("NEUTRAL", p_neut_pct)],
        key=lambda x: x[1],
    )[0]

    # Position multiplier from RET
    if ret_prob >= 80.0:
        mult = 1.00
    elif ret_prob >= 65.0:
        mult = 0.75
    elif ret_prob >= 55.0:
        mult = 0.50
    else:
        mult = 0.0

    # Check mode gate first if BEARISH or NEUTRAL dominates (>= cls_min) or even dominant non-bullish
    if dominant != "BULLISH":
        return BuyEntryGateResult("WAIT", "CLASS_DIRECTION_NOT_BULLISH", 0.0, dominant)

    if dir_prob < dir_min or ret_prob < ret_min or p_bull_pct < cls_min or arfez_score <= 55.0:
        return BuyEntryGateResult("WAIT", "LOW_CONFIDENCE", 0.0, dominant)

    return BuyEntryGateResult("BUY_CANDIDATE", "ENTRY_CONFIDENCE_PASSED", mult, dominant)


@dataclass(frozen=True)
class ValuationResult:
    status: str  # OK, WAIT, WARNING
    reason_code: str
    sector_adapter: str
    fair_value_per_share: Optional[float]
    margin_of_safety: Optional[float]
    s_val: float
    tv_ev_ratio: Optional[float] = None
    sensitivity_grid: Optional[Dict[str, float]] = None
    prohibited_metrics: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    details: Dict[str, Any] = field(default_factory=dict)


class ValuationEngine:
    """P0-06 GICS Sector-Adapted Fundamental & Valuation Engine (Bölüm 78.3 & 78.4)."""

    SECTOR_PROHIBITED_METRICS: Dict[str, List[str]] = {
        "BANK": ["FCFF", "EV/EBITDA", "Net Debt/EBITDA", "Gross Margin"],
        "INSURANCE": ["FCFF", "EV/EBITDA", "Net Debt/EBITDA", "Gross Margin"],
        "REIT": ["Raw EPS", "P/E", "FCFF"],
        "STANDARD": [],
    }

    def __init__(self, terminal_growth_cap: float = 0.025, forecast_years: int = 5):
        self.terminal_growth_cap = float(terminal_growth_cap)
        self.forecast_years = int(forecast_years)

    def value_standard_dcf(
        self,
        pv_fcff_1_to_n: float,
        terminal_fcff_next: float,  # FCFF_N * (1 + g)
        wacc: float,
        g: float,
        total_debt: float,
        lease_liabilities: float,
        preferred_equity: float,
        nci: float,
        unfunded_pension: float,
        cash_and_st: float,
        diluted_shares: float,
        current_price: float,
        years: Optional[int] = None,
        requested_metric: Optional[str] = None,
    ) -> ValuationResult:
        n_years = int(years or self.forecast_years)
        if g >= wacc or g > self.terminal_growth_cap:
            return ValuationResult(
                status="WAIT",
                reason_code="INVALID_TERMINAL_GROWTH",
                sector_adapter="STANDARD_DCF",
                fair_value_per_share=None,
                margin_of_safety=None,
                s_val=-1.0,
                warnings=["DATA_QUALITY"],
                details={"wacc": wacc, "g": g, "cap": self.terminal_growth_cap},
            )
        if diluted_shares <= 0 or current_price <= 0:
            return ValuationResult("WAIT", "DATA_QUALITY", "STANDARD_DCF", None, None, -1.0)

        def _fair_value_for(w_val: float, g_val: float) -> Tuple[float, float, float, float]:
            tv = terminal_fcff_next / (w_val - g_val)
            pv_tv = tv / ((1.0 + w_val) ** n_years)
            ev = pv_fcff_1_to_n + pv_tv
            equity = ev - total_debt - lease_liabilities - preferred_equity - nci - unfunded_pension + cash_and_st
            return ev, pv_tv / ev if ev > 0 else 0.0, equity, equity / diluted_shares

        ev, tv_ev, equity, fv = _fair_value_for(wacc, g)
        warnings: List[str] = []
        if ev <= 0 or equity <= 0:
            warnings.append("NEGATIVE_EQUITY_VALUE_WARNING")
            return ValuationResult(
                status="WARNING",
                reason_code="NEGATIVE_EV_OR_EQUITY",
                sector_adapter="STANDARD_DCF",
                fair_value_per_share=0.0,
                margin_of_safety=-1.0,
                s_val=-1.0,
                tv_ev_ratio=round(tv_ev, 4),
                warnings=warnings,
                details={"ev": ev, "equity": equity},
            )

        # Bear / Base / Bull sensitivity grid around WACC +/- 1% and g in [g-0.5%, g]
        _, _, _, bear_fv = _fair_value_for(wacc + 0.01, max(0.0, g - 0.005))
        _, _, _, bull_fv = _fair_value_for(max(g + 0.01, wacc - 0.01), min(self.terminal_growth_cap, g))
        sensitivity = {
            "BEAR": round(bear_fv, 2),
            "BASE": round(fv, 2),
            "BULL": round(bull_fv, 2),
        }

        mos = (fv - current_price) / current_price
        s_val = round(_np.clip(mos / 0.30, -1.0, 1.0), 4)
        return ValuationResult(
            status="OK",
            reason_code="DCF_VALUATION_COMPLETE",
            sector_adapter="STANDARD_DCF",
            fair_value_per_share=round(fv, 2),
            margin_of_safety=round(mos, 4),
            s_val=s_val,
            tv_ev_ratio=round(tv_ev, 4),
            sensitivity_grid=sensitivity,
            warnings=warnings,
            details={"ev": round(ev, 4), "equity": round(equity, 4), "requested_metric": requested_metric},
        )

    def value_bank(
        self,
        tbvps: float,
        rotce: float,
        coe: float,
        g: float,
        current_price: float,
        cet1: float,
        npl: float,
        requested_metric: Optional[str] = None,
    ) -> ValuationResult:
        prohibited = self.SECTOR_PROHIBITED_METRICS["BANK"]
        if requested_metric and requested_metric in prohibited:
            return ValuationResult(
                status="WAIT",
                reason_code="NOT_APPLICABLE_FOR_SECTOR",
                sector_adapter="BANK_P_TBV",
                fair_value_per_share=None,
                margin_of_safety=None,
                s_val=0.0,
                prohibited_metrics=prohibited,
            )
        if coe <= g or current_price <= 0:
            return ValuationResult("WAIT", "INVALID_TERMINAL_GROWTH", "BANK_P_TBV", None, None, -1.0, prohibited_metrics=prohibited)

        fair_p_tbv = (rotce - g) / (coe - g)
        fv = tbvps * fair_p_tbv
        mos = (fv - current_price) / current_price
        s_val = round(_np.clip(mos / 0.30, -1.0, 1.0), 4)
        return ValuationResult(
            status="OK",
            reason_code="BANK_ADAPTER_COMPLETE",
            sector_adapter="BANK_P_TBV",
            fair_value_per_share=round(fv, 2),
            margin_of_safety=round(mos, 4),
            s_val=s_val,
            prohibited_metrics=prohibited,
            details={"fair_p_tbv": round(fair_p_tbv, 4), "cet1": cet1, "npl": npl},
        )

    def value_insurance(
        self,
        bvps: float,
        roe: float,
        coe: float,
        g: float,
        combined_ratio: float,
        current_price: float,
        requested_metric: Optional[str] = None,
    ) -> ValuationResult:
        prohibited = self.SECTOR_PROHIBITED_METRICS["INSURANCE"]
        if requested_metric and requested_metric in prohibited:
            return ValuationResult("WAIT", "NOT_APPLICABLE_FOR_SECTOR", "INSURANCE_P_BV", None, None, 0.0, prohibited_metrics=prohibited)
        if coe <= g or current_price <= 0:
            return ValuationResult("WAIT", "INVALID_TERMINAL_GROWTH", "INSURANCE_P_BV", None, None, -1.0, prohibited_metrics=prohibited)

        fair_p_bv = (roe - g) / (coe - g)
        fv = bvps * fair_p_bv
        mos = (fv - current_price) / current_price
        s_val = round(_np.clip(mos / 0.30, -1.0, 1.0), 4)
        warnings = ["UNDERWRITING_LOSS_COMBINED_GT_100"] if combined_ratio >= 1.0 else []
        return ValuationResult(
            status="OK",
            reason_code="INSURANCE_ADAPTER_COMPLETE",
            sector_adapter="INSURANCE_P_BV",
            fair_value_per_share=round(fv, 2),
            margin_of_safety=round(mos, 4),
            s_val=s_val,
            prohibited_metrics=prohibited,
            warnings=warnings,
            details={"fair_p_bv": round(fair_p_bv, 4), "combined_ratio": combined_ratio},
        )

    def value_reit(
        self,
        affo_per_share: float,
        fair_p_affo: float,
        nav_per_share: float,
        net_debt_ebitdare: float,
        current_price: float,
        requested_metric: Optional[str] = None,
    ) -> ValuationResult:
        prohibited = self.SECTOR_PROHIBITED_METRICS["REIT"]
        if requested_metric and requested_metric in prohibited:
            return ValuationResult("WAIT", "NOT_APPLICABLE_FOR_SECTOR", "REIT_P_AFFO_NAV", None, None, 0.0, prohibited_metrics=prohibited)
        if current_price <= 0:
            return ValuationResult("WAIT", "DATA_QUALITY", "REIT_P_AFFO_NAV", None, None, -1.0, prohibited_metrics=prohibited)

        fv_affo = affo_per_share * fair_p_affo
        fv = 0.5 * fv_affo + 0.5 * nav_per_share
        mos = (fv - current_price) / current_price
        s_val = round(_np.clip(mos / 0.30, -1.0, 1.0), 4)
        return ValuationResult(
            status="OK",
            reason_code="REIT_ADAPTER_COMPLETE",
            sector_adapter="REIT_P_AFFO_NAV",
            fair_value_per_share=round(fv, 2),
            margin_of_safety=round(mos, 4),
            s_val=s_val,
            prohibited_metrics=prohibited,
            details={"fv_affo": round(fv_affo, 2), "nav": nav_per_share, "net_debt_ebitdare": net_debt_ebitdare},
        )

    @staticmethod
    def evaluate_negative_eps_fcf_health(
        gross_margin_pct: float,
        revenue_growth_pct: float,
        cash_and_st_investments: float,
        annual_fcf_burn: float,
        near_term_debt_maturity_24m: float,
        available_credit_facility: float,
        yoy_diluted_share_growth_pct: float,
        net_cash_position: bool,
    ) -> Dict[str, Any]:
        """Bölüm 78.3(4) Negative EPS/FCF resilience controls: Cash Runway, Debt/Refinancing, Dilution."""
        cash_runway_months = (cash_and_st_investments / max(abs(annual_fcf_burn) / 12.0, 1e-6)) if annual_fcf_burn < 0 else float("inf")
        high_growth_qualified = gross_margin_pct >= 0.40 and revenue_growth_pct >= 0.20

        warnings: List[str] = []
        if cash_runway_months < 12.0:
            warnings.append("SHORT_CASH_RUNWAY_LT_12M")
        refinancing_shortfall = (not net_cash_position) and (
            near_term_debt_maturity_24m > (cash_and_st_investments + available_credit_facility)
        )
        if refinancing_shortfall:
            warnings.append("HIGH_REFINANCING_RISK")
        if yoy_diluted_share_growth_pct > 0.05:
            warnings.append("HIGH_SHARE_DILUTION_RISK")

        if not high_growth_qualified:
            health_score = -1.0
            status = "UNHEALTHY_LOW_GROWTH_LOSS"
        elif warnings:
            # Never grants blind positive credit when runway/refinancing/dilution flags fire
            health_score = -0.25 if refinancing_shortfall or cash_runway_months < 12.0 else 0.0
            status = "HIGH_GROWTH_WITH_RESILIENCE_WARNINGS"
        else:
            health_score = 0.50
            status = "HIGH_GROWTH_EXCEPTION_RESILIENT"

        return {
            "status": status,
            "pe_metric": "N/A",
            "health_score": health_score,
            "cash_runway_months": round(cash_runway_months, 2) if math.isfinite(cash_runway_months) else None,
            "yoy_diluted_share_growth_pct": yoy_diluted_share_growth_pct,
            "warnings": warnings,
        }


def analyze_12m_oos_sharpe_compatibility(
    sharpe_hat: float,
    years_T: float = 1.0,
    autocorr_lags: Optional[Sequence[float]] = None,
    n_obs: Optional[int] = None,
) -> Dict[str, Any]:
    """Bölüm 81.5.1 P0-10 mathematical compatibility diagnostic (Lo 2002 SE & N_eff)."""
    if years_T <= 0:
        raise ValueError("years_T must be positive")
    lo_se = math.sqrt((1.0 + 0.5 * (sharpe_hat ** 2)) / years_T)
    t_lo = sharpe_hat / lo_se
    ci_95_low_lo = sharpe_hat - 1.96 * lo_se
    asymptotic_t_cap = math.sqrt(2.0 * years_T)

    # Effective sample size N_eff = N / (1 + 2 * sum_{k=1}^K (1 - k/(K+1)) * rho_k)
    n_eff = float(n_obs) if n_obs is not None else None
    if n_obs is not None and autocorr_lags:
        k_max = len(autocorr_lags)
        denom = 1.0 + 2.0 * sum(
            (1.0 - (idx + 1) / (k_max + 1)) * float(rho)
            for idx, rho in enumerate(autocorr_lags)
        )
        n_eff = float(n_obs) / max(denom, 1.0)

    gates_jointly_achievable_under_lo = not (asymptotic_t_cap <= 2.0) and (t_lo > 2.0 and ci_95_low_lo > 0.5)
    return {
        "sharpe_hat": round(sharpe_hat, 4),
        "years_T": years_T,
        "lo_se": round(lo_se, 4),
        "t_stat_lo": round(t_lo, 4),
        "ci_95_low_lo": round(ci_95_low_lo, 4),
        "asymptotic_lo_t_cap": round(asymptotic_t_cap, 4),
        "n_eff": round(n_eff, 2) if n_eff is not None else None,
        "passes_sharpe_min_1_0": sharpe_hat > 1.0,
        "passes_t_gt_2_0": t_lo > 2.0,
        "passes_ci_low_gt_0_5": ci_95_low_lo > 0.5,
        "gates_jointly_satisfiable_at_T": asymptotic_t_cap > 2.0,
        "all_gates_pass": gates_jointly_achievable_under_lo,
        "odr_11_status": "OWNER_DECISION_REQUIRED",
    }


def compute_paper_signal_quality(
    p_exec_t0: float,
    atr_14_t0: Optional[float],
    p_close_tk: float,
    split_factor_t0_to_tk: float = 1.0,
    cum_cash_div_per_share_tk: float = 0.0,
    wf_i: float = 1.0,
    di_i: float = 1.0,
    ra_i: float = 1.0,
) -> Dict[str, Any]:
    """AK-02 EK-O.3 F-09, F-11..F-14: Zero-lookahead T0 ATR + split/div normalization."""
    if atr_14_t0 is None or not math.isfinite(float(atr_14_t0)) or float(atr_14_t0) <= 0 or p_exec_t0 <= 0 or split_factor_t0_to_tk <= 0:
        return {"status": "VOIDED_DATA_ERROR", "atr_eff": None, "sat_pcr_i": None, "q_signal_i": None}

    p_exec_unit = float(p_exec_t0) / float(split_factor_t0_to_tk)
    atr_unit = float(atr_14_t0) / float(split_factor_t0_to_tk)
    atr_eff = max(atr_unit, 0.002 * p_exec_unit)
    p_hold_value = float(p_close_tk) + float(cum_cash_div_per_share_tk)

    sat_pcr_i = float(_np.clip(0.5 + 0.5 * ((p_exec_unit - p_hold_value) / (2.0 * atr_eff)), 0.0, 1.0))
    q_signal_i = float(
        _np.clip(0.375 * sat_pcr_i + 0.3125 * float(wf_i) + 0.1875 * float(di_i) + 0.125 * float(ra_i), 0.0, 1.0)
    )
    return {
        "status": "FINALIZED",
        "p_exec_unit": round(p_exec_unit, 6),
        "p_hold_value": round(p_hold_value, 6),
        "atr_eff": round(atr_eff, 6),
        "sat_pcr_i": round(sat_pcr_i, 6),
        "q_signal_i": round(q_signal_i, 6),
    }


def compute_execution_fidelity(
    spread_usd: Optional[float],
    p_ref: Optional[float],
    commission_usd: Optional[float],
    p_fill: Optional[float],
    execution_mode: str = "PAPER",
    slippage_bp: float = 0.0005,
) -> Dict[str, Any]:
    """AK-02 EK-O.3 F-10, F-16, F-17: Never fabricates EF=1.0 in pure PAPER mode."""
    mode = str(execution_mode).upper()
    if mode not in ("SHADOW", "BROKER_CONNECTED"):
        return {"ef_status": "UNVERIFIED_PAPER_ONLY", "ef_i": None, "c_budget_raw": None, "c_budget_eff": None}

    if (
        spread_usd is None
        or p_ref is None
        or commission_usd is None
        or p_fill is None
        or not all(math.isfinite(float(v)) for v in (spread_usd, p_ref, commission_usd, p_fill))
        or float(p_ref) <= 0
    ):
        return {"ef_status": "EF_DATA_MISSING_ERROR", "ef_i": None, "c_budget_raw": None, "c_budget_eff": None}

    c_raw = (float(spread_usd) / 2.0) + (float(slippage_bp) * float(p_ref)) + float(commission_usd)
    c_eff = max(c_raw, float(slippage_bp) * float(p_ref), 0.0001)
    realized_slip = abs(float(p_fill) - float(p_ref))
    ef_i = float(_np.clip(1.0 - max(0.0, realized_slip - c_eff) / c_eff, 0.0, 1.0))
    return {
        "ef_status": "FINALIZED",
        "c_budget_raw": round(c_raw, 6),
        "c_budget_eff": round(c_eff, 6),
        "ef_i": round(ef_i, 6),
    }


