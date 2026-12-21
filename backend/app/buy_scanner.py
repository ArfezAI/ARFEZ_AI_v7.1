"""ARFEZ AI v7.1 — Stage 3 BuyScannerService over canonical arfez_repo engines.

Strictly binds every candidate evaluation to a single immutable CanonicalSnapshot.
Never fabricates missing factors, NBBO spreads, or locked ODR-15 policies.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from arfez.core.financial_engines import (
    compute_directional_score_w2026_11b,
    evaluate_buy_entry_gate,
)
from arfez.core.risk_math_engines import CostAndEdgeEngine, StopEngine
from backend.app.contracts import (
    CanonicalSnapshot,
    ContractValidationError,
    PriceBasis,
)


class BuyScannerService:
    """Evaluates AL (buy entry) gates using canonical W-2026-11-B, entry, stop & edge engines."""

    def __init__(self, cfg: Dict[str, Any]) -> None:
        self._cfg = cfg
        risk_cfg = cfg.get("risk", {})
        self._confidence_cfg = cfg.get("confidence", {})
        self._slippage_bp = float(risk_cfg.get("SLIPPAGE_BP", 0.0005))
        self._min_edge = float(risk_cfg.get("MIN_EDGE_SAFETY_MARGIN", 0.002))
        self._risk_pct = float(
            risk_cfg.get("COLD_START_RISK_PCT", 0.005)
            if str(cfg.get("calibration_mode", "CALIBRATED")).upper() == "COLD_START"
            else risk_cfg.get("SINGLE_TRADE_RISK_PCT", 0.01)
        )
        self._stress_risk_pct = float(risk_cfg.get("STRESS_RISK_BUDGET_PCT", 0.015))
        self._stop_engine = StopEngine(slippage_bp=self._slippage_bp)
        self._cost_engine = CostAndEdgeEngine(
            slippage_bp=self._slippage_bp,
            min_edge_safety_margin=self._min_edge,
        )
        # Strict ODR-15 lock: read straight from config (None == LOCKED; never fabricate a choice)
        p7 = (
            cfg.get("sat", {})
            .get("v7_draft_proposals_pending_owner_approval", {})
            .get("priority_7_pending_owner_approval", {})
        )
        self._edge_classic_policy: Optional[str] = p7.get("EDGE_CLASSIC_THRESHOLD_POLICY")

    def evaluate_candidate(
        self,
        snapshot: CanonicalSnapshot,
        symbol: str,
        candidate_data: Dict[str, Any],
        kill_switch_state: str = "NORMAL",
        equity_usd: Optional[float] = None,
    ) -> Dict[str, Any]:
        sym = symbol.strip().upper()
        reason_codes: List[str] = []

        # 1. Single canonical price gate (fails closed on missing or QUARANTINED price)
        try:
            entry_price = snapshot.require_price(sym, PriceBasis.LAST_CLOSE)
        except ContractValidationError as exc:
            return {
                "symbol": sym,
                "snapshot_id": snapshot.snapshot_id,
                "data_snapshot_sha256": snapshot.data_snapshot_sha256,
                "al_action": "WAIT",
                "canonical_price": None,
                "reason_codes": ["CANONICAL_PRICE_BLOCKED"],
                "gates": {"price": {"status": "BLOCKED", "detail": str(exc)}},
                "sizing": None,
                "auto_order_sent": False,
            }

        gates_out: Dict[str, Any] = {
            "price": {"status": "PASS", "basis": PriceBasis.LAST_CLOSE.value, "value": entry_price},
        }

        # 2. Kill switch gate
        ks_ok = kill_switch_state == "NORMAL"
        gates_out["kill_switch"] = {"state": kill_switch_state, "status": "PASS" if ks_ok else "BLOCKED"}
        if not ks_ok:
            reason_codes.append(f"KILL_SWITCH_{kill_switch_state}_BLOCKS_NEW_BUY")

        # 3. W-2026-11-B Directional Score
        factors = candidate_data.get("factors") or {}
        dir_res = compute_directional_score_w2026_11b(factors)
        gates_out["directional_score"] = {
            "status": dir_res.status,
            "reason_code": dir_res.reason_code,
            "arfez_score": dir_res.arfez_score,
            "band": dir_res.band,
            "active_weight_sum": dir_res.active_weight_sum,
        }
        if dir_res.status != "OK" or dir_res.arfez_score is None:
            reason_codes.append(dir_res.reason_code)

        # 4. Forecast Buy Entry Gate
        forecast = candidate_data.get("forecast")
        entry_passed = False
        if (
            dir_res.status == "OK"
            and dir_res.arfez_score is not None
            and isinstance(forecast, dict)
            and forecast.get("dir_prob") is not None
            and forecast.get("ret_prob") is not None
            and isinstance(forecast.get("class_probability"), dict)
        ):
            eg_res = evaluate_buy_entry_gate(
                dir_prob=float(forecast["dir_prob"]),
                ret_prob=float(forecast["ret_prob"]),
                arfez_score=dir_res.arfez_score,
                class_probability=forecast["class_probability"],
                cfg=self._confidence_cfg,
            )
            entry_passed = eg_res.decision == "BUY_CANDIDATE"
            gates_out["entry_gate"] = {
                "decision": eg_res.decision,
                "reason_code": eg_res.reason_code,
                "position_multiplier": eg_res.position_multiplier,
                "dominant_class": eg_res.dominant_class,
            }
            if not entry_passed:
                reason_codes.append(eg_res.reason_code)
        else:
            gates_out["entry_gate"] = {
                "decision": "WAIT",
                "reason_code": "FORECAST_INPUTS_MISSING",
                "position_multiplier": 0.0,
                "dominant_class": None,
            }
            reason_codes.append("FORECAST_INPUTS_MISSING")

        # 5. Classic StopEngine (Phase-1 lock: asymmetric_active=False)
        stop_res = self._stop_engine.evaluate_entry_stop(
            entry_price=entry_price,
            atr_14=candidate_data.get("atr14"),
            higher_low=candidate_data.get("higher_low"),
            asymmetric_active=False,
        )
        stop_ok = stop_res.status == "OK" and stop_res.stop_active is not None
        gates_out["stop_engine"] = {
            "status": stop_res.status,
            "reason_code": stop_res.reason_code,
            "stop_atr": stop_res.stop_atr,
            "stop_struct": stop_res.stop_struct,
            "stop_active": stop_res.stop_active,
            "k_atr_used": stop_res.k_atr_used,
            "asymmetric_active": False,
        }
        if not stop_ok:
            reason_codes.append(stop_res.reason_code)

        # 6. Cost & Edge Gate + Risk Sizing (fail-closed when NBBO spread or target missing)
        spread_pct = candidate_data.get("spread_pct")
        target_raw = candidate_data.get("target_price")
        edge_ok = False
        sizing: Optional[Dict[str, Any]] = None
        if not stop_ok or stop_res.stop_active is None:
            gates_out["edge_gate"] = {"decision": "WAIT", "reason_code": "STOP_REQUIRED_BEFORE_EDGE"}
            reason_codes.append("STOP_REQUIRED_BEFORE_EDGE")
        elif spread_pct is None:
            gates_out["edge_gate"] = {"decision": "WAIT", "reason_code": "NBBO_SPREAD_MISSING_ODR16_LOCKED"}
            reason_codes.append("NBBO_SPREAD_MISSING_ODR16_LOCKED")
        elif target_raw is None:
            gates_out["edge_gate"] = {"decision": "WAIT", "reason_code": "TARGET_PRICE_MISSING"}
            reason_codes.append("TARGET_PRICE_MISSING")
        else:
            commission = float(candidate_data.get("commission_usd_per_share", 0.005))
            _, c_norm, c_rt = self._cost_engine.compute_unit_costs(
                ref_price=entry_price,
                spread_pct=float(spread_pct),
                commission_usd_per_share=commission,
            )
            edge_res = self._cost_engine.evaluate_edge_gate(
                entry_price=entry_price,
                target_raw=float(target_raw),
                stop_active=stop_res.stop_active,
                c_round_trip_usd=c_rt,
                asymmetric_active=False,
                classic_threshold_policy=self._edge_classic_policy,
            )
            edge_ok = edge_res.decision == "PASS"
            gates_out["edge_gate"] = {
                "decision": edge_res.decision,
                "reason_code": edge_res.reason_code,
                "p50_net": edge_res.p50_net,
                "c_norm_usd": c_norm,
                "c_round_trip_usd": c_rt,
                "classic_policy_active": self._edge_classic_policy,
            }
            if not edge_ok:
                reason_codes.append(edge_res.reason_code)

            if equity_usd is not None and float(equity_usd) > 0:
                try:
                    sizing = self._cost_engine.compute_planned_and_gap_qty(
                        equity_usd=float(equity_usd),
                        entry_price=entry_price,
                        stop_active=stop_res.stop_active,
                        spread_pct=float(spread_pct),
                        commission_usd_per_share=commission,
                        risk_pct=self._risk_pct,
                        stress_risk_pct=self._stress_risk_pct,
                    )
                except ValueError as exc:
                    reason_codes.append(str(exc))

        all_pass = ks_ok and dir_res.status == "OK" and entry_passed and stop_ok and edge_ok
        if all_pass:
            reason_codes = ["BUY_CANDIDATE_ALL_GATES_PASSED"]

        return {
            "symbol": sym,
            "snapshot_id": snapshot.snapshot_id,
            "data_snapshot_sha256": snapshot.data_snapshot_sha256,
            "al_action": "BUY_CANDIDATE" if all_pass else "WAIT",
            "canonical_price": entry_price,
            "reason_codes": reason_codes,
            "gates": gates_out,
            "sizing": sizing,
            "auto_order_sent": False,
        }

    def scan_snapshot(
        self,
        snapshot: CanonicalSnapshot,
        candidates_by_symbol: Dict[str, Dict[str, Any]],
        kill_switch_state: str = "NORMAL",
        equity_usd: Optional[float] = None,
    ) -> Dict[str, Any]:
        results: List[Dict[str, Any]] = []
        for sym in sorted({k.strip().upper() for k in candidates_by_symbol.keys()}):
            raw = candidates_by_symbol.get(sym) or candidates_by_symbol.get(sym.lower()) or {}
            results.append(
                self.evaluate_candidate(
                    snapshot=snapshot,
                    symbol=sym,
                    candidate_data=raw,
                    kill_switch_state=kill_switch_state,
                    equity_usd=equity_usd,
                )
            )
        return {
            "snapshot_id": snapshot.snapshot_id,
            "asof_date": snapshot.asof_date,
            "data_snapshot_sha256": snapshot.data_snapshot_sha256,
            "kill_switch_state": kill_switch_state,
            "edge_classic_policy": self._edge_classic_policy,
            "candidate_count": len(results),
            "buy_candidate_count": sum(1 for r in results if r["al_action"] == "BUY_CANDIDATE"),
            "results": results,
            "live_execution_allowed": False,
            "auto_order_sent": False,
        }
