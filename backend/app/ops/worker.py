"""ARFEZ AI v7.1 — Persistent Job Worker with Atomic Centralized HALT Gate (Round 4.2 P0-2).

Supports PG FOR UPDATE SKIP LOCKED + SQLite dev, exponential retry/backoff, DEAD_LETTER.
Enforces:
  - Atomic HALT gate check inside claim SQL (SELECT + UPDATE NOT EXISTS).
  - Pre-handler HALT re-check: if HALT triggers after claim, marks ABORTED_BY_HALT and skips handler.
  - Atomic conditional _finish_success(): never marks SUCCEEDED once global HALT is active; records ABORTED_BY_HALT.
  - Handler JSON returning DEGRADED_HALT/HALT/HALTED/CRITICAL_FAILURE is NEVER marked SUCCEEDED;
    it persists global DEGRADED_HALT and marks the job FAILED.
  - WATCHDOG_INTEGRITY_CHECK exception persists global DEGRADED_HALT fail-closed and marks FAILED.
  - Halts analysis/data jobs only; grants ZERO broker or order execution authority.
"""
from __future__ import annotations

import json
import os
import socket
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, Optional

from backend.app.ops.watchdog import (
    ensure_ops_halt_schema,
    get_ops_halt_state,
    set_ops_halt,
)

JobHandler = Callable[[Dict[str, Any]], Dict[str, Any]]

HALT_RESULT_STATUSES = frozenset({"DEGRADED_HALT", "HALT", "HALTED", "CRITICAL_FAILURE"})


def compute_backoff_seconds(attempts: int, base_seconds: int = 30, max_seconds: int = 1800) -> int:
    exp = max(0, int(attempts) - 1)
    return min(max_seconds, base_seconds * (2 ** exp))


