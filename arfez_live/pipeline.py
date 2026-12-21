from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import json
from math import isfinite
from typing import Any, Dict, List, Optional
import uuid

from arfez.core.gates import PaperTradingGate
from arfez.core.portfolio_state_store import ExecutionApplyResult, PortfolioStateStore, PositionState
from arfez.core.rotation_engine import RotationCandidate, RotationEngine
from arfez.core.sell_engine import SatDecision, SellEngine


SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS = (
    "decision_id",
    "symbol",
    "position_id",
    "timestamp_utc",
    "input_snapshot_hash",
    "config_version",
    "weight_set_id",
    "model_version",
    "execution_mode",
    "calibration_mode",
    "kill_switch_state",
    "market_regime",
    "exit_risk_score",
    "confidence_score",
    "sat_subscores",
    "profit_floor_state",
    "chandelier_exit_state",
    "cooldown_state",
    "reason_codes",
    "final_action",
    "sell_percentage",
    "invalidation_conditions",
    "next_evaluation_trigger",
    "capital_rotation_candidate",
    "asymmetric_tpsl_active",
    "front_run_tp_executed",
    "liquidity_confidence_level",
    "stop_buffer_applied",
    "tp_front_run_offset",
    "effective_rr_net",
    "recommended_order_type",
    "intraday_breach_count",
    "risk_pct_applied",
    "single_trade_risk_pct_preserved",
)


def build_sat_audit_event(
    pos: PositionState,
    decision: SatDecision,
    md: Dict,
    cfg: Dict,
    kill_switch_state: str,
    now: datetime,
    prev_hash: str,
) -> Dict[str, Any]:
    """EK-O.1.4 34 zorunlu payload alanı + 2 SHA-256 hash-zinciri alanı = 36 alanlı SatAuditEvent oluşturur."""
    snap_raw = json.dumps(
        {
            "symbol": pos.symbol,
            "close": md.get("close"),
            "high": md.get("high"),
            "atr14": md.get("atr14"),
            "regime": md.get("regime"),
            "quality_status": md.get("quality_status"),
        },
        sort_keys=True,
        default=str,
    )
    input_snapshot_hash = hashlib.sha256(snap_raw.encode("utf-8")).hexdigest()
    payload: Dict[str, Any] = {
        "decision_id": decision.decision_id or f"sat-{now.strftime('%Y%m%d%H%M%S')}-{pos.symbol}-{decision.decision_hash[:8]}",
        "symbol": pos.symbol,
        "position_id": pos.position_id,
        "timestamp_utc": (decision.timestamp_utc or now).isoformat(),
        "input_snapshot_hash": input_snapshot_hash,
        "config_version": str(cfg.get("schema_version", "7.0")),
        "weight_set_id": str(cfg.get("weight_set_id", "SAT-W-2026-12-A")),
        "model_version": str(cfg.get("model_version", "v6.2.1-REV-D")),
        "execution_mode": "LIVE" if cfg.get("governance", {}).get("LIVE_EXECUTION_ALLOWED") else "MANUAL_PORTFOLIO",
        "calibration_mode": str(cfg.get("calibration_mode", "CALIBRATED")),
        "kill_switch_state": kill_switch_state,
        "market_regime": decision.market_regime,
        "exit_risk_score": decision.exit_risk_score,
        "confidence_score": decision.confidence_score,
        "sat_subscores": dict(decision.subscores),
        "profit_floor_state": {"profit_floor_price": decision.profit_floor},
        "chandelier_exit_state": {"chandelier_exit_long": decision.chandelier_stop, "effective_m": decision.effective_m},
        "cooldown_state": dict(decision.cooldown_state),
        "reason_codes": list(decision.reason_codes),
        "final_action": decision.action,
        "sell_percentage": int(round(decision.sell_fraction * 100)),
        "invalidation_conditions": decision.invalidation_conditions,
        "next_evaluation_trigger": decision.next_evaluation_trigger,
        "capital_rotation_candidate": dict(decision.capital_rotation_candidate),
        "asymmetric_tpsl_active": decision.asymmetric_tpsl_active,
        "front_run_tp_executed": pos.front_run_tp_executed,
        "liquidity_confidence_level": decision.liquidity_confidence_level,
        "stop_buffer_applied": decision.stop_buffer_applied,
        "tp_front_run_offset": decision.tp_front_run_offset,
        "effective_rr_net": decision.effective_rr_net,
        "recommended_order_type": decision.recommended_order_type,
        "intraday_breach_count": decision.intraday_breach_count,
        "risk_pct_applied": decision.risk_pct_applied,
        "single_trade_risk_pct_preserved": decision.single_trade_risk_pct_preserved,
    }
    canonical_body = f"{prev_hash}|{json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)}"
    record_hash = hashlib.sha256(canonical_body.encode("utf-8")).hexdigest()
    return {**payload, "prev_hash": prev_hash, "record_hash": record_hash}


