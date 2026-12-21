"""Data provider interfaces and fail-closed adapters for ARFEZ AI v7.1 Stage 2."""
from backend.app.providers.base import DataProvider, ProviderResult, ProviderStatus, fetch_json_with_backoff
from backend.app.providers.adapters import (
    AnalystEstimatesProvider,
    MacroCalendarProvider,
    NbboQuoteProvider,
    NewsEventProvider,
    OhlcvProvider,
    SecEdgarProvider,
    build_default_providers,
)

__all__ = [
    "DataProvider",
    "ProviderResult",
    "ProviderStatus",
    "fetch_json_with_backoff",
    "SecEdgarProvider",
    "OhlcvProvider",
    "NewsEventProvider",
    "MacroCalendarProvider",
    "AnalystEstimatesProvider",
    "NbboQuoteProvider",
    "build_default_providers",
]
