"""ARFEZ AI v7.1 — Persistent Job Worker (PG SKIP LOCKED + SQLite dev, retry/backoff, DEAD_LETTER)."""
from __future__ import annotations

import json
import os
import socket
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, Optional

JobHandler = Callable[[Dict[str, Any]], Dict[str, Any]]


def compute_backoff_seconds(attempts: int, base_seconds: int = 30, max_seconds: int = 1800) -> int:
    exp = max(0, int(attempts) - 1)
    return min(max_seconds, base_seconds * (2 ** exp))


class JobWorker:
    """Claims one PENDING job safely and handles retries with exponential backoff + DEAD_LETTER."""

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
                    cur.execute(
                        """
                        SELECT job_run_id, job_key, job_name, job_type, attempts, max_attempts, payload_json
                        FROM job_runs
                        WHERE status = 'PENDING' AND available_at_utc <= %s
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
                        """,
                        (new_attempts, now, self._worker_id, row[0]),
                    )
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
                WHERE status = 'PENDING' AND available_at_utc <= ?
                ORDER BY scheduled_for_utc ASC
                LIMIT 1
                """,
                (now.isoformat(),),
            ).fetchone()
            if row is None:
                return None
            new_attempts = int(row[4]) + 1
            conn.execute(
                """
                UPDATE job_runs
                SET status = 'RUNNING', attempts = ?, started_at_utc = ?, worker_id = ?
                WHERE job_run_id = ?
                """,
                (new_attempts, now.isoformat(), self._worker_id, row[0]),
            )
            return {
                "job_run_id": row[0],
                "job_key": row[1],
                "job_name": row[2],
                "job_type": row[3],
                "attempts": new_attempts,
                "max_attempts": int(row[5]),
                "payload": json.loads(row[6] or "{}"),
            }

    def _finish_success(self, job_run_id: str, result: Dict[str, Any], now: datetime) -> None:
        res_str = json.dumps(result, sort_keys=True, default=str)
        if self._backend == "postgres":
            with self._adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'SUCCEEDED', finished_at_utc = %s, result_json = %s::jsonb, last_error = NULL
                        WHERE job_run_id = %s
                        """,
                        (now, res_str, job_run_id),
                    )
            return
        with self._adapter.transaction() as conn:
            conn.execute(
                """
                UPDATE job_runs
                SET status = 'SUCCEEDED', finished_at_utc = ?, result_json = ?, last_error = NULL
                WHERE job_run_id = ?
                """,
                (now.isoformat(), res_str, job_run_id),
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
        job = self._claim_next(now)
        if job is None:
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

        try:
            result = handler(job["payload"])
            self._finish_success(job["job_run_id"], result, now)
            return {
                "status": "SUCCEEDED",
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "job_type": job["job_type"],
                "attempts": job["attempts"],
                "result": result,
            }
        except Exception as exc:
            err_text = f"{type(exc).__name__}: {exc}"
            final_status = self._finish_failure(job, err_text, now)
            return {
                "status": final_status,
                "job_run_id": job["job_run_id"],
                "job_key": job["job_key"],
                "job_type": job["job_type"],
                "attempts": job["attempts"],
                "error": err_text,
            }
