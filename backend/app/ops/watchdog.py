"""ARFEZ AI v7.1 — Read-Only Service Watchdog (Heartbeats, 8/8 Locks & Prompt SHA-256).

NEVER modifies thresholds, security locks, or kill switch state automatically.
"""
from __future__ import annotations

import hashlib
import json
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
) -> Dict[str, Any]:
    lock_check = check_security_locks(locks)
    manifest_check = check_prompt_manifest_hashes(prompts_dir, manifest_path)
    hb_check = check_heartbeats(adapter, max_stale_seconds=max_stale_seconds, now_utc=now_utc) if adapter is not None else None
    overall_ok = lock_check["ok"] and manifest_check["ok"] and (hb_check["ok"] if hb_check is not None else True)
    return {
        "status": "OK" if overall_ok else "DEGRADED_HALT",
        "auto_remediation_performed": False,
        "locks_check": lock_check,
        "prompt_manifest_check": manifest_check,
        "heartbeats_check": hb_check,
    }