@dataclass
class CoordinatedDecision:
    """AL/SAT koordinasyon kararını ve gerekçe kodlarını birlikte taşıyan çıktı sözleşmesi."""

    action: str
    reason_code: Optional[str] = None
    reason_codes: List[str] = field(default_factory=list)
    has_open_position: Optional[bool] = None


class PortfolioCoordinator:
    """AL ve SAT sinyalleri aynı sembol/barda çakıştığında SAT > AL önceliğini ve Faz-1 kilidini uygular (BULGU-013, AK-05)."""

    BUY_CANDIDATE_ACTIONS = frozenset(
        {"BUY_CANDIDATE", "BUY_CANDIDATE (PULLBACK)", "PYRAMID_CANDIDATE"}
    )
    SAT_ACTIVE_ACTIONS = frozenset({"WATCH", "TRIM_25", "TRIM_50", "TRIM_75", "EXIT"})

    @staticmethod
    def _is_pyramiding_authorized(
        enable_pyramiding: bool,
        cfg: Optional[Dict] = None,
        phase2_owner_approved: bool = False,
    ) -> bool:
        """Yalnızca onaylanmış Faz-2 yapılandırması + Proje Sahibi/Risk Komitesi kilidiyle True döner."""
        if not enable_pyramiding or not phase2_owner_approved or not isinstance(cfg, dict):
            return False
        flags = cfg.get("feature_flags", {})
        if bool(flags.get("PHASE_1_CORE_ONLY", True)):
            return False
        if not bool(flags.get("ENABLE_PYRAMIDING", False)):
            return False
        gov = cfg.get("governance", {})
        if not bool(gov.get("PYRAMIDING_PHASE_2_OWNER_APPROVED", False)):
            return False
        return True

    @classmethod
    def resolve_action(
        cls,
        al_action: Optional[str],
        sat_decision: Optional[SatDecision],
        in_cooldown: bool,
        current_weight: float = 0.0,
        max_weight: float = 0.07,
        enable_pyramiding: bool = False,
        has_open_position: Optional[bool] = None,
        cfg: Optional[Dict] = None,
        phase2_owner_approved: bool = False,
    ) -> CoordinatedDecision:
        is_buy_signal = al_action in cls.BUY_CANDIDATE_ACTIONS
        pyramiding_authorized = cls._is_pyramiding_authorized(
            enable_pyramiding=enable_pyramiding,
            cfg=cfg,
            phase2_owner_approved=phase2_owner_approved,
        )

        # Çelişkili girdi koruması: has_open_position=False verilse bile sat_decision varsa güvenli taraf seçilir
        if has_open_position is False and sat_decision is not None:
            if sat_decision.action in cls.SAT_ACTIVE_ACTIONS:
                reasons = list(sat_decision.reason_codes) or [f"SAT_{sat_decision.action}"]
                return CoordinatedDecision(
                    action=sat_decision.action,
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=True,
                )
            reasons = ["POSITION_STATE_CONFLICT_HOLD"]
            if is_buy_signal and not pyramiding_authorized:
                reasons.insert(0, "PYRAMIDING_DISABLED_PHASE_1")
            return CoordinatedDecision(
                action="HOLD",
                reason_code=reasons[0],
                reason_codes=reasons,
                has_open_position=None,
            )

        # Açık pozisyon mevcutsa (has_open_position=True veya sat_decision != None)
        effective_open = (has_open_position is True) or (sat_decision is not None)
        if effective_open:
            if sat_decision is not None and sat_decision.action in cls.SAT_ACTIVE_ACTIONS:
                reasons = list(sat_decision.reason_codes) or [f"SAT_{sat_decision.action}"]
                return CoordinatedDecision(
                    action=sat_decision.action,
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=True,
                )

            if is_buy_signal:
                if not pyramiding_authorized:
                    # PYRAMIDING_DISABLED_PHASE_1: Açık pozisyonda sat_decision=None olsa dahi yeni BUY/ekleme yapılmaz (Bölüm 77 Adım 13, AK-05)
                    reasons = ["PYRAMIDING_DISABLED_PHASE_1"]
                    if sat_decision is None:
                        reasons.append("OPEN_POSITION_SAT_DECISION_MISSING")
                    if enable_pyramiding:
                        reasons.append("PYRAMIDING_UNAPPROVED_CONFIG_BLOCKED")
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="PYRAMIDING_DISABLED_PHASE_1",
                        reason_codes=reasons,
                        has_open_position=True,
                    )
                if sat_decision is None:
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="OPEN_POSITION_SAT_DECISION_MISSING",
                        reason_codes=["OPEN_POSITION_SAT_DECISION_MISSING"],
                        has_open_position=True,
                    )
                if in_cooldown:
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="SYMBOL_COOLDOWN_ACTIVE",
                        reason_codes=["SYMBOL_COOLDOWN_ACTIVE"],
                        has_open_position=True,
                    )
                if current_weight < max_weight:
                    # OWNER_DECISION_REQUIRED (AK-05 / ODR-05): Yalnızca tam Faz-2 onaylı yapılandırmada geçerli olur
                    return CoordinatedDecision(
                        action="PYRAMID_CANDIDATE",
                        reason_code="PHASE_2_APPROVED_PYRAMID_ALLOWED",
                        reason_codes=["PHASE_2_APPROVED_PYRAMID_ALLOWED"],
                        has_open_position=True,
                    )
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code="MAX_POSITION_WEIGHT_REACHED",
                    reason_codes=["MAX_POSITION_WEIGHT_REACHED"],
                    has_open_position=True,
                )

            if sat_decision is None:
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code="OPEN_POSITION_SAT_DECISION_MISSING",
                    reason_codes=["OPEN_POSITION_SAT_DECISION_MISSING"],
                    has_open_position=True,
                )
            sat_reasons = list(sat_decision.reason_codes) or ["OPEN_POSITION_HOLD"]
            return CoordinatedDecision(
                action="HOLD",
                reason_code=sat_reasons[0],
                reason_codes=sat_reasons,
                has_open_position=True,
            )

        # Belirsizlikte güvenli davranış: has_open_position=None ve sat_decision=None iken kör BUY üretilmez
        if has_open_position is None:
            if in_cooldown:
                return CoordinatedDecision(
                    action="WAIT",
                    reason_code="SYMBOL_COOLDOWN_WAIT",
                    reason_codes=["SYMBOL_COOLDOWN_WAIT", "OPEN_POSITION_UNKNOWN_FAIL_SAFE"],
                    has_open_position=None,
                )
            if is_buy_signal:
                reasons = ["OPEN_POSITION_UNKNOWN_FAIL_SAFE"]
                if not pyramiding_authorized:
                    reasons.insert(0, "PYRAMIDING_DISABLED_PHASE_1")
                    if enable_pyramiding:
                        reasons.append("PYRAMIDING_UNAPPROVED_CONFIG_BLOCKED")
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=None,
                )
            return CoordinatedDecision(
                action="WAIT",
                reason_code="OPEN_POSITION_UNKNOWN_FAIL_SAFE",
                reason_codes=["OPEN_POSITION_UNKNOWN_FAIL_SAFE"],
                has_open_position=None,
            )

        # Açık pozisyon kesin olarak yok (has_open_position is False ve sat_decision is None)
        if in_cooldown:
            return CoordinatedDecision(
                action="WAIT",
                reason_code="SYMBOL_COOLDOWN_WAIT",
                reason_codes=["SYMBOL_COOLDOWN_WAIT"],
                has_open_position=False,
            )
        if al_action:
            code = "NO_OPEN_POSITION" if al_action == "NO_OPEN_POSITION" else "NO_OPEN_POSITION_AL_PASSTHROUGH"
            return CoordinatedDecision(
                action=al_action,
                reason_code=code,
                reason_codes=[code],
                has_open_position=False,
            )
        return CoordinatedDecision(
            action="WAIT",
            reason_code="NO_ACTIVE_SIGNAL_WAIT",
            reason_codes=["NO_ACTIVE_SIGNAL_WAIT"],
            has_open_position=False,
        )


