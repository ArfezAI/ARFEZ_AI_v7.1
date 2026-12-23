"""ARFEZ AI v7.1 — P0-4 Strict PIT Invariant Checks & Revision Selection."""
from __future__ import annotations

import math
from datetime import date, datetime
from typing import Any, Dict, List, Optional, Sequence, Tuple

from backend.app.contracts import ContractValidationError, parse_utc_datetime


class PITViolationError(ValueError):
    """Raised on any missing/invalid/future-leaking PIT field (fail-closed)."""


def validate_pit_bar_invariants(
    row: Dict[str, Any],
    *,
    decision_time: Optional[datetime] = None,
    require_retrieved_at: bool = True,
) -> Dict[str, Any]:
    """Validate published_at <= available_at <= retrieved_at, asof_date, and revision_no >= 1."""
    for fld in ("published_at", "available_at", "asof_date", "revision_no"):
        if row.get(fld) in (None, ""):
            raise PITViolationError(f"PIT_MISSING_FIELD:{fld}")
    if require_retrieved_at and row.get("retrieved_at") in (None, ""):
        raise PITViolationError("PIT_MISSING_FIELD:retrieved_at")

    try:
        pub_dt = parse_utc_datetime(str(row["published_at"]), "published_at")
        avl_dt = parse_utc_datetime(str(row["available_at"]), "available_at")
    except ContractValidationError as exc:
        raise PITViolationError(f"PIT_TIMESTAMP_INVALID:{exc}") from exc

    if avl_dt < pub_dt:
        raise PITViolationError(
            f"PIT_CAUSAL_ORDER_VIOLATION: available_at ({avl_dt.isoformat()}) < published_at ({pub_dt.isoformat()})"
        )

    ret_dt: Optional[datetime] = None
    if row.get("retrieved_at") not in (None, ""):
        try:
            ret_dt = parse_utc_datetime(str(row["retrieved_at"]), "retrieved_at")
        except ContractValidationError as exc:
            raise PITViolationError(f"PIT_TIMESTAMP_INVALID:{exc}") from exc
        if ret_dt < avl_dt:
            raise PITViolationError(
                f"PIT_CAUSAL_ORDER_VIOLATION: retrieved_at ({ret_dt.isoformat()}) < available_at ({avl_dt.isoformat()})"
            )

    asof_str = str(row["asof_date"]).strip()
    try:
        asof_d = date.fromisoformat(asof_str)
    except ValueError as exc:
        raise PITViolationError(f"PIT_ASOF_DATE_INVALID:{asof_str}") from exc

    bar_date_str = row.get("bar_date")
    if bar_date_str is not None:
        try:
            bar_d = date.fromisoformat(str(bar_date_str).strip())
        except ValueError as exc:
            raise PITViolationError(f"PIT_BAR_DATE_INVALID:{bar_date_str}") from exc
        if asof_d > bar_d:
            raise PITViolationError(f"PIT_ASOF_AFTER_BAR_DATE:{asof_str}>{bar_date_str}")

    rev_raw = row["revision_no"]
    if isinstance(rev_raw, bool) or not isinstance(rev_raw, int) or rev_raw < 1:
        raise PITViolationError(f"PIT_REVISION_INVALID:{rev_raw}")

    if decision_time is not None:
        if decision_time.tzinfo is None:
            raise PITViolationError("PIT_DECISION_TIME_TIMEZONE_MISSING")
        dec_utc = parse_utc_datetime(decision_time.isoformat(), "decision_time")
        if avl_dt > dec_utc:
            raise PITViolationError(
                f"PIT_FUTURE_LEAK: available_at ({avl_dt.isoformat()}) > decision_time ({dec_utc.isoformat()})"
            )

    # Validate OHLC numeric invariants if present
    if all(row.get(k) is not None for k in ("open", "high", "low", "close")):
        o, h, l, c = float(row["open"]), float(row["high"]), float(row["low"]), float(row["close"])
        if not all(math.isfinite(x) and x > 0 for x in (o, h, l, c)):
            raise PITViolationError("PIT_PRICE_NON_POSITIVE_OR_NON_FINITE")
        if h < l:
            raise PITViolationError(f"PIT_HIGH_LT_LOW:{h}<{l}")

    norm = dict(row)
    norm["published_at"] = pub_dt.isoformat()
    norm["available_at"] = avl_dt.isoformat()
    if ret_dt is not None:
        norm["retrieved_at"] = ret_dt.isoformat()
    norm["asof_date"] = asof_str
    return norm


def select_latest_pit_revision(
    records: Sequence[Dict[str, Any]],
    decision_time: datetime,
    *,
    key_fields: Tuple[str, ...] = ("security_id", "asof_date"),
) -> List[Dict[str, Any]]:
    """Select the highest revision_no visible at decision_time (strictly available_at <= decision_time).

    Future restatements (available_at > decision_time) are strictly invisible.
    """
    if decision_time.tzinfo is None:
        raise PITViolationError("PIT_DECISION_TIME_TIMEZONE_MISSING")
    dec_utc = parse_utc_datetime(decision_time.isoformat(), "decision_time")

    winners: Dict[Tuple[Any, ...], Tuple[int, str, Dict[str, Any]]] = {}
    for raw in records:
        norm = validate_pit_bar_invariants(raw, decision_time=None, require_retrieved_at=False)
        avl_dt = parse_utc_datetime(norm["available_at"], "available_at")
        if avl_dt > dec_utc:
            continue
        key = tuple(norm.get(f) or norm.get("symbol") if f == "security_id" else norm.get(f) for f in key_fields)
        rev = int(norm["revision_no"])
        avl_iso = norm["available_at"]
        prev = winners.get(key)
        if prev is None or (rev, avl_iso) > (prev[0], prev[1]):
            winners[key] = (rev, avl_iso, norm)

    return [winners[k][2] for k in sorted(winners.keys(), key=str)]
