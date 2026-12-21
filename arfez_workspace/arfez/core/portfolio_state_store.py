import copy
from dataclasses import dataclass, field, fields
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Set
import json
import sqlite3

STATUS_ENUM = {
    "HOLD",
    "WATCH",
    "ACTIVE_TRIMMED_25",
    "ACTIVE_TRIMMED_50",
    "ACTIVE_TRIMMED_75",
    "PENDING_EXIT",
    "CLOSED",
}


def add_business_days(
    start_dt: datetime,
    business_days: int,
    holidays: Optional[Set[date]] = None,
) -> datetime:
    """Hafta sonları ve opsiyonel NYSE tatil günlerini atlayarak iş günü ekler."""
    if business_days <= 0:
        return start_dt
    holiday_set = holidays or set()
    cur = start_dt
    added = 0
    while added < business_days:
        cur = cur + timedelta(days=1)
        if cur.weekday() < 5 and cur.date() not in holiday_set:
            added += 1
    return cur


def count_business_days_between(
    earlier_dt: datetime,
    later_dt: datetime,
    holidays: Optional[Set[date]] = None,
) -> int:
    """İki zaman damgası arasındaki iş günü sayısını döndürür."""
    if later_dt <= earlier_dt:
        return 0
    holiday_set = holidays or set()
    cur = earlier_dt.date()
    end = later_dt.date()
    count = 0
    while cur < end:
        cur = cur + timedelta(days=1)
        if cur.weekday() < 5 and cur not in holiday_set:
            count += 1
    return count


@dataclass
class PositionState:
    position_id: str
    symbol: str
    entry_price: float
    entry_time: datetime
    initial_quantity: int
    current_quantity: int
    initial_stop: float
    current_stop: float
    highest_high_since_entry: float
    profit_floor: float = 0.0
    trim_level: int = 0
    status: str = "HOLD"  # STATUS_ENUM: HOLD|WATCH|ACTIVE_TRIMMED_*|PENDING_EXIT|CLOSED
    cooldown_until: Optional[datetime] = None
    realized_pnl: float = 0.0
    exit_reasons_log: List[Dict] = field(default_factory=list)
    # REV-A şema alanları (Bölüm 80A.1, 16..24)
    front_run_tp_executed: bool = False
    liquidity_confidence_level: str = "UNKNOWN"
    stop_buffer_applied: float = 0.0
    tp_front_run_offset: float = 0.0
    effective_rr_net: Optional[float] = None
    recommended_order_type: str = "MKT"
    intraday_breach_count: int = 0
    asymmetric_tpsl_active: bool = False
    intraday_breach_timestamps: List[str] = field(default_factory=list)
    # 80A.1 & AK-05 kanonik tamamlama alanları (25..36 — EK-O.1.4 36 alan sözleşmesi)
    avg_entry_cost: Optional[float] = None
    cost_basis_usd: Optional[float] = None
    last_action_date: Optional[datetime] = None
    last_collar_breach_nyse_date: Optional[date] = None
    schema_version: str = "7.0"
    source: str = "PORTFOLIO_STATE_STORE"
    asof_date: Optional[date] = None
    available_at: Optional[datetime] = None
    quality_status: str = "VALID"
    last_exit_risk_score: Optional[float] = None
    active_score_band: Optional[str] = None
    last_trim_trigger_score: Optional[float] = None

    def __post_init__(self) -> None:
        if self.avg_entry_cost is None:
            self.avg_entry_cost = float(self.entry_price)
        if self.cost_basis_usd is None:
            self.cost_basis_usd = round(float(self.avg_entry_cost) * int(self.current_quantity), 6)
        if self.asof_date is None:
            self.asof_date = self.entry_time.date()
        if self.available_at is None:
            self.available_at = self.entry_time


@dataclass
class ExecutionApplyResult:
    status: str  # APPLIED | ADJUSTMENT_APPLIED | DUPLICATE_NOOP | IGNORED
    position: PositionState
    applied_qty: int = 0
    cash_delta: float = 0.0
    pnl_delta: float = 0.0
    reconciliation_required: bool = False


# broker_event_seq kapsamı açıkça ORDER_INTENT başına artan broker olay sıra numarasıdır (broker/hesap geneli değil).
BROKER_EVENT_SEQ_SCOPE = "ORDER_INTENT"

ORDER_INTENT_STATUS_ENUM = {
    "PENDING_FILL_CONFIRMATION",
    "PARTIALLY_FILLED",
    "FILLED",
    "CANCELLED",
    "REJECTED",
}

# Yeni OrderIntent kaydı yalnızca başlangıç statüsüyle oluşturulabilir; terminal/dolum statüleri sonradan doğrudan atanamaz.
INITIAL_ORDER_INTENT_STATUSES = frozenset({"PENDING_FILL_CONFIRMATION"})

# Açık OrderIntent durum geçiş izin listesi: REJECTED/FILLED/CANCELLED normal akışta terminaldir;
# örn. REJECTED -> CANCELLED veya terminal durumdan dolum/iptal geçişi kesinlikle reddedilir.
ALLOWED_ORDER_INTENT_TRANSITIONS: Dict[str, Set[str]] = {
    "PENDING_FILL_CONFIRMATION": {"PARTIALLY_FILLED", "FILLED", "CANCELLED", "REJECTED"},
    "PARTIALLY_FILLED": {"PARTIALLY_FILLED", "FILLED", "CANCELLED"},
    "FILLED": set(),
    "CANCELLED": set(),
    "REJECTED": set(),
}

# AK-08 BUSTED/CORRECTED düzeltmelerinde yalnızca fill almış (veya kısmi fill + CANCELLED) intent'ler yeniden hesaplanabilir; REJECTED asla değişemez.
ALLOWED_REVERSAL_INTENT_TRANSITIONS: Dict[str, Set[str]] = {
    "PARTIALLY_FILLED": {"PENDING_FILL_CONFIRMATION", "PARTIALLY_FILLED", "FILLED"},
    "FILLED": {"PENDING_FILL_CONFIRMATION", "PARTIALLY_FILLED", "FILLED"},
    "CANCELLED": {"CANCELLED"},
    "PENDING_FILL_CONFIRMATION": set(),
    "REJECTED": set(),
}

EXECUTED_FILL_STATUSES = frozenset({"PARTIAL", "FILLED"})
ADJUSTMENT_FILL_STATUSES = frozenset({"BUSTED", "CORRECTED"})
LIFECYCLE_REVERSAL_STATUSES = frozenset({"CANCELLED", "BUSTED", "CORRECTED"})