def run_sat_step(
    symbol: str,
    md: Dict,
    now: datetime,
    store: PortfolioStateStore,
    sell_engine: SellEngine,
    rot_engine: RotationEngine,
    gate: PaperTradingGate,
    kill_switch_state: str = "NORMAL",
    candidates: Optional[List[RotationCandidate]] = None,
    al_action: Optional[str] = None,
) -> Dict:
    flags = sell_engine.cfg.get("feature_flags", {})
    gov = sell_engine.cfg.get("governance", {})
    enable_pyramiding = bool(flags.get("ENABLE_PYRAMIDING", False))
    phase2_approved = bool(gov.get("PYRAMIDING_PHASE_2_OWNER_APPROVED", False))

    pos = store.get_open_by_symbol(symbol)
    if not pos:
        in_cd = store.is_symbol_in_cooldown(symbol, now)
        coord = PortfolioCoordinator.resolve_action(
            al_action=al_action or "NO_OPEN_POSITION",
            sat_decision=None,
            in_cooldown=in_cd,
            has_open_position=False,
            enable_pyramiding=enable_pyramiding,
            cfg=sell_engine.cfg,
            phase2_owner_approved=phase2_approved,
        )
        return {
            "status": "NO_OPEN_POSITION",
            "coordinated_action": coord.action,
            "coordinated_reason_code": coord.reason_code,
            "coordinated_reason_codes": coord.reason_codes,
            "coordinated_decision": coord,
        }

    decision: SatDecision = sell_engine.evaluate(pos, md, kill_switch_state, now)
    store.apply_decision_state_transition(pos, decision)

    audit_event = build_sat_audit_event(
        pos=pos,
        decision=decision,
        md=md,
        cfg=sell_engine.cfg,
        kill_switch_state=kill_switch_state,
        now=now,
        prev_hash=store.get_last_audit_hash(),
    )
    store.append_audit_event(audit_event)

    order_intent = None
    if decision.action in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"} and decision.sell_quantity > 0:
        # P0-01: Karar aşamasında apply_execution() ve gerçekleşmemiş nakit rotasyonu YASAKTIR.
        # Tekil OrderIntent kalıcı order_intents tablosuna kaydedilir; pozisyon ve nakit yalnızca FillEvent sonrası güncellenir.
        ref_price = md.get("close")
        order_intent = {
            "order_intent_id": f"intent-{pos.position_id}-{now.strftime('%Y%m%d%H%M%S')}-{decision.action}-{uuid.uuid4().hex[:8]}",
            "position_id": pos.position_id,
            "symbol": symbol,
            "action": decision.action,
            "intended_qty": decision.sell_quantity,
            "sell_quantity": decision.sell_quantity,
            "limit_or_ref_price": float(ref_price) if ref_price is not None and isfinite(float(ref_price)) else None,
            "recommended_order_type": decision.recommended_order_type,
            "front_run_tp_triggered": decision.front_run_tp_triggered,
            "status": "PENDING_FILL_CONFIRMATION",
            "created_at": now.isoformat(),
        }
        store.register_order_intent(order_intent)

    coord = PortfolioCoordinator.resolve_action(
        al_action=al_action,
        sat_decision=decision,
        in_cooldown=store.is_symbol_in_cooldown(symbol, now),
        has_open_position=True,
        enable_pyramiding=enable_pyramiding,
        cfg=sell_engine.cfg,
        phase2_owner_approved=phase2_approved,
    )
    return {
        "decision": decision,
        "audit_event": audit_event,
        "order_intent": order_intent,
        "allocation": None,
        "execution_status": "PENDING_FILL_CONFIRMATION" if order_intent else "NO_ORDER_INTENT",
        "coordinated_action": coord.action,
        "coordinated_reason_code": coord.reason_code,
        "coordinated_reason_codes": coord.reason_codes,
        "coordinated_decision": coord,
    }


