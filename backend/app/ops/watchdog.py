"""ARFEZ AI v7.1 — Service Watchdog, Server-Authenticated Halt Clear & Hash-Chained Audit (Round 4.2 P0-1/P0-2).

Security guarantees:
  - Clearing DEGRADED_HALT requires a server-verified OpsAuthContext derived strictly from
    ARFEZ_ADMIN_TOKEN via constant-time hmac.compare_digest(). Bare caller-supplied roles
    ('PROJECT_OWNER'/'ADMIN') or emails are NEVER accepted.
  - Missing ARFEZ_ADMIN_TOKEN fails closed even in local development mode (zero bypass).
  - ops_halt_audit forms an append-only SHA-256 hash chain (prev_hash -> record_hash).
  - set_ops_halt() atomically transitions already-RUNNING jobs to ABORTED_BY_HALT.
  - NEVER modifies thresholds, security locks, or broker/execution permissions.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

from backend.app.security import SecurityConfig, _extract_bearer_token, load_security_config

EXPECTED_LOCKS: Dict[str, bool] = {
    "LIVE_EXECUTION_ALLOWED": False,
    "AUTO_EXECUTE_DEFAULT": False,
    "PHASE_1_CORE_ONLY": True,
    "ENABLE_PYRAMIDING": False,
    "ENABLE_ASYMMETRIC_TPSL": False,
    "ENABLE_CAPITAL_ROTATION": False,
    "ENABLE_S_VOLUME_INST": False,
    "ENABLE_S_VALUATION": False,
}

HALT_GATE_ID = "GLOBAL"
GENESIS_HASH = "0" * 64


@dataclass(frozen=True)
class OpsAuthContext:
    """Server-verified authentication context required for clear_ops_halt()."""

    actor_id: str
    role: str
    approval_ticket_id: str
    issued_at_utc: str
    verification_hmac: str


def _compute_audit_record_hash(prev_hash: str, payload: Dict[str, Any]) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str)
    return hashlib.sha256(f"{prev_hash}|{canonical}".encode("utf-8")).hexdigest()


def _sign_auth_context(
    *,
    admin_token: str,
    actor_id: str,
    role: str,
    approval_ticket_id: str,
    issued_at_utc: str,
) -> str:
    msg = json.dumps(
        {
            "actor_id": actor_id,
            "role": role,
            "approval_ticket_id": approval_ticket_id,
            "issued_at_utc": issued_at_utc,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")
    return hmac.new(admin_token.encode("utf-8"), msg, hashlib.sha256).hexdigest()


def issue_halt_clear_auth_context(
    *,
    authorization_header: Optional[str],
    actor_id: str,
    approval_ticket_id: str,
    security_config: Optional[SecurityConfig] = None,
    now_utc: Optional[datetime] = None,
) -> OpsAuthContext:
    """Verify server-side ARFEZ_ADMIN_TOKEN bearer auth and issue a signed OpsAuthContext.

    Fail-closed: raises PermissionError if ARFEZ_ADMIN_TOKEN is unset, token is missing/invalid,
    or a lower-privilege token (READER/OPERATOR) is presented.
    """
    cfg = security_config if security_config is not None else load_security_config()
    if not cfg.admin_token:
        raise PermissionError("HALT_CLEAR_DENIED: ARFEZ_ADMIN_TOKEN is not configured (fail-closed)")

    presented = _extract_bearer_token(authorization_header)
    if not presented:
        raise PermissionError("HALT_CLEAR_DENIED: Missing or malformed Authorization: Bearer token")

    if not hmac.compare_digest(presented, cfg.admin_token):
        raise PermissionError("HALT_CLEAR_DENIED: Invalid or insufficient-privilege bearer token (ADMIN required)")

    clean_actor = str(actor_id or "").strip()
    clean_ticket = str(approval_ticket_id or "").strip()
    if not clean_actor:
        raise ValueError("HALT_CLEAR_DENIED: actor_id is required")
    if not clean_ticket:
        raise ValueError("HALT_CLEAR_DENIED: approval_ticket_id is required")

    issued = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc).isoformat()
    role = "ADMIN"  # Derived strictly from verified server admin_token, never from caller
    sig = _sign_auth_context(
        admin_token=cfg.admin_token,
        actor_id=clean_actor[:120],
        role=role,
        approval_ticket_id=clean_ticket[:120],
        issued_at_utc=issued,
    )
    return OpsAuthContext(
        actor_id=clean_actor[:120],
        role=role,
        approval_ticket_id=clean_ticket[:120],
        issued_at_utc=issued,
        verification_hmac=sig,
    )


def _verify_auth_context(auth_context: Any, cfg: SecurityConfig) -> OpsAuthContext:
    if not cfg.admin_token:
        raise PermissionError("HALT_CLEAR_DENIED: ARFEZ_ADMIN_TOKEN is not configured (fail-closed)")
    if not isinstance(auth_context, OpsAuthContext):
        raise PermissionError("HALT_CLEAR_DENIED: Verified server OpsAuthContext is required")
    if auth_context.role != "ADMIN":
        raise PermissionError(f"HALT_CLEAR_DENIED: Role '{auth_context.role}' is not authorized (ADMIN required)")
    if not auth_context.actor_id.strip() or not auth_context.approval_ticket_id.strip():
        raise PermissionError("HALT_CLEAR_DENIED: Incomplete OpsAuthContext fields")
    expected_sig = _sign_auth_context(
        admin_token=cfg.admin_token,
        actor_id=auth_context.actor_id,
        role=auth_context.role,
        approval_ticket_id=auth_context.approval_ticket_id,
        issued_at_utc=auth_context.issued_at_utc,
    )
    if not hmac.compare_digest(str(auth_context.verification_hmac or ""), expected_sig):
        raise PermissionError("HALT_CLEAR_DENIED: Forged or invalid OpsAuthContext signature")
    return auth_context


def ensure_ops_halt_schema(adapter: Any) -> None:
    """Create SQLite ops_halt_state and hash-chained ops_halt_audit tables if running on SQLite."""
    if getattr(adapter, "backend", "sqlite") == "postgres":
        return
    with adapter.transaction() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ops_halt_state (
                gate_id TEXT PRIMARY KEY,
                halted INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL,
                reason TEXT NOT NULL,
                source TEXT NOT NULL,
                details_json TEXT NOT NULL,
                halted_at_utc TEXT,
                cleared_by TEXT,
                cleared_at_utc TEXT,
                updated_at_utc TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS ops_halt_audit (
                event_seq INTEGER PRIMARY KEY AUTOINCREMENT,
                event_id TEXT UNIQUE NOT NULL,
                gate_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                approval_ticket_id TEXT,
                reason TEXT NOT NULL,
                details_json TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                record_hash TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            )
            """
        )
        now_iso = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT OR IGNORE INTO ops_halt_state (
                gate_id, halted, status, reason, source, details_json, updated_at_utc
            ) VALUES (?, 0, 'RUNNING', 'INIT', 'SYSTEM', '{}', ?)
            """,
            (HALT_GATE_ID, now_iso),
        )


def _append_audit_row_pg(
    cur: Any,
    *,
    event_id: str,
    event_type: str,
    actor: str,
    approval_ticket_id: Optional[str],
    reason: str,
    details_obj: Dict[str, Any],
    created_at_dt: datetime,
) -> str:
    cur.execute(
        "SELECT record_hash FROM ops_halt_audit WHERE gate_id = %s ORDER BY event_seq DESC LIMIT 1 FOR UPDATE",
        (HALT_GATE_ID,),
    )
    prev_row = cur.fetchone()
    prev_hash = str(prev_row[0]) if prev_row else GENESIS_HASH
    created_iso = created_at_dt.astimezone(timezone.utc).isoformat()
    payload = {
        "event_id": event_id,
        "gate_id": HALT_GATE_ID,
        "event_type": event_type,
        "actor": actor,
        "approval_ticket_id": approval_ticket_id,
        "reason": reason,
        "details": details_obj,
        "created_at_utc": created_iso,
    }
    rec_hash = _compute_audit_record_hash(prev_hash, payload)
    cur.execute(
        """
        INSERT INTO ops_halt_audit (
            event_id, gate_id, event_type, actor, approval_ticket_id,
            reason, details_json, prev_hash, record_hash, created_at_utc
        ) VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb, %s, %s, %s)
        """,
        (
            event_id,
            HALT_GATE_ID,
            event_type,
            actor,
            approval_ticket_id,
            reason,
            json.dumps(details_obj, sort_keys=True, default=str),
            prev_hash,
            rec_hash,
            created_at_dt,
        ),
    )
    return rec_hash


def _append_audit_row_sqlite(
    conn: Any,
    *,
    event_id: str,
    event_type: str,
    actor: str,
    approval_ticket_id: Optional[str],
    reason: str,
    details_obj: Dict[str, Any],
    created_at_dt: datetime,
) -> str:
    prev_row = conn.execute(
        "SELECT record_hash FROM ops_halt_audit WHERE gate_id = ? ORDER BY event_seq DESC LIMIT 1",
        (HALT_GATE_ID,),
    ).fetchone()
    prev_hash = str(prev_row[0]) if prev_row else GENESIS_HASH
    created_iso = created_at_dt.astimezone(timezone.utc).isoformat()
    payload = {
        "event_id": event_id,
        "gate_id": HALT_GATE_ID,
        "event_type": event_type,
        "actor": actor,
        "approval_ticket_id": approval_ticket_id,
        "reason": reason,
        "details": details_obj,
        "created_at_utc": created_iso,
    }
    rec_hash = _compute_audit_record_hash(prev_hash, payload)
    conn.execute(
        """
        INSERT INTO ops_halt_audit (
            event_id, gate_id, event_type, actor, approval_ticket_id,
            reason, details_json, prev_hash, record_hash, created_at_utc
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            event_id,
            HALT_GATE_ID,
            event_type,
            actor,
            approval_ticket_id,
            reason,
            json.dumps(details_obj, sort_keys=True, default=str),
            prev_hash,
            rec_hash,
            created_iso,
        ),
    )
    return rec_hash


