"""ARFEZ AI v7.1 — Stage 4 / Task 1 PortfolioLedgerService & Risk Gate Facade.

Enforces the Golden Rule:
  positions and cash_ledger NEVER change without a verified row in fill_ledger.

Persistence routing (fail-closed):
  - ARFEZ_ENV in {production, prod, shadow}: PostgreSQL 15+ via ARFEZ_DATABASE_URL
    is MANDATORY. ':memory:' and silent SQLite fallback are strictly forbidden.
  - ARFEZ_DATABASE_URL=postgresql://...: Uses pooled psycopg v3 PostgresAdapter.
    Missing driver or connection failure raises DatabaseUnavailableError (DEGRADED_HALT).
  - ARFEZ_ENV in {development, test} with no PostgreSQL URL: Uses backward-compatible
    SQLiteAdapter (file-backed via ARFEZ_SQLITE_DB_PATH or ':memory:' for local tests).
"""
from __future__ import annotations

import threading
from typing import Any, Dict, Optional, Sequence

from arfez.core.risk_math_engines import KillSwitchEngine, KillSwitchState, VarEsEngine
from arfez.core.rotation_engine import RotationEngine
from arfez.core.sell_engine import SellEngine
from backend.app.db.adapter import DBAdapter, PostgresAdapter, SQLiteAdapter, create_adapter
from backend.app.db.config import DatabaseRuntimeConfig, resolve_database_config
from backend.app.db.repository import (
    PortfolioRepository,
    PostgresPortfolioRepository,
    SQLitePortfolioRepository,
    parse_utc,
)


class PortfolioLedgerService:
    """Thread-safe repository facade enforcing append-only 5-table reconciliation."""

    def __init__(
        self,
        cfg: Dict[str, Any],
        db_path: Optional[str] = None,
        *,
        env: Optional[str] = None,
        database_url: Optional[str] = None,
        db_adapter: Optional[DBAdapter] = None,
        repository: Optional[PortfolioRepository] = None,
        auto_migrate: bool = False,
    ) -> None:
        self._cfg = cfg
        if db_adapter is not None:
            self._adapter = db_adapter
            self._db_config = db_adapter.config
        else:
            self._db_config: DatabaseRuntimeConfig = resolve_database_config(
                env=env,
                database_url=database_url,
                sqlite_db_path=db_path,
            )
            self._adapter = create_adapter(self._db_config)

        self._lock: threading.RLock = getattr(self._adapter, "lock", threading.RLock())
        self._store = None

        if repository is not None:
            self._repo = repository
        elif isinstance(self._adapter, PostgresAdapter):
            self._repo = PostgresPortfolioRepository(self._adapter, auto_migrate=auto_migrate)
        elif isinstance(self._adapter, SQLiteAdapter):
            sqlite_repo = SQLitePortfolioRepository(self._adapter)
            self._store = sqlite_repo.store
            self._repo = sqlite_repo
        else:
            raise ValueError(f"Unsupported DBAdapter backend: {self._adapter.backend}")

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

    @property
    def adapter(self) -> DBAdapter:
        return self._adapter

    @property
    def db_config(self) -> DatabaseRuntimeConfig:
        return self._db_config

    @property
    def is_sqlite(self) -> bool:
        return self._adapter.backend == "sqlite"

    def close(self) -> None:
        self._adapter.close()

    def open_position_manual(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Explicit manual/paper position seed (separate from order_intents)."""
        import uuid
        from arfez.core.portfolio_state_store import PositionState
        from backend.app.db.repository import pos_to_dict

        sym = str(payload["symbol"]).strip().upper()
        entry_price = float(payload["entry_price"])
        init_qty = int(payload.get("initial_quantity", payload["current_quantity"]))
        curr_qty = int(payload["current_quantity"])
        if entry_price <= 0 or init_qty <= 0 or curr_qty < 0 or curr_qty > init_qty:
            raise ValueError("Invalid entry_price or quantity values")
        init_stop = float(payload["initial_stop"])
        curr_stop = float(payload.get("current_stop", init_stop))
        now = parse_utc(payload.get("entry_time"))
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
        self._repo.upsert_position(pos)
        return {"status": "POSITION_SAVED", "position": pos_to_dict(pos)}

    def save_canonical_snapshot(self, snapshot_dict: Dict[str, Any]) -> Dict[str, Any]:
        return self._repo.save_canonical_snapshot(snapshot_dict)

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._repo.record_forecast(payload)

    def record_decision_snapshot(self, envelope: Dict[str, Any]) -> Dict[str, Any]:
        return self._repo.record_decision_snapshot(envelope)

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Registers PENDING_FILL_CONFIRMATION intent. NEVER mutates positions or cash_ledger."""
        return self._repo.register_order_intent(payload)

    def apply_fill(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Applies verified FillEvent and updates cash_ledger ONLY on fill."""
        return self._repo.apply_fill(payload, sell_engine=self._sell_engine, rot_engine=self._rot_engine)

    def verify_audit_chain(self) -> Dict[str, Any]:
        return self._repo.verify_audit_chain()

    def get_portfolio_summary(self) -> Dict[str, Any]:
        return self._repo.get_portfolio_summary()

    def get_reconciliation_snapshot(self) -> Dict[str, Any]:
        return self._repo.get_reconciliation_snapshot()

    def evaluate_var_es(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        losses: Sequence[float] = payload.get("daily_losses", [])
        if not isinstance(losses, list):
            raise ValueError("daily_losses must be a list")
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
            latched_at=parse_utc(st_in["latched_at"]) if st_in.get("latched_at") else None,
            clean_consecutive_cycles=int(st_in.get("clean_consecutive_cycles", 0)),
            recovering_clean_days=int(st_in.get("recovering_clean_days", 0)),
            measurement_week_id=st_in.get("measurement_week_id"),
            last_reason=str(st_in.get("last_reason", "INIT")),
        )
        now = parse_utc(payload.get("now_utc"))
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
