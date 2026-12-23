"""ARFEZ AI v7.1 — Service Watchdog & Persistent Centralized Ops Halt Gate (Round 4 P0-4).

Enforces fail-closed halting for analysis/data jobs when security locks, prompt SHA-256,
heartbeats, or watchdog execution itself fail. NEVER modifies thresholds, security locks,
or broker/execution permissions. Clearing HALT requires authorized, auditable manual approval.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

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
ALLOWED_HALT_CLEAR_ROLES = frozenset({"ADMIN", "PROJECT_OWNER"})


def ensure_ops_halt_schema(adapter: Any) -> None:
    """Create SQLite ops_halt_state and ops_halt_audit tables if running on SQLite dev/test."""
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
                event_id TEXT PRIMARY KEY,
                gate_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                reason TEXT NOT NULL,
                details_json TEXT NOT NULL,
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
        halted_bool = bool(row[0])
        return {
            "gate_id": HALT_GATE_ID,
            "halted": halted_bool,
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
) -> Dict[str, Any]:
    """Atomically persist DEGRADED_HALT state and append HALT_TRIGGERED audit event."""
    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    safe_reason = str(reason or "UNSPECIFIED_HALT")[:500]
    safe_source = str(source or "WATCHDOG")[:100]
    details_str = json.dumps(details or {}, sort_keys=True, default=str)
    event_id = f"halt-{uuid.uuid4().hex[:12]}"
    backend = getattr(adapter, "backend", "sqlite")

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
                cur.execute(
                    """
                    INSERT INTO ops_halt_audit (
                        event_id, gate_id, event_type, actor, reason, details_json, created_at_utc
                    ) VALUES (%s, %s, 'HALT_TRIGGERED', %s, %s, %s::jsonb, %s)
                    """,
                    (event_id, HALT_GATE_ID, safe_source, safe_reason, details_str, now),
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
            conn.execute(
                """
                INSERT INTO ops_halt_audit (
                    event_id, gate_id, event_type, actor, reason, details_json, created_at_utc
                ) VALUES (?, ?, 'HALT_TRIGGERED', ?, ?, ?, ?)
                """,
                (event_id, HALT_GATE_ID, safe_source, safe_reason, details_str, now.isoformat()),
            )
    return {
        "gate_id": HALT_GATE_ID,
        "halted": True,
        "status": "DEGRADED_HALT",
        "reason": safe_reason,
        "source": safe_source,
        "event_id": event_id,
    }


def clear_ops_halt(
    adapter: Any,
    *,
    approved_by: str,
    approval_reason: str,
    actor_role: str = "",
    manual_approval_confirmed: bool = False,
    now_utc: Optional[datetime] = None,
) -> Dict[str, Any]:
    """Clear persistent DEGRADED_HALT ONLY with explicit authorized manual approval & audit trail."""
    if manual_approval_confirmed is not True:
        raise PermissionError("HALT_CLEAR_DENIED: manual_approval_confirmed=True is required (never auto-cleared)")
    role_norm = str(actor_role or "").strip().upper()
    if role_norm not in ALLOWED_HALT_CLEAR_ROLES:
        raise PermissionError(
            f"HALT_CLEAR_DENIED: actor_role '{role_norm or 'MISSING'}' not authorized (required: {sorted(ALLOWED_HALT_CLEAR_ROLES)})"
        )
    actor_clean = str(approved_by or "").strip()
    reason_clean = str(approval_reason or "").strip()
    if not actor_clean:
        raise ValueError("HALT_CLEAR_DENIED: approved_by is required")
    if not reason_clean:
        raise ValueError("HALT_CLEAR_DENIED: approval_reason is required")

    now = (now_utc or datetime.now(timezone.utc)).astimezone(timezone.utc)
    event_id = f"halt-clr-{uuid.uuid4().hex[:12]}"
    details_str = json.dumps({"actor_role": role_norm, "manual_approval_confirmed": True}, sort_keys=True)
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
                    (reason_clean[:500], actor_clean[:120], now, now, HALT_GATE_ID),
                )
                cur.execute(
                    """
                    INSERT INTO ops_halt_audit (
                        event_id, gate_id, event_type, actor, reason, details_json, created_at_utc
                    ) VALUES (%s, %s, 'HALT_CLEARED', %s, %s, %s::jsonb, %s)
                    """,
                    (event_id, HALT_GATE_ID, f"{role_norm}:{actor_clean[:100]}", reason_clean[:500], details_str, now),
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
                (reason_clean[:500], actor_clean[:120], now.isoformat(), now.isoformat(), HALT_GATE_ID),
            )
            conn.execute(
                """
                INSERT INTO ops_halt_audit (
                    event_id, gate_id, event_type, actor, reason, details_json, created_at_utc
                ) VALUES (?, ?, 'HALT_CLEARED', ?, ?, ?, ?)
                """,
                (event_id, HALT_GATE_ID, f"{role_norm}:{actor_clean[:100]}", reason_clean[:500], details_str, now.isoformat()),
            )
    return {
        "gate_id": HALT_GATE_ID,
        "halted": False,
        "status": "RUNNING",
        "cleared_by": actor_clean,
        "actor_role": role_norm,
        "reason": reason_clean,
        "event_id": event_id,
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