def verify_ops_halt_audit_chain(adapter: Any) -> Dict[str, Any]:
    """Independently verify SHA-256 hash chain integrity across ops_halt_audit."""
    backend = getattr(adapter, "backend", "sqlite")
    if backend == "postgres":
        with adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT event_id, event_type, actor, approval_ticket_id,
                           reason, details_json, prev_hash, record_hash, created_at_utc
                    FROM ops_halt_audit
                    WHERE gate_id = %s
                    ORDER BY event_seq ASC
                    """,
                    (HALT_GATE_ID,),
                )
                rows = cur.fetchall()
    else:
        ensure_ops_halt_schema(adapter)
        with adapter.transaction() as conn:
            rows = conn.execute(
                """
                SELECT event_id, event_type, actor, approval_ticket_id,
                       reason, details_json, prev_hash, record_hash, created_at_utc
                FROM ops_halt_audit
                WHERE gate_id = ?
                ORDER BY event_seq ASC
                """,
                (HALT_GATE_ID,),
            ).fetchall()

    expected_prev = GENESIS_HASH
    for r in rows:
        event_id, event_type, actor, ticket, reason, raw_details, prev_hash, rec_hash, created_raw = r
        if str(prev_hash) != expected_prev:
            return {"ok": False, "event_count": len(rows), "broken_event_id": str(event_id), "reason": "PREV_HASH_MISMATCH"}
        details_obj = json.loads(raw_details) if isinstance(raw_details, str) else (raw_details or {})
        created_iso = created_raw.astimezone(timezone.utc).isoformat() if isinstance(created_raw, datetime) else str(created_raw)
        payload = {
            "event_id": str(event_id),
            "gate_id": HALT_GATE_ID,
            "event_type": str(event_type),
            "actor": str(actor),
            "approval_ticket_id": ticket,
            "reason": str(reason),
            "details": details_obj,
            "created_at_utc": created_iso,
        }
        calc = _compute_audit_record_hash(expected_prev, payload)
        if not hmac.compare_digest(calc, str(rec_hash)):
            return {"ok": False, "event_count": len(rows), "broken_event_id": str(event_id), "reason": "RECORD_HASH_MISMATCH"}
        expected_prev = str(rec_hash)

    return {"ok": True, "event_count": len(rows), "broken_event_id": None, "latest_hash": expected_prev}


def get_ops_halt_state(adapter: Any) -> Dict[str, Any]:
    """Read centralized persistent HALT gate state. Fail-closed (halted=True) on DB error."""
    if adapter is None:
        return {
            "gate_id": HALT_GATE_ID,
            "halted": True,
            "status": "DEGRADED_HALT",
            "reason": "HALT_GATE_ADAPTER_MISSING",
            "source": "WATCHDOG_FAIL_CLOSED",
            "details": {},
            "halted_at_utc": None,
            "cleared_by": None,
            "cleared_at_utc": None,
            "updated_at_utc": None,
        }
    backend = getattr(adapter, "backend", "sqlite")
    try:
        if backend == "postgres":
            with adapter.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT halted, status, reason, source, details_json,
                               halted_at_utc, cleared_by, cleared_at_utc, updated_at_utc
                        FROM ops_halt_state
                        WHERE gate_id = %s
                        """,
                        (HALT_GATE_ID,),
                    )
                    row = cur.fetchone()
        else:
            ensure_ops_halt_schema(adapter)
            with adapter.transaction() as conn:
                row = conn.execute(
                    """
                    SELECT halted, status, reason, source, details_json,
                           halted_at_utc, cleared_by, cleared_at_utc, updated_at_utc
                    FROM ops_halt_state
                    WHERE gate_id = ?
                    """,
                    (HALT_GATE_ID,),
                ).fetchone()
        if row is None:
            return {
                "gate_id": HALT_GATE_ID,
                "halted": False,
                "status": "RUNNING",
                "reason": "NOT_INITIALIZED",
                "source": "SYSTEM",
                "details": {},
                "halted_at_utc": None,
                "cleared_by": None,
                "cleared_at_utc": None,
                "updated_at_utc": None,
            }
        raw_details = row[4]
        details = json.loads(raw_details) if isinstance(raw_details, str) else (raw_details or {})
        return {
            "gate_id": HALT_GATE_ID,
            "halted": bool(row[0]),
            "status": str(row[1]),
            "reason": str(row[2]),
            "source": str(row[3]),
            "details": details,
            "halted_at_utc": row[5].isoformat() if isinstance(row[5], datetime) else row[5],
            "cleared_by": row[6],
            "cleared_at_utc": row[7].isoformat() if isinstance(row[7], datetime) else row[7],
            "updated_at_utc": row[8].isoformat() if isinstance(row[8], datetime) else row[8],
        }
    except Exception as exc:
        return {
            "gate_id": HALT_GATE_ID,
            "halted": True,
            "status": "DEGRADED_HALT",
            "reason": f"HALT_STATE_READ_ERROR:{type(exc).__name__}",
            "source": "WATCHDOG_FAIL_CLOSED",
            "details": {"error": str(exc)},
            "halted_at_utc": None,
            "cleared_by": None,
            "cleared_at_utc": None,
            "updated_at_utc": None,
        }


