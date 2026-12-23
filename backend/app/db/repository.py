"""ARFEZ AI v7.1 — Portfolio Repository Abstraction (SQLite dev/test + PostgreSQL 15+ prod/shadow).

Golden Rule:
  positions and cash_ledger NEVER change without a verified row in fill_ledger.
  order_intents registration NEVER mutates positions or cash_ledger.
  Duplicate fill_id or (order_intent_id, broker_event_seq) returns DUPLICATE_NOOP.
  Audit trail uses append-only SHA-256 hash chaining (linearized with
  pg_advisory_xact_lock on PostgreSQL).
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Protocol

from arfez.core.pipeline import process_fill_event
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState
from arfez.core.rotation_engine import RotationEngine
from arfez.core.sell_engine import SellEngine
from backend.app.db.adapter import PostgresAdapter, SQLiteAdapter

AUDIT_CHAIN_ADVISORY_LOCK_KEY = 71020261221
GENESIS_HASH = "0" * 64


def parse_utc(raw: Any, fallback: Optional[datetime] = None) -> datetime:
    if raw is None:
        return fallback or datetime.now(timezone.utc)
    if isinstance(raw, datetime):
        return raw if raw.tzinfo is not None else raw.replace(tzinfo=timezone.utc)
    dt = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def pos_to_dict(pos: PositionState) -> Dict[str, Any]:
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


def compute_audit_hash(prev_hash: str, payload: Dict[str, Any]) -> str:
    canonical = f"{prev_hash}|{json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)}"
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class PortfolioRepository(Protocol):
    backend: str

    def init_schema(self) -> None: ...

    def upsert_position(self, pos: PositionState) -> None: ...

    def save_canonical_snapshot(self, snapshot_dict: Dict[str, Any]) -> Dict[str, Any]: ...

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]: ...

    def record_decision_snapshot(self, envelope: Dict[str, Any]) -> Dict[str, Any]: ...

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]: ...

    def apply_fill(self, payload: Dict[str, Any], sell_engine: SellEngine, rot_engine: RotationEngine) -> Dict[str, Any]: ...

    def verify_audit_chain(self) -> Dict[str, Any]: ...

    def get_portfolio_summary(self) -> Dict[str, Any]: ...

    def get_reconciliation_snapshot(self) -> Dict[str, Any]: ...


class SQLitePortfolioRepository:
    """Backward-compatible SQLite repository wrapping canonical PortfolioStateStore."""

    backend = "sqlite"

    def __init__(self, adapter: SQLiteAdapter) -> None:
        self._adapter = adapter
        self._lock = adapter.lock
        store = PortfolioStateStore.__new__(PortfolioStateStore)
        store.conn = adapter.conn
        store._init_schema()
        self._store = store
        self.init_schema()

    @property
    def store(self) -> PortfolioStateStore:
        return self._store

    def init_schema(self) -> None:
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS canonical_snapshots (
                    snapshot_id TEXT PRIMARY KEY,
                    asof_date TEXT NOT NULL,
                    data_snapshot_sha256 TEXT NOT NULL,
                    record_count INTEGER NOT NULL CHECK (record_count > 0),
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS canonical_market_records (
                    record_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    snapshot_id TEXT NOT NULL REFERENCES canonical_snapshots(snapshot_id) ON DELETE RESTRICT,
                    symbol TEXT NOT NULL,
                    currency TEXT NOT NULL,
                    instrument_class TEXT,
                    price_basis TEXT NOT NULL,
                    value REAL NOT NULL CHECK (value > 0),
                    asof_date TEXT NOT NULL,
                    published_at TEXT NOT NULL,
                    available_at TEXT NOT NULL,
                    revision_no INTEGER NOT NULL CHECK (revision_no >= 1),
                    source TEXT NOT NULL,
                    data_type TEXT NOT NULL,
                    quality_status TEXT NOT NULL,
                    payload_sha256 TEXT NOT NULL,
                    UNIQUE (snapshot_id, symbol, price_basis, revision_no)
                )
                """
            )
            conn.execute(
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
            conn.execute(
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
            conn.execute(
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

    def upsert_position(self, pos: PositionState) -> None:
        with self._lock:
            self._store.upsert(pos)

    def save_canonical_snapshot(self, snapshot_dict: Dict[str, Any]) -> Dict[str, Any]:
        snapshot_id = str(snapshot_dict["snapshot_id"]).strip()
        asof_date = str(snapshot_dict["asof_date"]).strip()
        sha = str(snapshot_dict["data_snapshot_sha256"]).strip()
        records = list(snapshot_dict.get("records") or [])
        if not snapshot_id or not asof_date or not sha or not records:
            raise ValueError("snapshot_id, asof_date, data_snapshot_sha256, and non-empty records are required")
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._adapter.transaction() as conn:
            existing = conn.execute(
                "SELECT data_snapshot_sha256, record_count FROM canonical_snapshots WHERE snapshot_id = ?",
                (snapshot_id,),
            ).fetchone()
            if existing is not None:
                if str(existing[0]) != sha:
                    raise ValueError(
                        f"Snapshot ID collision with different SHA-256 for {snapshot_id}: "
                        f"existing={existing[0]} incoming={sha}"
                    )
                return {
                    "status": "ALREADY_EXISTS",
                    "snapshot_id": snapshot_id,
                    "data_snapshot_sha256": sha,
                    "record_count": int(existing[1]),
                }
            conn.execute(
                """
                INSERT INTO canonical_snapshots (snapshot_id, asof_date, data_snapshot_sha256, record_count, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (snapshot_id, asof_date, sha, len(records), now_iso),
            )
            for rec in records:
                conn.execute(
                    """
                    INSERT INTO canonical_market_records (
                        snapshot_id, symbol, currency, instrument_class, price_basis, value,
                        asof_date, published_at, available_at, revision_no, source, data_type,
                        quality_status, payload_sha256
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        snapshot_id,
                        str(rec["symbol"]).strip().upper(),
                        str(rec["currency"]).strip().upper(),
                        rec.get("instrument_class"),
                        str(rec["price_basis"]),
                        float(rec["value"]),
                        str(rec["asof_date"]),
                        str(rec["published_at"]),
                        str(rec["available_at"]),
                        int(rec.get("revision_no", 1)),
                        str(rec["source"]),
                        str(rec["data_type"]),
                        str(rec["quality_status"]),
                        str(rec["payload_sha256"]),
                    ),
                )
        return {
            "status": "SNAPSHOT_SAVED",
            "snapshot_id": snapshot_id,
            "data_snapshot_sha256": sha,
            "record_count": len(records),
        }

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        fid = str(payload.get("forecast_id") or f"fc-{uuid.uuid4().hex[:12]}")
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._adapter.transaction() as conn:
            conn.execute(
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
        return {"status": "FORECAST_RECORDED", "forecast_id": fid}

    def record_decision_snapshot(self, envelope: Dict[str, Any]) -> Dict[str, Any]:
        dec_id = str(envelope["decision_id"])
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._adapter.transaction() as conn:
            conn.execute(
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
                    str(envelope.get("engine_version", "TASK_1_DB")),
                    str(envelope.get("prompt_manifest_version", "UNKNOWN")),
                    str(envelope.get("model_version", "NONE_DETERMINISTIC_RULE_ENGINE")),
                    json.dumps(envelope.get("active_locks", {}), sort_keys=True),
                    json.dumps(envelope.get("gate_results", {}), sort_keys=True),
                    str(envelope["decision"]),
                    now_iso,
                ),
            )
        return {"status": "DECISION_RECORDED", "decision_id": dec_id}

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]:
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
            now_iso = parse_utc(payload.get("created_at")).isoformat()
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

    def apply_fill(self, payload: Dict[str, Any], sell_engine: SellEngine, rot_engine: RotationEngine) -> Dict[str, Any]:
        fill_event = dict(payload.get("fill_event", payload))
        md = dict(payload.get("market_data") or {})
        md.setdefault("regime", "NEUTRAL")
        md.setdefault("close", float(fill_event.get("fill_price", 0.0) or 0.0))
        md.setdefault("atr14", 1.0)
        now = parse_utc(payload.get("now_utc"))

        with self._lock:
            result = process_fill_event(
                store=self._store,
                sell_engine=sell_engine,
                rot_engine=rot_engine,
                fill_event=fill_event,
                md=md,
                now=now,
                candidates=[],
            )
            status = result.get("status", "UNKNOWN")
            cash_entry_id: Optional[str] = None
            cash_delta_recorded = 0.0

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
            "position": pos_to_dict(pos_obj) if isinstance(pos_obj, PositionState) else None,
            "allocation": result.get("allocation"),
            "live_execution_allowed": False,
        }

    def verify_audit_chain(self) -> Dict[str, Any]:
        with self._lock:
            rows = self._store.conn.execute(
                "SELECT audit_id, prev_hash, record_hash, payload_json FROM audit_trail ORDER BY audit_id ASC"
            ).fetchall()
        expected_prev = GENESIS_HASH
        for audit_id, prev_hash, record_hash, payload_json in rows:
            if prev_hash != expected_prev:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            payload = json.loads(payload_json)
            if compute_audit_hash(prev_hash, payload) != record_hash:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            expected_prev = record_hash
        return {"valid": True, "row_count": len(rows), "head_hash": expected_prev}

    def get_portfolio_summary(self) -> Dict[str, Any]:
        with self._lock:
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
                for r in self._store.conn.execute(
                    "SELECT position_id, symbol, entry_price, current_quantity, initial_quantity, current_stop, status, realized_pnl "
                    "FROM positions ORDER BY position_id ASC"
                ).fetchall()
            ]
            cash_balance = float(
                self._store.conn.execute("SELECT COALESCE(SUM(cash_delta), 0.0) FROM cash_ledger").fetchone()[0]
            )
            counts = {
                tbl: int(self._store.conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0])
                for tbl in (
                    "canonical_snapshots",
                    "forecasts",
                    "decision_snapshots",
                    "order_intents",
                    "fill_ledger",
                    "cash_ledger",
                    "audit_trail",
                )
            }
        return {
            "database_mode": self._adapter.config.database_mode_label,
            "database_status": "OK",
            "database_target": self._adapter.config.redacted_target,
            "postgres_migration_files": [
                "backend/migrations/0001_arfez_v71_postgres_schema.sql",
                "backend/migrations/0002_arfez_v71_postgres_parity_and_indexes.sql",
                "backend/migrations/0003_arfez_v71_jobs_and_ops.sql",
                "backend/migrations/0004_arfez_v71_pit_universe_and_bars.sql",
            ],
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
                    "SELECT order_intent_id, position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq "
                    "FROM order_intents ORDER BY created_at ASC"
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
                    "SELECT fill_id, order_intent_id, position_id, action, fill_status, net_filled_qty, fill_price, cash_delta, pnl_delta, broker_event_seq "
                    "FROM fill_ledger ORDER BY created_at ASC"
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


class PostgresPortfolioRepository:
    """Production PostgreSQL 15+ repository with SELECT ... FOR UPDATE & advisory-locked audit chain.

    NOTE: Requires live PostgreSQL 15+ and 'psycopg[binary,pool]>=3.2.0'.
    Not executed in containers without PostgreSQL (reported honestly as NOT_VERIFIED).
    """

    backend = "postgres"

    def __init__(self, adapter: PostgresAdapter, auto_migrate: bool = False) -> None:
        self._adapter = adapter
        if auto_migrate:
            self._adapter.apply_migrations()

    def init_schema(self) -> None:
        self._adapter.apply_migrations()

    def upsert_position(self, pos: PositionState) -> None:
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO positions (
                        position_id, symbol, entry_price, entry_time,
                        initial_quantity, current_quantity, initial_stop, current_stop,
                        highest_high_since_entry, profit_floor, trim_level, status,
                        cooldown_until, realized_pnl, exit_reasons_log,
                        front_run_tp_executed, liquidity_confidence_level,
                        stop_buffer_applied, tp_front_run_offset, effective_rr_net,
                        recommended_order_type, intraday_breach_count,
                        asymmetric_tpsl_active, intraday_breach_timestamps,
                        avg_entry_cost, cost_basis_usd, last_action_date,
                        last_collar_breach_nyse_date, schema_version, source,
                        asof_date, available_at, quality_status,
                        last_exit_risk_score, active_score_band, last_trim_trigger_score,
                        updated_at
                    ) VALUES (
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s, %s,
                        %s, %s, %s::jsonb,
                        %s, %s,
                        %s, %s, %s,
                        %s, %s,
                        %s, %s::jsonb,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        %s, %s, %s,
                        NOW()
                    )
                    ON CONFLICT (position_id) DO UPDATE SET
                        current_quantity = EXCLUDED.current_quantity,
                        current_stop = EXCLUDED.current_stop,
                        highest_high_since_entry = EXCLUDED.highest_high_since_entry,
                        profit_floor = EXCLUDED.profit_floor,
                        trim_level = EXCLUDED.trim_level,
                        status = EXCLUDED.status,
                        cooldown_until = EXCLUDED.cooldown_until,
                        realized_pnl = EXCLUDED.realized_pnl,
                        exit_reasons_log = EXCLUDED.exit_reasons_log,
                        front_run_tp_executed = EXCLUDED.front_run_tp_executed,
                        last_action_date = EXCLUDED.last_action_date,
                        last_collar_breach_nyse_date = EXCLUDED.last_collar_breach_nyse_date,
                        last_exit_risk_score = EXCLUDED.last_exit_risk_score,
                        active_score_band = EXCLUDED.active_score_band,
                        last_trim_trigger_score = EXCLUDED.last_trim_trigger_score,
                        updated_at = NOW()
                    """,
                    (
                        pos.position_id,
                        pos.symbol,
                        pos.entry_price,
                        pos.entry_time,
                        pos.initial_quantity,
                        pos.current_quantity,
                        pos.initial_stop,
                        pos.current_stop,
                        pos.highest_high_since_entry,
                        pos.profit_floor,
                        pos.trim_level,
                        pos.status,
                        pos.cooldown_until,
                        pos.realized_pnl,
                        json.dumps(list(pos.exit_reasons_log), ensure_ascii=False),
                        bool(pos.front_run_tp_executed),
                        pos.liquidity_confidence_level,
                        pos.stop_buffer_applied,
                        pos.tp_front_run_offset,
                        pos.effective_rr_net,
                        pos.recommended_order_type,
                        pos.intraday_breach_count,
                        bool(pos.asymmetric_tpsl_active),
                        json.dumps(list(pos.intraday_breach_timestamps), ensure_ascii=False),
                        pos.avg_entry_cost,
                        pos.cost_basis_usd,
                        getattr(pos, "last_action_date", None),
                        getattr(pos, "last_collar_breach_nyse_date", None),
                        getattr(pos, "schema_version", "7.1"),
                        getattr(pos, "source", "PORTFOLIO_STATE_STORE"),
                        getattr(pos, "asof_date", None),
                        getattr(pos, "available_at", None),
                        getattr(pos, "quality_status", "VALID"),
                        getattr(pos, "last_exit_risk_score", None),
                        getattr(pos, "active_score_band", None),
                        getattr(pos, "last_trim_trigger_score", None),
                    ),
                )

    def save_canonical_snapshot(self, snapshot_dict: Dict[str, Any]) -> Dict[str, Any]:
        snapshot_id = str(snapshot_dict["snapshot_id"]).strip()
        asof_date = str(snapshot_dict["asof_date"]).strip()
        sha = str(snapshot_dict["data_snapshot_sha256"]).strip()
        records = list(snapshot_dict.get("records") or [])
        if not snapshot_id or not asof_date or not sha or not records:
            raise ValueError("snapshot_id, asof_date, data_snapshot_sha256, and non-empty records are required")
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT data_snapshot_sha256, record_count FROM canonical_snapshots WHERE snapshot_id = %s",
                    (snapshot_id,),
                )
                existing = cur.fetchone()
                if existing is not None:
                    if str(existing[0]) != sha:
                        raise ValueError(
                            f"Snapshot ID collision with different SHA-256 for {snapshot_id}: "
                            f"existing={existing[0]} incoming={sha}"
                        )
                    return {
                        "status": "ALREADY_EXISTS",
                        "snapshot_id": snapshot_id,
                        "data_snapshot_sha256": sha,
                        "record_count": int(existing[1]),
                    }
                cur.execute(
                    """
                    INSERT INTO canonical_snapshots (snapshot_id, asof_date, data_snapshot_sha256, record_count)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (snapshot_id, asof_date, sha, len(records)),
                )
                for rec in records:
                    cur.execute(
                        """
                        INSERT INTO canonical_market_records (
                            snapshot_id, symbol, currency, instrument_class, price_basis, value,
                            asof_date, published_at, available_at, revision_no, source, data_type,
                            quality_status, payload_sha256
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            snapshot_id,
                            str(rec["symbol"]).strip().upper(),
                            str(rec["currency"]).strip().upper(),
                            rec.get("instrument_class"),
                            str(rec["price_basis"]),
                            float(rec["value"]),
                            str(rec["asof_date"]),
                            parse_utc(rec["published_at"]),
                            parse_utc(rec["available_at"]),
                            int(rec.get("revision_no", 1)),
                            str(rec["source"]),
                            str(rec["data_type"]),
                            str(rec["quality_status"]),
                            str(rec["payload_sha256"]),
                        ),
                    )
        return {
            "status": "SNAPSHOT_SAVED",
            "snapshot_id": snapshot_id,
            "data_snapshot_sha256": sha,
            "record_count": len(records),
        }

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        fid = str(payload.get("forecast_id") or f"fc-{uuid.uuid4().hex[:12]}")
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO forecasts (
                        forecast_id, snapshot_id, symbol, horizon_days, dir_prob, ret_prob,
                        class_probability_json, arfez_score, model_version
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s)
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
                    ),
                )
        return {"status": "FORECAST_RECORDED", "forecast_id": fid}

    def record_decision_snapshot(self, envelope: Dict[str, Any]) -> Dict[str, Any]:
        dec_id = str(envelope["decision_id"])
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO decision_snapshots (
                        decision_id, snapshot_id, data_snapshot_sha256, config_hash,
                        engine_version, prompt_manifest_version, model_version,
                        active_locks_json, gate_results_json, decision
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s::jsonb, %s::jsonb, %s)
                    """,
                    (
                        dec_id,
                        str(envelope["snapshot_id"]),
                        str(envelope["data_snapshot_sha256"]),
                        str(envelope["config_hash"]),
                        str(envelope.get("engine_version", "TASK_1_PG")),
                        str(envelope.get("prompt_manifest_version", "UNKNOWN")),
                        str(envelope.get("model_version", "NONE_DETERMINISTIC_RULE_ENGINE")),
                        json.dumps(envelope.get("active_locks", {}), sort_keys=True),
                        json.dumps(envelope.get("gate_results", {}), sort_keys=True),
                        str(envelope["decision"]),
                    ),
                )
        return {"status": "DECISION_RECORDED", "decision_id": dec_id}

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pos_id = str(payload["position_id"]).strip()
        sym = str(payload["symbol"]).strip().upper()
        action = str(payload["action"]).strip().upper()
        if action not in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}:
            raise ValueError("action must be one of TRIM_25, TRIM_50, TRIM_75, EXIT")
        intended_qty = int(payload["intended_qty"])
        if intended_qty <= 0:
            raise ValueError("intended_qty must be > 0")

        intent_id = str(payload.get("order_intent_id") or f"intent-{pos_id}-{action}-{uuid.uuid4().hex[:8]}")
        now = parse_utc(payload.get("created_at"))
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT symbol, current_quantity FROM positions WHERE position_id = %s FOR UPDATE",
                    (pos_id,),
                )
                row = cur.fetchone()
                if row is None:
                    raise KeyError(f"Position not found: {pos_id}")
                if row[0] != sym:
                    raise ValueError(f"Position symbol mismatch: expected {row[0]}, got {sym}")
                if intended_qty > int(row[1]):
                    raise ValueError(f"intended_qty ({intended_qty}) exceeds current_quantity ({row[1]})")

                cur.execute(
                    """
                    INSERT INTO order_intents (
                        order_intent_id, decision_id, position_id, symbol, action,
                        intended_qty, filled_qty, limit_or_ref_price,
                        recommended_order_type, front_run_tp_triggered, status, created_at
                    ) VALUES (%s, %s, %s, %s, %s, %s, 0, %s, %s, %s, 'PENDING_FILL_CONFIRMATION', %s)
                    """,
                    (
                        intent_id,
                        payload.get("decision_id"),
                        pos_id,
                        sym,
                        action,
                        intended_qty,
                        float(payload["limit_or_ref_price"]) if payload.get("limit_or_ref_price") is not None else None,
                        str(payload.get("recommended_order_type", "LIMIT" if action != "EXIT" else "MKT")),
                        bool(payload.get("front_run_tp_triggered", False)),
                        now,
                    ),
                )
        return {
            "status": "PENDING_FILL_CONFIRMATION",
            "position_mutated": False,
            "cash_mutated": False,
            "order_intent": {
                "order_intent_id": intent_id,
                "position_id": pos_id,
                "symbol": sym,
                "action": action,
                "intended_qty": intended_qty,
                "filled_qty": 0,
                "status": "PENDING_FILL_CONFIRMATION",
                "created_at": now.isoformat(),
            },
        }

    def _append_audit_in_tx(self, cur: Any, decision_id: str, symbol: str, position_id: str, payload: Dict[str, Any]) -> str:
        # Linearize SHA-256 hash chain across concurrent PostgreSQL workers
        cur.execute("SELECT pg_advisory_xact_lock(%s)", (AUDIT_CHAIN_ADVISORY_LOCK_KEY,))
        cur.execute("SELECT record_hash FROM audit_trail ORDER BY audit_id DESC LIMIT 1")
        row = cur.fetchone()
        prev_hash = str(row[0]) if row else GENESIS_HASH
        record_hash = compute_audit_hash(prev_hash, payload)
        cur.execute(
            """
            INSERT INTO audit_trail (decision_id, symbol, position_id, prev_hash, record_hash, payload_json)
            VALUES (%s, %s, %s, %s, %s, %s::jsonb)
            """,
            (decision_id, symbol, position_id, prev_hash, record_hash, json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str)),
        )
        return record_hash

    def apply_fill(self, payload: Dict[str, Any], sell_engine: SellEngine, rot_engine: RotationEngine) -> Dict[str, Any]:
        """Atomic PostgreSQL fill processing with FOR UPDATE locks, idempotency, CORRECTED/BUSTED, Golden Rule & audit chain."""
        fill_event = dict(payload.get("fill_event", payload))
        fill_id = str(fill_event["fill_id"])
        intent_id = str(fill_event["order_intent_id"])
        pos_id = str(fill_event["position_id"])
        symbol = str(fill_event["symbol"]).strip().upper()
        action = str(fill_event["action"]).strip().upper()
        fill_status = str(fill_event["fill_status"]).strip().upper()
        if fill_status not in {"PARTIAL", "FILLED", "CANCELLED", "CORRECTED", "BUSTED"}:
            raise ValueError(f"Unsupported fill_status for PostgresRepository apply_fill: {fill_status}")
        parent_fill_id = str(fill_event["parent_fill_id"]).strip() if fill_event.get("parent_fill_id") else None
        if fill_status in {"CORRECTED", "BUSTED"} and not parent_fill_id:
            raise ValueError(f"parent_fill_id is required for fill_status={fill_status}")
        broker_seq = int(fill_event["broker_event_seq"])
        if broker_seq < 1:
            raise ValueError("broker_event_seq must be >= 1")
        filled_qty = int(fill_event.get("fill_qty", fill_event.get("filled_qty", fill_event.get("gross_filled_qty", 0))))
        fill_price = float(fill_event.get("fill_price", 0.0))
        commission = float(fill_event.get("commission", 0.0))
        now = parse_utc(payload.get("now_utc"))
        eval_date = str(fill_event.get("eval_nyse_date") or now.date().isoformat())

        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                # 1. Idempotency check by fill_id
                cur.execute("SELECT fill_id FROM fill_ledger WHERE fill_id = %s", (fill_id,))
                if cur.fetchone() is not None:
                    return {
                        "status": "DUPLICATE_NOOP",
                        "reconciliation_required": False,
                        "cash_entry_id": None,
                        "cash_delta_recorded": 0.0,
                        "position": None,
                        "allocation": None,
                        "live_execution_allowed": False,
                    }

                # 2. Row-level locks in consistent order (position -> order_intent)
                cur.execute(
                    "SELECT symbol, entry_price, current_quantity, initial_quantity, current_stop, status, realized_pnl "
                    "FROM positions WHERE position_id = %s FOR UPDATE",
                    (pos_id,),
                )
                pos_row = cur.fetchone()
                if pos_row is None:
                    raise KeyError(f"Position not found: {pos_id}")

                cur.execute(
                    "SELECT intended_qty, filled_qty, status, last_broker_event_seq "
                    "FROM order_intents WHERE order_intent_id = %s FOR UPDATE",
                    (intent_id,),
                )
                intent_row = cur.fetchone()
                if intent_row is None:
                    raise KeyError(f"Order intent not found: {intent_id}")

                intended_qty = int(intent_row[0])
                already_filled = int(intent_row[1])
                last_seq = int(intent_row[3])
                if broker_seq <= last_seq:
                    return {
                        "status": "DUPLICATE_NOOP",
                        "reconciliation_required": False,
                        "cash_entry_id": None,
                        "cash_delta_recorded": 0.0,
                        "position": None,
                        "allocation": None,
                        "live_execution_allowed": False,
                    }

                curr_qty = int(pos_row[2])
                entry_price = float(pos_row[1])
                realized_pnl = float(pos_row[6])
                is_adjustment = fill_status in {"CORRECTED", "BUSTED"}
                reconciliation_required = False
                gross_qty_for_row = 0

                if fill_status == "CANCELLED":
                    delta_qty = 0
                    gross_qty_for_row = 0
                    cash_delta = 0.0
                    pnl_delta = 0.0
                    new_intent_status = "CANCELLED"
                elif is_adjustment:
                    cur.execute(
                        """
                        SELECT order_intent_id, position_id, action, fill_status,
                               gross_filled_qty, net_filled_qty, cash_delta, pnl_delta
                        FROM fill_ledger
                        WHERE fill_id = %s FOR UPDATE
                        """,
                        (parent_fill_id,),
                    )
                    parent_row = cur.fetchone()
                    if parent_row is None:
                        raise KeyError(f"parent_fill_id not found: {parent_fill_id}")
                    if str(parent_row[0]) != intent_id or str(parent_row[1]) != pos_id:
                        raise ValueError("parent_fill_id does not belong to the same order_intent_id/position_id")
                    parent_status = str(parent_row[3]).upper()
                    if parent_status == "CANCELLED":
                        raise ValueError("Cannot adjust or bust a CANCELLED fill")

                    parent_gross = int(parent_row[4])
                    parent_net = int(parent_row[5])
                    parent_cash = float(parent_row[6])
                    parent_pnl = float(parent_row[7])

                    if fill_status == "BUSTED":
                        gross_qty_for_row = 0
                        delta_qty = -parent_net
                        cash_delta = round(-parent_cash, 6)
                        pnl_delta = round(-parent_pnl, 6)
                        reconciliation_required = True
                    else:  # CORRECTED
                        if filled_qty <= 0 or fill_price < 0:
                            raise ValueError("CORRECTED fill requires filled_qty > 0 and fill_price >= 0")
                        new_gross = filled_qty
                        new_cash_total = round((new_gross * fill_price) - commission, 6)
                        new_pnl_total = round((new_gross * (fill_price - entry_price)) - commission, 6)
                        # Compare against the parent's gross cumulative contribution
                        gross_qty_for_row = new_gross
                        delta_qty = new_gross - parent_gross
                        cash_delta = round(new_cash_total - parent_cash, 6)
                        pnl_delta = round(new_pnl_total - parent_pnl, 6)
                        reconciliation_required = True

                    if already_filled + delta_qty < 0 or already_filled + delta_qty > intended_qty:
                        raise ValueError("Adjustment causes order_intents.filled_qty to violate bounds")
                    if curr_qty - delta_qty < 0:
                        raise ValueError("Adjustment causes position current_quantity to go negative")
                    updated_filled = already_filled + delta_qty
                    new_intent_status = (
                        "FILLED" if updated_filled >= intended_qty else ("PARTIALLY_FILLED" if updated_filled > 0 else "PENDING_FILL_CONFIRMATION")
                    )
                else:
                    if filled_qty <= 0 or fill_price < 0:
                        raise ValueError("filled_qty must be > 0 and fill_price >= 0")
                    if already_filled + filled_qty > intended_qty:
                        raise ValueError("Cumulative filled_qty exceeds intended_qty")
                    if filled_qty > curr_qty:
                        raise ValueError("filled_qty exceeds current position quantity")
                    gross_qty_for_row = filled_qty
                    delta_qty = filled_qty
                    cash_delta = round((delta_qty * fill_price) - commission, 6)
                    pnl_delta = round((delta_qty * (fill_price - entry_price)) - commission, 6)
                    new_intent_status = "FILLED" if (already_filled + delta_qty) >= intended_qty else "PARTIALLY_FILLED"

                # 3. Append immutable fill_ledger row FIRST (Golden Rule)
                cur.execute(
                    """
                    INSERT INTO fill_ledger (
                        fill_id, order_intent_id, position_id, action, fill_status,
                        gross_filled_qty, net_filled_qty, fill_price, commission,
                        cash_delta, pnl_delta, parent_fill_id, broker_event_seq,
                        broker_event_ts, eval_nyse_date
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        fill_id,
                        intent_id,
                        pos_id,
                        action,
                        fill_status,
                        gross_qty_for_row,
                        delta_qty,
                        fill_price,
                        commission,
                        cash_delta,
                        pnl_delta,
                        parent_fill_id,
                        broker_seq,
                        now,
                        eval_date,
                    ),
                )

                # 4. Update order_intent
                cur.execute(
                    """
                    UPDATE order_intents
                    SET filled_qty = filled_qty + %s,
                        status = %s,
                        last_broker_event_seq = %s,
                        last_broker_event_ts = %s
                    WHERE order_intent_id = %s
                    """,
                    (delta_qty, new_intent_status, broker_seq, now, intent_id),
                )

                cash_entry_id: Optional[str] = None
                new_qty = curr_qty - delta_qty
                new_realized = round(realized_pnl + pnl_delta, 6)
                new_status = pos_row[5]

                if fill_status != "CANCELLED":
                    if new_qty == 0:
                        new_status = "CLOSED"
                    elif new_status == "CLOSED" and new_qty > 0:
                        new_status = "HOLD"
                    cur.execute(
                        """
                        UPDATE positions
                        SET current_quantity = %s,
                            realized_pnl = %s,
                            status = %s,
                            updated_at = NOW()
                        WHERE position_id = %s
                        """,
                        (new_qty, new_realized, new_status, pos_id),
                    )
                    cash_entry_id = f"cash-{uuid.uuid4().hex[:12]}"
                    cash_entry_type = "FILL_ADJUSTMENT" if is_adjustment else "FILL_SETTLEMENT"
                    cur.execute(
                        """
                        INSERT INTO cash_ledger (cash_entry_id, fill_id, entry_type, currency, cash_delta, note, created_at)
                        VALUES (%s, %s, %s, 'USD', %s, %s, %s)
                        """,
                        (
                            cash_entry_id,
                            fill_id,
                            cash_entry_type,
                            cash_delta,
                            f"{symbol} {action} {fill_status}" + (f" (parent={parent_fill_id})" if parent_fill_id else ""),
                            now,
                        ),
                    )

                audit_payload = {
                    "event": "FILL_ADJUSTMENT" if is_adjustment else "FILL_SETTLEMENT",
                    "fill_id": fill_id,
                    "parent_fill_id": parent_fill_id,
                    "order_intent_id": intent_id,
                    "position_id": pos_id,
                    "symbol": symbol,
                    "action": action,
                    "fill_status": fill_status,
                    "gross_filled_qty": gross_qty_for_row,
                    "net_filled_qty": delta_qty,
                    "fill_price": fill_price,
                    "cash_delta": cash_delta,
                    "pnl_delta": pnl_delta,
                    "broker_event_seq": broker_seq,
                }
                self._append_audit_in_tx(
                    cur=cur,
                    decision_id=f"fill-{fill_id}",
                    symbol=symbol,
                    position_id=pos_id,
                    payload=audit_payload,
                )

                result_status = (
                    "FILL_CANCELLED_RECORDED"
                    if fill_status == "CANCELLED"
                    else ("FILL_ADJUSTMENT_APPLIED" if is_adjustment else "FILL_APPLIED")
                )
                return {
                    "status": result_status,
                    "reconciliation_required": reconciliation_required,
                    "cash_entry_id": cash_entry_id,
                    "cash_delta_recorded": cash_delta,
                    "position": {
                        "position_id": pos_id,
                        "symbol": symbol,
                        "entry_price": entry_price,
                        "current_quantity": new_qty,
                        "initial_quantity": int(pos_row[3]),
                        "current_stop": float(pos_row[4]),
                        "status": new_status,
                        "realized_pnl": new_realized,
                    },
                    "allocation": None,
                    "live_execution_allowed": False,
                }

    def verify_audit_chain(self) -> Dict[str, Any]:
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT audit_id, prev_hash, record_hash, payload_json FROM audit_trail ORDER BY audit_id ASC"
                )
                rows = cur.fetchall()
        expected_prev = GENESIS_HASH
        for audit_id, prev_hash, record_hash, payload_obj in rows:
            if prev_hash != expected_prev:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            payload = json.loads(payload_obj) if isinstance(payload_obj, str) else payload_obj
            if compute_audit_hash(prev_hash, payload) != record_hash:
                return {"valid": False, "row_count": len(rows), "broken_at_audit_id": audit_id}
            expected_prev = record_hash
        return {"valid": True, "row_count": len(rows), "head_hash": expected_prev}

    def get_portfolio_summary(self) -> Dict[str, Any]:
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT position_id, symbol, entry_price, current_quantity, initial_quantity, current_stop, status, realized_pnl "
                    "FROM positions ORDER BY position_id ASC"
                )
                positions = [
                    {
                        "position_id": r[0],
                        "symbol": r[1],
                        "entry_price": float(r[2]),
                        "current_quantity": int(r[3]),
                        "initial_quantity": int(r[4]),
                        "current_stop": float(r[5]),
                        "status": r[6],
                        "realized_pnl": float(r[7]),
                    }
                    for r in cur.fetchall()
                ]
                cur.execute("SELECT COALESCE(SUM(cash_delta), 0.0) FROM cash_ledger")
                cash_balance = float(cur.fetchone()[0])
                counts: Dict[str, int] = {}
                for tbl in (
                    "canonical_snapshots",
                    "forecasts",
                    "decision_snapshots",
                    "order_intents",
                    "fill_ledger",
                    "cash_ledger",
                    "audit_trail",
                ):
                    cur.execute(f"SELECT COUNT(*) FROM {tbl}")
                    counts[tbl] = int(cur.fetchone()[0])
        return {
            "database_mode": self._adapter.config.database_mode_label,
            "database_status": "OK",
            "database_target": self._adapter.config.redacted_target,
            "applied_migrations": self._adapter.get_applied_migrations(),
            "position_count": len(positions),
            "positions": positions,
            "cash_ledger_balance_usd": round(cash_balance, 6),
            "table_counts": counts,
            "audit_chain": self.verify_audit_chain(),
            "live_execution_allowed": False,
        }

    def get_reconciliation_snapshot(self) -> Dict[str, Any]:
        summary = self.get_portfolio_summary()
        with self._adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT order_intent_id, position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq "
                    "FROM order_intents ORDER BY created_at ASC"
                )
                intents = [
                    {
                        "order_intent_id": r[0],
                        "position_id": r[1],
                        "symbol": r[2],
                        "action": r[3],
                        "intended_qty": int(r[4]),
                        "filled_qty": int(r[5]),
                        "status": r[6],
                        "last_broker_event_seq": int(r[7]),
                    }
                    for r in cur.fetchall()
                ]
                cur.execute(
                    "SELECT fill_id, order_intent_id, position_id, action, fill_status, net_filled_qty, fill_price, cash_delta, pnl_delta, broker_event_seq "
                    "FROM fill_ledger ORDER BY created_at ASC"
                )
                fills = [
                    {
                        "fill_id": r[0],
                        "order_intent_id": r[1],
                        "position_id": r[2],
                        "action": r[3],
                        "fill_status": r[4],
                        "net_filled_qty": int(r[5]),
                        "fill_price": float(r[6]),
                        "cash_delta": float(r[7]),
                        "pnl_delta": float(r[8]),
                        "broker_event_seq": int(r[9]),
                    }
                    for r in cur.fetchall()
                ]
                cur.execute(
                    "SELECT cash_entry_id, fill_id, entry_type, cash_delta, note FROM cash_ledger ORDER BY created_at ASC"
                )
                cash_entries = [
                    {
                        "cash_entry_id": r[0],
                        "fill_id": r[1],
                        "entry_type": r[2],
                        "cash_delta": float(r[3]),
                        "note": r[4],
                    }
                    for r in cur.fetchall()
                ]
        return {
            **summary,
            "order_intents": intents,
            "fill_ledger": fills,
            "cash_ledger": cash_entries,
        }
