from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class RotationCandidate:
    symbol: str
    entry_price: float
    target_price: float
    stop_price: float
    atr14: float
    win_prob: float
    quality_mult: float
    max_port_corr: float
    buy_cost_pct: float
    horizon_days: int = 20


class RotationEngine:
    def __init__(self, cfg: Dict):
        self.flags = cfg["feature_flags"]
        self.rot = cfg["sat"]["rotation"]

    def optimize(
        self,
        freed_cash: float,
        regime: str,
        current_metrics: Dict[str, Optional[float]],
        sell_cost_pct: Optional[float],
        candidates: List[RotationCandidate],
    ) -> Dict:
        cash_default = str(self.rot["CASH_DEFAULT"])
        if (
            freed_cash <= 0
            or self.flags["PHASE_1_CORE_ONLY"]
            or not self.flags.get("ENABLE_CAPITAL_ROTATION", False)
            or regime in {"RISK_OFF", "CRISIS_STRESS"}
            or not candidates
            or current_metrics.get("target_price") is None
        ):
            return {"target": cash_default, "allocated_cash": freed_cash, "reason": "PARKED_TBILL"}
        if current_metrics.get("quality_mult") is None or sell_cost_pct is None or float(sell_cost_pct) < 0:
            return {"target": cash_default, "allocated_cash": freed_cash, "reason": "ROTATION_COST_OR_QUALITY_DATA_MISSING"}

        c_price = float(current_metrics["close"])
        p_cont = max(0.0, min(1.0, 1.0 - float(current_metrics["exit_risk_score"]) / 100.0))
        r_rem = max(0.0, (float(current_metrics["target_price"]) - c_price) / max(c_price, 1e-6))
        l_stop_i = max(0.001, (c_price - float(current_metrics["current_stop"])) / max(c_price, 1e-6))
        sig_i = max(float(current_metrics["atr14"]) / max(c_price, 1e-6), 1e-4)
        q_i = float(current_metrics["quality_mult"])
        u_i = (((p_cont * r_rem) - ((1.0 - p_cont) * l_stop_i)) / sig_i) * q_i

        best_c: Optional[RotationCandidate] = None
        best_u_j = -1e9
        best_sig_j = 1e-4
        best_r_tgt = 0.0
        for cand in candidates:
            r_tgt = max(0.0, (cand.target_price - cand.entry_price) / max(cand.entry_price, 1e-6))
            l_stp = max(0.001, (cand.entry_price - cand.stop_price) / max(cand.entry_price, 1e-6))
            sig_j = max(cand.atr14 / max(cand.entry_price, 1e-6), 1e-4)
            corr_mult = (
                float(self.rot["CORR_PENALTY_MULTIPLIER"])
                if cand.max_port_corr > float(self.rot["CORR_PENALTY_THRESHOLD"])
                else 1.0
            )
            u_j = (((cand.win_prob * r_tgt) - ((1.0 - cand.win_prob) * l_stp)) / sig_j) * cand.quality_mult * corr_mult
            if u_j > best_u_j:
                best_u_j = u_j
                best_c = cand
                best_sig_j = sig_j
                best_r_tgt = r_tgt

        assert best_c is not None
        # Boyut tutarlılığı: geçiş maliyeti hem volatilite ölçeğinde (tc_util) hem net getiri farkında kontrol edilir (BULGU-015)
        tc_util = (sell_cost_pct / sig_i) + (best_c.buy_cost_pct / best_sig_j)
        min_util_delta = float(self.rot["ROTATION_RISK_ADJUSTED_DELTA"])
        net_ret_adv = (best_r_tgt - r_rem) - (sell_cost_pct + best_c.buy_cost_pct)
        hurdle_ret = float(self.rot["ROTATION_HURDLE_RATE"]) * (best_c.horizon_days / 252.0)

        delta_u = best_u_j - u_i
        if delta_u > (tc_util + min_util_delta) and net_ret_adv > hurdle_ret:
            return {
                "target": best_c.symbol,
                "allocated_cash": freed_cash,
                "u_i": round(u_i, 4),
                "u_j": round(best_u_j, 4),
                "threshold": round(tc_util + min_util_delta, 4),
                "net_ret_adv": round(net_ret_adv, 6),
                "reason": "ROTATE_APPROVED",
            }
        return {
            "target": cash_default,
            "allocated_cash": freed_cash,
            "u_i": round(u_i, 4),
            "u_j": round(best_u_j, 4),
            "threshold": round(tc_util + min_util_delta, 4),
            "net_ret_adv": round(net_ret_adv, 6),
            "reason": "HURDLE_NOT_MET_PARKED_TBILL",
        }
