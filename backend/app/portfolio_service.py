"""ARFEZ AI v7.1 — Stage 4 PortfolioLedgerService & Risk Gate Facade.

Enforces the Golden Rule:
  positions and cash_ledger NEVER change without a verified row in fill_ledger.

Uses canonical arfez.core.portfolio_state_store.PortfolioStateStore,
arfez.core.pipeline.process_fill_event, arfez.core.rotation_engine.RotationEngine,
arfez.core.risk_math_engines.VarEsEngine, and KillSwitchEngine.
Local runtime uses SQLite (parameterized, append-only ledger mirrors); production
PostgreSQL 15+ DDL is provided in backend/migrations/0001_arfez_v71_postgres_schema.sql.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

from arfez.core.pipeline import process_fill_event
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState
from arfez.core.risk_math_engines import KillSwitchEngine, KillSwitchState, VarEsEngine
from arfez.core.rotation_engine import RotationEngine
from arfez.core.sell_engine import SellEngine


def _parse_utc(raw: Any, fallback: Optional[datetime] = None) -> datetime:
    if raw is None:
        return fallback or datetime.now(timezone.utc)
    if isinstance(raw, datetime):
        return raw if raw.tzinfo is not None else raw.replace(tzinfo=timezone.utc)
    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def _pos_to_dict(pos: PositionState) -> Dict[str, Any]:
    return {
        "position_id": pos.position_id,
        "symbol": pos.symbol,
        "entry_price": pos.entry_price,
        "entry_time": pos.entry_time.isoformat(),
        "initial_quantity": pos.initial_quantity,
        "current_quantity": pos.current_quantity,
        "initial_stop": pos.initial_stop,
        "current_stop": pos.current_stop,
        "highest_high_since_entry": pos.highest_high_since_entry,
        "profit_floor": pos.profit_floor,
        "trim_level": pos.trim_level,
        "status": pos.status,
        "realized_pnl": pos.realized_pnl,
        "cooldown_until": pos.cooldown_until.isoformat() if pos.cooldown_until else None,
        "front_run_tp_executed": pos.front_run_tp_executed,
    }


class PortfolioLedgerService:
    """Thread-safe repository facade enforcing append-only 5-table reconciliation."""

    def __init__(self, cfg: Dict[str, Any], db_path: Optional[str] = None) -> None:
        self._cfg = cfg
        self._lock = threading.RLock()
        self._db_path = db_path or os.environ.get("ARFEZ_SQLITE_DB_PATH", ":memory:")

        # Reuse canonical PortfolioStateStore without mutating arfez_repo/
        store = PortfolioStateStore.__new__(PortfolioStateStore)
        store.conn = sqlite3.connect(self._db_path, check_same_thread=False)
        store._init_schema()
        self._store = store

        self._sell_engine = SellEngine(cfg)
        self._rot_engine = RotationEngine(cfg)

        risk_cfg = cfg.get("risk", {})
        self._var_engine = VarEsEngine(
            window_days=int(risk_cfg.get("VAR_WINDOW_DAYS", 252)),
            var_95_limit=float(risk_cfg.get("VAR_95_DAILY_LIMIT", 0.025)),
            var_99_limit=float(risk_cfg.get("VAR_99_DAILY_LIMIT", 0.040)),
        )
        # Strict ODR-14 lock read directly from thresholds.yaml
        p7 = (
            cfg.get("sat", {})
            .get("v7_draft_proposals_pending_owner_approval", {})
            .get("priority_7_pending_owner_approval", {})
        )
        self._var_sign_convention: Optional[str] = p7.get("VAR_LOSS_SIGN_CONVENTION")
        self._var_segmented: Optional[bool] = p7.get("VAR_SEGMENTED_BY_BOOK")

        self._ks_engine = KillSwitchEngine(cfg.get("kill_switch", {}))
        self._init_reconciliation_tables()

    def _init_reconciliation_tables(self) -> None:
        with self._lock:
            self._store.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS forecasts (
                    forecast_id TEXT PRIMARY KEY,
                    snapshot_id TEXT NOT NULL,
                    symbol TEXT NOT NULL,
                    horizon_days INTEGER NOT NULL,
                    dir_prob REAL,
                    ret_prob REAL,
                    class_probability_json TEXT NOT NULL,
                    arfez_score REAL,
                    model_version TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._store.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS decision_snapshots (
                    decision_id TEXT PRIMARY KEY,
                    snapshot_id TEXT NOT NULL,
                    data_snapshot_sha256 TEXT NOT NULL,
                    config_hash TEXT NOT NULL,
                    engine_version TEXT NOT NULL,
                    prompt_manifest_version TEXT NOT NULL,
                    model_version TEXT NOT NULL,
                    active_locks_json TEXT NOT NULL,
                    gate_results_json TEXT NOT NULL,
                    decision TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._store.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cash_ledger (
                    cash_entry_id TEXT PRIMARY KEY,
                    fill_id TEXT UNIQUE,
                    entry_type TEXT NOT NULL,
                    currency TEXT NOT NULL DEFAULT 'USD',
                    cash_delta REAL NOT NULL,
                    note TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._store.conn.commit()

    def open_position_manual(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Explicit manual/paper position seed (separate from order_intents)."""
        sym = str(payload["symbol"]).strip().upper()
        entry_price = float(payload["entry_price"])
        init_qty = int(payload.get("initial_quantity", payload["current_quantity"]))
        curr_qty = int(payload["current_quantity"])
        if entry_price <= 0 or init_qty <= 0 or curr_qty < 0 or curr_qty > init_qty:
            raise ValueError("Invalid entry_price or quantity values")
        init_stop = float(payload["initial_stop"])
        curr_stop = float(payload.get("current_stop", init_stop))
        now = _parse_utc(payload.get("entry_time"))
        pos_id = str(payload.get("position_id") or f"pos-{now.strftime('%Y%m%d')}-{sym}-{uuid.uuid4().hex[:6]}")
        pos = PositionState(
            position_id=pos_id,
            symbol=sym,
            entry_price=entry_price,
            entry_time=now,
            initial_quantity=init_qty,
            current_quantity=curr_qty,
            initial_stop=init_stop,
            current_stop=curr_stop,
            highest_high_since_entry=float(payload.get("highest_high_since_entry", entry_price)),
            profit_floor=float(payload.get("profit_floor", 0.0)),
            status=str(payload.get("status", "HOLD")),
        )
        with self._lock:
            self._store.upsert(pos)
        return {"status": "POSITION_SAVED", "position": _pos_to_dict(pos)}

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        fid = str(payload.get("forecast_id") or f"fc-{uuid.uuid4().hex[:12]}")
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._store.conn.execute(
                """
                INSERT INTO forecasts (
                    forecast_id, snapshot_id, symbol, horizon_days, dir_prob, ret_prob,
                    class_probability_json, arfez_score, model_version, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fid,
                    str(payload["snapshot_id"]),
                    str(payload["symbol"]).strip().upper(),
                    int(payload.get("horizon_days", 5)),
                    float(payload["dir_prob"]) if payload.get("dir_prob") is not None else None,
                    float(payload["ret_prob"]) if payload.get("ret_prob") is not None else None,
                    json.dumps(payload.get("class_probability", {}), sort_keys=True),
                    float(payload["arfez_score"]) if payload.get("arfez_score") is not None else None,
                    str(payload.get("model_version", "NONE_DETERMINISTIC_RULE_ENGINE")),
                    now_iso,
                ),
            )
            self._store.conn.commit()
        return {"status": "FORECAST_RECORDED", "forecast_id": fid}

    def record_decision_snapshot(self, envelope: Dict[str, Any]) -> Dict[str, Any]:
        dec_id = str(envelope["decision_id"])
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._lock:
            self._store.conn.execute(
                """
                INSERT INTO decision_snapshots (
                    decision_id, snapshot_id, data_snapshot_sha256, config_hash,
                    engine_version, prompt_manifest_version, model_version,
                    active_locks_json, gate_results_json, decision, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    dec_id,
                    str(envelope["snapshot_id"]),
                    str(envelope["data_snapshot_sha256"]),
                    str(envelope["config_hash"]),
                    str(envelope.get("engine_version", "STAGE_4")),
                    str(envelope.get("prompt_manifest_version", "UNKNOWN")),
                    str(envelope.get("model_version", "NONE_DETERMINISTIC_RULE_ENGINE")),
                    json.dumps(envelope.get("active_locks", {}), sort_keys=True),
                    json.dumps(envelope.get("gate_results", {}), sort_keys=True),
                    str(envelope["decision"]),
                    now_iso,
                ),
            )
            self._store.conn.commit()
        return {"status": "DECISION_RECORDED", "decision_id": dec_id}

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Registers PENDING_FILL_CONFIRMATION intent. NEVER mutates positions or cash_ledger."""
        pos_id = str(payload["position_id"]).strip()
        sym = str(payload["symbol"]).strip().upper()
        action = str(payload["action"]).strip().upper()
        if action not in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}:
            raise ValueError("action must be one of TRIM_25, TRIM_50, TRIM_75, EXIT")
        intended_qty = int(payload["intended_qty"])
        if intended_qty <= 0:
            raise ValueError("intended_qty must be > 0")

        with self._lock:
            pos = self._store.get_by_position_id(pos_id)
            if pos is None:
                raise KeyError(f"Position not found: {pos_id}")
            if pos.symbol != sym:
                raise ValueError(f"Position symbol mismatch: expected {pos.symbol}, got {sym}")
            if intended_qty > pos.current_quantity:
                raise ValueError(f"intended_qty ({intended_qty}) exceeds current_quantity ({pos.current_quantity})")

            intent_id = str(payload.get("order_intent_id") or f"intent-{pos_id}-{action}-{uuid.uuid4().hex[:8]}")
            now_iso = _parse_utc(payload.get("created_at")).isoformat()
            intent = {
                "order_intent_id": intent_id,
                "position_id": pos_id,
                "symbol": sym,
                "action": action,
                "intended_qty": intended_qty,
                "limit_or_ref_price": float(payload["limit_or_ref_price"]) if payload.get("limit_or_ref_price") is not None else None,
                "recommended_order_type": str(payload.get("recommended_order_type", "LIMIT" if action != "EXIT" else "MKT")),
                "front_run_tp_triggered": bool(payload.get("front_run_tp_triggered", False)),
                "status": "PENDING_FILL_CONFIRMATION",
                "created_at": now_iso,
            }
            saved = self._store.register_order_intent(intent)
        return {
            "status": "PENDING_FILL_CONFIRMATION",
            "position_mutated": False,
            "cash_mutated": False,
            "order_intent": saved,
        }

    def apply_fill(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Applies verified FillEvent via canonical process_fill_event and updates cash_ledger ONLY on fill."""
        fill_event = dict(payload.get("fill_event", payload))
        md = dict(payload.get("market_data") or {})
        md.setdefault("regime", "NEUTRAL")
        md.setdefault("close", float(fill_event.get("fill_price", 0.0) or 0.0))
        md.setdefault("atr14", 1.0)
        now = _parse_utc(payload.get("now_utc"))

        with self._lock:
            result = process_fill_event(
                store=self._store,
                sell_engine=self._sell_engine,
                rot_engine=self._rot_engine,
                fill_event=fill_event,
                md=md,
                now=now,
                candidates=[],
            )
            status = result.get("status", "UNKNOWN")
            cash_entry_id: Optional[str] = None
            cash_delta_recorded: float = 0.0

            if status in ("FILL_APPLIED", "FILL_ADJUSTMENT_APPLIED"):
                fill_id = str(fill_event["fill_id"])
                row = self._store.conn.execute(
                    "SELECT cash_delta FROM fill_ledger WHERE fill_id = ?",
                    (fill_id,),
                ).fetchone()
                if row is not None:
                    cash_delta_recorded = float(row[0])
                    cash_entry_id = f"cash-{uuid.uuid4().hex[:12]}"
                    entry_type = "FILL_SETTLEMENT" if status == "FILL_APPLIED" else "FILL_ADJUSTMENT"
                    self._store.conn.execute(
                        """
                        INSERT INTO cash_ledger (cash_entry_id, fill_id, entry_type, currency, cash_delta, note, created_at)
                        VALUES (?, ?, ?, 'USD', ?, ?, ?)
                        """,
                        (
                            cash_entry_id,
                            fill_id,
                            entry_type,
                            cash_delta_recorded,
                            f"{fill_event.get('symbol')} {fill_event.get('action')} {fill_event.get('fill_status')}",
                            now.isoformat(),
                        ),
                    )
                    self._store.conn.commit()

        pos_obj = result.get("position")
        return {
            "status": status,
            "reconciliation_required": bool(result.get("reconciliation_required", False)),
            "cash_entry_id": cash_entry_id,
            "cash_delta_recorded": cash_delta_recorded,
            "position": _pos_to_dict(pos_obj) if isinstance(pos_obj, PositionState) else None,
            "allocation": result.get("allocation"),
            "live_execution_allowed": False,
        }

    def verify_audit_chain(self) -> Dict[str, Any]:
        with self._lock:
            rows = self._store.conn.execute(
                "SELECT audit_id, prev_hash, record_hash, payload_json FROM audit_trail ORDER BY audit_id ASC"
            ).fetchall()
        expected_prev = "0" * 64
        for audit_id, prev_hash, record_hash, payload_json in rows:
            if prev_hash != expected_prev:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            payload = json.loads(payload_json)
            canonical = f"{prev_hash}|{json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)}"
            actual_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            if actual_hash != record_hash:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            expected_prev = record_hash
        return {"valid": True, "row_count": len(rows), "head_hash": expected_prev}

    def get_portfolio_summary(self) -> Dict[str, Any]:
        with self._lock:
            cur = self._store.conn.execute(
                "SELECT position_id, symbol, entry_price, current_quantity, initial_quantity, current_stop, status, realized_pnl FROM positions ORDER BY position_id ASC"
            )
            positions = [
                {
                    "position_id": r[0],
                    "symbol": r[1],
                    "entry_price": r[2],
                    "current_quantity": r[3],
                    "initial_quantity": r[4],
                    "current_stop": r[5],
                    "status": r[6],
                    "realized_pnl": r[7],
                }
                for r in cur.fetchall()
            ]
            cash_balance = float(
                self._store.conn.execute("SELECT COALESCE(SUM(cash_delta), 0.0) FROM cash_ledger").fetchone()[0]
            )
            counts = {
                tbl: int(self._store.conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0])
                for tbl in ("forecasts", "decision_snapshots", "order_intents", "fill_ledger", "cash_ledger", "audit_trail")
            }
        return {
            "database_mode": "LOCAL_SQLITE_DEV_LEDGER_PG_DDL_READY",
            "postgres_migration_file": "backend/migrations/0001_arfez_v71_postgres_schema.sql",
            "position_count": len(positions),
            "positions": positions,
            "cash_ledger_balance_usd": round(cash_balance, 6),
            "table_counts": counts,
            "audit_chain": self.verify_audit_chain(),
            "live_execution_allowed": False,
        }

    def get_reconciliation_snapshot(self) -> Dict[str, Any]:
        with self._lock:
            summary = self.get_portfolio_summary()
            intents = [
                {
                    "order_intent_id": r[0],
                    "position_id": r[1],
                    "symbol": r[2],
                    "action": r[3],
                    "intended_qty": r[4],
                    "filled_qty": r[5],
                    "status": r[6],
                    "last_broker_event_seq": r[7],
                }
                for r in self._store.conn.execute(
                    "SELECT order_intent_id, position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq FROM order_intents ORDER BY created_at ASC"
                ).fetchall()
            ]
            fills = [
                {
                    "fill_id": r[0],
                    "order_intent_id": r[1],
                    "position_id": r[2],
                    "action": r[3],
                    "fill_status": r[4],
                    "net_filled_qty": r[5],
                    "fill_price": r[6],
                    "cash_delta": r[7],
                    "pnl_delta": r[8],
                    "broker_event_seq": r[9],
                }
                for r in self._store.conn.execute(
                    "SELECT fill_id, order_intent_id, position_id, action, fill_status, net_filled_qty, fill_price, cash_delta, pnl_delta, broker_event_seq FROM fill_ledger ORDER BY created_at ASC"
                ).fetchall()
            ]
            cash_entries = [
                {
                    "cash_entry_id": r[0],
                    "fill_id": r[1],
                    "entry_type": r[2],
                    "cash_delta": r[3],
                    "note": r[4],
                }
                for r in self._store.conn.execute(
                    "SELECT cash_entry_id, fill_id, entry_type, cash_delta, note FROM cash_ledger ORDER BY created_at ASC"
                ).fetchall()
            ]
        return {
            **summary,
            "order_intents": intents,
            "fill_ledger": fills,
            "cash_ledger": cash_entries,
        }

    def evaluate_var_es(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        losses: Sequence[float] = payload.get("daily_losses", [])
        if not isinstance(losses, list):
            raise ValueError("daily_losses must be a list")
        # Strictly preserve ODR-14 lock: default from thresholds.yaml (None == LOCKED)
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

    def evaluate_kill_switch(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        st_in = payload.get("state") or {}
        state = KillSwitchState(
            status=str(st_in.get("status", "NORMAL")),
            latched_at=_parse_utc(st_in["latched_at"]) if st_in.get("latched_at") else None,
            clean_consecutive_cycles=int(st_in.get("clean_consecutive_cycles", 0)),
            recovering_clean_days=int(st_in.get("recovering_clean_days", 0)),
            measurement_week_id=st_in.get("measurement_week_id"),
            last_reason=str(st_in.get("last_reason", "INIT")),
        )
        now = _parse_utc(payload.get("now_utc"))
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