def process_fill_event(
    store: PortfolioStateStore,
    sell_engine: SellEngine,
    rot_engine: RotationEngine,
    fill_event: Dict,
    md: Dict,
    now: datetime,
    candidates: Optional[List[RotationCandidate]] = None,
) -> Dict:
    """Kayıtlı OrderIntent eşleşmesi ile doğrulanan FillEvent sonrası muhasebeyi ve AK-08 CORRECTED/BUSTED düzeltmelerini uygular; duplicate dolumda rotasyonu tetiklemez (P0-01 / P1-02)."""
    fill_id = fill_event.get("fill_id")
    order_intent_id = fill_event.get("order_intent_id")
    position_id = fill_event.get("position_id")
    symbol = fill_event.get("symbol")
    action = fill_event.get("action")
    if (
        not isinstance(fill_id, str)
        or not fill_id.strip()
        or not isinstance(order_intent_id, str)
        or not order_intent_id.strip()
        or not isinstance(position_id, str)
        or not position_id.strip()
        or not isinstance(symbol, str)
        or not symbol.strip()
    ):
        return {"status": "INVALID_FILL_IDENTITY", "allocation": None}
    if action not in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}:
        return {"status": "INVALID_FILL_ACTION", "allocation": None}

    raw_fill_status = fill_event.get("fill_status")
    if not isinstance(raw_fill_status, str) or not raw_fill_status.strip():
        return {"status": "INVALID_FILL_STATUS", "allocation": None}
    fill_status = raw_fill_status.strip().upper()
    if fill_status not in {"PARTIAL", "FILLED", "CANCELLED", "BUSTED", "CORRECTED"}:
        return {"status": "INVALID_FILL_STATUS", "allocation": None}

    # Çift dolum kontrolü: aynı fill_id tekrar geldiyse pozisyonu ve nakit rotasyonunu yeniden tetiklemez
    if store.conn.execute("SELECT 1 FROM fill_ledger WHERE fill_id = ?", (fill_id,)).fetchone() is not None:
        return {"status": "DUPLICATE_NOOP", "position": store.get_by_position_id(position_id), "allocation": None}

    intent = store.get_order_intent(order_intent_id)
    if intent is None:
        return {"status": "ORDER_INTENT_NOT_FOUND", "allocation": None}
    if intent["position_id"] != position_id or intent["symbol"] != symbol or intent["action"] != action:
        return {"status": "ORDER_INTENT_MISMATCH", "allocation": None}

    raw_seq = fill_event.get("broker_event_seq")
    if raw_seq is None:
        return {"status": "BROKER_EVENT_SEQ_MISSING_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
    if isinstance(raw_seq, bool) or not isinstance(raw_seq, int) or raw_seq < 1:
        return {"status": "INVALID_BROKER_EVENT_SEQ_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
    broker_seq = raw_seq
    if broker_seq <= int(intent["last_broker_event_seq"]):
        return {"status": "OUT_OF_ORDER_BROKER_EVENT_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
    broker_ts = fill_event.get("broker_event_ts")

    if fill_status == "CANCELLED":
        canc_res = store.record_cancelled_fill(
            fill_id=fill_id,
            order_intent_id=order_intent_id,
            position_id=position_id,
            symbol=symbol,
            action=action,
            now=now,
            broker_event_seq=broker_seq,
            broker_event_ts=str(broker_ts) if broker_ts is not None else None,
        )
        return {**canc_res, "allocation": None}

    if fill_status in {"BUSTED", "CORRECTED"}:
        parent_fill_id = fill_event.get("parent_fill_id")
        if not isinstance(parent_fill_id, str) or not parent_fill_id.strip():
            return {"status": "PARENT_FILL_REQUIRED_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
        pos_adj = store.get_by_position_id(position_id)
        if pos_adj is None:
            return {"status": "POSITION_NOT_FOUND", "allocation": None}
        if pos_adj.symbol != symbol:
            return {"status": "POSITION_ID_MISMATCH", "allocation": None}

        corr_qty: Optional[int] = None
        corr_price: Optional[float] = None
        corr_comm: Optional[float] = None
        if fill_status == "CORRECTED":
            raw_qty = fill_event.get("fill_qty")
            raw_price = fill_event.get("fill_price")
            if isinstance(raw_qty, bool) or not isinstance(raw_qty, int) or raw_qty <= 0:
                return {"status": "INVALID_FILL_QUANTITY", "allocation": None}
            try:
                corr_price = float(raw_price)
            except (TypeError, ValueError):
                return {"status": "INVALID_FILL_PRICE", "allocation": None}
            if not isfinite(corr_price) or corr_price <= 0:
                return {"status": "INVALID_FILL_PRICE", "allocation": None}
            corr_qty = raw_qty
            corr_comm = float(fill_event.get("commission", 0.0))

        try:
            adj_res = store.apply_fill_adjustment(
                pos=pos_adj,
                order_intent_id=order_intent_id,
                fill_id=fill_id,
                parent_fill_id=parent_fill_id.strip(),
                fill_status=fill_status,
                now=now,
                corrected_qty=corr_qty,
                corrected_price=corr_price,
                corrected_commission=corr_comm,
                broker_event_seq=broker_seq,
                broker_event_ts=str(broker_ts) if broker_ts is not None else None,
                reasons=fill_event.get("reason_codes", []),
            )
        except ValueError as exc:
            err_code = str(exc).split(":", 1)[0].strip()
            return {"status": f"{err_code}_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
        return {
            "status": "FILL_ADJUSTMENT_APPLIED",
            "position": adj_res.position,
            "applied_qty": adj_res.applied_qty,
            "cash_delta": adj_res.cash_delta,
            "pnl_delta": adj_res.pnl_delta,
            "reconciliation_required": adj_res.reconciliation_required,
            "allocation": None,
        }

    if intent["status"] == "CANCELLED":
        return {"status": "LATE_FILL_ON_CANCELLED_INTENT_RECONCILIATION_REQUIRED", "reconciliation_required": True, "allocation": None}
    if intent["status"] in {"REJECTED", "FILLED"}:
        return {"status": f"ORDER_INTENT_{intent['status']}", "reconciliation_required": intent["status"] == "REJECTED", "allocation": None}

    raw_qty = fill_event.get("fill_qty")
    raw_price = fill_event.get("fill_price")
    if isinstance(raw_qty, bool) or not isinstance(raw_qty, int) or raw_qty <= 0:
        return {"status": "INVALID_FILL_QUANTITY", "allocation": None}
    try:
        fill_price = float(raw_price)
    except (TypeError, ValueError):
        return {"status": "INVALID_FILL_PRICE", "allocation": None}
    if not isfinite(fill_price) or fill_price <= 0:
        return {"status": "INVALID_FILL_PRICE", "allocation": None}

    if intent["filled_qty"] + raw_qty > intent["intended_qty"]:
        return {"status": "FILL_QTY_EXCEEDS_ORDER_INTENT", "allocation": None}

    ref_price = intent.get("limit_or_ref_price")
    max_dev = fill_event.get("max_price_deviation_pct")
    if ref_price is not None and ref_price > 0 and max_dev is not None:
        if abs(fill_price - float(ref_price)) / float(ref_price) > float(max_dev):
            return {"status": "FILL_PRICE_OUT_OF_BOUNDS", "allocation": None}

    pos = store.get_open_by_symbol(symbol)
    if not pos:
        return {"status": "POSITION_NOT_FOUND", "allocation": None}
    if pos.position_id != position_id:
        return {"status": "POSITION_ID_MISMATCH", "allocation": None}

    cd_days = int(sell_engine.cfg["sat"]["cooldown_days"].get(action, 5))
    exec_res: ExecutionApplyResult = store.apply_execution(
        pos=pos,
        action=action,
        sell_qty=raw_qty,
        exec_price=fill_price,
        now=now,
        cooldown_days=cd_days,
        reasons=fill_event.get("reason_codes", []),
        fill_id=fill_id,
        order_intent_id=order_intent_id,
        front_run_tp_executed=bool(fill_event.get("front_run_tp_triggered", False)),
        commission=float(fill_event.get("commission", 0.0)),
        fill_status=fill_status,
        parent_fill_id=fill_event.get("parent_fill_id"),
        broker_event_seq=broker_seq,
        broker_event_ts=str(broker_ts) if broker_ts is not None else None,
    )
    if exec_res.status != "APPLIED":
        return {"status": exec_res.status, "position": exec_res.position, "allocation": None}

    freed_cash = exec_res.cash_delta
    allocation = rot_engine.optimize(
        freed_cash=freed_cash,
        regime=md["regime"],
        current_metrics={
            "close": float(md["close"]),
            "target_price": float(md["target_price"]) if md.get("target_price") is not None else None,
            "current_stop": exec_res.position.current_stop,
            "atr14": float(md["atr14"]),
            "exit_risk_score": float(fill_event.get("exit_risk_score", 0.0)),
            "quality_mult": float(md["quality_mult"]) if md.get("quality_mult") is not None else None,
        },
        sell_cost_pct=float(md["sell_cost_pct"]) if md.get("sell_cost_pct") is not None else None,
        candidates=candidates or [],
    )
    return {"status": "FILL_APPLIED", "position": exec_res.position, "allocation": allocation}
