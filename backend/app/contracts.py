"""ARFEZ AI v7.1 — Merkezi Veri Sözleşmesi (Tek Veri Sözlüğü) & Karar Yeniden Üretilebilirliği.

Pure Python 3.11 stdlib implementation so Stage 1 runs deterministically with
zero external dependencies while serving as the canonical schema behind both
http_server.py (local/dev) and main.py (FastAPI/OpenAPI).
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple


class PriceBasis(str, Enum):
    LAST_CLOSE = "LAST_CLOSE"
    BID = "BID"
    ASK = "ASK"
    MID = "MID"
    ADJUSTED_CLOSE = "ADJUSTED_CLOSE"


class DataType(str, Enum):
    DIRECT = "DIRECT"
    DERIVED = "DERIVED"
    PROXY = "PROXY"
    SYNTHETIC = "SYNTHETIC"


class QualityStatus(str, Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY_VERIFIED"
    QUARANTINED = "QUARANTINED"
    DATA_UNAVAILABLE = "DATA_UNAVAILABLE"


class ContractValidationError(ValueError):
    """Raised when a record violates the single data dictionary or PIT rules."""


_ISO_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


def parse_utc_datetime(raw: str, field_name: str) -> datetime:
    if not isinstance(raw, str) or not raw.strip():
        raise ContractValidationError(f"{field_name} must be a non-empty ISO-8601 string")
    norm = raw.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(norm)
    except ValueError as exc:
        raise ContractValidationError(f"{field_name} is not valid ISO-8601: {raw}") from exc
    if dt.tzinfo is None:
        raise ContractValidationError(f"{field_name} must include timezone offset or 'Z': {raw}")
    return dt.astimezone(timezone.utc)


def _canonical_sha256(payload: Dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


@dataclass(frozen=True)
class CanonicalMarketRecord:
    symbol: str
    currency: str
    price_basis: PriceBasis
    value: float
    asof_date: str
    published_at: str
    available_at: str
    revision_no: int
    source: str
    data_type: DataType
    quality_status: QualityStatus
    instrument_class: Optional[str] = None
    snapshot_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    payload_sha256: str = ""

    def __post_init__(self) -> None:
        if not self.symbol or not self.symbol.strip():
            raise ContractValidationError("symbol must be non-empty")
        if not _ISO_CURRENCY_RE.match(self.currency):
            raise ContractValidationError(f"currency must be ISO-4217 (3 uppercase letters): {self.currency}")
        if not isinstance(self.value, (int, float)) or isinstance(self.value, bool):
            raise ContractValidationError("value must be numeric")
        if self.value < 0:
            raise ContractValidationError(f"value cannot be negative: {self.value}")
        try:
            date.fromisoformat(self.asof_date)
        except ValueError as exc:
            raise ContractValidationError(f"asof_date must be YYYY-MM-DD: {self.asof_date}") from exc
        pub_dt = parse_utc_datetime(self.published_at, "published_at")
        avl_dt = parse_utc_datetime(self.available_at, "available_at")
        if avl_dt < pub_dt:
            raise ContractValidationError(
                f"PIT violation: available_at ({self.available_at}) < published_at ({self.published_at})"
            )
        if not isinstance(self.revision_no, int) or self.revision_no < 1:
            raise ContractValidationError("revision_no must be an integer >= 1")
        if not self.source or not self.source.strip():
            raise ContractValidationError("source must be non-empty")
        if not self.payload_sha256:
            body = {
                "symbol": self.symbol.strip().upper(),
                "currency": self.currency,
                "instrument_class": self.instrument_class,
                "price_basis": self.price_basis.value,
                "value": float(self.value),
                "asof_date": self.asof_date,
                "published_at": pub_dt.isoformat(),
                "available_at": avl_dt.isoformat(),
                "revision_no": self.revision_no,
                "source": self.source.strip(),
                "data_type": self.data_type.value,
                "quality_status": self.quality_status.value,
            }
            object.__setattr__(self, "payload_sha256", _canonical_sha256(body))

    @classmethod
    def from_dict(cls, raw: Dict[str, Any], snapshot_id: Optional[str] = None) -> "CanonicalMarketRecord":
        try:
            return cls(
                symbol=str(raw["symbol"]).strip().upper(),
                currency=str(raw["currency"]).strip().upper(),
                instrument_class=raw.get("instrument_class"),
                price_basis=PriceBasis(raw["price_basis"]),
                value=float(raw["value"]),
                asof_date=str(raw["asof_date"]).strip(),
                published_at=str(raw["published_at"]).strip(),
                available_at=str(raw["available_at"]).strip(),
                revision_no=int(raw.get("revision_no", 1)),
                source=str(raw["source"]).strip(),
                data_type=DataType(raw["data_type"]),
                quality_status=QualityStatus(raw["quality_status"]),
                snapshot_id=snapshot_id or str(raw.get("snapshot_id") or uuid.uuid4()),
            )
        except KeyError as exc:
            raise ContractValidationError(f"Missing required field: {exc}") from exc
        except ValueError as exc:
            raise ContractValidationError(str(exc)) from exc

    def to_dict(self) -> Dict[str, Any]:
        d = asdict(self)
        d["price_basis"] = self.price_basis.value
        d["data_type"] = self.data_type.value
        d["quality_status"] = self.quality_status.value
        return d


@dataclass(frozen=True)
class CanonicalSnapshot:
    """Single immutable data snapshot shared by technical, risk, buy, and sell engines."""

    snapshot_id: str
    asof_date: str
    records: Tuple[CanonicalMarketRecord, ...]
    data_snapshot_sha256: str = ""

    def __post_init__(self) -> None:
        seen: Dict[Tuple[str, str], CanonicalMarketRecord] = {}
        for rec in self.records:
            if rec.asof_date != self.asof_date:
                raise ContractValidationError(
                    f"Mixed asof_date in snapshot {self.snapshot_id}: {rec.asof_date} != {self.asof_date}"
                )
            key = (rec.symbol, rec.price_basis.value)
            if key in seen:
                raise ContractValidationError(
                    f"Duplicate (symbol, price_basis) in snapshot {self.snapshot_id}: {key}. "
                    "Use a single authoritative revision per snapshot."
                )
            seen[key] = rec
        if not self.data_snapshot_sha256:
            ordered = sorted(rec.payload_sha256 for rec in self.records)
            object.__setattr__(
                self,
                "data_snapshot_sha256",
                _canonical_sha256({"snapshot_id": self.snapshot_id, "asof_date": self.asof_date, "records": ordered}),
            )

    def get_record(self, symbol: str, price_basis: PriceBasis = PriceBasis.LAST_CLOSE) -> Optional[CanonicalMarketRecord]:
        norm = symbol.strip().upper()
        for rec in self.records:
            if rec.symbol == norm and rec.price_basis == price_basis:
                return rec
        return None

    def require_price(self, symbol: str, price_basis: PriceBasis = PriceBasis.LAST_CLOSE) -> float:
        rec = self.get_record(symbol, price_basis)
        if rec is None or rec.quality_status == QualityStatus.DATA_UNAVAILABLE:
            raise ContractValidationError(f"DATA_UNAVAILABLE for {symbol} ({price_basis.value}) in {self.snapshot_id}")
        if rec.quality_status == QualityStatus.QUARANTINED:
            raise ContractValidationError(f"QUARANTINED record for {symbol} ({price_basis.value}) in {self.snapshot_id}")
        return rec.value

    @classmethod
    def from_payload(cls, payload: Dict[str, Any]) -> "CanonicalSnapshot":
        snapshot_id = str(payload.get("snapshot_id") or uuid.uuid4())
        asof_date = str(payload.get("asof_date") or "").strip()
        if not asof_date:
            raise ContractValidationError("asof_date is required on snapshot")
        raw_records = payload.get("records")
        if not isinstance(raw_records, list) or not raw_records:
            raise ContractValidationError("records must be a non-empty list")
        recs = tuple(CanonicalMarketRecord.from_dict(r, snapshot_id=snapshot_id) for r in raw_records)
        return cls(snapshot_id=snapshot_id, asof_date=asof_date, records=recs)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "snapshot_id": self.snapshot_id,
            "asof_date": self.asof_date,
            "data_snapshot_sha256": self.data_snapshot_sha256,
            "record_count": len(self.records),
            "records": [r.to_dict() for r in self.records],
        }


@dataclass(frozen=True)
class DecisionSnapshot:
    """Immutable reproducibility envelope required for every BUY/SELL decision."""

    decision_id: str
    snapshot_id: str
    data_snapshot_sha256: str
    config_hash: str
    engine_version: str
    prompt_manifest_version: str
    model_version: str
    active_locks: Dict[str, bool]
    gate_results: Dict[str, Any]
    decision: str
    created_at_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
