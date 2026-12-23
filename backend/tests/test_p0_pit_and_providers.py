"""ARFEZ AI v7.1 — P0 Verification Suite (Providers, Schemas, Migration 0004, PIT Invariants & PitDatasetBuilder)."""
from __future__ import annotations

import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ARFEZ_REPO_PATH = REPO_ROOT / "arfez_repo"
if str(ARFEZ_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(ARFEZ_REPO_PATH))

from backend.app.contracts import ContractValidationError
from backend.app.providers.adapters import (
    AnalystEstimatesProvider,
    MacroCalendarProvider,
    NbboQuoteProvider,
    NewsEventProvider,
    OhlcvProvider,
    SecEdgarProvider,
)
from backend.app.providers.base import ProviderStatus
from backend.app.providers.schemas import map_nbbo_quote_to_records
from backend.app.validation.pit_contract_checks import (
    PITViolationError,
    select_latest_pit_revision,
    validate_pit_bar_invariants,
)
from backend.app.validation.pit_dataset import PitDatasetBuilder


def _epoch(iso_utc: str) -> int:
    return int(datetime.fromisoformat(iso_utc.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp())


class TestP0ProvidersAndSchemas(unittest.TestCase):
    def test_ohlcv_fetch_history_parses_bars_and_corporate_actions_deterministic(self) -> None:
        payload = {
            "chart": {
                "result": [
                    {
                        "meta": {"currency": "USD", "exchangeName": "NMS"},
                        "timestamp": [
                            _epoch("2026-12-16T21:00:00Z"),
                            _epoch("2026-12-17T21:00:00Z"),
                            _epoch("2026-12-20T21:00:00Z"),  # future relative to asof_date=2026-12-18
                        ],
                        "indicators": {
                            "quote": [
                                {
                                    "open": [100.0, 102.0, 110.0],
                                    "high": [103.0, 105.0, 112.0],
                                    "low": [99.0, 101.0, 108.0],
                                    "close": [102.0, 104.0, 111.0],
                                    "volume": [1000000, 1200000, 1500000],
                                }
                            ],
                            "adjclose": [{"adjclose": [101.5, 104.0, 111.0]}],
                        },
                        "events": {
                            "splits": {
                                "s1": {"date": _epoch("2026-12-17T14:30:00Z"), "numerator": 2, "denominator": 1}
                            },
                            "dividends": {
                                "d1": {"date": _epoch("2026-12-16T14:30:00Z"), "amount": 0.25},
                                "d2": {"date": _epoch("2026-12-20T14:30:00Z"), "amount": 0.30},
                            },
                        },
                    }
                ]
            }
        }

        def fake_opener(_req, _timeout):
            return 200, json.dumps(payload).encode("utf-8")

        provider = OhlcvProvider(base_url="https://example.invalid/chart", opener=fake_opener)
        res = provider.fetch_history("AAPL", "2026-12-18", retrieved_at_utc="2026-12-19T00:00:00Z")
        self.assertEqual(res.status, ProviderStatus.OK)
        self.assertEqual(res.metadata["bar_count"], 2)  # future 2026-12-20 excluded
        self.assertEqual(res.metadata["corporate_action_count"], 2)  # future d2 excluded
        # Deterministic available_at == published_at == bar timestamp
        self.assertEqual(res.metadata["bars"][0]["available_at"], res.metadata["bars"][0]["published_at"])

    def test_sec_edgar_companyfacts_pit_filtering(self) -> None:
        facts_payload = {
            "facts": {
                "us-gaap": {
                    "Revenues": {
                        "units": {
                            "USD": [
                                {"end": "2026-09-30", "filed": "2026-11-01", "val": 1000, "form": "10-Q"},
                                {"end": "2026-12-31", "filed": "2027-02-01", "val": 2000, "form": "10-K"},
                            ]
                        }
                    }
                }
            }
        }

        def fake_opener(_req, _timeout):
            return 200, json.dumps(facts_payload).encode("utf-8")

        sec = SecEdgarProvider(user_agent="ARFEZ-Test research@example.com", opener=fake_opener)
        res = sec.fetch_companyfacts("AAPL", "2026-12-18", cik="320193")
        self.assertEqual(res.status, ProviderStatus.OK)
        self.assertEqual(res.metadata["fact_count"], 1)
        self.assertEqual(res.metadata["facts"][0]["filed_date"], "2026-11-01")

    def test_pending_providers_remain_strictly_fail_closed(self) -> None:
        for cls, expected_when_empty in (
            (NewsEventProvider, ProviderStatus.DATA_UNAVAILABLE),
            (MacroCalendarProvider, ProviderStatus.DATA_UNAVAILABLE),
            (AnalystEstimatesProvider, ProviderStatus.LICENSE_BLOCKED),
            (NbboQuoteProvider, ProviderStatus.LICENSE_BLOCKED),
        ):
            p_empty = cls(endpoint_url="")
            self.assertEqual(p_empty.fetch("AAPL", "2026-12-18").status, expected_when_empty)
            p_url = cls(endpoint_url="https://example.invalid/feed")
            self.assertEqual(p_url.fetch("AAPL", "2026-12-18").status, ProviderStatus.DATA_UNAVAILABLE)

    def test_nbbo_mapper_rejects_crossed_quotes(self) -> None:
        with self.assertRaises(ContractValidationError):
            map_nbbo_quote_to_records(
                {
                    "bid": 101.0,
                    "ask": 100.5,
                    "published_at": "2026-12-18T15:00:00Z",
                    "available_at": "2026-12-18T15:00:01Z",
                },
                "AAPL",
                "2026-12-18",
                "NBBO_TEST",
            )


class TestP0PitInvariantsAndDatasetBuilder(unittest.TestCase):
    def _bar(
        self,
        *,
        sec_id: str = "SEC001",
        symbol: str = "AAPL",
        asof: str = "2026-01-05",
        pub: str = "2026-01-05T21:00:00Z",
        avl: str = "2026-01-05T21:05:00Z",
        ret: str = "2026-01-05T21:10:00Z",
        rev: int = 1,
        close: float = 100.0,
    ) -> dict:
        return {
            "security_id": sec_id,
            "symbol": symbol,
            "bar_date": asof,
            "asof_date": asof,
            "open": close - 1.0,
            "high": close + 2.0,
            "low": close - 2.0,
            "close": close,
            "published_at": pub,
            "available_at": avl,
            "retrieved_at": ret,
            "revision_no": rev,
            "source": "UNIT_TEST",
        }

    def test_pit_invariants_reject_bad_ordering_tz_and_revision(self) -> None:
        with self.assertRaises(PITViolationError):
            validate_pit_bar_invariants(self._bar(pub="2026-01-05T22:00:00Z", avl="2026-01-05T21:00:00Z"))
        with self.assertRaises(PITViolationError):
            validate_pit_bar_invariants(self._bar(avl="2026-01-05T21:05:00Z", ret="2026-01-05T21:01:00Z"))
        with self.assertRaises(PITViolationError):
            validate_pit_bar_invariants(self._bar(avl="2026-01-05T21:05:00"))  # naive TZ
        with self.assertRaises(PITViolationError):
            validate_pit_bar_invariants(self._bar(rev=0))

    def test_revision_selection_hides_future_restatements(self) -> None:
        rows = [
            self._bar(rev=1, avl="2026-01-05T21:05:00Z", ret="2026-01-05T21:10:00Z", close=100.0),
            self._bar(rev=2, avl="2026-01-08T21:05:00Z", ret="2026-01-08T21:10:00Z", close=98.5),
        ]
        at_t1 = select_latest_pit_revision(rows, datetime(2026, 1, 6, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(len(at_t1), 1)
        self.assertEqual(at_t1[0]["revision_no"], 1)
        self.assertEqual(at_t1[0]["close"], 100.0)

        at_t3 = select_latest_pit_revision(rows, datetime(2026, 1, 9, 0, 0, tzinfo=timezone.utc))
        self.assertEqual(at_t3[0]["revision_no"], 2)
        self.assertEqual(at_t3[0]["close"], 98.5)

    def test_pit_dataset_builder_survivorship_and_future_leak_rejection(self) -> None:
        builder = PitDatasetBuilder()
        delisted_membership = [
            {
                "index_code": "SP500",
                "security_id": "SEC_DEL",
                "effective_from": "2025-01-01",
                "effective_to": "2026-01-05",
                "available_at": "2025-01-01T00:00:00Z",
                "published_at": "2024-12-30T00:00:00Z",
            }
        ]
        rows = [
            self._bar(sec_id="SEC_DEL", symbol="OLDCO", asof="2026-01-05"),
            self._bar(sec_id="SEC_DEL", symbol="OLDCO", asof="2026-01-06", pub="2026-01-06T21:00:00Z", avl="2026-01-06T21:05:00Z", ret="2026-01-06T21:10:00Z"),
        ]
        ds1 = builder.build(rows, index_code="SP500", membership_rows=delisted_membership)
        ds2 = builder.build(rows, index_code="SP500", membership_rows=delisted_membership)
        self.assertEqual(ds1.universe_status, "SURVIVORSHIP_FREE")
        self.assertEqual(len(ds1.rows), 1)  # excluded after effective_to
        self.assertEqual(ds1.dataset_sha256, ds2.dataset_sha256)

        # Missing membership -> LIMITED_DATA
        ds_lim = builder.build(rows, index_code="SP500", membership_rows=[])
        self.assertEqual(ds_lim.universe_status, "LIMITED_DATA")

        # Future leak raises PITViolationError
        leaked = [self._bar(asof="2026-01-05", avl="2026-01-06T12:00:00Z", ret="2026-01-06T12:05:00Z")]
        with self.assertRaises(PITViolationError):
            builder.build(leaked, index_code="SP500", membership_rows=[])

    def test_migration_0004_contains_required_pit_tables(self) -> None:
        sql = (REPO_ROOT / "backend" / "migrations" / "0004_arfez_v71_pit_universe_and_bars.sql").read_text(encoding="utf-8")
        for table in ("security_master", "universe_membership_pit", "corporate_actions_pit", "ohlcv_bars_pit"):
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", sql)
        self.assertIn("CHECK (available_at >= published_at)", sql)
        self.assertIn("CHECK (retrieved_at >= available_at)", sql)


if __name__ == "__main__":
    unittest.main()
