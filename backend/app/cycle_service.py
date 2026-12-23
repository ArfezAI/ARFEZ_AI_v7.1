"""ARFEZ AI v7.1 — Stage 3 UnifiedCycleService combining AL + SAT + PortfolioCoordinator.

Strictly executes both BuyScannerService (AL) and canonical SellEngine (SAT)
against the exact same immutable CanonicalSnapshot and returns reproducible
DecisionSnapshot envelopes. Dry-run recommendation only (zero order execution).
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from arfez.core.pipeline import PortfolioCoordinator
from arfez.core.portfolio_state_store import PositionState
from arfez.core.risk_math_engines import KillSwitchEngine, KillSwitchState, VarEsEngine
from arfez.core.sell_engine import SatDecision, SellEngine
from backend.app.buy_scanner import BuyScannerService
from backend.app.contracts import (
    CanonicalSnapshot,
    ContractValidationError,
    DecisionSnapshot,
    PriceBasis,
)


def _parse_utc_dt(raw: Any, fallback: datetime) -> datetime:
    if raw is None:
        return fallback
    if isinstance(raw, datetime):
        return raw if raw.tzinfo is not None else raw.replace(tzinfo=timezone.utc)
    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _build_position_state(raw: Dict[str, Any], symbol: str, fallback_dt: datetime) -> PositionState:
    entry_price = float(raw["entry_price"])
    init_qty = int(raw.get("initial_quantity", raw["current_quantity"]))
    curr_qty = int(raw["current_quantity"])
    init_stop = float(raw["initial_stop"])
    curr_stop = float(raw.get("current_stop", init_stop))
    hh = float(raw.get("highest_high_since_entry", entry_price))
    cooldown_raw = raw.get("cooldown_until")
    return PositionState(
        position_id=str(raw.get("position_id", f"pos-dryrun-{symbol}")),
        symbol=symbol,
        entry_price=entry_price,
        entry_time=_parse_utc_dt(raw.get("entry_time"), fallback_dt),
        initial_quantity=init_qty,
        current_quantity=curr_qty,
        initial_stop=init_stop,
        current_stop=curr_stop,
        highest_high_since_entry=hh,
        profit_floor=float(raw.get("profit_floor", 0.0)),
        trim_level=int(raw.get("trim_level", 0)),
        status=str(raw.get("status", "HOLD")),
        cooldown_until=_parse_utc_dt(cooldown_raw, fallback_dt) if cooldown_raw else None,
        front_run_tp_executed=bool(raw.get("front_run_tp_executed", False)),
        liquidity_confidence_level=str(raw.get("liquidity_confidence_level", "UNKNOWN")),
    )


def _sat_decision_to_dict(dec: SatDecision) -> Dict[str, Any]:
    return {
        "symbol": dec.symbol,
        "position_id": dec.position_id,
        "action": dec.action,
        "sell_fraction": dec.sell_fraction,
        "sell_quantity": dec.sell_quantity,
        "exit_risk_score": dec.exit_risk_score,
        "subscores": dec.subscores,
        "active_weights": dec.active_weights,
        "new_stop": dec.new_stop,
        "profit_floor": dec.profit_floor,
        "chandelier_stop": dec.chandelier_stop,
        "effective_m": dec.effective_m,
        "reason_codes": dec.reason_codes,
        "recommended_order_type": dec.recommended_order_type,
        "asymmetric_tpsl_active": dec.asymmetric_tpsl_active,
        "decision_hash": dec.decision_hash,
        "market_regime": dec.market_regime,
    }


_KILL_SWITCH_SEVERITY = {
    "NORMAL": 0,
    "WARNING": 1,
    "THROTTLE": 2,
    "RECOVERING": 2,
    "HARD_STOP": 3,
    "HALT": 3,
    "LATCHED": 3,
}


class UnifiedCycleService:
    """Runs AL scanner + SAT SellEngine + Risk Engines + PortfolioCoordinator on ONE CanonicalSnapshot."""

    def __init__(
        self,
        cfg: Dict[str, Any],
        config_hash: str,
        active_locks: Dict[str, Any],
        prompt_manifest_version: str,
    ) -> None:
        self._cfg = cfg
        self._config_hash = config_hash
        self._active_locks = dict(active_locks)
        self._prompt_manifest_version = prompt_manifest_version
        self._buy_scanner = BuyScannerService(cfg)
        self._sell_engine = SellEngine(cfg)
        risk_cfg = cfg.get("risk", {})
        self._var_engine = VarEsEngine(
            window_days=int(risk_cfg.get("VAR_WINDOW_DAYS", 252)),
            var_95_limit=float(risk_cfg.get("VAR_95_DAILY_LIMIT", 0.025)),
            var_99_limit=float(risk_cfg.get("VAR_99_DAILY_LIMIT", 0.040)),
        )
        p7 = (
            cfg.get("sat", {})
            .get("v7_draft_proposals_pending_owner_approval", {})
            .get("priority_7_pending_owner_approval", {})
        )
        self._var_sign_convention: Optional[str] = p7.get("VAR_LOSS_SIGN_CONVENTION")
        self._var_segmented: Optional[bool] = p7.get("VAR_SEGMENTED_BY_BOOK")
        self._ks_engine = KillSwitchEngine(cfg.get("kill_switch", {}))

    def _evaluate_var_es(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        losses = payload.get("daily_losses", [])
        if not isinstance(losses, list):
            raise ValueError("var_es.daily_losses must be a list")
        sign_conv = payload.get("loss_sign_convention", self._var_sign_convention)
        seg = payload.get("segmented_by_book", self._var_segmented)
        report = self._var_engine.evaluate(
            daily_losses=[float(x) for x in losses],
            loss_sign_convention=sign_conv,
            book_losses=payload.get("book_losses"),
            segmented_by_book=seg,
        )
        return {
            "status": report.status,
            "reason_code": report.reason_code,
            "var_95": report.var_95,
            "es_95": report.es_95,
            "var_99": report.var_99,
            "es_99": report.es_99,
            "var_breach": report.var_breach,
            "parametric_var_included_in_trigger": report.parametric_var_included_in_trigger,
            "small_sample_99_warning": report.small_sample_99_warning,
            "tail_count_95": report.tail_count_95,
            "tail_count_99": report.tail_count_99,
            "odr14_config_lock": self._var_sign_convention is None,
        }

    def _evaluate_kill_switch(self, payload: Dict[str, Any], eval_dt: datetime) -> Dict[str, Any]:
        st_in = payload.get("state") or {}
        state = KillSwitchState(
            status=str(st_in.get("status", "NORMAL")),
            latched_at=_parse_utc_dt(st_in["latched_at"], eval_dt) if st_in.get("latched_at") else None,
            clean_consecutive_cycles=int(st_in.get("clean_consecutive_cycles", 0)),
            recovering_clean_days=int(st_in.get("recovering_clean_days", 0)),
            measurement_week_id=st_in.get("measurement_week_id"),
            last_reason=str(st_in.get("last_reason", "INIT")),
        )
        now = _parse_utc_dt(payload.get("now_utc"), eval_dt)
        updated = self._ks_engine.evaluate_cycle(
            state=state,
            now=now,
            daily_pnl_pct=float(payload["daily_pnl_pct"]),
            drawdown_pct=float(payload["drawdown_pct"]),
            weekly_pnl_pct=float(payload.get("weekly_pnl_pct", 0.0)),
            measurement_week_id=str(payload.get("measurement_week_id", now.strftime("%Y-W%W"))),
            is_trading_day_open_after_latch=bool(payload.get("is_trading_day_open_after_latch", False)),
            portfolio_reconciled=bool(payload.get("portfolio_reconciled", False)),
            authorized_reset_approved=bool(payload.get("authorized_reset_approved", False)),
        )
        return {
            "status": updated.status,
            "last_reason": updated.last_reason,
            "latched_at": updated.latched_at.isoformat() if updated.latched_at else None,
            "clean_consecutive_cycles": updated.clean_consecutive_cycles,
            "recovering_clean_days": updated.recovering_clean_days,
            "measurement_week_id": updated.measurement_week_id,
            "calendar_reset": False,
        }

    def run_cycle(
        self,
        snapshot: CanonicalSnapshot,
        candidates_by_symbol: Optional[Dict[str, Dict[str, Any]]] = None,
        positions_by_symbol: Optional[Dict[str, Dict[str, Any]]] = None,
        market_data_by_symbol: Optional[Dict[str, Dict[str, Any]]] = None,
        cooldown_symbols: Optional[List[str]] = None,
        kill_switch_state: str = "NORMAL",
        equity_usd: Optional[float] = None,
        now_utc: Optional[datetime] = None,
        var_es_payload: Optional[Dict[str, Any]] = None,
        kill_switch_payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        eval_dt = now_utc or datetime.now(timezone.utc)
        if eval_dt.tzinfo is None:
            eval_dt = eval_dt.replace(tzinfo=timezone.utc)

        # Evaluate risk engines BEFORE AL/SAT coordination (fail-safe to stricter kill switch state)
        var_es_result: Optional[Dict[str, Any]] = None
        ks_result: Optional[Dict[str, Any]] = None
        effective_ks_state = str(kill_switch_state or "NORMAL").strip().upper()
        if var_es_payload is not None:
            var_es_result = self._evaluate_var_es(var_es_payload)
        if kill_switch_payload is not None:
            ks_result = self._evaluate_kill_switch(kill_switch_payload, eval_dt)
            computed_ks = str(ks_result["status"]).strip().upper()
            if _KILL_SWITCH_SEVERITY.get(computed_ks, 3) > _KILL_SWITCH_SEVERITY.get(effective_ks_state, 0):
                effective_ks_state = computed_ks

        cand_map = {k.strip().upper(): v for k, v in (candidates_by_symbol or {}).items()}
        pos_map = {k.strip().upper(): v for k, v in (positions_by_symbol or {}).items()}
        md_map = {k.strip().upper(): v for k, v in (market_data_by_symbol or {}).items()}
        cd_set = {s.strip().upper() for s in (cooldown_symbols or [])}

        symbols = sorted(set(cand_map.keys()) | set(pos_map.keys()))
        if not symbols:
            symbols = sorted({r.symbol for r in snapshot.records})

        cycle_id = f"cycle-{uuid.uuid4().hex[:12]}"
        decisions: List[Dict[str, Any]] = []
        envelopes: List[Dict[str, Any]] = []

        for sym in symbols:
            # 1. AL evaluation bound to snapshot
            al_result: Optional[Dict[str, Any]] = None
            al_action: Optional[str] = None
            if sym in cand_map:
                al_result = self._buy_scanner.evaluate_candidate(
                    snapshot=snapshot,
                    symbol=sym,
                    candidate_data=cand_map[sym],
                    kill_switch_state=effective_ks_state,
                    equity_usd=equity_usd,
                )
                al_action = str(al_result["al_action"])

            # 2. SAT evaluation bound to the EXACT SAME snapshot price
            sat_decision: Optional[SatDecision] = None
            sat_dict: Optional[Dict[str, Any]] = None
            price_error: Optional[str] = None
            has_open = sym in pos_map
            if has_open:
                try:
                    canonical_close = snapshot.require_price(sym, PriceBasis.LAST_CLOSE)
                except ContractValidationError as exc:
                    price_error = str(exc)
                    canonical_close = None

                pos = _build_position_state(pos_map[sym], sym, eval_dt)
                raw_md = dict(md_map.get(sym, {}))
                if canonical_close is not None:
                    matched_rec = next(
                        (r for r in snapshot.records if r.symbol == sym and r.price_basis == PriceBasis.LAST_CLOSE),
                        None,
                    )
                    # Force SAT to consume the exact CanonicalSnapshot close (zero price divergence)
                    raw_md["close"] = canonical_close
                    raw_md.setdefault("high", canonical_close)
                    raw_md.setdefault("highs", [canonical_close])
                    fq = dict(raw_md.get("field_quality") or {})
                    fq["close"] = "VALID"
                    raw_md["field_quality"] = fq
                    if matched_rec is not None:
                        raw_md.setdefault("available_at", matched_rec.available_at)
                else:
                    # Fail-closed quarantine signal into SellEngine
                    raw_md["quality_status"] = "INVALID"

                # Normalize timezone of available_at before calling read-only arfez_repo SellEngine
                raw_avail = raw_md.get("available_at")
                if isinstance(raw_avail, str) and raw_avail.strip():
                    try:
                        norm_dt = datetime.fromisoformat(raw_avail.strip().replace("Z", "+00:00"))
                        if norm_dt.tzinfo is None:
                            raw_md["available_at"] = None  # Force fail-closed PIT_AVAILABLE_AT_MISSING on naive timestamp
                        else:
                            raw_md["available_at"] = norm_dt.astimezone(timezone.utc).isoformat()
                    except ValueError:
                        raw_md["available_at"] = None
                elif isinstance(raw_avail, datetime):
                    raw_md["available_at"] = None if raw_avail.tzinfo is None else raw_avail.astimezone(timezone.utc).isoformat()

                sat_decision = self._sell_engine.evaluate(pos, raw_md, effective_ks_state, eval_dt)
                sat_dict = _sat_decision_to_dict(sat_decision)

            # 3. Canonical SAT > AL + Phase-1 pyramiding lock coordination
            coord = PortfolioCoordinator.resolve_action(
                al_action=al_action,
                sat_decision=sat_decision,
                in_cooldown=(sym in cd_set),
                enable_pyramiding=bool(self._active_locks.get("ENABLE_PYRAMIDING", False)),
                has_open_position=has_open,
                cfg=self._cfg,
                phase2_owner_approved=False,
            )

            gate_results: Dict[str, Any] = {
                "al": al_result["gates"] if al_result else None,
                "sat": {
                    "exit_risk_score": sat_decision.exit_risk_score,
                    "action": sat_decision.action,
                    "reason_codes": sat_decision.reason_codes,
                    "price_error": price_error,
                }
                if sat_decision
                else None,
                "coordinator": {
                    "action": coord.action,
                    "reason_code": coord.reason_code,
                    "reason_codes": coord.reason_codes,
                    "has_open_position": coord.has_open_position,
                },
                "risk": {
                    "effective_kill_switch_state": effective_ks_state,
                    "var_es_status": var_es_result["status"] if var_es_result else None,
                    "var_breach": var_es_result["var_breach"] if var_es_result else None,
                    "calendar_reset": False,
                },
            }

            envelope = DecisionSnapshot(
                decision_id=f"{cycle_id}-{sym}",
                snapshot_id=snapshot.snapshot_id,
                data_snapshot_sha256=snapshot.data_snapshot_sha256,
                config_hash=self._config_hash,
                engine_version="STAGE_3_UNIFIED_DRY_RUN",
                prompt_manifest_version=self._prompt_manifest_version,
                model_version="NONE_DETERMINISTIC_RULE_ENGINE",
                active_locks=self._active_locks,
                gate_results=gate_results,
                decision=coord.action,
            )

            decisions.append(
                {
                    "symbol": sym,
                    "coordinated_action": coord.action,
                    "coordinated_reason_code": coord.reason_code,
                    "coordinated_reason_codes": coord.reason_codes,
                    "has_open_position": coord.has_open_position,
                    "al": al_result,
                    "sat": sat_dict,
                    "decision_snapshot": envelope.to_dict(),
                }
            )
            envelopes.append(envelope.to_dict())

        return {
            "cycle_id": cycle_id,
            "snapshot_id": snapshot.snapshot_id,
            "asof_date": snapshot.asof_date,
            "data_snapshot_sha256": snapshot.data_snapshot_sha256,
            "config_hash": self._config_hash,
            "kill_switch_state": effective_ks_state,
            "risk_evaluation": {
                "var_es": var_es_result,
                "kill_switch": ks_result,
            },
            "execution_mode": "DRY_RUN_RECOMMENDATION_ONLY",
            "live_execution_allowed": False,
            "auto_order_sent": False,
            "symbol_count": len(decisions),
            "decisions": decisions,
            "decision_envelopes": envelopes,
        }