def set_ops_halt(
    adapter: Any,
    *,
    reason: str,
    source: str = "WATCHDOG",
    details: Optional[Dict[str, Any]] = None,
    now_utc: Optional[datetime] = None,
    abort_running_jobs: bool = True,
) -> Dict[str, Any]:
    """Atomically persist DEGRADED_HALT, abort in-flight RUNNING jobs, and append hash-chained audit row."""
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    safe_reason = str(reason or "UNSPECIFIED_HALT")[:500]
    safe_source = str(source or "WATCHDOG")[:100]
    details_obj = dict(details or {})
    details_str = json.dumps(details_obj, sort_keys=True, default=str)
    event_id = f"halt-{uuid.uuid4().hex[:12]}"
    backend = getattr(adapter, "backend", "sqlite")
    aborted_count = 0

    if backend == "postgres":
        with adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO ops_halt_state (
                        gate_id, halted, status, reason, source, details_json, halted_at_utc, updated_at_utc
                    ) VALUES (%s, TRUE, 'DEGRADED_HALT', %s, %s, %s::jsonb, %s, %s)
                    ON CONFLICT (gate_id) DO UPDATE SET
                        halted = TRUE,
                        status = 'DEGRADED_HALT',
                        reason = EXCLUDED.reason,
                        source = EXCLUDED.source,
                        details_json = EXCLUDED.details_json,
                        halted_at_utc = COALESCE(ops_halt_state.halted_at_utc, EXCLUDED.halted_at_utc),
                        updated_at_utc = EXCLUDED.updated_at_utc
                    """,
                    (HALT_GATE_ID, safe_reason, safe_source, details_str, now, now),
                )
                if abort_running_jobs:
                    cur.execute(
                        """
                        UPDATE job_runs
                        SET status = 'ABORTED_BY_HALT',
                            finished_at_utc = %s,
                            last_error = %s
                        WHERE status = 'RUNNING'
                        """,
                        (now, f"ABORTED_BY_HALT:{safe_reason}"[:1000]),
                    )
                    aborted_count = cur.rowcount or 0
                details_obj["aborted_running_jobs"] = aborted_count
                rec_hash = _append_audit_row_pg(
                    cur,
                    event_id=event_id,
                    event_type="HALT_TRIGGERED",
                    actor=safe_source,
                    approval_ticket_id=None,
                    reason=safe_reason,
                    details_obj=details_obj,
                    created_at_dt=now,
                )
    else:
        ensure_ops_halt_schema(adapter)
        with adapter.transaction() as conn:
            conn.execute(
                """
                INSERT INTO ops_halt_state (
                    gate_id, halted, status, reason, source, details_json, halted_at_utc, updated_at_utc
                ) VALUES (?, 1, 'DEGRADED_HALT', ?, ?, ?, ?, ?)
                ON CONFLICT (gate_id) DO UPDATE SET
                    halted = 1,
                    status = 'DEGRADED_HALT',
                    reason = excluded.reason,
                    source = excluded.source,
                    details_json = excluded.details_json,
                    halted_at_utc = COALESCE(ops_halt_state.halted_at_utc, excluded.halted_at_utc),
                    updated_at_utc = excluded.updated_at_utc
                """,
                (HALT_GATE_ID, safe_reason, safe_source, details_str, now.isoformat(), now.isoformat()),
            )
            if abort_running_jobs:
                try:
                    cur = conn.execute(
                        """
                        UPDATE job_runs
                        SET status = 'ABORTED_BY_HALT',
                            finished_at_utc = ?,
                            last_error = ?
                        WHERE status = 'RUNNING'
                        """,
                        (now.isoformat(), f"ABORTED_BY_HALT:{safe_reason}"[:1000]),
                    )
                    aborted_count = max(0, cur.rowcount)
                except Exception:
                    aborted_count = 0
            details_obj["aborted_running_jobs"] = aborted_count
            rec_hash = _append_audit_row_sqlite(
                conn,
                event_id=event_id,
                event_type="HALT_TRIGGERED",
                actor=safe_source,
                approval_ticket_id=None,
                reason=safe_reason,
                details_obj=details_obj,
                created_at_dt=now,
            )
    return {
        "gate_id": HALT_GATE_ID,
        "halted": True,
        "status": "DEGRADED_HALT",
        "reason": safe_reason,
        "source": safe_source,
        "aborted_running_jobs": aborted_count,
        "event_id": event_id,
        "record_hash": rec_hash,
    }


def clear_ops_halt(
    adapter: Any,
    *,
    auth_context: OpsAuthContext,
    approval_reason: str,
    manual_approval_confirmed: bool = False,
    security_config: Optional[SecurityConfig] = None,
    now_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Clear persistent DEGRADED_HALT ONLY with server-verified ADMIN OpsAuthContext & hash-chained audit."""
    if manual_approval_confirmed is not True:
        raise PermissionError("HALT_CLEAR_DENIED: manual_approval_confirmed=True is required (never auto-cleared)")
    cfg = security_config if security_config is not None else load_security_config()
    verified_ctx = _verify_auth_context(auth_context, cfg)
    reason_clean = str(approval_reason or "").strip()
    if not reason_clean:
        raise ValueError("HALT_CLEAR_DENIED: approval_reason is required")

    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    event_id = f"halt-clr-{uuid.uuid4().hex[:12]}"
    details_obj = {
        "role": verified_ctx.role,
        "manual_approval_confirmed": True,
        "auth_issued_at_utc": verified_ctx.issued_at_utc,
        "auth_hmac_prefix": verified_ctx.verification_hmac[:16],
    }
    backend = getattr(adapter, "backend", "sqlite")

    if backend == "postgres":
        with adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE ops_halt_state
                    SET halted = FALSE,
                        status = 'RUNNING',
                        reason = %s,
                        source = 'MANUAL_APPROVAL',
                        cleared_by = %s,
                        cleared_at_utc = %s,
                        updated_at_utc = %s
                    WHERE gate_id = %s
                    """,
                    (reason_clean[:500], verified_ctx.actor_id, now, now, HALT_GATE_ID),
                )
                rec_hash = _append_audit_row_pg(
                    cur,
                    event_id=event_id,
                    event_type="HALT_CLEARED",
                    actor=f"{verified_ctx.role}:{verified_ctx.actor_id}",
                    approval_ticket_id=verified_ctx.approval_ticket_id,
                    reason=reason_clean[:500],
                    details_obj=details_obj,
                    created_at_dt=now,
                )
    else:
        ensure_ops_halt_schema(adapter)
        with adapter.transaction() as conn:
            conn.execute(
                """
                UPDATE ops_halt_state
                SET halted = 0,
                    status = 'RUNNING',
                    reason = ?,
                    source = 'MANUAL_APPROVAL',
                    cleared_by = ?,
                    cleared_at_utc = ?,
                    updated_at_utc = ?
                WHERE gate_id = ?
                """,
                (reason_clean[:500], verified_ctx.actor_id, now.isoformat(), now.isoformat(), HALT_GATE_ID),
            )
            rec_hash = _append_audit_row_sqlite(
                conn,
                event_id=event_id,
                event_type="HALT_CLEARED",
                actor=f"{verified_ctx.role}:{verified_ctx.actor_id}",
                approval_ticket_id=verified_ctx.approval_ticket_id,
                reason=reason_clean[:500],
                details_obj=details_obj,
                created_at_dt=now,
            )
    return {
        "gate_id": HALT_GATE_ID,
        "halted": False,
        "status": "RUNNING",
        "cleared_by": verified_ctx.actor_id,
        "role": verified_ctx.role,
        "approval_ticket_id": verified_ctx.approval_ticket_id,
        "reason": reason_clean,
        "event_id": event_id,
        "record_hash": rec_hash,
    }


def check_security_locks(locks: Dict[str, Any]) -> Dict[str, Any]:
    violations: List[str] = []
    for key, expected in EXPECTED_LOCKS.items():
        actual = locks.get(key)
        if actual is not expected:
            violations.append(f"{key}: expected={expected} actual={actual}")
    return {
        "ok": len(violations) == 0,
        "checked_count": len(EXPECTED_LOCKS),
        "violations": violations,
    }


def check_prompt_manifest_hashes(prompts_dir: Path, manifest_path: Path) -> Dict[str, Any]:
    if not manifest_path.exists():
        return {"ok": False, "reason": "MANIFEST_MISSING", "mismatches": ["PROMPT_MANIFEST.json"]}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    mismatches: List[str] = []
    checked = 0
    for item in manifest.get("prompts", []):
        checked += 1
        fn = item["new_prompt_file"]
        expected = item.get("new_prompt_sha256")
        path = prompts_dir / fn
        if not path.exists():
            mismatches.append(f"{fn}:MISSING")
            continue
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            mismatches.append(f"{fn}:HASH_MISMATCH")
    return {
        "ok": len(mismatches) == 0,
        "checked_count": checked,
        "mismatches": mismatches,
    }


def check_heartbeats(adapter: Any, *, max_stale_seconds: int = 300, now_utc: Optional[datetime] = None) -> Dict[str, Any]:
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    backend = getattr(adapter, "backend", "sqlite")
    rows: List[Any] = []
    if backend == "postgres":
        with adapter.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT service_name, instance_id, status, last_heartbeat_utc FROM service_heartbeats")
                rows = cur.fetchall()
    else:
        with adapter.transaction() as conn:
            rows = conn.execute(
                "SELECT service_name, instance_id, status, last_heartbeat_utc FROM service_heartbeats"
            ).fetchall()

    services: List[Dict[str, Any]] = []
    stale: List[str] = []
    unhealthy: List[str] = []
    for svc_name, inst_id, status, hb_raw in rows:
        hb_dt = hb_raw if isinstance(hb_raw, datetime) else datetime.fromisoformat(str(hb_raw).replace("Z", "+00:00"))
        if hb_dt.tzinfo is None:
            hb_dt = hb_dt.replace(tzinfo=timezone.utc)
        age_sec = round((now - hb_dt).total_seconds(), 2)
        is_stale = age_sec > max_stale_seconds
        if is_stale:
            stale.append(str(svc_name))
        if str(status) != "OK":
            unhealthy.append(str(svc_name))
        services.append(
            {
                "service_name": str(svc_name),
                "instance_id": str(inst_id),
                "status": str(status),
                "age_seconds": age_sec,
                "stale": is_stale,
            }
        )
    return {
        "ok": len(stale) == 0 and len(unhealthy) == 0,
        "service_count": len(services),
        "stale_services": stale,
        "unhealthy_services": unhealthy,
        "services": services,
    }


def run_watchdog_report(
    *,
    locks: Dict[str, Any],
    prompts_dir: Path,
    manifest_path: Path,
    adapter: Any = None,
    max_stale_seconds: int = 300,
    now_utc: Optional[datetime] = None,
    persist_halt: bool = True,
) -> Dict[str, Any]:
    try:
        lock_check = check_security_locks(locks)
        manifest_check = check_prompt_manifest_hashes(prompts_dir, manifest_path)
        hb_check = check_heartbeats(adapter, max_stale_seconds=max_stale_seconds, now_utc=now_utc) if adapter is not None else None
        overall_ok = lock_check["ok"] and manifest_check["ok"] and (hb_check["ok"] if hb_check is not None else True)
        report: Dict[str, Any] = {
            "status": "OK" if overall_ok else "DEGRADED_HALT",
            "auto_remediation_performed": False,
            "halt_persisted": False,
            "locks_check": lock_check,
            "prompt_manifest_check": manifest_check,
            "heartbeats_check": hb_check,
        }
        if not overall_ok and persist_halt and adapter is not None:
            reasons: List[str] = []
            if not lock_check["ok"]:
                reasons.append(f"LOCKS:{lock_check['violations']}")
            if not manifest_check["ok"]:
                reasons.append(f"MANIFEST:{manifest_check.get('mismatches')}")
            if hb_check is not None and not hb_check["ok"]:
                reasons.append(f"HEARTBEATS:stale={hb_check['stale_services']}:unhealthy={hb_check['unhealthy_services']}")
            set_ops_halt(
                adapter,
                reason="; ".join(reasons) or "WATCHDOG_INTEGRITY_FAILED",
                source="WATCHDOG",
                details=report,
                now_utc=now_utc,
            )
            report["halt_persisted"] = True
        return report
    except Exception as exc:
        err_report: Dict[str, Any] = {
            "status": "DEGRADED_HALT",
            "auto_remediation_performed": False,
            "halt_persisted": False,
            "error": f"{type(exc).__name__}: {exc}",
        }
        if persist_halt and adapter is not None:
            try:
                set_ops_halt(
                    adapter,
                    reason=f"WATCHDOG_EXCEPTION:{type(exc).__name__}: {exc}",
                    source="WATCHDOG",
                    details=err_report,
                    now_utc=now_utc,
                )
                err_report["halt_persisted"] = True
            except Exception:
                pass
        return err_report
