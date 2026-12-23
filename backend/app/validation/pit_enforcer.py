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
    require_decision_time: bool = False,
) -> Dict[str, Any]:
    """Validate that every row in a FIT or PREDICT slice obeys strict PIT causality.

    Raises PITViolationError (fail-closed) on any violation.
    """
    violations: List[str] = []
    max_avl_dt: Optional[datetime] = None
    stage_up = stage.upper()

    cut_utc: Optional[datetime] = None
    if cutoff_decision_time is not None:
        if cutoff_decision_time.tzinfo is None:
            raise PITViolationError(f"PIT_ENFORCER_FAILED({stage_up}):CUTOFF_DECISION_TIME_TIMEZONE_MISSING")
        cut_utc = cutoff_decision_time.astimezone(timezone.utc)

    for idx, row in enumerate(rows):
        row_dec_raw = row.get("decision_time")
        row_dec: Optional[datetime] = None
        try:
            if row_dec_raw not in (None, ""):
                try:
                    row_dec = parse_utc_datetime(str(row_dec_raw), "decision_time")
                except Exception as exc:
                    raise PITViolationError(f"PIT_DECISION_TIME_INVALID:{exc}") from exc
            elif require_decision_time:
                raise PITViolationError("PIT_MISSING_FIELD:decision_time")

            # Use the strictest available decision-time ceiling.
            effective_dec: Optional[datetime]
            if cut_utc is not None and row_dec is not None:
                effective_dec = min(cut_utc, row_dec)
            else:
                effective_dec = cut_utc if cut_utc is not None else row_dec

            norm = validate_pit_bar_invariants(
                row,
                decision_time=effective_dec,
                require_retrieved_at=require_retrieved_at,
            )
            avl_dt = parse_utc_datetime(norm["available_at"], "available_at")
            if stage_up == "FIT" and cut_utc is not None and row.get("label_end_time") not in (None, ""):
                lbl_dt = parse_utc_datetime(str(row["label_end_time"]), "label_end_time")
                if lbl_dt >= cut_utc:
                    raise PITViolationError(
                        f"LABEL_OVERLAPS_OOS_CUTOFF:{lbl_dt.isoformat()}>={cut_utc.isoformat()}"
                    )
            if max_avl_dt is None or avl_dt > max_avl_dt:
                max_avl_dt = avl_dt
            if idx > 0 and str(row.get("date") or row.get("asof_date") or "") < str(
                rows[idx - 1].get("date") or rows[idx - 1].get("asof_date") or ""
            ):
                violations.append(f"ROW_{idx}_NON_MONOTONIC_DATE")
        except PITViolationError as exc:
            violations.append(f"ROW_{idx}_{stage_up}:{exc}")

    if violations:
        raise PITViolationError(f"PIT_ENFORCER_FAILED({stage_up}):{';'.join(violations[:5])}")

    return {
        "stage": stage_up,
        "row_count": len(rows),
        "pit_check_passed": True,
        "require_decision_time": bool(require_decision_time),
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
