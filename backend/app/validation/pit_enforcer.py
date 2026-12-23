"""ARFEZ AI v7.1 — P1-4 Runtime PIT Enforcer & Canary Leakage Probe."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Dict, List, Optional, Sequence

from backend.app.contracts import parse_utc_datetime
from backend.app.validation.pit_contract_checks import PITViolationError, validate_pit_bar_invariants


def verify_slice_pit(
    rows: Sequence[Dict[str, Any]],
    *,
    cutoff_decision_time: Optional[datetime] = None,
    stage: str = "FIT",
    require_retrieved_at: bool = False,
) -> Dict[str, Any]:
    """Validate that every row in a FIT or PREDICT slice obeys strict PIT causality.

    Raises PITViolationError (fail-closed) on any violation.
    """
    violations: List[str] = []
    prev_dt: Optional[datetime] = None
    max_avl_dt: Optional[datetime] = None

    for idx, row in enumerate(rows):
        row_dec: Optional[datetime] = cutoff_decision_time
        if row_dec is None and row.get("decision_time") not in (None, ""):
            row_dec = parse_utc_datetime(str(row["decision_time"]), "decision_time")
        try:
            norm = validate_pit_bar_invariants(
                row,
                decision_time=row_dec,
                require_retrieved_at=require_retrieved_at,
            )
            avl_dt = parse_utc_datetime(norm["available_at"], "available_at")
            if stage.upper() == "FIT" and cutoff_decision_time is not None and row.get("label_end_time") not in (None, ""):
                lbl_dt = parse_utc_datetime(str(row["label_end_time"]), "label_end_time")
                cut_utc = cutoff_decision_time.astimezone(timezone.utc)
                if lbl_dt >= cut_utc:
                    raise PITViolationError(
                        f"LABEL_OVERLAPS_OOS_CUTOFF:{lbl_dt.isoformat()}>={cut_utc.isoformat()}"
                    )
            if max_avl_dt is None or avl_dt > max_avl_dt:
                max_avl_dt = avl_dt
            if prev_dt is not None and str(row.get("date") or row.get("asof_date") or "") < str(
                rows[idx - 1].get("date") or rows[idx - 1].get("asof_date") or ""
            ):
                violations.append(f"ROW_{idx}_NON_MONOTONIC_DATE")
            prev_dt = avl_dt
        except PITViolationError as exc:
            violations.append(f"ROW_{idx}_{stage.upper()}:{exc}")

    if violations:
        raise PITViolationError(f"PIT_ENFORCER_FAILED({stage}):{';'.join(violations[:5])}")

    return {
        "stage": stage.upper(),
        "row_count": len(rows),
        "pit_check_passed": True,
        "max_available_at": max_avl_dt.isoformat() if max_avl_dt is not None else None,
    }


def run_canary_leakage_probe(
    sample_rows: Sequence[Dict[str, Any]],
    verify_fn: Callable[[Sequence[Dict[str, Any]]], Any],
) -> Dict[str, Any]:
    """Inject a +1 day future-leaking row and confirm the verifier catches it."""
    if not sample_rows:
        return {"canary_detected": False, "detail": "EMPTY_SAMPLE"}
    base = dict(sample_rows[0])
    dec_raw = base.get("decision_time")
    if dec_raw:
        dec_dt = parse_utc_datetime(str(dec_raw), "decision_time")
    else:
        dec_dt = parse_utc_datetime(str(base.get("available_at", "2026-01-02T00:00:00Z")), "available_at")
        base["decision_time"] = dec_dt.isoformat()
    base["available_at"] = (dec_dt + timedelta(days=1)).isoformat()
    if base.get("retrieved_at"):
        base["retrieved_at"] = (dec_dt + timedelta(days=1, minutes=1)).isoformat()

    poisoned = list(sample_rows) + [base]
    try:
        verify_fn(poisoned)
        return {"canary_detected": False, "detail": "CRITICAL: verifier failed to catch future leak"}
    except PITViolationError as exc:
        return {"canary_detected": True, "detail": str(exc)}
