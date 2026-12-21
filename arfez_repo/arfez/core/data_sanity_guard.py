"""Data Sanity Guard implementing EK-O.3 F-01..F-05 and AK-07 scenarios (#1-#6)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence
import math

from arfez.core import _compat as _np


@dataclass(frozen=True)
class SanityCheckResult:
    status: str  # VALID, QUARANTINED, RECONCILIATION_REQUIRED
    action: str  # PROCEED, HOLD, EXIT_INTENT
    reason: str
    r_1d: Optional[float] = None
    mu_med_60: Optional[float] = None
    mad_60: Optional[float] = None
    robust_sigma_60d: Optional[float] = None
    z_mad60: Optional[float] = None
    auto_order_sent: bool = False
    details: Dict[str, Any] = field(default_factory=dict)


class DataSanityGuard:
    """Implements Split-Adjusted basis, vendor split glitch gate, centered MAD_60, and 2d escalation."""

    def __init__(self, cfg: Optional[Dict[str, Any]] = None):
        cfg = cfg or {}
        self.daily_jump_pct_threshold = float(cfg.get("DAILY_JUMP_PCT_THRESHOLD", 0.35))
        self.daily_jump_sigma_threshold = float(cfg.get("DAILY_JUMP_SIGMA_THRESHOLD", 6.0))
        self.robust_sigma_floor = float(cfg.get("ROBUST_SIGMA_FLOOR", 0.005))
        self.robust_sigma_min_obs = int(cfg.get("ROBUST_SIGMA_MIN_OBS", 20))
        self.split_glitch_tolerance = float(cfg.get("SPLIT_GLITCH_TOLERANCE_PCT", 0.05))
        self.special_div_prefilter = float(cfg.get("SPECIAL_DIVIDEND_PREFILTER_PCT", 0.05))
        self.quarantine_escalation_days = int(cfg.get("QUARANTINE_ESCALATION_DAYS", 2))

    @staticmethod
    def compute_split_adjusted_return(prev_close_split_adj: float, curr_close_split_adj: float) -> float:
        """F-01: Uses ONLY SPLIT_ADJUSTED_CLOSE (excludes cash dividend & unadjusted close)."""
        if prev_close_split_adj <= 0 or curr_close_split_adj <= 0:
            raise ValueError("NON_POSITIVE_SPLIT_ADJUSTED_CLOSE")
        return (curr_close_split_adj / prev_close_split_adj) - 1.0

    @staticmethod
    def compute_centered_mad60_stats(
        returns_60: Sequence[float],
        floor_sigma: float = 0.005,
    ) -> Dict[str, float]:
        """F-02, F-03: mu_med_60, MAD_60 = median(|r - mu_med_60|), robust_sigma = max(1.4826 * MAD_60, floor)."""
        clean = [float(r) for r in returns_60 if r is not None and not math.isnan(float(r))]
        if not clean:
            raise ValueError("EMPTY_RETURNS_60")
        mu_med = _np.median(clean)
        abs_devs = [abs(r - mu_med) for r in clean]
        mad_60 = _np.median(abs_devs)
        robust_sigma = max(1.4826 * mad_60, floor_sigma)
        return {
            "n_obs": float(len(clean)),
            "mu_med_60": float(mu_med),
            "mad_60": float(mad_60),
            "robust_sigma_60d": float(robust_sigma),
        }

    def evaluate_bar(
        self,
        prev_close_split_adj: float,
        curr_close_split_adj: float,
        r_60_valid_history: Sequence[float],
        prev_close_unadj: Optional[float] = None,
        curr_close_unadj: Optional[float] = None,
        corporate_action_split_ratio: Optional[float] = None,  # e.g. 4.0 for 4:1 split
        special_dividend_usd: float = 0.0,
        consecutive_quarantine_days: int = 0,
        kill_switch_state: str = "NORMAL",
        live_execution_allowed: bool = False,
        explicit_mu_med: Optional[float] = None,
        explicit_mad_60: Optional[float] = None,
    ) -> SanityCheckResult:
        ks_latched = str(kill_switch_state).upper() == "LATCHED"

        # 1. Split gate BEFORE MAD_60
        adj_ratio = curr_close_split_adj / prev_close_split_adj if prev_close_split_adj > 0 else 0.0
        unadj_ratio = (
            (curr_close_unadj / prev_close_unadj)
            if (prev_close_unadj and curr_close_unadj and prev_close_unadj > 0)
            else None
        )
        if corporate_action_split_ratio is not None and corporate_action_split_ratio > 1.0:
            expected_split_factor = 1.0 / float(corporate_action_split_ratio)
            adj_looks_unadjusted = abs(adj_ratio - expected_split_factor) <= self.split_glitch_tolerance
            if adj_looks_unadjusted:
                return self._finalize_quarantine(
                    reason="SPLIT_GLITCH_DETECTED",
                    consecutive_days=consecutive_quarantine_days + 1,
                    ks_latched=ks_latched,
                    live_execution_allowed=live_execution_allowed,
                )

        # 2. Compute F-01 return strictly on SPLIT_ADJUSTED_CLOSE
        r_1d = self.compute_split_adjusted_return(prev_close_split_adj, curr_close_split_adj)

        # Special dividend >= 5% prefilter (adjust expected ex-div price drop before anomaly check)
        effective_r_1d = r_1d
        div_prefiltered = False
        if special_dividend_usd > 0 and prev_close_split_adj > 0:
            div_yield = special_dividend_usd / prev_close_split_adj
            if div_yield >= self.special_div_prefilter:
                effective_r_1d = ((curr_close_split_adj + special_dividend_usd) / prev_close_split_adj) - 1.0
                div_prefiltered = True

        # 3. Minimum observation guard (< 20 -> statistical z-gate disabled, only pct cap applies)
        clean_hist = [float(x) for x in r_60_valid_history if x is not None and not math.isnan(float(x))]
        pct_breach = abs(effective_r_1d) >= self.daily_jump_pct_threshold

        if explicit_mu_med is not None and explicit_mad_60 is not None:
            mu_med = float(explicit_mu_med)
            mad_60 = float(explicit_mad_60)
            robust_sigma = max(1.4826 * mad_60, self.robust_sigma_floor)
            n_obs = max(len(clean_hist), self.robust_sigma_min_obs)
        elif len(clean_hist) >= self.robust_sigma_min_obs:
            stats = self.compute_centered_mad60_stats(clean_hist, floor_sigma=self.robust_sigma_floor)
            mu_med = stats["mu_med_60"]
            mad_60 = stats["mad_60"]
            robust_sigma = stats["robust_sigma_60d"]
            n_obs = int(stats["n_obs"])
        else:
            if pct_breach:
                return self._finalize_quarantine(
                    reason="DAILY_PCT_JUMP_THRESHOLD_BREACH",
                    consecutive_days=consecutive_quarantine_days + 1,
                    ks_latched=ks_latched,
                    live_execution_allowed=live_execution_allowed,
                    r_1d=effective_r_1d,
                )
            return SanityCheckResult(
                status="VALID",
                action="EXIT_INTENT" if ks_latched else "PROCEED",
                reason="VALID_BELOW_MIN_OBS_STAT_GATE_SKIPPED",
                r_1d=effective_r_1d,
                auto_order_sent=False if not ks_latched else bool(live_execution_allowed),
                details={"div_prefiltered": div_prefiltered, "unadj_ratio": unadj_ratio},
            )

        # F-04 / F-05 Centered robust z-score
        z_mad = abs(effective_r_1d - mu_med) / robust_sigma
        z_breach = z_mad >= self.daily_jump_sigma_threshold

        if pct_breach or z_breach:
            reason = "DAILY_JUMP_MAD60_AND_PCT" if (pct_breach and z_breach) else (
                "DAILY_PCT_JUMP_THRESHOLD_BREACH" if pct_breach else "DAILY_JUMP_MAD60_SIGMA_BREACH"
            )
            return self._finalize_quarantine(
                reason=reason,
                consecutive_days=consecutive_quarantine_days + 1,
                ks_latched=ks_latched,
                live_execution_allowed=live_execution_allowed,
                r_1d=effective_r_1d,
                mu_med=mu_med,
                mad_60=mad_60,
                robust_sigma=robust_sigma,
                z_mad=z_mad,
            )

        return SanityCheckResult(
            status="VALID",
            action="EXIT_INTENT" if ks_latched else "PROCEED",
            reason="KS_LATCHED_EXIT" if ks_latched else "VALID",
            r_1d=r_1d,
            mu_med_60=mu_med,
            mad_60=mad_60,
            robust_sigma_60d=robust_sigma,
            z_mad60=z_mad,
            auto_order_sent=False,
            details={"n_obs": n_obs, "div_prefiltered": div_prefiltered, "effective_r_1d": effective_r_1d},
        )

    def _finalize_quarantine(
        self,
        reason: str,
        consecutive_days: int,
        ks_latched: bool,
        live_execution_allowed: bool,
        r_1d: Optional[float] = None,
        mu_med: Optional[float] = None,
        mad_60: Optional[float] = None,
        robust_sigma: Optional[float] = None,
        z_mad: Optional[float] = None,
    ) -> SanityCheckResult:
        escalate = consecutive_days >= self.quarantine_escalation_days
        status = "RECONCILIATION_REQUIRED" if escalate else "QUARANTINED"
        if ks_latched:
            # AK-07 #6: KillSwitch == LATCHED is NEVER swallowed by single-stock quarantine,
            # yet auto order is NOT sent under corrupted price / LIVE_EXECUTION_ALLOWED=False.
            action = "EXIT_INTENT"
            final_reason = f"{reason}_BUT_KS_LATCHED_MANUAL_EXEC_REVIEW"
        else:
            action = "HOLD"
            final_reason = reason
        return SanityCheckResult(
            status=status,
            action=action,
            reason=final_reason,
            r_1d=r_1d,
            mu_med_60=mu_med,
            mad_60=mad_60,
            robust_sigma_60d=robust_sigma,
            z_mad60=z_mad,
            auto_order_sent=bool(ks_latched and live_execution_allowed and False),
            details={"exclude_bar_from_r60": True, "consecutive_quarantine_days": consecutive_days},
        )
