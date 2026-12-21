"""ARFEZ AI v7.1 — Base DataProvider contract & HTTP 429 fail-closed fetcher (pure stdlib)."""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Tuple

from backend.app.contracts import CanonicalMarketRecord


class ProviderStatus(str, Enum):
    OK = "OK"
    RATE_LIMITED = "RATE_LIMITED"
    DATA_UNAVAILABLE = "DATA_UNAVAILABLE"
    LICENSE_BLOCKED = "LICENSE_BLOCKED"
    ERROR = "ERROR"


@dataclass(frozen=True)
class ProviderResult:
    provider_name: str
    symbol: str
    asof_date: str
    status: ProviderStatus
    records: Tuple[CanonicalMarketRecord, ...] = ()
    metadata: Dict[str, Any] = field(default_factory=dict)
    http_status: Optional[int] = None
    attempts: int = 0
    error_detail: Optional[str] = None
    fetched_at_utc: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "provider_name": self.provider_name,
            "symbol": self.symbol,
            "asof_date": self.asof_date,
            "status": self.status.value,
            "record_count": len(self.records),
            "records": [r.to_dict() for r in self.records],
            "metadata": self.metadata,
            "http_status": self.http_status,
            "attempts": self.attempts,
            "error_detail": self.error_detail,
            "fetched_at_utc": self.fetched_at_utc,
        }


OpenerFn = Callable[[urllib.request.Request, float], Tuple[int, bytes]]


def _default_opener(req: urllib.request.Request, timeout: float) -> Tuple[int, bytes]:
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return int(getattr(resp, "status", 200)), resp.read()


def fetch_json_with_backoff(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    timeout: float = 10.0,
    max_retries: int = 2,
    base_delay_sec: float = 0.05,
    opener: OpenerFn = _default_opener,
    sleep_fn: Callable[[float], None] = time.sleep,
) -> Tuple[ProviderStatus, Optional[Dict[str, Any]], Optional[int], int, Optional[str]]:
    """Fetch JSON fail-closed with exponential backoff for HTTP 429 / transient 5xx."""
    req = urllib.request.Request(url, headers=headers or {}, method="GET")
    attempts = 0
    last_http: Optional[int] = None
    last_err: Optional[str] = None

    for attempt in range(max_retries + 1):
        attempts += 1
        try:
            status_code, raw_bytes = opener(req, timeout)
            last_http = status_code
            if status_code == 429:
                last_err = "HTTP 429 Too Many Requests"
                if attempt < max_retries:
                    sleep_fn(base_delay_sec * (2 ** attempt))
                    continue
                return ProviderStatus.RATE_LIMITED, None, 429, attempts, last_err
            if 500 <= status_code < 600:
                last_err = f"HTTP {status_code} Upstream Error"
                if attempt < max_retries:
                    sleep_fn(base_delay_sec * (2 ** attempt))
                    continue
                return ProviderStatus.ERROR, None, status_code, attempts, last_err
            if status_code != 200:
                return ProviderStatus.ERROR, None, status_code, attempts, f"HTTP {status_code}"
            data = json.loads(raw_bytes.decode("utf-8"))
            if not isinstance(data, dict):
                return ProviderStatus.ERROR, None, status_code, attempts, "Expected JSON object"
            return ProviderStatus.OK, data, status_code, attempts, None
        except urllib.error.HTTPError as exc:
            last_http = int(exc.code)
            last_err = f"HTTP {exc.code}: {exc.reason}"
            if exc.code == 429:
                if attempt < max_retries:
                    sleep_fn(base_delay_sec * (2 ** attempt))
                    continue
                return ProviderStatus.RATE_LIMITED, None, 429, attempts, last_err
            if 500 <= exc.code < 600 and attempt < max_retries:
                sleep_fn(base_delay_sec * (2 ** attempt))
                continue
            if exc.code in (401, 403):
                return ProviderStatus.LICENSE_BLOCKED, None, last_http, attempts, last_err
            return ProviderStatus.ERROR, None, last_http, attempts, last_err
        except Exception as exc:  # noqa: BLE001 — fail-closed boundary
            last_err = f"{type(exc).__name__}: {exc}"
            if attempt < max_retries:
                sleep_fn(base_delay_sec * (2 ** attempt))
                continue
            return ProviderStatus.DATA_UNAVAILABLE, None, last_http, attempts, last_err

    return ProviderStatus.DATA_UNAVAILABLE, None, last_http, attempts, last_err


class DataProvider(ABC):
    """Abstract base for all ARFEZ market, fundamental, news, macro, and quote adapters."""

    provider_name: str
    domain: str
    requires_license: bool = False

    @abstractmethod
    def is_configured(self) -> Tuple[bool, str]:
        """Return (configured, reason) without fabricating readiness."""

    @abstractmethod
    def fetch(self, symbol: str, asof_date: str, **kwargs: Any) -> ProviderResult:
        """Fetch records fail-closed; never fabricate synthetic market data."""

    def readiness_dict(self) -> Dict[str, Any]:
        configured, reason = self.is_configured()
        return {
            "provider_name": self.provider_name,
            "domain": self.domain,
            "requires_license": self.requires_license,
            "configured": configured,
            "status": "CONFIGURED_UNVERIFIED_LIVE" if configured else ("LICENSE_BLOCKED" if self.requires_license else "NOT_CONFIGURED"),
            "detail": reason,
        }