class PortfolioStateStore:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS positions (
                position_id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                entry_price REAL NOT NULL,
                entry_time TEXT NOT NULL,
                initial_quantity INTEGER NOT NULL,
                current_quantity INTEGER NOT NULL,
                initial_stop REAL NOT NULL,
                current_stop REAL NOT NULL,
                highest_high_since_entry REAL NOT NULL,
                profit_floor REAL NOT NULL,
                trim_level INTEGER NOT NULL,
                status TEXT NOT NULL,
                cooldown_until TEXT,
                realized_pnl REAL NOT NULL,
                exit_reasons_log TEXT NOT NULL,
                front_run_tp_executed INTEGER NOT NULL DEFAULT 0,
                liquidity_confidence_level TEXT NOT NULL DEFAULT 'UNKNOWN',
                stop_buffer_applied REAL NOT NULL DEFAULT 0.0,
                tp_front_run_offset REAL NOT NULL DEFAULT 0.0,
                effective_rr_net REAL,
                recommended_order_type TEXT NOT NULL DEFAULT 'MKT',
                intraday_breach_count INTEGER NOT NULL DEFAULT 0,
                asymmetric_tpsl_active INTEGER NOT NULL DEFAULT 0,
                intraday_breach_timestamps TEXT NOT NULL DEFAULT '[]',
                avg_entry_cost REAL NOT NULL DEFAULT 0.0,
                cost_basis_usd REAL NOT NULL DEFAULT 0.0,
                last_action_date TEXT,
                last_collar_breach_nyse_date TEXT,
                schema_version TEXT NOT NULL DEFAULT '7.0',
                source TEXT NOT NULL DEFAULT 'PORTFOLIO_STATE_STORE',
                asof_date TEXT,
                available_at TEXT,
                quality_status TEXT NOT NULL DEFAULT 'VALID',
                last_exit_risk_score REAL,
                active_score_band TEXT,
                last_trim_trigger_score REAL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS order_intents (
                order_intent_id TEXT PRIMARY KEY,
                position_id TEXT NOT NULL,
                symbol TEXT NOT NULL,
                action TEXT NOT NULL,
                intended_qty INTEGER NOT NULL,
                filled_qty INTEGER NOT NULL DEFAULT 0,
                limit_or_ref_price REAL,
                recommended_order_type TEXT NOT NULL DEFAULT 'MKT',
                front_run_tp_triggered INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL DEFAULT 'PENDING_FILL_CONFIRMATION',
                broker_seq_scope TEXT NOT NULL DEFAULT 'ORDER_INTENT',
                last_broker_event_seq INTEGER NOT NULL DEFAULT 0,
                last_broker_event_ts TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS fill_ledger (
                fill_id TEXT PRIMARY KEY,
                order_intent_id TEXT NOT NULL,
                position_id TEXT NOT NULL,
                action TEXT NOT NULL,
                fill_status TEXT NOT NULL,
                gross_filled_qty INTEGER NOT NULL,
                net_filled_qty INTEGER NOT NULL,
                fill_price REAL NOT NULL,
                commission REAL NOT NULL DEFAULT 0.0,
                cash_delta REAL NOT NULL DEFAULT 0.0,
                pnl_delta REAL NOT NULL DEFAULT 0.0,
                parent_fill_id TEXT,
                broker_event_seq INTEGER NOT NULL,
                broker_event_ts TEXT,
                eval_nyse_date TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_trail (
                audit_id INTEGER PRIMARY KEY AUTOINCREMENT,
                decision_id TEXT UNIQUE NOT NULL,
                symbol TEXT NOT NULL,
                position_id TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                record_hash TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        self.conn.commit()

    @staticmethod
    def _sync_position_state(target: PositionState, source: PositionState) -> None:
        for f in fields(PositionState):
            setattr(target, f.name, copy.deepcopy(getattr(source, f.name)))

    def _upsert_in_tx(self, pos: PositionState) -> None:
        if pos.status == "OPEN":
            pos.status = "HOLD"
        if pos.status not in STATUS_ENUM:
            raise ValueError(f"Geçersiz pozisyon statüsü: {pos.status}")
        avg_cost = float(pos.avg_entry_cost if pos.avg_entry_cost is not None else pos.entry_price)
        cost_basis = float(pos.cost_basis_usd if pos.cost_basis_usd is not None else avg_cost * pos.current_quantity)
        asof_str = pos.asof_date.isoformat() if pos.asof_date else pos.entry_time.date().isoformat()
        avail_str = pos.available_at.isoformat() if pos.available_at else pos.entry_time.isoformat()
        self.conn.execute(
            """
            INSERT INTO positions (
                position_id, symbol, entry_price, entry_time, initial_quantity,
                current_quantity, initial_stop, current_stop, highest_high_since_entry,
                profit_floor, trim_level, status, cooldown_until, realized_pnl,
                exit_reasons_log, front_run_tp_executed, liquidity_confidence_level,
                stop_buffer_applied, tp_front_run_offset, effective_rr_net,
                recommended_order_type, intraday_breach_count, asymmetric_tpsl_active,
                intraday_breach_timestamps, avg_entry_cost, cost_basis_usd,
                last_action_date, last_collar_breach_nyse_date, schema_version,
                source, asof_date, available_at, quality_status,
                last_exit_risk_score, active_score_band, last_trim_trigger_score
            ) VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
            ON CONFLICT(position_id) DO UPDATE SET
                symbol = excluded.symbol,
                entry_price = excluded.entry_price,
                entry_time = excluded.entry_time,
                initial_quantity = excluded.initial_quantity,
                current_quantity = excluded.current_quantity,
                initial_stop = excluded.initial_stop,
                current_stop = excluded.current_stop,
                highest_high_since_entry = excluded.highest_high_since_entry,
                profit_floor = excluded.profit_floor,
                trim_level = excluded.trim_level,
                status = excluded.status,
                cooldown_until = excluded.cooldown_until,
                realized_pnl = excluded.realized_pnl,
                exit_reasons_log = excluded.exit_reasons_log,
                front_run_tp_executed = excluded.front_run_tp_executed,
                liquidity_confidence_level = excluded.liquidity_confidence_level,
                stop_buffer_applied = excluded.stop_buffer_applied,
                tp_front_run_offset = excluded.tp_front_run_offset,
                effective_rr_net = excluded.effective_rr_net,
                recommended_order_type = excluded.recommended_order_type,
                intraday_breach_count = excluded.intraday_breach_count,
                asymmetric_tpsl_active = excluded.asymmetric_tpsl_active,
                intraday_breach_timestamps = excluded.intraday_breach_timestamps,
                avg_entry_cost = excluded.avg_entry_cost,
                cost_basis_usd = excluded.cost_basis_usd,
                last_action_date = excluded.last_action_date,
                last_collar_breach_nyse_date = excluded.last_collar_breach_nyse_date,
                schema_version = excluded.schema_version,
                source = excluded.source,
                asof_date = excluded.asof_date,
                available_at = excluded.available_at,
                quality_status = excluded.quality_status,
                last_exit_risk_score = excluded.last_exit_risk_score,
                active_score_band = excluded.active_score_band,
                last_trim_trigger_score = excluded.last_trim_trigger_score
            """,
            (
                pos.position_id,
                pos.symbol,
                pos.entry_price,
                pos.entry_time.isoformat(),
                pos.initial_quantity,
                pos.current_quantity,
                pos.initial_stop,
                pos.current_stop,
                pos.highest_high_since_entry,
                pos.profit_floor,
                pos.trim_level,
                pos.status,
                pos.cooldown_until.isoformat() if pos.cooldown_until else None,
                pos.realized_pnl,
                json.dumps(pos.exit_reasons_log),
                int(pos.front_run_tp_executed),
                pos.liquidity_confidence_level,
                pos.stop_buffer_applied,
                pos.tp_front_run_offset,
                pos.effective_rr_net,
                pos.recommended_order_type,
                pos.intraday_breach_count,
                int(pos.asymmetric_tpsl_active),
                json.dumps(pos.intraday_breach_timestamps),
                avg_cost,
                cost_basis,
                pos.last_action_date.isoformat() if pos.last_action_date else None,
                pos.last_collar_breach_nyse_date.isoformat() if pos.last_collar_breach_nyse_date else None,
                pos.schema_version,
                pos.source,
                asof_str,
                avail_str,
                pos.quality_status,
                pos.last_exit_risk_score,
                pos.active_score_band,
                pos.last_trim_trigger_score,
            ),
        )

    def upsert(self, pos: PositionState) -> None:
        with self.conn:
            self._upsert_in_tx(pos)

    def _row_to_state(self, row: tuple) -> PositionState:
        return PositionState(
            position_id=row[0],
            symbol=row[1],
            entry_price=float(row[2]),
            entry_time=datetime.fromisoformat(row[3]),
            initial_quantity=int(row[4]),
            current_quantity=int(row[5]),
            initial_stop=float(row[6]),
            current_stop=float(row[7]),
            highest_high_since_entry=float(row[8]),
            profit_floor=float(row[9]),
            trim_level=int(row[10]),
            status=str(row[11]),
            cooldown_until=datetime.fromisoformat(row[12]) if row[12] else None,
            realized_pnl=float(row[13]),
            exit_reasons_log=json.loads(row[14]),
            front_run_tp_executed=bool(row[15]),
            liquidity_confidence_level=str(row[16]),
            stop_buffer_applied=float(row[17]),
            tp_front_run_offset=float(row[18]),
            effective_rr_net=float(row[19]) if row[19] is not None else None,
            recommended_order_type=str(row[20]),
            intraday_breach_count=int(row[21]),
            asymmetric_tpsl_active=bool(row[22]),
            intraday_breach_timestamps=json.loads(row[23]),
            avg_entry_cost=float(row[24]) if row[24] is not None else float(row[2]),
            cost_basis_usd=float(row[25]) if row[25] is not None else float(row[2]) * int(row[5]),
            last_action_date=datetime.fromisoformat(row[26]) if row[26] else None,
            last_collar_breach_nyse_date=date.fromisoformat(row[27]) if row[27] else None,
            schema_version=str(row[28]),
            source=str(row[29]),
            asof_date=date.fromisoformat(row[30]) if row[30] else None,
            available_at=datetime.fromisoformat(row[31]) if row[31] else None,
            quality_status=str(row[32]),
            last_exit_risk_score=float(row[33]) if row[33] is not None else None,
            active_score_band=str(row[34]) if row[34] is not None else None,
            last_trim_trigger_score=float(row[35]) if row[35] is not None else None,
        )

    def get_by_position_id(self, position_id: str) -> Optional[PositionState]:
        cur = self.conn.execute("SELECT * FROM positions WHERE position_id = ? LIMIT 1", (position_id,))
        row = cur.fetchone()
        return self._row_to_state(row) if row else None

    def get_open_by_symbol(self, symbol: str) -> Optional[PositionState]:
        cur = self.conn.execute(
            "SELECT * FROM positions WHERE symbol = ? AND status != 'CLOSED' LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
        return self._row_to_state(row) if row else None

    def get_latest_closed_by_symbol(self, symbol: str) -> Optional[PositionState]:
        cur = self.conn.execute(
            "SELECT * FROM positions WHERE symbol = ? AND status = 'CLOSED' ORDER BY entry_time DESC LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
        return self._row_to_state(row) if row else None

    def is_symbol_in_cooldown(self, symbol: str, now: datetime) -> bool:
        """AL motoru için: açık veya son kapanmış pozisyonda aktif cooldown var mı kontrol eder."""
        for pos in (self.get_open_by_symbol(symbol), self.get_latest_closed_by_symbol(symbol)):
            if pos and pos.cooldown_until is not None and now < pos.cooldown_until:
                return True
        return False

    def apply_decision_state_transition(self, pos: PositionState, decision: "SatDecision") -> PositionState:
        """Yalnızca karar-dışı koruyucu stop/telemetri güncellemelerini kopya üzerinde uygular; DB commit sonrası bellek nesnesini eşitler (P0-01 / P0-05)."""
        staged = copy.deepcopy(pos)
        if getattr(decision, "new_highest_high", None) is not None:
            staged.highest_high_since_entry = max(staged.highest_high_since_entry, float(decision.new_highest_high))
        staged.current_stop = max(staged.current_stop, decision.new_stop)
        staged.profit_floor = max(staged.profit_floor, decision.profit_floor)
        staged.asymmetric_tpsl_active = decision.asymmetric_tpsl_active
        staged.stop_buffer_applied = decision.stop_buffer_applied
        staged.tp_front_run_offset = decision.tp_front_run_offset
        staged.liquidity_confidence_level = decision.liquidity_confidence_level
        staged.recommended_order_type = decision.recommended_order_type
        if decision.effective_rr_net is not None:
            staged.effective_rr_net = decision.effective_rr_net
        if getattr(decision, "intraday_breach_count", None) is not None:
            staged.intraday_breach_count = decision.intraday_breach_count
        if getattr(decision, "intraday_breach_timestamps", None) is not None:
            staged.intraday_breach_timestamps = list(decision.intraday_breach_timestamps)
        if getattr(decision, "timestamp_utc", None) is not None:
            staged.last_action_date = decision.timestamp_utc
            staged.asof_date = decision.timestamp_utc.date()
            staged.available_at = decision.timestamp_utc
        staged.last_exit_risk_score = decision.exit_risk_score
        if getattr(decision, "active_score_band", None) is not None:
            staged.active_score_band = decision.active_score_band
        if getattr(decision, "next_status", None) and staged.status == "HOLD":
            staged.status = decision.next_status
        self.upsert(staged)
        self._sync_position_state(pos, staged)
        return pos

    def register_order_intent(self, intent: Dict) -> Dict:
        """run_sat_step() tarafından üretilen OrderIntent kaydını kalıcı olarak order_intents tablosuna yazar; başlangıç statüsü kısıtlıdır."""
        order_intent_id = str(intent.get("order_intent_id") or "").strip()
        position_id = str(intent.get("position_id") or "").strip()
        symbol = str(intent.get("symbol") or "").strip()
        action = str(intent.get("action") or "").strip()
        intended_qty = intent.get("intended_qty", intent.get("sell_quantity", 0))
        if not order_intent_id or not position_id or not symbol or not action:
            raise ValueError("INVALID_ORDER_INTENT_FIELDS: zorunlu kimlik/sembol/aksiyon eksik")
        if isinstance(intended_qty, bool) or int(intended_qty) <= 0:
            raise ValueError("INVALID_ORDER_INTENT_QTY: intended_qty pozitif tamsayı olmalıdır")
        status = str(intent.get("status") or "PENDING_FILL_CONFIRMATION")
        if status not in INITIAL_ORDER_INTENT_STATUSES:
            raise ValueError(
                f"INVALID_INITIAL_ORDER_INTENT_STATUS: {status} (yeni OrderIntent yalnız {sorted(INITIAL_ORDER_INTENT_STATUSES)} olabilir)"
            )
        seq_scope = str(intent.get("broker_seq_scope") or BROKER_EVENT_SEQ_SCOPE)
        if seq_scope != BROKER_EVENT_SEQ_SCOPE:
            raise ValueError(f"INVALID_BROKER_SEQ_SCOPE: {seq_scope} != {BROKER_EVENT_SEQ_SCOPE}")
        created_at = str(intent.get("created_at") or datetime.utcnow().isoformat())
        limit_or_ref_price = intent.get("limit_or_ref_price")
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO order_intents (
                    order_intent_id, position_id, symbol, action, intended_qty,
                    filled_qty, limit_or_ref_price, recommended_order_type,
                    front_run_tp_triggered, status, broker_seq_scope, last_broker_event_seq,
                    last_broker_event_ts, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_intent_id,
                    position_id,
                    symbol,
                    action,
                    int(intended_qty),
                    0,
                    float(limit_or_ref_price) if limit_or_ref_price is not None else None,
                    str(intent.get("recommended_order_type") or "MKT"),
                    int(bool(intent.get("front_run_tp_triggered", False))),
                    status,
                    seq_scope,
                    int(intent.get("last_broker_event_seq") or 0),
                    intent.get("last_broker_event_ts"),
                    created_at,
                ),
            )
        out = dict(intent)
        out["status"] = status
        out["broker_seq_scope"] = seq_scope
        return out

    def reject_order_intent(
        self,
        order_intent_id: str,
        broker_event_seq: Optional[int] = None,
        broker_event_ts: Optional[str] = None,
        reason: str = "",
    ) -> Dict:
        """PENDING_FILL_CONFIRMATION -> REJECTED kontrollü geçişini zorunlu broker_event_seq ile uygular."""
        if not isinstance(order_intent_id, str) or not order_intent_id.strip():
            raise ValueError("MISSING_REQUIRED_ORDER_INTENT_ID")
        if broker_event_seq is None:
            return {"status": "BROKER_EVENT_SEQ_MISSING_RECONCILIATION_REQUIRED", "reconciliation_required": True}
        if isinstance(broker_event_seq, bool) or not isinstance(broker_event_seq, int) or broker_event_seq < 1:
            return {"status": "INVALID_BROKER_EVENT_SEQ_RECONCILIATION_REQUIRED", "reconciliation_required": True}
        with self.conn:
            row = self.conn.execute(
                "SELECT status, filled_qty, last_broker_event_seq, last_broker_event_ts FROM order_intents WHERE order_intent_id = ?",
                (order_intent_id,),
            ).fetchone()
            if row is None:
                return {"status": "ORDER_INTENT_NOT_FOUND", "reconciliation_required": False}
            cur_status, filled_qty, last_seq, last_ts = row
            if int(broker_event_seq) <= int(last_seq):
                return {"status": "OUT_OF_ORDER_BROKER_EVENT_RECONCILIATION_REQUIRED", "reconciliation_required": True}
            if "REJECTED" not in ALLOWED_ORDER_INTENT_TRANSITIONS.get(cur_status, set()) or int(filled_qty) > 0:
                return {
                    "status": f"INVALID_ORDER_INTENT_TRANSITION_{cur_status}_TO_REJECTED_RECONCILIATION_REQUIRED",
                    "reconciliation_required": True,
                }
            self.conn.execute(
                "UPDATE order_intents SET status = 'REJECTED', last_broker_event_seq = ?, last_broker_event_ts = ? WHERE order_intent_id = ?",
                (int(broker_event_seq), broker_event_ts or last_ts, order_intent_id),
            )
        return {"status": "ORDER_INTENT_REJECTED", "reason": reason, "reconciliation_required": False}

    def get_order_intent(self, order_intent_id: str) -> Optional[Dict]:
        if not isinstance(order_intent_id, str) or not order_intent_id.strip():
            return None
        row = self.conn.execute(
            """
            SELECT order_intent_id, position_id, symbol, action, intended_qty,
                   filled_qty, limit_or_ref_price, recommended_order_type,
                   front_run_tp_triggered, status, broker_seq_scope, last_broker_event_seq,
                   last_broker_event_ts, created_at
            FROM order_intents WHERE order_intent_id = ?
            """,
            (order_intent_id,),
        ).fetchone()
        if row is None:
            return None
        return {
            "order_intent_id": row[0],
            "position_id": row[1],
            "symbol": row[2],
            "action": row[3],
            "intended_qty": int(row[4]),
            "filled_qty": int(row[5]),
            "limit_or_ref_price": float(row[6]) if row[6] is not None else None,
            "recommended_order_type": str(row[7]),
            "front_run_tp_triggered": bool(row[8]),
            "status": str(row[9]),
            "broker_seq_scope": str(row[10]),
            "last_broker_event_seq": int(row[11]),
            "last_broker_event_ts": row[12],
            "created_at": str(row[13]),
        }

    def get_position_ledger_summary(self, position_id: str) -> Dict:
        row = self.conn.execute(
            """
            SELECT COALESCE(SUM(net_filled_qty), 0),
                   COALESCE(SUM(cash_delta), 0.0),
                   COALESCE(SUM(pnl_delta), 0.0),
                   COUNT(*)
            FROM fill_ledger WHERE position_id = ?
            """,
            (position_id,),
        ).fetchone()
        return {
            "net_sold_qty": int(row[0]),
            "total_cash_delta": float(row[1]),
            "total_pnl_delta": float(row[2]),
            "ledger_count": int(row[3]),
        }

    def get_last_audit_hash(self) -> str:
        row = self.conn.execute(
            "SELECT record_hash FROM audit_trail ORDER BY audit_id DESC LIMIT 1"
        ).fetchone()
        return str(row[0]) if row else ("0" * 64)

    def append_audit_event(self, event: Dict) -> Dict:
        """34 payload + prev_hash + record_hash = 36 alanlı SatAuditEvent kaydını append-only zincire yazar."""
        decision_id = str(event.get("decision_id") or "").strip()
        symbol = str(event.get("symbol") or "").strip()
        position_id = str(event.get("position_id") or "").strip()
        prev_hash = str(event.get("prev_hash") or "").strip()
        record_hash = str(event.get("record_hash") or "").strip()
        created_at = str(event.get("timestamp_utc") or "")
        if not decision_id or not symbol or not position_id or not prev_hash or not record_hash:
            raise ValueError("INVALID_AUDIT_EVENT: zorunlu audit zarf alanları eksik")
        with self.conn:
            self.conn.execute(
                """
                INSERT INTO audit_trail (
                    decision_id, symbol, position_id, prev_hash, record_hash, payload_json, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    decision_id,
                    symbol,
                    position_id,
                    prev_hash,
                    record_hash,
                    json.dumps(event, sort_keys=True, default=str),
                    created_at,
                ),
            )
        return dict(event)

    def cancel_order_intent(self, order_intent_id: str) -> bool:
        cancellable = tuple(
            src for src, allowed in ALLOWED_ORDER_INTENT_TRANSITIONS.items() if "CANCELLED" in allowed
        )
        placeholders = ",".join("?" for _ in cancellable)
        with self.conn:
            cur = self.conn.execute(
                f"""
                UPDATE order_intents
                SET status = 'CANCELLED'
                WHERE order_intent_id = ? AND status IN ({placeholders})
                """,
                (order_intent_id, *cancellable),
            )
            return cur.rowcount > 0

    def record_cancelled_fill(
        self,
        fill_id: str,
        order_intent_id: str,
        position_id: str,
        symbol: str,
        action: str,
        now: datetime,
        broker_event_seq: Optional[int] = None,
        broker_event_ts: Optional[str] = None,
    ) -> Dict:
        """ORDER_INTENT kapsamlı zorunlu broker_event_seq ve ALLOWED_ORDER_INTENT_TRANSITIONS altında CANCELLED olayını işler (filled_qty korunur, REJECTED->CANCELLED reddedilir)."""
        if not isinstance(fill_id, str) or not fill_id.strip():
            raise ValueError("MISSING_REQUIRED_FILL_ID: fill_id zorunludur")
        if not isinstance(order_intent_id, str) or not order_intent_id.strip():
            raise ValueError("MISSING_REQUIRED_ORDER_INTENT_ID: order_intent_id zorunludur")
        if broker_event_seq is None:
            return {"status": "BROKER_EVENT_SEQ_MISSING_RECONCILIATION_REQUIRED", "reconciliation_required": True}
        if isinstance(broker_event_seq, bool) or not isinstance(broker_event_seq, int) or broker_event_seq < 1:
            return {"status": "INVALID_BROKER_EVENT_SEQ_RECONCILIATION_REQUIRED", "reconciliation_required": True}

        with self.conn:
            if self.conn.execute("SELECT 1 FROM fill_ledger WHERE fill_id = ?", (fill_id,)).fetchone() is not None:
                return {"status": "DUPLICATE_NOOP", "reconciliation_required": False}

            row = self.conn.execute(
                "SELECT position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq, last_broker_event_ts FROM order_intents WHERE order_intent_id = ?",
                (order_intent_id,),
            ).fetchone()
            if row is None:
                return {"status": "ORDER_INTENT_NOT_FOUND", "reconciliation_required": False}
            int_pos_id, int_sym, int_act, intended_qty, filled_qty, int_status, last_seq, last_ts = row
            if int_pos_id != position_id or int_sym != symbol or int_act != action:
                return {"status": "ORDER_INTENT_MISMATCH", "reconciliation_required": False}
            if int(broker_event_seq) <= int(last_seq):
                return {"status": "OUT_OF_ORDER_BROKER_EVENT_RECONCILIATION_REQUIRED", "reconciliation_required": True}
            if int_status == "FILLED":
                return {
                    "status": "LATE_CANCEL_AFTER_FULL_FILL_RECONCILIATION_REQUIRED",
                    "filled_qty_preserved": int(filled_qty),
                    "cancelled_remaining_qty": 0,
                    "reconciliation_required": True,
                }
            if int_status == "CANCELLED":
                return {
                    "status": "ORDER_INTENT_ALREADY_CANCELLED",
                    "filled_qty_preserved": int(filled_qty),
                    "cancelled_remaining_qty": int(intended_qty) - int(filled_qty),
                    "reconciliation_required": False,
                }
            if int_status == "REJECTED":
                return {
                    "status": "INVALID_STATE_TRANSITION_REJECTED_TO_CANCELLED_RECONCILIATION_REQUIRED",
                    "filled_qty_preserved": int(filled_qty),
                    "cancelled_remaining_qty": 0,
                    "reconciliation_required": True,
                }
            if "CANCELLED" not in ALLOWED_ORDER_INTENT_TRANSITIONS.get(int_status, set()):
                return {
                    "status": f"INVALID_ORDER_INTENT_TRANSITION_{int_status}_TO_CANCELLED_RECONCILIATION_REQUIRED",
                    "filled_qty_preserved": int(filled_qty),
                    "cancelled_remaining_qty": 0,
                    "reconciliation_required": True,
                }

            new_seq = int(broker_event_seq)
            new_ts = broker_event_ts or last_ts
            # Gerçekleşmiş filled_qty korunur, yalnızca kalan miktar iptal edilmiş sayılır (status -> CANCELLED)
            self.conn.execute(
                "UPDATE order_intents SET status = 'CANCELLED', last_broker_event_seq = ?, last_broker_event_ts = ? WHERE order_intent_id = ?",
                (new_seq, new_ts, order_intent_id),
            )
            self.conn.execute(
                """
                INSERT INTO fill_ledger (
                    fill_id, order_intent_id, position_id, action, fill_status,
                    gross_filled_qty, net_filled_qty, fill_price, commission, cash_delta, pnl_delta,
                    parent_fill_id, broker_event_seq, broker_event_ts, eval_nyse_date, created_at
                ) VALUES (?, ?, ?, ?, 'CANCELLED', 0, 0, 0.0, 0.0, 0.0, 0.0, NULL, ?, ?, ?, ?)
                """,
                (
                    fill_id,
                    order_intent_id,
                    position_id,
                    action,
                    new_seq,
                    broker_event_ts,
                    now.date().isoformat(),
                    now.isoformat(),
                ),
            )
        return {
            "status": "ORDER_INTENT_CANCELLED_REMAINDER",
            "filled_qty_preserved": int(filled_qty),
            "cancelled_remaining_qty": int(intended_qty) - int(filled_qty),
            "reconciliation_required": False,
        }

    def apply_fill_adjustment(
        self,
        pos: PositionState,
        order_intent_id: str,
        fill_id: str,
        parent_fill_id: str,
        fill_status: str,
        now: datetime,
        corrected_qty: Optional[int] = None,
        corrected_price: Optional[float] = None,
        corrected_commission: Optional[float] = None,
        broker_event_seq: Optional[int] = None,
        broker_event_ts: Optional[str] = None,
        reasons: Optional[List[str]] = None,
    ) -> ExecutionApplyResult:
        """AK-08 FillProcessor: CORRECTED/BUSTED olaylarında parent_fill_id üzerinden append-only ters/düzeltme kaydı yazar ve PositionState + OrderIntent durumunu atomik yeniden hesaplar."""
        if not isinstance(fill_id, str) or not fill_id.strip():
            raise ValueError("MISSING_REQUIRED_FILL_ID: fill_id zorunludur")
        if not isinstance(order_intent_id, str) or not order_intent_id.strip():
            raise ValueError("MISSING_REQUIRED_ORDER_INTENT_ID: order_intent_id zorunludur")
        if not isinstance(pos.position_id, str) or not pos.position_id.strip():
            raise ValueError("MISSING_REQUIRED_POSITION_ID: position_id zorunludur")
        if not isinstance(parent_fill_id, str) or not parent_fill_id.strip():
            raise ValueError("PARENT_FILL_REQUIRED_RECONCILIATION_REQUIRED: BUSTED/CORRECTED için parent_fill_id zorunludur")
        norm_status = str(fill_status or "").strip().upper()
        if norm_status not in ADJUSTMENT_FILL_STATUSES:
            raise ValueError(f"INVALID_ADJUSTMENT_FILL_STATUS: {norm_status}")
        if broker_event_seq is None or isinstance(broker_event_seq, bool) or not isinstance(broker_event_seq, int) or broker_event_seq < 1:
            raise ValueError("BROKER_EVENT_SEQ_REQUIRED_RECONCILIATION_REQUIRED: pozitif broker_event_seq zorunludur")

        if norm_status == "BUSTED":
            target_qty = 0
            target_price = 0.0
            target_comm = 0.0
        else:
            if corrected_qty is None or isinstance(corrected_qty, bool) or not isinstance(corrected_qty, int) or corrected_qty < 1:
                raise ValueError("INVALID_CORRECTED_QTY: CORRECTED için pozitif tamsayı miktar zorunludur")
            if corrected_price is None or corrected_price <= 0:
                raise ValueError("INVALID_CORRECTED_PRICE: CORRECTED için pozitif fiyat zorunludur")
            target_qty = int(corrected_qty)
            target_price = float(corrected_price)
            target_comm = max(0.0, float(corrected_commission if corrected_commission is not None else 0.0))

        with self.conn:
            if self.conn.execute("SELECT 1 FROM fill_ledger WHERE fill_id = ?", (fill_id,)).fetchone() is not None:
                return ExecutionApplyResult(status="DUPLICATE_NOOP", position=pos, applied_qty=0)

            intent_row = self.conn.execute(
                "SELECT position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq, last_broker_event_ts FROM order_intents WHERE order_intent_id = ?",
                (order_intent_id,),
            ).fetchone()
            if intent_row is None:
                raise ValueError(f"ORDER_INTENT_NOT_FOUND: {order_intent_id}")
            int_pos_id, int_sym, int_action, intended_qty, intent_filled_qty, int_status, last_seq, last_ts = intent_row
            if int_pos_id != pos.position_id or int_sym != pos.symbol:
                raise ValueError("ORDER_INTENT_MISMATCH: düzeltme fill'i ile OrderIntent uyuşmuyor")
            if int(broker_event_seq) <= int(last_seq):
                raise ValueError(f"OUT_OF_ORDER_BROKER_EVENT: seq={broker_event_seq} <= last_seq={last_seq}")
            parent_row = self.conn.execute(
                """
                SELECT order_intent_id, position_id, action, fill_status, gross_filled_qty, fill_price, commission
                FROM fill_ledger WHERE fill_id = ?
                """,
                (parent_fill_id,),
            ).fetchone()
            if parent_row is None:
                raise ValueError(f"PARENT_FILL_NOT_FOUND: {parent_fill_id}")
            p_intent_id, p_pos_id, p_action, p_status, p_gross_qty, p_price, p_comm = parent_row
            if p_intent_id != order_intent_id or p_pos_id != pos.position_id:
                raise ValueError("PARENT_FILL_MISMATCH: parent_fill_id başka emir/pozisyona ait")
            if p_status not in {"PARTIAL", "FILLED", "CORRECTED"}:
                raise ValueError(f"INVALID_PARENT_FILL_STATUS: {p_status} düzeltilemez/iptal edilemez")

            superseded = self.conn.execute(
                "SELECT fill_id FROM fill_ledger WHERE parent_fill_id = ? AND fill_status IN ('BUSTED', 'CORRECTED')",
                (parent_fill_id,),
            ).fetchone()
            if superseded is not None:
                raise ValueError(f"PARENT_FILL_ALREADY_SUPERSEDED: {parent_fill_id} -> {superseded[0]}")

            if int_status not in ALLOWED_REVERSAL_INTENT_TRANSITIONS or not ALLOWED_REVERSAL_INTENT_TRANSITIONS[int_status]:
                raise ValueError(f"INVALID_ORDER_INTENT_FOR_ADJUSTMENT: status={int_status}")

            # Parent dolumun netleşmiş nakit ve PnL katkısı çıkarılıp yeni hedef katkı eklenir (zincirli düzeltmelerde birebir tutarlı)
            prev_qty = int(p_gross_qty)
            prev_cash = prev_qty * float(p_price) - float(p_comm)
            prev_pnl = (float(p_price) - float(pos.entry_price)) * prev_qty - float(p_comm)

            if norm_status == "BUSTED":
                new_cash, new_pnl = 0.0, 0.0
            else:
                new_cash = target_qty * target_price - target_comm
                new_pnl = (target_price - float(pos.entry_price)) * target_qty - target_comm

            delta_qty = target_qty - prev_qty
            delta_cash = round(new_cash - prev_cash, 6)
            delta_pnl = round(new_pnl - prev_pnl, 6)

            new_intent_filled = int(intent_filled_qty) + delta_qty
            if new_intent_filled < 0 or new_intent_filled > int(intended_qty):
                raise ValueError(
                    f"ADJUSTMENT_EXCEEDS_INTENT: filled={intent_filled_qty}+delta={delta_qty} (intended={intended_qty})"
                )

            if int_status == "CANCELLED":
                new_intent_status = "CANCELLED"
            elif new_intent_filled >= int(intended_qty):
                new_intent_status = "FILLED"
            elif new_intent_filled > 0:
                new_intent_status = "PARTIALLY_FILLED"
            else:
                new_intent_status = "PENDING_FILL_CONFIRMATION"

            if new_intent_status not in ALLOWED_REVERSAL_INTENT_TRANSITIONS.get(int_status, set()):
                raise ValueError(f"INVALID_REVERSAL_INTENT_TRANSITION: {int_status} -> {new_intent_status}")

            new_seq = int(broker_event_seq)
            new_ts = broker_event_ts or last_ts
            self.conn.execute(
                "UPDATE order_intents SET filled_qty = ?, status = ?, last_broker_event_seq = ?, last_broker_event_ts = ? WHERE order_intent_id = ?",
                (new_intent_filled, new_intent_status, new_seq, new_ts, order_intent_id),
            )
            self.conn.execute(
                """
                INSERT INTO fill_ledger (
                    fill_id, order_intent_id, position_id, action, fill_status,
                    gross_filled_qty, net_filled_qty, fill_price, commission, cash_delta, pnl_delta,
                    parent_fill_id, broker_event_seq, broker_event_ts, eval_nyse_date, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fill_id,
                    order_intent_id,
                    pos.position_id,
                    p_action,
                    norm_status,
                    target_qty,
                    delta_qty,
                    target_price,
                    target_comm,
                    delta_cash,
                    delta_pnl,
                    parent_fill_id,
                    new_seq,
                    broker_event_ts,
                    now.date().isoformat(),
                    now.isoformat(),
                ),
            )

            totals = self.get_position_ledger_summary(pos.position_id)
            net_sold = totals["net_sold_qty"]
            recomputed_qty = int(pos.initial_quantity) - net_sold
            if recomputed_qty < 0 or recomputed_qty > int(pos.initial_quantity):
                raise ValueError(
                    f"ADJUSTMENT_POSITION_QTY_OUT_OF_BOUNDS: initial={pos.initial_quantity}, net_sold={net_sold}"
                )

            staged = copy.deepcopy(pos)
            staged.current_quantity = recomputed_qty
            staged.realized_pnl = round(totals["total_pnl_delta"], 6)
            avg_cost = float(staged.avg_entry_cost if staged.avg_entry_cost is not None else staged.entry_price)
            staged.cost_basis_usd = round(avg_cost * staged.current_quantity, 6)

            # Hayatta kalan (superseded olmayan) aktif dolumlara göre status ve trim_level atomik yeniden hesaplanır
            superseded_rows = self.conn.execute(
                "SELECT parent_fill_id FROM fill_ledger WHERE position_id = ? AND parent_fill_id IS NOT NULL AND fill_status IN ('BUSTED', 'CORRECTED')",
                (staged.position_id,),
            ).fetchall()
            superseded_ids = {str(r[0]) for r in superseded_rows}
            active_rows = self.conn.execute(
                """
                SELECT fill_id, action, gross_filled_qty
                FROM fill_ledger
                WHERE position_id = ? AND fill_status IN ('PARTIAL', 'FILLED', 'CORRECTED') AND gross_filled_qty > 0
                """,
                (staged.position_id,),
            ).fetchall()
            surviving = [(str(r[0]), str(r[1]), int(r[2])) for r in active_rows if str(r[0]) not in superseded_ids]
            surviving_ids = {r[0] for r in surviving}
            surviving_actions = {r[1] for r in surviving}

            trim_level = 0
            if "TRIM_25" in surviving_actions:
                trim_level = max(trim_level, 1)
            if "TRIM_50" in surviving_actions:
                trim_level = max(trim_level, 2)
            if "TRIM_75" in surviving_actions:
                trim_level = max(trim_level, 3)
            staged.trim_level = trim_level

            if staged.current_quantity < 1:
                staged.current_quantity = 0
                staged.status = "CLOSED"
            elif "EXIT" in surviving_actions:
                staged.status = "PENDING_EXIT"
            elif trim_level == 3:
                staged.status = "ACTIVE_TRIMMED_75"
            elif trim_level == 2:
                staged.status = "ACTIVE_TRIMMED_50"
            elif trim_level == 1:
                staged.status = "ACTIVE_TRIMMED_25"
            else:
                staged.status = "HOLD"

            staged.front_run_tp_executed = any(
                bool(e.get("front_run_tp_executed")) and str(e.get("fill_id")) in surviving_ids
                for e in staged.exit_reasons_log
            )
            staged.exit_reasons_log.append(
                {
                    "ts": now.isoformat(),
                    "fill_id": fill_id,
                    "parent_fill_id": parent_fill_id,
                    "order_intent_id": order_intent_id,
                    "action": p_action,
                    "fill_status": norm_status,
                    "delta_qty": delta_qty,
                    "delta_cash": delta_cash,
                    "delta_pnl": delta_pnl,
                    "broker_event_seq": new_seq,
                    "reasons": list(reasons or []),
                }
            )
            self._upsert_in_tx(staged)

        self._sync_position_state(pos, staged)
        return ExecutionApplyResult(
            status="ADJUSTMENT_APPLIED",
            position=pos,
            applied_qty=delta_qty,
            cash_delta=delta_cash,
            pnl_delta=delta_pnl,
            reconciliation_required=delta_cash < 0,
        )

    def apply_execution(
        self,
        pos: PositionState,
        action: str,
        sell_qty: int,
        exec_price: float,
        now: datetime,
        cooldown_days: int,
        reasons: List[str],
        holidays: Optional[Set[date]] = None,
        fill_id: str = "",
        order_intent_id: str = "",
        front_run_tp_executed: bool = False,
        commission: float = 0.0,
        fill_status: str = "",
        parent_fill_id: Optional[str] = None,
        broker_event_seq: Optional[int] = None,
        broker_event_ts: Optional[str] = None,
    ) -> ExecutionApplyResult:
        """Yalnızca zorunlu fill_id, order_intent_id, position_id, açık PARTIAL/FILLED statüsü, zorunlu ORDER_INTENT kapsamlı pozitif broker_event_seq ve izinli OrderIntent durum geçişi ile doğrulanan FillEvent sonrası atomik muhasebeyi uygular (P0-01 / P1-02)."""
        if not isinstance(fill_id, str) or not fill_id.strip():
            raise ValueError("MISSING_REQUIRED_FILL_ID: fill_id zorunludur")
        if not isinstance(order_intent_id, str) or not order_intent_id.strip():
            raise ValueError("MISSING_REQUIRED_ORDER_INTENT_ID: order_intent_id zorunludur")
        if not isinstance(pos.position_id, str) or not pos.position_id.strip():
            raise ValueError("MISSING_REQUIRED_POSITION_ID: position_id zorunludur")
        if not isinstance(fill_status, str) or not fill_status.strip():
            raise ValueError("NON_EXECUTABLE_FILL_STATUS: fill_status zorunludur (varsayılan FILLED yoktur)")
        norm_fill_status = fill_status.strip().upper()
        if norm_fill_status not in EXECUTED_FILL_STATUSES:
            raise ValueError(
                f"NON_EXECUTABLE_FILL_STATUS: {norm_fill_status} normal dolum olarak uygulanamaz (yalnız PARTIAL/FILLED)"
            )
        if broker_event_seq is None or isinstance(broker_event_seq, bool) or not isinstance(broker_event_seq, int) or broker_event_seq < 1:
            raise ValueError("BROKER_EVENT_SEQ_REQUIRED_RECONCILIATION_REQUIRED: pozitif broker_event_seq zorunludur")
        if isinstance(sell_qty, bool) or sell_qty <= 0 or exec_price <= 0 or pos.status == "CLOSED":
            return ExecutionApplyResult(status="IGNORED", position=pos, applied_qty=0)

        with self.conn:
            existing = self.conn.execute("SELECT 1 FROM fill_ledger WHERE fill_id = ?", (fill_id,)).fetchone()
            if existing is not None:
                return ExecutionApplyResult(status="DUPLICATE_NOOP", position=pos, applied_qty=0)

            intent_row = self.conn.execute(
                "SELECT position_id, symbol, action, intended_qty, filled_qty, status, last_broker_event_seq, last_broker_event_ts FROM order_intents WHERE order_intent_id = ?",
                (order_intent_id,),
            ).fetchone()
            if intent_row is None:
                raise ValueError(f"ORDER_INTENT_NOT_FOUND: {order_intent_id}")
            intent_pos_id, intent_symbol, intent_action, intended_qty, filled_qty, intent_status, last_seq, last_ts = intent_row
            if intent_pos_id != pos.position_id or intent_symbol != pos.symbol or intent_action != action:
                raise ValueError("ORDER_INTENT_MISMATCH: fill ile kayıtlı OrderIntent uyuşmuyor")
            if int(broker_event_seq) <= int(last_seq):
                raise ValueError(
                    f"OUT_OF_ORDER_BROKER_EVENT: seq={broker_event_seq} <= last_seq={last_seq}"
                )
            if intent_status == "CANCELLED":
                raise ValueError("LATE_FILL_ON_CANCELLED_INTENT_RECONCILIATION_REQUIRED")
            if intent_status in {"REJECTED", "FILLED"}:
                raise ValueError(f"ORDER_INTENT_INACTIVE: status={intent_status}")
            if int(filled_qty) + sell_qty > int(intended_qty):
                raise ValueError(
                    f"FILL_QTY_EXCEEDS_INTENT: filled={filled_qty}+sell={sell_qty} > intended={intended_qty}"
                )

            new_intent_filled = int(filled_qty) + sell_qty
            new_intent_status = "FILLED" if new_intent_filled >= int(intended_qty) else "PARTIALLY_FILLED"
            if new_intent_status not in ALLOWED_ORDER_INTENT_TRANSITIONS.get(intent_status, set()):
                raise ValueError(f"INVALID_ORDER_INTENT_TRANSITION: {intent_status} -> {new_intent_status}")

            if sell_qty > pos.current_quantity:
                raise ValueError(f"OVER_SELL_REJECTED: sell_qty={sell_qty} > current_quantity={pos.current_quantity}")

            staged = copy.deepcopy(pos)
            actual_sell = sell_qty
            comm_val = max(0.0, float(commission))
            cash_delta = round(float(exec_price) * actual_sell - comm_val, 6)
            pnl_delta = round((float(exec_price) - staged.entry_price) * actual_sell - comm_val, 6)
            staged.realized_pnl = round(staged.realized_pnl + pnl_delta, 6)
            staged.current_quantity -= actual_sell
            avg_cost = float(staged.avg_entry_cost if staged.avg_entry_cost is not None else staged.entry_price)
            staged.cost_basis_usd = round(avg_cost * max(0, staged.current_quantity), 6)
            staged.last_action_date = now
            if front_run_tp_executed:
                staged.front_run_tp_executed = True

            # Pozisyon yalnızca gerçek dolum sonrasında current_quantity < 1 olduğunda kapanır; kısmi EXIT açık kalır (PENDING_EXIT)
            if staged.current_quantity < 1:
                staged.current_quantity = 0
                staged.cost_basis_usd = 0.0
                staged.status = "CLOSED"
            elif action == "EXIT":
                staged.status = "PENDING_EXIT"
            elif action == "TRIM_25":
                staged.status = "ACTIVE_TRIMMED_25"
                staged.trim_level = max(staged.trim_level, 1)
            elif action == "TRIM_50":
                staged.status = "ACTIVE_TRIMMED_50"
                staged.trim_level = max(staged.trim_level, 2)
            elif action == "TRIM_75":
                staged.status = "ACTIVE_TRIMMED_75"
                staged.trim_level = max(staged.trim_level, 3)

            if cooldown_days > 0:
                staged.cooldown_until = add_business_days(now, cooldown_days, holidays=holidays)

            staged.exit_reasons_log.append(
                {
                    "ts": now.isoformat(),
                    "fill_id": fill_id,
                    "order_intent_id": order_intent_id,
                    "action": action,
                    "sell_qty": actual_sell,
                    "exec_price": exec_price,
                    "commission": comm_val,
                    "cash_delta": cash_delta,
                    "pnl_delta": pnl_delta,
                    "front_run_tp_executed": bool(front_run_tp_executed),
                    "fill_status": norm_fill_status,
                    "broker_event_seq": int(broker_event_seq),
                    "reasons": reasons,
                }
            )
            new_seq = int(broker_event_seq)
            new_ts = broker_event_ts or last_ts
            self.conn.execute(
                "UPDATE order_intents SET filled_qty = ?, status = ?, last_broker_event_seq = ?, last_broker_event_ts = ? WHERE order_intent_id = ?",
                (new_intent_filled, new_intent_status, new_seq, new_ts, order_intent_id),
            )
            self.conn.execute(
                """
                INSERT INTO fill_ledger (
                    fill_id, order_intent_id, position_id, action, fill_status,
                    gross_filled_qty, net_filled_qty, fill_price, commission, cash_delta, pnl_delta,
                    parent_fill_id, broker_event_seq, broker_event_ts, eval_nyse_date, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fill_id,
                    order_intent_id,
                    staged.position_id,
                    action,
                    norm_fill_status,
                    actual_sell,
                    actual_sell,
                    float(exec_price),
                    comm_val,
                    cash_delta,
                    pnl_delta,
                    parent_fill_id,
                    new_seq,
                    broker_event_ts,
                    now.date().isoformat(),
                    now.isoformat(),
                ),
            )
            self._upsert_in_tx(staged)

        # Yalnızca DB commit hatasız tamamlandıktan sonra bellek içi pos nesnesi güncellenir (rollback olursa pos dokunulmaz)
        self._sync_position_state(pos, staged)
        return ExecutionApplyResult(status="APPLIED", position=pos, applied_qty=actual_sell, cash_delta=cash_delta, pnl_delta=pnl_delta)
