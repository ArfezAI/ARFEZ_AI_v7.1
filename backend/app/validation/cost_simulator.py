"""ARFEZ AI v7.1 — P1-5 Transaction Cost, Overnight Gap & Conservative Intrabar Fill Simulator.

Wraps read-only arfez_repo StopEngine & CostAndEdgeEngine without modifying thresholds.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional

_ARFEZ_ROOT = str(Path(__file__).resolve().parents[3] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)

from arfez.core.risk_math_engines import CostAndEdgeEngine, StopEngine


@dataclass(frozen=True)
class SimulatedFill:
    fill_price: float
    reason: str  # STOP_GAP_THROUGH, STOP_INTRABAR_CONSERVATIVE, TARGET_LIMIT, CLOSE_EXIT
    c_norm_usd: float
    c_round_trip_usd: float
    spread_verified: bool
    net_performance_verified: bool


class CostSimulator:
    """Applies canonical SLIPPAGE_BP, spread/2, commission, gap-through & intrabar rules."""

    def __init__(
        self,
        *,
        slippage_bp: float = 0.0005,
        commission_usd_per_share: float = 0.005,
        slippage_max_mult: float = 3.0,
    ) -> None:
        self.slippage_bp = float(slippage_bp)
        self.commission_usd_per_share = float(commission_usd_per_share)
        self.slippage_max_mult = float(slippage_max_mult)
        self._stop_engine = StopEngine(slippage_bp=self.slippage_bp)
        self._cost_engine = CostAndEdgeEngine(slippage_bp=self.slippage_bp)

    def compute_round_trip_cost(
        self,
        *,
        ref_price: float,
        spread_pct: Optional[float],
        commission_usd_per_share: Optional[float] = None,
    ) -> Dict[str, Any]:
        comm = self.commission_usd_per_share if commission_usd_per_share is None else float(commission_usd_per_share)
        if spread_pct is None:
            # ODR-16 honesty: never fabricate synthetic NBBO spread silently
            half_slip = self.slippage_bp * float(ref_price)
            c_norm_no_spread = half_slip + comm
            return {
                "spread_status": "SPREAD_DATA_MISSING",
                "spread_usd": None,
                "c_norm_usd": round(c_norm_no_spread, 6),
                "c_round_trip_usd": round(2.0 * c_norm_no_spread, 6),
                "net_performance_verified": False,
            }
        spread_usd, c_norm, c_rt = self._cost_engine.compute_unit_costs(
            ref_price=float(ref_price),
            spread_pct=float(spread_pct),
            commission_usd_per_share=comm,
        )
        return {
            "spread_status": "SPREAD_SUPPLIED",
            "spread_usd": spread_usd,
            "c_norm_usd": c_norm,
            "c_round_trip_usd": c_rt,
            "net_performance_verified": True,
        }

    def simulate_exit_bar(
        self,
        *,
        bar_open: float,
        bar_high: float,
        bar_low: float,
        bar_close: float,
        stop_active: Optional[float],
        target_price: Optional[float] = None,
        spread_pct: Optional[float] = None,
        stress_mult: float = 1.0,
        commission_usd_per_share: Optional[float] = None,
    ) -> SimulatedFill:
        """Simulate exit fill on a daily bar using Section 81.3 gap & conservative ordering rules."""
        eff_mult = max(1.0, min(float(stress_mult), self.slippage_max_mult))
        comm = self.commission_usd_per_share if commission_usd_per_share is None else float(commission_usd_per_share)
        cost_info = self.compute_round_trip_cost(
            ref_price=bar_close,
            spread_pct=spread_pct,
            commission_usd_per_share=comm,
        )
        half_spread_usd = (cost_info["spread_usd"] / 2.0) if cost_info["spread_usd"] is not None else 0.0

        stop_hit = stop_active is not None and bar_low <= float(stop_active)
        target_hit = target_price is not None and bar_high >= float(target_price)

        if stop_hit:
            # Section 81.3 conservative rule: if both stop & target hit on same bar, stop wins first.
            fill_px = self._stop_engine.simulate_gap_through_fill_price(
                stop_active=float(stop_active),  # type: ignore[arg-type]
                bar_open_price=float(bar_open),
                stress_mult=eff_mult if bar_open < float(stop_active) else max(1.0, eff_mult),
                half_spread_usd=half_spread_usd,
                commission_usd_per_share=comm,
            )
            reason = "STOP_GAP_THROUGH" if bar_open < float(stop_active) else (
                "STOP_INTRABAR_CONSERVATIVE" if target_hit else "STOP_TRIGGERED"
            )
            return SimulatedFill(
                fill_price=fill_px,
                reason=reason,
                c_norm_usd=cost_info["c_norm_usd"],
                c_round_trip_usd=cost_info["c_round_trip_usd"],
                spread_verified=cost_info["net_performance_verified"],
                net_performance_verified=cost_info["net_performance_verified"],
            )

        if target_hit:
            slip = self.slippage_bp * float(target_price) * eff_mult  # type: ignore[arg-type]
            fill_px = round(float(target_price) - slip - half_spread_usd - comm, 6)  # type: ignore[arg-type]
            return SimulatedFill(
                fill_price=fill_px,
                reason="TARGET_LIMIT",
                c_norm_usd=cost_info["c_norm_usd"],
                c_round_trip_usd=cost_info["c_round_trip_usd"],
                spread_verified=cost_info["net_performance_verified"],
                net_performance_verified=cost_info["net_performance_verified"],
            )

        slip = self.slippage_bp * float(bar_close) * eff_mult
        fill_px = round(float(bar_close) - slip - half_spread_usd - comm, 6)
        return SimulatedFill(
            fill_price=fill_px,
            reason="CLOSE_EXIT",
            c_norm_usd=cost_info["c_norm_usd"],
            c_round_trip_usd=cost_info["c_round_trip_usd"],
            spread_verified=cost_info["net_performance_verified"],
            net_performance_verified=cost_info["net_performance_verified"],
        )

    def net_trade_return(
        self,
        *,
        entry_price: float,
        exit_price: float,
        spread_pct: Optional[float],
        commission_usd_per_share: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Compute gross vs net return using single round-trip deduction."""
        if entry_price <= 0:
            raise ValueError("entry_price must be > 0")
        gross = (float(exit_price) - float(entry_price)) / float(entry_price)
        cost_info = self.compute_round_trip_cost(
            ref_price=float(entry_price),
            spread_pct=spread_pct,
            commission_usd_per_share=commission_usd_per_share,
        )
        net = (float(exit_price) - float(entry_price) - cost_info["c_round_trip_usd"]) / float(entry_price)
        return {
            "gross_return": round(gross, 8),
            "net_return": round(net, 8),
            "c_round_trip_usd": cost_info["c_round_trip_usd"],
            "spread_status": cost_info["spread_status"],
            "net_performance_verified": cost_info["net_performance_verified"],
        }
