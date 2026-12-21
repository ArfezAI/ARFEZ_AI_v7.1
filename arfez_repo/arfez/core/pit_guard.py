"""Centralized Point-in-Time (PIT) guard, timezone/ordering checks & Bölüm 89 Central Data Packet (P0-03 / ODR-18)."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Sequence, Tuple


REQUIRED_PIT_RECORD_FIELDS: Tuple[str, ...] = (
    "symbol",
    "data_type",
    "source",
    "source_url",
    "published_at",
    "available_at",
    "asof_date",
    "retrieved_at",
    "currency",
    "unit",
    "quality_status",
)

ALLOWED_QUALITY_STATES = frozenset({"VALID", "DELAYED", "STALE", "MISSING", "CONFLICT", "INVALID"})


def parse_pit_timestamp(
    ts: Any,
    require_timezone: bool = False,
    default_tz: timezone = timezone.utc,
) -> datetime:
    """Parse ISO-8601 strings (including Z suffix) or datetime safely with optional TZ enforcement."""
    if isinstance(ts, str):
        s = ts.strip()
        if s.endswith("Z") or s.endswith("z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
    elif isinstance(ts, datetime):
        dt = ts
    else:
        raise ValueError(f"PIT_TIMESTAMP_TYPE_ERROR: {type(ts).__name__}")

    if require_timezone and dt.tzinfo is None:
        raise ValueError("PIT_TIMEZONE_MISSING: naive timestamp prohibited in strict TZ mode")
    if dt.tzinfo is not None:
        return dt.astimezone(default_tz)
    return dt


def _comparable_pair(a: datetime, b: datetime, require_timezone: bool = False) -> Tuple[datetime, datetime]:
    if require_timezone and (a.tzinfo is None or b.tzinfo is None):
        raise ValueError("PIT_TIMEZONE_MISSING: both timestamps must be timezone-aware")
    if (a.tzinfo is None) != (b.tzinfo is None):
        # Explicitly normalize to UTC when strict tz isn't requested vs reject mismatch
        if require_timezone:
            raise ValueError("PIT_TIMEZONE_MISMATCH: cannot mix naive and aware datetimes")
        a = a.replace(tzinfo=timezone.utc) if a.tzinfo is None else a.astimezone(timezone.utc)
        b = b.replace(tzinfo=timezone.utc) if b.tzinfo is None else b.astimezone(timezone.utc)
    elif a.tzinfo is not None and b.tzinfo is not None:
        a = a.astimezone(timezone.utc)
        b = b.astimezone(timezone.utc)
    return a, b


def filter_pit_records(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
    strict: bool = True,
    require_timezone: bool = False,
    enforce_chronological: bool = False,
) -> List[Dict]:
    """Karar anından (decision_time) sonra erişilebilir hale gelen veya available_at eksik hiçbir kaydı içeri almaz (P0-03)."""
    valid: List[Dict] = []
    prev_ts: Optional[datetime] = None
    for rec in records:
        raw_ts = rec.get(ts_key)
        if raw_ts is None:
            if strict:
                raise ValueError(f"PIT_AVAILABLE_AT_MISSING: '{ts_key}' eksik")
            continue
        try:
            ts = parse_pit_timestamp(raw_ts, require_timezone=require_timezone)
        except ValueError as exc:
            if strict:
                if "PIT_TIMESTAMP_TYPE_ERROR" in str(exc) or "PIT_TIMEZONE" in str(exc):
                    raise
                raise ValueError(f"PIT_TIMESTAMP_INVALID: {raw_ts}") from exc
            continue

        # published_at <= available_at causal ordering check when published_at is present
        pub_raw = rec.get("published_at")
        if pub_raw is not None:
            try:
                pub_ts = parse_pit_timestamp(pub_raw, require_timezone=require_timezone)
                pub_cmp, avail_cmp = _comparable_pair(pub_ts, ts, require_timezone=require_timezone)
                if avail_cmp < pub_cmp and strict:
                    raise ValueError(
                        f"PIT_CAUSAL_ORDER_VIOLATION: available_at ({avail_cmp.isoformat()}) < published_at ({pub_cmp.isoformat()})"
                    )
            except ValueError as exc:
                if strict:
                    raise
                continue

        ts_cmp, dec_cmp = _comparable_pair(ts, decision_time, require_timezone=require_timezone)
        if enforce_chronological and prev_ts is not None and ts_cmp < prev_ts:
            raise ValueError(
                f"PIT_NON_MONOTONIC_ORDER: {ts_cmp.isoformat()} < {prev_ts.isoformat()}"
            )
        prev_ts = ts_cmp

        if ts_cmp <= dec_cmp:
            valid.append(rec)
    return valid


def extract_pit_series(
    records: Sequence[Dict],
    value_key: str,
    decision_time: datetime,
    ts_key: str = "available_at",
    max_len: Optional[int] = None,
    strict: bool = True,
    require_timezone: bool = False,
    enforce_chronological: bool = False,
) -> List[float]:
    pit = filter_pit_records(
        records,
        decision_time,
        ts_key=ts_key,
        strict=strict,
        require_timezone=require_timezone,
        enforce_chronological=enforce_chronological,
    )
    vals = [float(r[value_key]) for r in pit if r.get(value_key) is not None]
    if max_len is not None and len(vals) > max_len:
        return vals[-max_len:]
    return vals


@dataclass(frozen=True)
class CentralDataPacketValidation:
    valid: bool
    status: str
    errors: List[str] = field(default_factory=list)
    normalized_records: List[Dict[str, Any]] = field(default_factory=list)


def validate_central_data_packet(
    packet: Dict[str, Any],
    stale_threshold_hours: float = 24.0,
    require_timezone: bool = True,
) -> CentralDataPacketValidation:
    """Validate Bölüm 89.3/89.5 Central Data Packet contract (ODR-18 & P0-03 fail-closed)."""
    errors: List[str] = []
    if not isinstance(packet, dict):
        return CentralDataPacketValidation(False, "DATA_UNAVAILABLE", ["PACKET_NOT_DICT"])

    dec_raw = packet.get("decision_time")
    cutoff_raw = packet.get("asof_date") or packet.get("cutoff")
    records = packet.get("records")
    if dec_raw is None:
        errors.append("MISSING_DECISION_TIME")
    if cutoff_raw is None:
        errors.append("MISSING_ASOF_CUTOFF")
    if not isinstance(records, list) or len(records) == 0:
        errors.append("MISSING_OR_EMPTY_RECORDS")

    if errors:
        return CentralDataPacketValidation(False, "DATA_UNAVAILABLE", errors)

    try:
        decision_time = parse_pit_timestamp(dec_raw, require_timezone=require_timezone)
    except ValueError as exc:
        return CentralDataPacketValidation(False, "INVALID", [str(exc)])

    normalized: List[Dict[str, Any]] = []
    seen_timestamps_by_key: Dict[Tuple[str, str], datetime] = {}

    for idx, rec in enumerate(records):
        if not isinstance(rec, dict):
            errors.append(f"RECORD_{idx}_NOT_DICT")
            continue
        missing = [f for f in REQUIRED_PIT_RECORD_FIELDS if rec.get(f) in (None, "")]
        if missing:
            errors.append(f"RECORD_{idx}_MISSING_FIELDS:{','.join(missing)}")
            continue

        q_status = str(rec["quality_status"]).upper()
        if q_status not in ALLOWED_QUALITY_STATES:
            errors.append(f"RECORD_{idx}_UNKNOWN_QUALITY_STATUS:{q_status}")
            continue
        if q_status in ("MISSING", "CONFLICT", "INVALID", "STALE"):
            errors.append(f"RECORD_{idx}_NON_ACTIONABLE_QUALITY:{q_status}")
            continue

        try:
            pub_ts = parse_pit_timestamp(rec["published_at"], require_timezone=require_timezone)
            avail_ts = parse_pit_timestamp(rec["available_at"], require_timezone=require_timezone)
            ret_ts = parse_pit_timestamp(rec["retrieved_at"], require_timezone=require_timezone)
        except ValueError as exc:
            errors.append(f"RECORD_{idx}_TS_ERROR:{exc}")
            continue

        if avail_ts < pub_ts:
            errors.append(f"RECORD_{idx}_AVAILABLE_BEFORE_PUBLISHED")
            continue
        if avail_ts > decision_time:
            errors.append(f"RECORD_{idx}_PIT_FUTURE_LEAK")
            continue
        if ret_ts < avail_ts:
            errors.append(f"RECORD_{idx}_RETRIEVED_BEFORE_AVAILABLE")
            continue
        if (decision_time - avail_ts) > timedelta(hours=float(stale_threshold_hours)):
            errors.append(f"RECORD_{idx}_STALE_DATA_GT_{stale_threshold_hours}H")
            continue

        series_key = (str(rec["symbol"]), str(rec["data_type"]))
        prev_asof = seen_timestamps_by_key.get(series_key)
        if prev_asof is not None and avail_ts < prev_asof:
            errors.append(f"RECORD_{idx}_OUT_OF_ORDER:{series_key[0]}:{series_key[1]}")
            continue
        seen_timestamps_by_key[series_key] = avail_ts

        norm_rec = dict(rec)
        norm_rec["published_at_utc"] = pub_ts
        norm_rec["available_at_utc"] = avail_ts
        norm_rec["retrieved_at_utc"] = ret_ts
        normalized.append(norm_rec)

    if errors:
        return CentralDataPacketValidation(False, "INVALID", errors, normalized)
    return CentralDataPacketValidation(True, "VALID", [], normalized)
