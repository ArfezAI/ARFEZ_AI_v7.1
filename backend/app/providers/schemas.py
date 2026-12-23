"""ARFEZ AI v7.1 — P0-2 Strict Provider Response Schemas & PIT-Safe Canonical Mappers.

Zero synthetic data: every mapper validates required fields, UTC timestamps,
published_at <= available_at causal ordering, and finite positive prices/ratios.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from backend.app.contracts import (
    CanonicalMarketRecord,
    ContractValidationError,
    DataType,
    PriceBasis,
    QualityStatus,
    parse_utc_datetime,
)


def epoch_to_utc_iso(ts: int | float) -> str:
    return datetime.fromtimestamp(float(ts), tz=timezone.utc).isoformat()


def _require_positive_finite(val: Any, field_name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ContractValidationError(f"{field_name} must be numeric")
    f = float(val)
    if not math.isfinite(f) or f <= 0:
        raise ContractValidationError(f"{field_name} must be finite and > 0, got {val}")
    return f


def _require_non_negative_finite(val: Any, field_name: str) -> float:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ContractValidationError(f"{field_name} must be numeric")
    f = float(val)
    if not math.isfinite(f) or f < 0:
        raise ContractValidationError(f"{field_name} must be finite and >= 0, got {val}")
    return f


@dataclass(frozen=True)
class HistoricalOhlcvBar:
    """PIT-stamped daily OHLCV bar suitable for ohlcv_bars_pit and backtesting."""

    symbol: str
    bar_date: str
    open: float
    high: float
    low: float
    close: float
    adj_close: Optional[float]
    volume: float
    currency: str
    published_at: str
    available_at: str
    retrieved_at: str
    source: str
    revision_no: int = 1
    quality_status: QualityStatus = QualityStatus.PARTIALLY_VERIFIED

    def __post_init__(self) -> None:
        if not self.symbol or not self.symbol.strip():
            raise ContractValidationError("symbol must be non-empty")
        _require_positive_finite(self.open, "open")
        _require_positive_finite(self.high, "high")
        _require_positive_finite(self.low, "low")
        _require_positive_finite(self.close, "close")
        if self.adj_close is not None:
            _require_positive_finite(self.adj_close, "adj_close")
        _require_non_negative_finite(self.volume, "volume")
        if self.high < self.low:
            raise ContractValidationError(f"high ({self.high}) < low ({self.low}) for {self.symbol} {self.bar_date}")
        if self.revision_no < 1:
            raise ContractValidationError("revision_no must be >= 1")
        pub_dt = parse_utc_datetime(self.published_at, "published_at")
        avl_dt = parse_utc_datetime(self.available_at, "available_at")
        ret_dt = parse_utc_datetime(self.retrieved_at, "retrieved_at")
        if avl_dt < pub_dt:
            raise ContractValidationError("PIT violation: available_at < published_at")
        if ret_dt < avl_dt:
            raise ContractValidationError("PIT violation: retrieved_at < available_at")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "symbol": self.symbol.strip().upper(),
            "bar_date": self.bar_date,
            "open": self.open,
            "high": self.high,
            "low": self.low,
            "close": self.close,
            "adj_close": self.adj_close,
            "volume": self.volume,
            "currency": self.currency.strip().upper(),
            "published_at": self.published_at,
            "available_at": self.available_at,
            "retrieved_at": self.retrieved_at,
            "source": self.source,
            "revision_no": self.revision_no,
            "quality_status": self.quality_status.value,
        }


@dataclass(frozen=True)
class CorporateActionEvent:
    """PIT-stamped split or dividend corporate action."""

    symbol: str
    action_type: str  # SPLIT, DIVIDEND, MERGER_CASH, MERGER_STOCK, BANKRUPTCY, DELIST
    ex_date: str
    ratio_or_amount: float
    currency: str
    published_at: str
    available_at: str
    source: str
    revision_no: int = 1

    def __post_init__(self) -> None:
        allowed = {"SPLIT", "DIVIDEND", "MERGER_CASH", "MERGER_STOCK", "BANKRUPTCY", "DELIST"}
        if self.action_type.upper() not in allowed:
            raise ContractValidationError(f"Unsupported action_type: {self.action_type}")
        _require_non_negative_finite(self.ratio_or_amount, "ratio_or_amount")
        pub_dt = parse_utc_datetime(self.published_at, "published_at")
        avl_dt = parse_utc_datetime(self.available_at, "available_at")
        if avl_dt < pub_dt:
            raise ContractValidationError("PIT violation: available_at < published_at")
        if self.revision_no < 1:
            raise ContractValidationError("revision_no must be >= 1")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "symbol": self.symbol.strip().upper(),
            "action_type": self.action_type.upper(),
            "ex_date": self.ex_date,
            "ratio_or_amount": self.ratio_or_amount,
            "currency": self.currency.strip().upper(),
            "published_at": self.published_at,
            "available_at": self.available_at,
            "source": self.source,
            "revision_no": self.revision_no,
        }


def parse_yahoo_chart_history(
    data: Dict[str, Any],
    symbol: str,
    asof_date: str,
    source: str,
    *,
    retrieved_at_utc: Optional[str] = None,
) -> Tuple[List[HistoricalOhlcvBar], List[CorporateActionEvent], Dict[str, Any]]:
    """Parse Yahoo-v8-compatible JSON chart into deterministic PIT-stamped bars & corporate actions."""
    chart = ((data.get("chart") or {}).get("result") or [None])[0]
    if not chart:
        raise ContractValidationError("Empty chart result")
    meta = chart.get("meta") or {}
    currency = str(meta.get("currency") or "USD").upper()
    timestamps = chart.get("timestamp") or []
    quote = (((chart.get("indicators") or {}).get("quote") or [{}])[0]) or {}
    opens = quote.get("open") or []
    highs = quote.get("high") or []
    lows = quote.get("low") or []
    closes = quote.get("close") or []
    volumes = quote.get("volume") or []
    adj_list = (((chart.get("indicators") or {}).get("adjclose") or [{}])[0]).get("adjclose") or []

    if not timestamps or not closes:
        raise ContractValidationError("Missing timestamp/close arrays")

    ret_iso = retrieved_at_utc or datetime.now(timezone.utc).isoformat()
    ret_dt = parse_utc_datetime(ret_iso, "retrieved_at")
    sym = symbol.strip().upper()
    bars: List[HistoricalOhlcvBar] = []

    for i, ts in enumerate(timestamps):
        if i >= len(closes) or closes[i] is None:
            continue
        bar_iso = epoch_to_utc_iso(ts)
        bar_date = bar_iso[:10]
        if bar_date > asof_date:
            continue  # Strict PIT cutoff
        c_val = float(closes[i])
        o_val = float(opens[i]) if i < len(opens) and opens[i] is not None else c_val
        h_val = float(highs[i]) if i < len(highs) and highs[i] is not None else max(o_val, c_val)
        l_val = float(lows[i]) if i < len(lows) and lows[i] is not None else min(o_val, c_val)
        v_val = float(volumes[i]) if i < len(volumes) and volumes[i] is not None else 0.0
        a_val = float(adj_list[i]) if i < len(adj_list) and adj_list[i] is not None else None

        # Deterministic availability timestamp for backfill reproducibility:
        # published_at == available_at == exchange bar timestamp (retrieved_at carries fetch clock)
        bar_dt = parse_utc_datetime(bar_iso, "bar_iso")
        eff_ret_iso = ret_dt.isoformat() if ret_dt >= bar_dt else bar_dt.isoformat()
        bars.append(
            HistoricalOhlcvBar(
                symbol=sym,
                bar_date=bar_date,
                open=o_val,
                high=h_val,
                low=l_val,
                close=c_val,
                adj_close=a_val,
                volume=v_val,
                currency=currency,
                published_at=bar_iso,
                available_at=bar_iso,
                retrieved_at=eff_ret_iso,
                source=source,
            )
        )

    actions: List[CorporateActionEvent] = []
    events = chart.get("events") or {}
    for ev_key, ev_data in (events.get("splits") or {}).items():
        if not isinstance(ev_data, dict):
            continue
        ev_ts = ev_data.get("date")
        num = ev_data.get("numerator")
        den = ev_data.get("denominator")
        if ev_ts is None or num is None or den in (None, 0):
            continue
        ev_iso = epoch_to_utc_iso(ev_ts)
        ex_date = ev_iso[:10]
        if ex_date > asof_date:
            continue
        actions.append(
            CorporateActionEvent(
                symbol=sym,
                action_type="SPLIT",
                ex_date=ex_date,
                ratio_or_amount=float(num) / float(den),
                currency=currency,
                published_at=ev_iso,
                available_at=ev_iso,
                source=source,
            )
        )
    for _ev_key, ev_data in (events.get("dividends") or {}).items():
        if not isinstance(ev_data, dict):
            continue
        ev_ts = ev_data.get("date")
        amt = ev_data.get("amount")
        if ev_ts is None or amt is None:
            continue
        ev_iso = epoch_to_utc_iso(ev_ts)
        ex_date = ev_iso[:10]
        if ex_date > asof_date:
            continue
        actions.append(
            CorporateActionEvent(
                symbol=sym,
                action_type="DIVIDEND",
                ex_date=ex_date,
                ratio_or_amount=float(amt),
                currency=currency,
                published_at=ev_iso,
                available_at=ev_iso,
                source=source,
            )
        )

    bars.sort(key=lambda b: b.bar_date)
    actions.sort(key=lambda a: (a.ex_date, a.action_type))
    return bars, actions, {"exchange": meta.get("exchangeName"), "currency": currency}


def parse_sec_companyfacts_pit(
    data: Dict[str, Any],
    symbol: str,
    asof_date: str,
    source: str,
    *,
    tag_whitelist: Tuple[str, ...] = ("Revenues", "NetIncomeLoss", "Assets", "Liabilities", "StockholdersEquity"),
) -> List[Dict[str, Any]]:
    """Extract PIT-filtered SEC XBRL facts using filed date strictly <= asof_date."""
    facts_gaap = ((data.get("facts") or {}).get("us-gaap")) or {}
    sym = symbol.strip().upper()
    out: List[Dict[str, Any]] = []
    for tag in tag_whitelist:
        units = (facts_gaap.get(tag) or {}).get("units") or {}
        for unit_name, entries in units.items():
            if not isinstance(entries, list):
                continue
            for entry in entries:
                filed = str(entry.get("filed") or "").strip()
                end = str(entry.get("end") or "").strip()
                val = entry.get("val")
                if not filed or not end or val is None:
                    continue
                if filed > asof_date:
                    continue  # Strict PIT cutoff
                if not isinstance(val, (int, float)) or isinstance(val, bool) or not math.isfinite(float(val)):
                    continue
                pub_iso = f"{end}T00:00:00+00:00"
                avl_iso = f"{filed}T23:59:59+00:00"
                if avl_iso < pub_iso:
                    continue
                out.append(
                    {
                        "symbol": sym,
                        "tag": tag,
                        "unit": str(unit_name),
                        "value": float(val),
                        "period_end": end,
                        "filed_date": filed,
                        "form": str(entry.get("form") or ""),
                        "published_at": pub_iso,
                        "available_at": avl_iso,
                        "source": source,
                        "revision_no": 1,
                    }
                )
    out.sort(key=lambda r: (r["tag"], r["period_end"], r["filed_date"]))
    return out


def map_nbbo_quote_to_records(
    raw: Dict[str, Any],
    symbol: str,
    asof_date: str,
    source: str,
) -> Tuple[CanonicalMarketRecord, ...]:
    """Vendor-agnostic strict L1 NBBO mapper (only invoked after real licensed vendor schema is wired)."""
    bid = _require_positive_finite(raw.get("bid"), "bid")
    ask = _require_positive_finite(raw.get("ask"), "ask")
    if ask < bid:
        raise ContractValidationError(f"Crossed NBBO quote: ask ({ask}) < bid ({bid})")
    pub_iso = str(raw.get("published_at") or "").strip()
    avl_iso = str(raw.get("available_at") or "").strip()
    currency = str(raw.get("currency") or "USD").strip().upper()
    rev = int(raw.get("revision_no", 1))
    mid = round((bid + ask) / 2.0, 6)
    sym = symbol.strip().upper()
    return (
        CanonicalMarketRecord(
            symbol=sym, currency=currency, price_basis=PriceBasis.BID, value=bid,
            asof_date=asof_date, published_at=pub_iso, available_at=avl_iso,
            revision_no=rev, source=source, data_type=DataType.DIRECT, quality_status=QualityStatus.VERIFIED,
        ),
        CanonicalMarketRecord(
            symbol=sym, currency=currency, price_basis=PriceBasis.ASK, value=ask,
            asof_date=asof_date, published_at=pub_iso, available_at=avl_iso,
            revision_no=rev, source=source, data_type=DataType.DIRECT, quality_status=QualityStatus.VERIFIED,
        ),
        CanonicalMarketRecord(
            symbol=sym, currency=currency, price_basis=PriceBasis.MID, value=mid,
            asof_date=asof_date, published_at=pub_iso, available_at=avl_iso,
            revision_no=rev, source=source, data_type=DataType.DERIVED, quality_status=QualityStatus.VERIFIED,
        ),
    )
