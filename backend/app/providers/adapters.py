"""ARFEZ AI v7.1 — Fail-closed adapters for SEC EDGAR, OHLCV, News, Macro, Analyst & NBBO.

Zero fake data: unconfigured adapters return DATA_UNAVAILABLE or LICENSE_BLOCKED.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

from backend.app.contracts import (
    CanonicalMarketRecord,
    ContractValidationError,
    DataType,
    PriceBasis,
    QualityStatus,
)
from backend.app.providers.base import (
    DataProvider,
    OpenerFn,
    ProviderResult,
    ProviderStatus,
    _default_opener,
    fetch_json_with_backoff,
)
from backend.app.providers.schemas import (
    epoch_to_utc_iso,
    parse_sec_companyfacts_pit,
    parse_yahoo_chart_history,
)


def _epoch_to_utc_iso(ts: int | float) -> str:
    return epoch_to_utc_iso(ts)


class SecEdgarProvider(DataProvider):
    """SEC EDGAR submissions metadata adapter requiring compliant User-Agent & CIK."""

    provider_name = "SEC_EDGAR"
    domain = "FUNDAMENTALS_AND_FILINGS_PIT"
    requires_license = False

    def __init__(self, user_agent: Optional[str] = None, opener: OpenerFn = _default_opener) -> None:
        self._user_agent = user_agent if user_agent is not None else os.environ.get("SEC_EDGAR_USER_AGENT", "").strip()
        self._opener = opener

    def is_configured(self) -> Tuple[bool, str]:
        if not self._user_agent:
            return False, "SEC_EDGAR_USER_AGENT env var missing (required by SEC fair-access policy)"
        return True, "SEC_EDGAR_USER_AGENT set; live connectivity unverified"

    def fetch(self, symbol: str, asof_date: str, **kwargs: Any) -> ProviderResult:
        sym = symbol.strip().upper()
        cik = str(kwargs.get("cik") or "").strip()
        configured, reason = self.is_configured()
        if not configured:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, error_detail=reason)
        if not cik.isdigit():
            return ProviderResult(
                self.provider_name,
                sym,
                asof_date,
                ProviderStatus.DATA_UNAVAILABLE,
                error_detail="Numeric SEC CIK required (not provided)",
            )
        padded = cik.zfill(10)
        url = f"https://data.sec.gov/submissions/CIK{padded}.json"
        status, data, http_code, attempts, err = fetch_json_with_backoff(
            url,
            headers={"User-Agent": self._user_agent, "Accept": "application/json"},
            opener=self._opener,
        )
        if status != ProviderStatus.OK or not data:
            return ProviderResult(self.provider_name, sym, asof_date, status, http_status=http_code, attempts=attempts, error_detail=err)

        recent = ((data.get("filings") or {}).get("recent")) or {}
        forms = recent.get("form") or []
        filing_dates = recent.get("filingDate") or []
        acceptance_dates = recent.get("acceptanceDateTime") or []
        filings: List[Dict[str, Any]] = []
        for idx in range(min(len(forms), len(filing_dates), 25)):
            f_date = str(filing_dates[idx])
            if f_date > asof_date:
                continue  # Strict PIT filter: ignore filings after asof_date
            acc = acceptance_dates[idx] if idx < len(acceptance_dates) else ""
            if kwargs.get("strict_acceptance", False) and not acc:
                continue
            filings.append(
                {
                    "form": forms[idx],
                    "filing_date": f_date,
                    "acceptance_utc": str(acc) if acc else f"{f_date}T23:59:59Z",
                }
            )
        return ProviderResult(
            self.provider_name,
            sym,
            asof_date,
            ProviderStatus.OK,
            metadata={"cik": padded, "entity_name": data.get("name"), "pit_filings_count": len(filings), "filings": filings[:10]},
            http_status=http_code,
            attempts=attempts,
        )

    def fetch_companyfacts(self, symbol: str, asof_date: str, *, cik: str) -> ProviderResult:
        """Fetch SEC EDGAR XBRL companyfacts strictly filtered by filed <= asof_date."""
        sym = symbol.strip().upper()
        configured, reason = self.is_configured()
        if not configured:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, error_detail=reason)
        if not str(cik).strip().isdigit():
            return ProviderResult(
                self.provider_name,
                sym,
                asof_date,
                ProviderStatus.DATA_UNAVAILABLE,
                error_detail="Numeric SEC CIK required (not provided)",
            )
        padded = str(cik).strip().zfill(10)
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{padded}.json"
        status, data, http_code, attempts, err = fetch_json_with_backoff(
            url,
            headers={"User-Agent": self._user_agent, "Accept": "application/json"},
            opener=self._opener,
        )
        if status != ProviderStatus.OK or not data:
            return ProviderResult(self.provider_name, sym, asof_date, status, http_status=http_code, attempts=attempts, error_detail=err)
        facts = parse_sec_companyfacts_pit(data, sym, asof_date, source=self.provider_name)
        return ProviderResult(
            self.provider_name,
            sym,
            asof_date,
            ProviderStatus.OK,
            metadata={"cik": padded, "fact_count": len(facts), "facts": facts},
            http_status=http_code,
            attempts=attempts,
        )


class OhlcvProvider(DataProvider):
    """OHLCV adapter parsing Yahoo-v8-compatible JSON charts with HTTP 429 fail-closed."""

    provider_name = "OHLCV_MARKET_FEED"
    domain = "OHLCV_AND_ADV"
    requires_license = False

    def __init__(self, base_url: Optional[str] = None, opener: OpenerFn = _default_opener, max_retries: int = 2) -> None:
        self._base_url = (base_url if base_url is not None else os.environ.get("ARFEZ_OHLCV_BASE_URL", "")).strip()
        self._opener = opener
        self._max_retries = max_retries

    def is_configured(self) -> Tuple[bool, str]:
        if not self._base_url:
            return False, "ARFEZ_OHLCV_BASE_URL env var not configured (free public endpoints frequently return HTTP 429)"
        return True, f"Configured endpoint host only; live feed unverified"

    def fetch(self, symbol: str, asof_date: str, **kwargs: Any) -> ProviderResult:
        sym = symbol.strip().upper()
        configured, reason = self.is_configured()
        if not configured:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, error_detail=reason)

        url = f"{self._base_url.rstrip('/')}/{sym}"
        status, data, http_code, attempts, err = fetch_json_with_backoff(
            url,
            headers={"Accept": "application/json", "User-Agent": "ARFEZ-Research/7.1"},
            max_retries=self._max_retries,
            opener=self._opener,
        )
        if status != ProviderStatus.OK or not data:
            return ProviderResult(self.provider_name, sym, asof_date, status, http_status=http_code, attempts=attempts, error_detail=err)

        try:
            chart = ((data.get("chart") or {}).get("result") or [None])[0]
            if not chart:
                return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, http_status=http_code, attempts=attempts, error_detail="Empty chart result")
            meta = chart.get("meta") or {}
            currency = str(meta.get("currency") or "USD").upper()
            timestamps = chart.get("timestamp") or []
            quote = (((chart.get("indicators") or {}).get("quote") or [{}])[0]) or {}
            closes = quote.get("close") or []
            adj_list = (((chart.get("indicators") or {}).get("adjclose") or [{}])[0]).get("adjclose") or []
            if not timestamps or not closes:
                return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, http_status=http_code, attempts=attempts, error_detail="Missing timestamp/close arrays")

            # Pick latest bar strictly on or before asof_date (PIT-safe)
            chosen_idx: Optional[int] = None
            for i, ts in enumerate(timestamps):
                bar_date = _epoch_to_utc_iso(ts)[:10]
                if bar_date <= asof_date and closes[i] is not None:
                    chosen_idx = i
            if chosen_idx is None:
                return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, http_status=http_code, attempts=attempts, error_detail="No bar <= asof_date")

            bar_iso = _epoch_to_utc_iso(timestamps[chosen_idx])
            # Deterministic PIT availability for historical reproducibility:
            # use exchange bar timestamp rather than wall-clock now() when backfilling.
            avail_iso = bar_iso
            records: List[CanonicalMarketRecord] = [
                CanonicalMarketRecord(
                    symbol=sym,
                    currency=currency,
                    instrument_class=kwargs.get("instrument_class"),
                    price_basis=PriceBasis.LAST_CLOSE,
                    value=float(closes[chosen_idx]),
                    asof_date=asof_date,
                    published_at=bar_iso,
                    available_at=avail_iso,
                    revision_no=1,
                    source=self.provider_name,
                    data_type=DataType.DIRECT,
                    quality_status=QualityStatus.PARTIALLY_VERIFIED,
                )
            ]
            if chosen_idx < len(adj_list) and adj_list[chosen_idx] is not None:
                records.append(
                    CanonicalMarketRecord(
                        symbol=sym,
                        currency=currency,
                        instrument_class=kwargs.get("instrument_class"),
                        price_basis=PriceBasis.ADJUSTED_CLOSE,
                        value=float(adj_list[chosen_idx]),
                        asof_date=asof_date,
                        published_at=bar_iso,
                        available_at=avail_iso,
                        revision_no=1,
                        source=self.provider_name,
                        data_type=DataType.DIRECT,
                        quality_status=QualityStatus.PARTIALLY_VERIFIED,
                    )
                )
            return ProviderResult(
                self.provider_name,
                sym,
                asof_date,
                ProviderStatus.OK,
                records=tuple(records),
                metadata={
                    "bar_utc": bar_iso,
                    "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
                    "exchange": meta.get("exchangeName"),
                },
                http_status=http_code,
                attempts=attempts,
            )
        except (KeyError, IndexError, TypeError, ValueError, ContractValidationError) as exc:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.ERROR, http_status=http_code, attempts=attempts, error_detail=str(exc))

    def fetch_history(self, symbol: str, asof_date: str, **kwargs: Any) -> ProviderResult:
        """Fetch full historical OHLCV bars and split/dividend events strictly <= asof_date."""
        sym = symbol.strip().upper()
        configured, reason = self.is_configured()
        if not configured:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.DATA_UNAVAILABLE, error_detail=reason)

        query = str(kwargs.get("query_params") or "").strip()
        url = f"{self._base_url.rstrip('/')}/{sym}" + (f"?{query}" if query else "")
        status, data, http_code, attempts, err = fetch_json_with_backoff(
            url,
            headers={"Accept": "application/json", "User-Agent": "ARFEZ-Research/7.1"},
            max_retries=self._max_retries,
            opener=self._opener,
        )
        if status != ProviderStatus.OK or not data:
            return ProviderResult(self.provider_name, sym, asof_date, status, http_status=http_code, attempts=attempts, error_detail=err)
        try:
            bars, actions, meta = parse_yahoo_chart_history(
                data,
                symbol=sym,
                asof_date=asof_date,
                source=self.provider_name,
                retrieved_at_utc=kwargs.get("retrieved_at_utc"),
            )
            return ProviderResult(
                self.provider_name,
                sym,
                asof_date,
                ProviderStatus.OK,
                metadata={
                    **meta,
                    "bar_count": len(bars),
                    "corporate_action_count": len(actions),
                    "bars": [b.to_dict() for b in bars],
                    "corporate_actions": [a.to_dict() for a in actions],
                },
                http_status=http_code,
                attempts=attempts,
            )
        except (KeyError, IndexError, TypeError, ValueError, ContractValidationError) as exc:
            return ProviderResult(self.provider_name, sym, asof_date, ProviderStatus.ERROR, http_status=http_code, attempts=attempts, error_detail=str(exc))


class _EnvGatedProvider(DataProvider):
    """Reusable fail-closed adapter for domains awaiting licensed/configured endpoints."""

    env_var: str = ""
    missing_status: ProviderStatus = ProviderStatus.DATA_UNAVAILABLE
    missing_reason: str = "Endpoint not configured"

    def __init__(self, endpoint_url: Optional[str] = None) -> None:
        self._endpoint = (endpoint_url if endpoint_url is not None else os.environ.get(self.env_var, "")).strip()

    def is_configured(self) -> Tuple[bool, str]:
        if not self._endpoint:
            return False, self.missing_reason
        return True, f"{self.env_var} set; live feed unverified"

    def fetch(self, symbol: str, asof_date: str, **kwargs: Any) -> ProviderResult:
        sym = symbol.strip().upper()
        configured, reason = self.is_configured()
        if not configured:
            return ProviderResult(self.provider_name, sym, asof_date, self.missing_status, error_detail=reason)
        return ProviderResult(
            self.provider_name,
            sym,
            asof_date,
            ProviderStatus.DATA_UNAVAILABLE,
            error_detail="Adapter schema mapping pending live credential verification",
        )


class NewsEventProvider(_EnvGatedProvider):
    provider_name = "NEWS_EVENTS_FEED"
    domain = "NEWS_AND_CORPORATE_EVENTS"
    requires_license = False
    env_var = "ARFEZ_NEWS_API_URL"
    missing_reason = "ARFEZ_NEWS_API_URL env var not configured"


class MacroCalendarProvider(_EnvGatedProvider):
    provider_name = "MACRO_CALENDAR_FEED"
    domain = "ECONOMIC_CALENDAR_AND_MACRO"
    requires_license = False
    env_var = "ARFEZ_MACRO_API_URL"
    missing_reason = "ARFEZ_MACRO_API_URL env var not configured"


class AnalystEstimatesProvider(_EnvGatedProvider):
    provider_name = "ANALYST_ESTIMATES_FEED"
    domain = "ANALYST_CONSENSUS_PIT"
    requires_license = True
    env_var = "ARFEZ_ANALYST_API_URL"
    missing_status = ProviderStatus.LICENSE_BLOCKED
    missing_reason = "Licensed analyst consensus feed required (ARFEZ_ANALYST_API_URL missing)"


class NbboQuoteProvider(_EnvGatedProvider):
    provider_name = "L1_NBBO_QUOTE_FEED"
    domain = "NBBO_SPREAD_AND_LIQUIDITY"
    requires_license = True
    env_var = "ARFEZ_NBBO_API_URL"
    missing_status = ProviderStatus.LICENSE_BLOCKED
    missing_reason = "Licensed L1 NBBO feed required (ARFEZ_NBBO_API_URL missing — no synthetic spread allowed)"


def build_default_providers() -> List[DataProvider]:
    return [
        SecEdgarProvider(),
        OhlcvProvider(),
        NewsEventProvider(),
        MacroCalendarProvider(),
        AnalystEstimatesProvider(),
        NbboQuoteProvider(),
    ]
