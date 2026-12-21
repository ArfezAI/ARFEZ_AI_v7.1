"""ARFEZ AI v7.1 — NYSE/NASDAQ Calendar-Aware Idempotent Job Scheduler (EK-P).

Hard governance guard:
  - Allowed job types are strictly operational/read-only/dry-run tasks.
  - Automatic A0-A5 agent orchestration or live broker execution is FORBIDDEN.
"""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Dict, List, Optional, Set
from zoneinfo import ZoneInfo

NYSE_TZ = ZoneInfo("America/New_York")

ALLOWED_JOB_TYPES = frozenset(
    {
        "PROVIDER_HEALTH_CHECK",
        "CANONICAL_SNAPSHOT_REFRESH",
        "UNIFIED_CYCLE_DRY_RUN",
        "RECONCILIATION_AUDIT",
        "WATCHDOG_INTEGRITY_CHECK",
    }
)

FORBIDDEN_AGENT_CHAIN_MARKERS = frozenset(
    {"A0", "A1", "A2", "A3", "A4", "A5", "AUTO_ORCHESTRATE", "LIVE_ORDER", "BROKER_SUBMIT"}
)


def _nth_weekday_of_month(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    return first + timedelta(days=offset + 7 * (n - 1))


def _last_weekday_of_month(year: int, month: int, weekday: int) -> date:
    if month == 12:
        last = date(year, 12, 31)
    else:
        last = date(year, month + 1, 1) - timedelta(days=1)
    offset = (last.weekday() - weekday) % 7
    return last - timedelta(days=offset)


def _observed_fixed_holiday(year: int, month: int, day: int) -> date:
    d = date(year, month, day)
    if d.weekday() == 5:  # Saturday -> Friday
        return d - timedelta(days=1)
    if d.weekday() == 6:  # Sunday -> Monday
        return d + timedelta(days=1)
    return d


def _easter_sunday(year: int) -> date:
    """Anonymous Gregorian algorithm for Easter Sunday (used for Good Friday)."""
    a = year % 19
    b = year // 100
    c = year % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = ((h + l - 7 * m + 114) % 31) + 1
    return date(year, month, day)


def nyse_holidays_for_year(year: int) -> Set[date]:
    """Standard annual NYSE full-day holidays (no external calendar package required)."""
    holidays = {
        _observed_fixed_holiday(year, 1, 1),          # New Year's Day
        _nth_weekday_of_month(year, 1, 0, 3),         # MLK Jr. Day (3rd Monday Jan)
        _nth_weekday_of_month(year, 2, 0, 3),         # Presidents' Day (3rd Monday Feb)
        _easter_sunday(year) - timedelta(days=2),     # Good Friday
        _last_weekday_of_month(year, 5, 0),           # Memorial Day (Last Monday May)
        _observed_fixed_holiday(year, 6, 19),         # Juneteenth
        _observed_fixed_holiday(year, 7, 4),          # Independence Day
        _nth_weekday_of_month(year, 9, 0, 1),         # Labor Day (1st Monday Sep)
        _nth_weekday_of_month(year, 11, 3, 4),        # Thanksgiving (4th Thursday Nov)
        _observed_fixed_holiday(year, 12, 25),        # Christmas Day
    }
    return holidays


def is_nyse_trading_day(dt_utc: datetime) -> bool:
    et = dt_utc.astimezone(NYSE_TZ) if dt_utc.tzinfo else dt_utc.replace(tzinfo=timezone.utc).astimezone(NYSE_TZ)
    d = et.date()
    if d.weekday() >= 5:
        return False
    return d not in nyse_holidays_for_year(d.year)


def is_nyse_market_open(dt_utc: datetime, *, include_post_close_minutes: int = 0) -> bool:
    if not is_nyse_trading_day(dt_utc):
        return False
    et = dt_utc.astimezone(NYSE_TZ) if dt_utc.tzinfo else dt_utc.replace(tzinfo=timezone.utc).astimezone(NYSE_TZ)
    open_t = time(9, 30)
    close_dt = datetime.combine(et.date(), time(16, 0), tzinfo=NYSE_TZ) + timedelta(minutes=max(0, include_post_close_minutes))
    open_dt = datetime.combine(et.date(), open_t, tzinfo=NYSE_TZ)
    return open_dt <= et <= close_dt


@dataclass(frozen=True)
class ScheduledJobSpec:
    job_name: str
    job_type: str
    bucket_minutes: int
    market_hours_only: bool = False
    max_attempts: int = 3
    include_post_close_minutes: int = 30
    payload: Optional[Dict[str, Any]] = None


def validate_job_type(job_type: str) -> str:
    norm = str(job_type or "").strip().upper()
    if norm in FORBIDDEN_AGENT_CHAIN_MARKERS or any(tok in norm for tok in ("AGENT_CHAIN", "AUTO_ORCHESTR", "LIVE_ORDER")):
        raise ValueError(f"Governance violation: job_type '{norm}' is forbidden under MANUAL_AGENT_DISPATCH / LIVE_EXECUTION_ALLOWED=false")
    if norm not in ALLOWED_JOB_TYPES:
        raise ValueError(f"Unsupported job_type '{norm}'. Allowed: {sorted(ALLOWED_JOB_TYPES)}")
    return norm


def build_idempotent_job_key(job_name: str, scheduled_for_utc: datetime, bucket_minutes: int) -> str:
    dt = scheduled_for_utc.astimezone(timezone.utc) if scheduled_for_utc.tzinfo else scheduled_for_utc.replace(tzinfo=timezone.utc)
    bucket_sec = max(60, int(bucket_minutes) * 60)
    epoch = int(dt.timestamp())
    floored = epoch - (epoch % bucket_sec)
    bucket_iso = datetime.fromtimestamp(floored, tz=timezone.utc).strftime("%Y%m%dT%H%MZ")
    return f"{job_name}:{bucket_iso}"


DEFAULT_JOB_SPECS: tuple[ScheduledJobSpec, ...] = (
    ScheduledJobSpec("watchdog_integrity_5m", "WATCHDOG_INTEGRITY_CHECK", bucket_minutes=5, market_hours_only=False, max_attempts=2),
    ScheduledJobSpec("provider_health_15m", "PROVIDER_HEALTH_CHECK", bucket_minutes=15, market_hours_only=False, max_attempts=3),
    ScheduledJobSpec("reconciliation_audit_1h", "RECONCILIATION_AUDIT", bucket_minutes=60, market_hours_only=False, max_attempts=3),
    ScheduledJobSpec("unified_cycle_eod_dryrun", "UNIFIED_CYCLE_DRY_RUN", bucket_minutes=1440, market_hours_only=True, max_attempts=3, include_post_close_minutes=45),
)


class JobScheduler:
    """Generates idempotent job_runs rows honoring NYSE market calendar & governance locks."""

    def __init__(self, adapter: Any, specs: tuple[ScheduledJobSpec, ...] = DEFAULT_JOB_SPECS) -> None:
        self._adapter = adapter
        self._backend = getattr(adapter, "backend", "sqlite")
        self._specs = specs
        for sp in self._specs:
            validate_job_type(sp.job_type)
        self._ensure_sqlite_schema()

    def _ensure_sqlite_schema(self) -> None:
        if self._backend == "postgres":
            return
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS job_runs (
                    job_run_id TEXT PRIMARY KEY,
                    job_key TEXT NOT NULL UNIQUE,
                    job_name TEXT NOT NULL,
                    job_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    attempts INTEGER NOT NULL DEFAULT 0,
                    max_attempts INTEGER NOT NULL DEFAULT 3,
                    scheduled_for_utc TEXT NOT NULL,
                    available_at_utc TEXT NOT NULL,
                    started_at_utc TEXT,
                    finished_at_utc TEXT,
                    worker_id TEXT,
                    payload_json TEXT NOT NULL,
                    result_json TEXT,
                    last_error TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS service_heartbeats (
                    service_name TEXT PRIMARY KEY,
                    instance_id TEXT NOT NULL,
                    status TEXT NOT NULL,
                    details_json TEXT NOT NULL,
                    last_heartbeat_utc TEXT NOT NULL
                )
                """
            )

    def enqueue_due_jobs(self, now_utc: Optional[datetime] = None) -> Dict[str, Any]:
        now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        enqueued: List[Dict[str, str]] = []
        skipped: List[Dict[str, str]] = []

        for spec in self._specs:
            if spec.market_hours_only and not is_nyse_market_open(now, include_post_close_minutes=spec.include_post_close_minutes):
                skipped.append({"job_name": spec.job_name, "reason": "OUTSIDE_NYSE_MARKET_HOURS_OR_HOLIDAY"})
                continue

            job_key = build_idempotent_job_key(spec.job_name, now, spec.bucket_minutes)
            job_run_id = f"jr-{uuid.uuid4().hex[:12]}"
            payload_str = json.dumps(spec.payload or {}, sort_keys=True)
            inserted = self._insert_job_run(job_run_id, job_key, spec, now, payload_str)
            if inserted:
                enqueued.append({"job_run_id": job_run_id, "job_key": job_key, "job_type": spec.job_type})
            else:
                skipped.append({"job_name": spec.job_name, "reason": "DUPLICATE_JOB_KEY"})

        return {
            "evaluated_at_utc": now.isoformat(),
            "nyse_trading_day": is_nyse_trading_day(now),
            "nyse_market_open": is_nyse_market_open(now),
            "auto_agent_orchestration": False,
            "enqueued": enqueued,
            "skipped": skipped,
        }

    def enqueue_one(
        self,
        job_name: str,
        job_type: str,
        *,
        job_key: str,
        payload: Optional[Dict[str, Any]] = None,
        max_attempts: int = 3,
        now_utc: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        valid_type = validate_job_type(job_type)
        now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        spec = ScheduledJobSpec(job_name=job_name, job_type=valid_type, bucket_minutes=1, max_attempts=max_attempts, payload=payload)
        job_run_id = f"jr-{uuid.uuid4().hex[:12]}"
        inserted = self._insert_job_run(job_run_id, job_key, spec, now, json.dumps(payload or {}, sort_keys=True))
        return {
            "status": "ENQUEUED" if inserted else "DUPLICATE_NOOP",
            "job_run_id": job_run_id if inserted else None,
            "job_key": job_key,
            "job_type": valid_type,
        }

    def _insert_job_run(
        self,
        job_run_id: str,
        job_key: str,
        spec: ScheduledJobSpec,
        now: datetime,
        payload_str: str,
    ) -> bool:
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO job_runs (
                            job_run_id, job_key, job_name, job_type, status, attempts, max_attempts,
                            scheduled_for_utc, available_at_utc, payload_json
                        ) VALUES (%s, %s, %s, %s, 'PENDING', 0, %s, %s, %s, %s::jsonb)
                        ON CONFLICT (job_key) DO NOTHING
                        """,
                        (job_run_id, job_key, spec.job_name, spec.job_type, spec.max_attempts, now, now, payload_str),
                    )
                    return cur.rowcount == 1
        with self._adapter.transaction() as conn:
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO job_runs (
                    job_run_id, job_key, job_name, job_type, status, attempts, max_attempts,
                    scheduled_for_utc, available_at_utc, payload_json, created_at
                ) VALUES (?, ?, ?, ?, 'PENDING', 0, ?, ?, ?, ?, ?)
                """,
                (
                    job_run_id,
                    job_key,
                    spec.job_name,
                    spec.job_type,
                    spec.max_attempts,
                    now.isoformat(),
                    now.isoformat(),
                    payload_str,
                    now.isoformat(),
                ),
            )
            return cur.rowcount == 1