class JobWorker:
    """Claims one PENDING job safely when NOT halted; enforces retry/backoff + DEAD_LETTER + HALT."""

    def __init__(
        self,
        adapter: Any,
        handlers: Dict[str, JobHandler],
        *,
        worker_id: Optional[str] = None,
        base_backoff_seconds: int = 30,
    ) -> None:
        self._adapter = adapter
        self._backend = getattr(adapter, "backend", "sqlite")
        self._handlers = dict(handlers)
        self._worker_id = worker_id or f"{socket.gethostname()}-{os.getpid()}"
        self._base_backoff_seconds = max(1, int(base_backoff_seconds))
        ensure_ops_halt_schema(self._adapter)

    def emit_heartbeat(self, service_name: str, status: str = "OK", details: Optional[Dict[str, Any]] = None, now_utc: Optional[datetime] = None) -> None:
        now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
        details_str = json.dumps(details or {}, sort_keys=True, default=str)
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        INSERT INTO service_heartbeats (service_name, instance_id, status, details_json, last_heartbeat_utc)
                        VALUES (%s, %s, %s, %s::jsonb, %s)
                        ON CONFLICT (service_name) DO UPDATE SET
                            instance_id = EXCLUDED.instance_id,
                            status = EXCLUDED.status,
                            details_json = EXCLUDED.details_json,
                            last_heartbeat_utc = EXCLUDED.last_heartbeat_utc
                        """,
                        (service_name, self._worker_id, status, details_str, now),
                    )
            return
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                INSERT INTO service_heartbeats (service_name, instance_id, status, details_json, last_heartbeat_utc)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT (service_name) DO UPDATE SET
                    instance_id = excluded.instance_id,
                    status = excluded.status,
                    details_json = excluded.details_json,
                    last_heartbeat_utc = excluded.last_heartbeat_utc
                """,
                (service_name, self._worker_id, status, details_str, now.isoformat()),
            )

    def _claim_next(self, now: datetime) -> Optional[Dict[str, Any]]:
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    # Atomic HALT gate inside claim query prevents multi-worker races past DEGRADED_HALT.
                    cur.execute(
                        """
                        SELECT job_run_id, job_key, job_name, job_type, attempts, max_attempts, payload_json
                        FROM job_runs
                        WHERE status = 'PENDING'
                          AND available_at_utc <= %s
                          AND NOT EXISTS (
                              SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = TRUE
                          )
                        ORDER BY scheduled_for_utc ASC
                        FOR UPDATE SKIP LOCKED
                        LIMIT 1
                        """,
                        (now,),
                    )
                    row = cur.fetchone()
                    if row is None:
                        return None
                    new_attempts = int(row[4]) + 1
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'RUNNING', attempts = %s, started_at_utc = %s, worker_id = %s
                        WHERE job_run_id = %s
                          AND status = 'PENDING'
                          AND NOT EXISTS (
                              SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = TRUE
                          )
                        """,
                        (new_attempts, now, self._worker_id, row[0]),
                    )
                    if cur.rowcount != 1:
                        return None
                    payload = json.loads(row[6]) if isinstance(row[6], str) else (row[6] or {})
                    return {
                        "job_run_id": row[0],
                        "job_key": row[1],
                        "job_name": row[2],
                        "job_type": row[3],
                        "attempts": new_attempts,
                        "max_attempts": int(row[5]),
                        "payload": payload,
                    }

        with self._adapter.transaction() as conn:
            row = conn.execute(
                """
                SELECT job_run_id, job_key, job_name, job_type, attempts, max_attempts, payload_json
                FROM job_runs
                WHERE status = 'PENDING'
                  AND available_at_utc <= ?
                  AND NOT EXISTS (
                      SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = 1
                  )
                ORDER BY scheduled_for_utc ASC
                LIMIT 1
                """,
                (now.isoformat(),),
            ).fetchone()
            if row is None:
                return None
            new_attempts = int(row[4]) + 1
            cur = conn.execute(
                """
                UPDATE job_runs
                SET status = 'RUNNING', attempts = ?, started_at_utc = ?, worker_id = ?
                WHERE job_run_id = ?
                  AND status = 'PENDING'
                  AND NOT EXISTS (
                      SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = 1
                  )
                """,
                (new_attempts, now.isoformat(), self._worker_id, row[0]),
            )
            if cur.rowcount != 1:
                return None
            return {
                "job_run_id": row[0],
                "job_key": row[1],
                "job_name": row[2],
                "job_type": row[3],
                "attempts": new_attempts,
                "max_attempts": int(row[5]),
                "payload": json.loads(row[6] or "{}"),
            }

    def _finish_success(self, job_run_id: str, result: Dict[str, Any], now: datetime) -> bool:
        """Atomically transition RUNNING -> SUCCEEDED only if global HALT gate is NOT active."""
        res_str = json.dumps(result, sort_keys=True, default=str)
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'SUCCEEDED', finished_at_utc = %s, result_json = %s::jsonb, last_error = NULL
                        WHERE job_run_id = %s
                          AND status = 'RUNNING'
                          AND NOT EXISTS (
                              SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = TRUE
                          )
                        """,
                        (now, res_str, job_run_id),
                    )
                    return cur.rowcount == 1
        with self._adapter.transaction() as conn:
            cur = conn.execute(
                """
                UPDATE job_runs
                SET status = 'SUCCEEDED', finished_at_utc = ?, result_json = ?, last_error = NULL
                WHERE job_run_id = ?
                  AND status = 'RUNNING'
                  AND NOT EXISTS (
                      SELECT 1 FROM ops_halt_state WHERE gate_id = 'GLOBAL' AND halted = 1
                  )
                """,
                (now.isoformat(), res_str, job_run_id),
            )
            return cur.rowcount == 1

    def _finish_aborted_by_halt(
        self,
        job_run_id: str,
        err_msg: str,
        result: Optional[Dict[str, Any]],
        now: datetime,
    ) -> None:
        """Record a job interrupted by global DEGRADED_HALT strictly as ABORTED_BY_HALT (never SUCCEEDED)."""
        res_str = json.dumps(result, sort_keys=True, default=str) if result is not None else None
        safe_err = err_msg[:1000]
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'ABORTED_BY_HALT',
                            finished_at_utc = COALESCE(finished_at_utc, %s),
                            result_json = COALESCE(%s::jsonb, result_json),
                            last_error = COALESCE(last_error, %s)
                        WHERE job_run_id = %s AND status IN ('RUNNING', 'ABORTED_BY_HALT')
                        """,
                        (now, res_str, safe_err, job_run_id),
                    )
            return
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                UPDATE job_runs
                SET status = 'ABORTED_BY_HALT',
                    finished_at_utc = COALESCE(finished_at_utc, ?),
                    result_json = COALESCE(?, result_json),
                    last_error = COALESCE(last_error, ?)
                WHERE job_run_id = ? AND status IN ('RUNNING', 'ABORTED_BY_HALT')
                """,
                (now.isoformat(), res_str, safe_err, job_run_id),
            )

    def _finish_halted(self, job_run_id: str, err_msg: str, result: Optional[Dict[str, Any]], now: datetime) -> None:
        """Record a job that triggered DEGRADED_HALT strictly as FAILED (never SUCCEEDED)."""
        res_str = json.dumps(result, sort_keys=True, default=str) if result is not None else None
        safe_err = err_msg[:1000]
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'FAILED', finished_at_utc = %s, result_json = %s::jsonb, last_error = %s
                        WHERE job_run_id = %s
                        """,
                        (now, res_str, safe_err, job_run_id),
                    )
            return
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                UPDATE job_runs
                SET status = 'FAILED', finished_at_utc = ?, result_json = ?, last_error = ?
                WHERE job_run_id = ?
                """,
                (now.isoformat(), res_str, safe_err, job_run_id),
            )

    def _finish_failure(self, job: Dict[str, Any], err_msg: str, now: datetime) -> str:
        exhausted = int(job["attempts"]) >= int(job["max_attempts"])
        next_status = "DEAD_LETTER" if exhausted else "PENDING"
        backoff = compute_backoff_seconds(job["attempts"], base_seconds=self._base_backoff_seconds)
        next_available = now + timedelta(seconds=backoff) if not exhausted else now
        safe_err = err_msg[:1000]
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = %s,
                            available_at_utc = %s,
                            finished_at_utc = %s,
                            last_error = %s
                        WHERE job_run_id = %s
                        """,
                        (next_status, next_available, now if exhausted else None, safe_err, job["job_run_id"]),
                    )
            return next_status
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                UPDATE job_runs
                SET status = ?,
                    available_at_utc = ?,
                    finished_at_utc = ?,
                    last_error = ?
                WHERE job_run_id = ?
                """,
                (
                    next_status,
                    next_available.isoformat(),
                    now.isoformat() if exhausted else None,
                    safe_err,
                    job["job_run_id"],
                ),
            )
        return next_status

    def run_once(self, now_utc: Optional[datetime] = None) -> Dict[str, Any]:
        now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)

        # Central persistent HALT gate check BEFORE claiming any job
        halt_state = get_ops_halt_state(self._adapter)
        if halt_state.get("halted"):
            return {
                "status": "HALTED",
                "halted": True,
                "halt_reason": halt_state.get("reason"),
                "halt_source": halt_state.get("source"),
                "worker_id": self._worker_id,
            }

        job = self._claim_next(now)
        if job is None:
            # Distinguish IDLE vs concurrent HALT triggered between pre-check and claim SQL
            recheck = get_ops_halt_state(self._adapter)
            if recheck.get("halted"):
                return {
                    "status": "HALTED",
                    "halted": True,
                    "halt_reason": recheck.get("reason"),
                    "halt_source": recheck.get("source"),
                    "worker_id": self._worker_id,
                }
            return {"status": "IDLE", "worker_id": self._worker_id}

        handler = self._handlers.get(job["job_type"])
        if handler is None:
            final_status = self._finish_failure(job, f"No handler registered for job_type={job['job_type']}", now)
            return {
                "status": final_status,
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "attempts": job["attempts"],
                "error": f"No handler registered for job_type={job['job_type']}",
            }

        # Round 4.2 P0-2: Re-check global HALT immediately before invoking handler
        pre_handler_halt = get_ops_halt_state(self._adapter)
        if pre_handler_halt.get("halted"):
            halt_reason = pre_handler_halt.get("reason")
            self._finish_aborted_by_halt(
                job["job_run_id"],
                f"ABORTED_BY_HALT:{halt_reason}",
                None,
                now,
            )
            return {
                "status": "ABORTED_BY_HALT",
                "db_status": "ABORTED_BY_HALT",
                "halted": True,
                "handler_executed": False,
                "halt_reason": halt_reason,
                "halt_source": pre_handler_halt.get("source"),
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "job_type": job["job_type"],
                "attempts": job["attempts"],
                "worker_id": self._worker_id,
            }

        try:
            result = handler(job["payload"])
            # CRITICAL: Handler returning DEGRADED_HALT/HALT in JSON MUST NEVER be marked SUCCEEDED.
            res_status = str(result.get("status", "")).strip().upper() if isinstance(result, dict) else ""
            if res_status in HALT_RESULT_STATUSES:
                halt_reason = f"{job['job_type']}_RETURNED_{res_status}"
                set_ops_halt(
                    self._adapter,
                    reason=halt_reason,
                    source=job["job_type"],
                    details=result,
                    now_utc=now,
                )
                self._finish_halted(job["job_run_id"], f"DEGRADED_HALT:{halt_reason}", result, now)
                return {
                    "status": "HALTED",
                    "db_status": "FAILED",
                    "halted": True,
                    "halt_persisted": True,
                    "halt_reason": halt_reason,
                    "job_run_id": job["job_run_id"],
                    "job_key": job["job_key"],
                    "job_type": job["job_type"],
                    "attempts": job["attempts"],
                    "result": result,
                }

            committed = self._finish_success(job["job_run_id"], result, now)
            if not committed:
                post_halt = get_ops_halt_state(self._adapter)
                halt_reason = post_halt.get("reason") or "MID_HANDLER_HALT"
                self._finish_aborted_by_halt(
                    job["job_run_id"],
                    f"ABORTED_BY_HALT:{halt_reason}",
                    result if isinstance(result, dict) else None,
                    now,
                )
                return {
                    "status": "ABORTED_BY_HALT",
                    "db_status": "ABORTED_BY_HALT",
                    "halted": True,
                    "handler_executed": True,
                    "halt_reason": halt_reason,
                    "job_run_id": job["job_run_id"],
                    "job_key": job["job_key"],
                    "job_type": job["job_type"],
                    "attempts": job["attempts"],
                    "result": result,
                }
            return {
                "status": "SUCCEEDED",
                "handler_executed": True,
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "job_type": job["job_type"],
                "attempts": job["attempts"],
                "result": result,
            }
        except Exception as exc:
            err_text = f"{type(exc).__name__}: {exc}"
            # Watchdog exception MUST fail closed by persisting global DEGRADED_HALT immediately.
            if job["job_type"] == "WATCHDOG_INTEGRITY_CHECK":
                halt_reason = f"WATCHDOG_EXCEPTION:{err_text}"
                set_ops_halt(
                    self._adapter,
                    reason=halt_reason,
                    source="WATCHDOG_INTEGRITY_CHECK",
                    details={"job_run_id": job["job_run_id"], "error": err_text},
                    now_utc=now,
                )
                self._finish_halted(job["job_run_id"], halt_reason, {"status": "DEGRADED_HALT", "error": err_text}, now)
                return {
                    "status": "HALTED",
                    "db_status": "FAILED",
                    "halted": True,
                    "halt_persisted": True,
                    "halt_reason": halt_reason,
                    "job_run_id": job["job_run_id"],
                    "job_key": job["job_key"],
                    "job_type": job["job_type"],
                    "attempts": job["attempts"],
                    "error": err_text,
                }
            concurrent_halt = get_ops_halt_state(self._adapter)
            if concurrent_halt.get("halted"):
                halt_reason = concurrent_halt.get("reason") or err_text
                self._finish_aborted_by_halt(
                    job["job_run_id"],
                    f"ABORTED_BY_HALT:{halt_reason}",
                    None,
                    now,
                )
                return {
                    "status": "ABORTED_BY_HALT",
                    "db_status": "ABORTED_BY_HALT",
                    "halted": True,
                    "handler_executed": True,
                    "halt_reason": halt_reason,
                    "job_run_id": job["job_run_id"],
                    "job_key": job["job_key"],
                    "job_type": job["job_type"],
                    "attempts": job["attempts"],
                    "error": err_text,
                }
            final_status = self._finish_failure(job, err_text, now)
            return {
                "status": final_status,
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "job_type": job["job_type"],
                "attempts": job["attempts"],
                "error": err_text,
            }
