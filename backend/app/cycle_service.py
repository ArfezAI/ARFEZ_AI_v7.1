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


class UnifiedCycleService:
    """Runs AL scanner + SAT SellEngine + PortfolioCoordinator on ONE CanonicalSnapshot."""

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
    ) -> Dict[str, Any]:
        eval_dt = now_utc or datetime.now(timezone.utc)
        if eval_dt.tzinfo is None:
            eval_dt = eval_dt.replace(tzinfo=timezone.utc)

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
                    kill_switch_state=kill_switch_state,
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

                sat_decision = self._sell_engine.evaluate(pos, raw_md, kill_switch_state, eval_dt)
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
            "kill_switch_state": kill_switch_state,
            "execution_mode": "DRY_RUN_RECOMMENDATION_ONLY",
            "live_execution_allowed": False,
            "auto_order_sent": False,
            "symbol_count": len(decisions),
            "decisions": decisions,
            "decision_envelopes": envelopes,
        }
