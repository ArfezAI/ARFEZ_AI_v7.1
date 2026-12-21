"""Executable Stage 2 verification suite (providers, backoff, DataSanityGuard & HTTP API)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from datetime import datetime, timezone

from backend.app.contracts import CanonicalSnapshot, ContractValidationError
from backend.app.data_assembler import SnapshotAssembler
from backend.app.http_server import create_server
from backend.app.providers import (
    AnalystEstimatesProvider,
    MacroCalendarProvider,
    NbboQuoteProvider,
    NewsEventProvider,
    OhlcvProvider,
    ProviderStatus,
    SecEdgarProvider,
    fetch_json_with_backoff,
)


def _epoch(iso_utc: str) -> int:
    return int(datetime.fromisoformat(iso_utc.replace("Z", "+00:00")).astimezone(timezone.utc).timestamp())


def _sample_record(symbol: str = "GOOGL", value: float = 284.38, quality_status: str = "PARTIALLY_VERIFIED"):
    return {
        "symbol": symbol,
        "currency": "USD",
        "instrument_class": "CLASS_A",
        "price_basis": "LAST_CLOSE",
        "value": value,
        "asof_date": "2026-12-18",
        "published_at": "2026-12-18T21:00:00Z",
        "available_at": "2026-12-18T21:05:00Z",
        "revision_no": 1,
        "source": "UNIT_TEST_FIXTURE",
        "data_type": "DIRECT",
        "quality_status": quality_status,
    }


class TestStage2ProvidersAndAssembly(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server("127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def _get(self, path: str):
        with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))

    def _post(self, path: str, payload: dict):
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}",
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

    def test_http_429_exponential_backoff_fail_closed(self) -> None:
        sleeps = []

        def opener_429(_req, _timeout):
            return 429, b""

        status, data, http_code, attempts, err = fetch_json_with_backoff(
            "https://example.invalid/chart/GOOGL",
            max_retries=2,
            base_delay_sec=0.1,
            opener=opener_429,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(status, ProviderStatus.RATE_LIMITED)
        self.assertIsNone(data)
        self.assertEqual(http_code, 429)
        self.assertEqual(attempts, 3)
        self.assertEqual(sleeps, [0.1, 0.2])
        self.assertIn("429", err or "")

        def opener_http_error_429(_req, _timeout):
            raise urllib.error.HTTPError("https://example.invalid", 429, "Too Many Requests", {}, None)

        sleeps_err = []
        status2, data2, http_code2, attempts2, _ = fetch_json_with_backoff(
            "https://example.invalid/chart/GOOGL",
            max_retries=1,
            base_delay_sec=0.05,
            opener=opener_http_error_429,
            sleep_fn=sleeps_err.append,
        )
        self.assertEqual(status2, ProviderStatus.RATE_LIMITED)
        self.assertIsNone(data2)
        self.assertEqual(http_code2, 429)
        self.assertEqual(attempts2, 2)
        self.assertEqual(sleeps_err, [0.05])

    def test_http_403_returns_license_blocked_without_retry(self) -> None:
        sleeps = []

        def opener_403(_req, _timeout):
            raise urllib.error.HTTPError("https://example.invalid", 403, "Forbidden", {}, None)

        status, data, http_code, attempts, _ = fetch_json_with_backoff(
            "https://example.invalid/nbbo/GOOGL",
            max_retries=3,
            opener=opener_403,
            sleep_fn=sleeps.append,
        )
        self.assertEqual(status, ProviderStatus.LICENSE_BLOCKED)
        self.assertIsNone(data)
        self.assertEqual(http_code, 403)
        self.assertEqual(attempts, 1)
        self.assertEqual(sleeps, [])

    def test_sec_edgar_unconfigured_missing_cik_and_pit_filter(self) -> None:
        p_missing_ua = SecEdgarProvider(user_agent="")
        res_ua = p_missing_ua.fetch("GOOGL", "2026-12-18", cik="1652044")
        self.assertEqual(res_ua.status, ProviderStatus.DATA_UNAVAILABLE)

        p_missing_cik = SecEdgarProvider(user_agent="ARFEZ-Test contact@example.invalid")
        res_cik = p_missing_cik.fetch("GOOGL", "2026-12-18")
        self.assertEqual(res_cik.status, ProviderStatus.DATA_UNAVAILABLE)

        mock_sec_payload = {
            "name": "Alphabet Inc.",
            "filings": {
                "recent": {
                    "form": ["8-K", "10-Q", "10-K"],
                    "filingDate": ["2026-12-20", "2026-10-30", "2026-02-05"],
                    "acceptanceDateTime": [
                        "2026-12-20T12:00:00Z",
                        "2026-10-30T20:00:00Z",
                        "2026-02-05T21:00:00Z",
                    ],
                }
            },
        }
        p_ok = SecEdgarProvider(
            user_agent="ARFEZ-Test contact@example.invalid",
            opener=lambda _req, _t: (200, json.dumps(mock_sec_payload).encode("utf-8")),
        )
        res_ok = p_ok.fetch("GOOGL", "2026-12-18", cik="1652044")
        self.assertEqual(res_ok.status, ProviderStatus.OK)
        self.assertEqual(res_ok.metadata["pit_filings_count"], 2)
        filing_dates = [f["filing_date"] for f in res_ok.metadata["filings"]]
        self.assertNotIn("2026-12-20", filing_dates)
        self.assertEqual(filing_dates, ["2026-10-30", "2026-02-05"])

    def test_ohlcv_pit_selection_and_rate_limit(self) -> None:
        unconf = OhlcvProvider(base_url="")
        self.assertEqual(unconf.fetch("GOOGL", "2026-12-18").status, ProviderStatus.DATA_UNAVAILABLE)

        chart_payload = {
            "chart": {
                "result": [
                    {
                        "meta": {"currency": "USD", "exchangeName": "NMS"},
                        "timestamp": [
                            _epoch("2026-12-17T21:00:00Z"),
                            _epoch("2026-12-18T21:00:00Z"),
                            _epoch("2026-12-21T21:00:00Z"),
                        ],
                        "indicators": {
                            "quote": [{"close": [280.10, 284.38, 999.99]}],
                            "adjclose": [{"adjclose": [280.10, 284.38, 999.99]}],
                        },
                    }
                ]
            }
        }
        provider = OhlcvProvider(
            base_url="https://example.invalid/v8/finance/chart",
            opener=lambda _req, _t: (200, json.dumps(chart_payload).encode("utf-8")),
        )
        res = provider.fetch("GOOGL", "2026-12-18", instrument_class="CLASS_A")
        self.assertEqual(res.status, ProviderStatus.OK)
        self.assertEqual(len(res.records), 2)
        values = {r.price_basis.value: r.value for r in res.records}
        self.assertEqual(values["LAST_CLOSE"], 284.38)
        self.assertEqual(values["ADJUSTED_CLOSE"], 284.38)

        rl_provider = OhlcvProvider(
            base_url="https://example.invalid/v8/finance/chart",
            opener=lambda _req, _t: (429, b""),
            max_retries=1,
        )
        rl_res = rl_provider.fetch("GOOGL", "2026-12-18")
        self.assertEqual(rl_res.status, ProviderStatus.RATE_LIMITED)
        self.assertEqual(len(rl_res.records), 0)

    def test_unconfigured_licensed_and_free_adapters_fail_closed(self) -> None:
        self.assertEqual(NbboQuoteProvider(endpoint_url="").fetch("GOOGL", "2026-12-18").status, ProviderStatus.LICENSE_BLOCKED)
        self.assertEqual(AnalystEstimatesProvider(endpoint_url="").fetch("GOOGL", "2026-12-18").status, ProviderStatus.LICENSE_BLOCKED)
        self.assertEqual(NewsEventProvider(endpoint_url="").fetch("GOOGL", "2026-12-18").status, ProviderStatus.DATA_UNAVAILABLE)
        self.assertEqual(MacroCalendarProvider(endpoint_url="").fetch("GOOGL", "2026-12-18").status, ProviderStatus.DATA_UNAVAILABLE)

    def test_snapshot_assembler_sanity_quarantine_and_empty_fail_closed(self) -> None:
        assembler = SnapshotAssembler()
        r60 = [0.002 * ((-1) ** i) for i in range(60)]

        # Valid bar remains PARTIALLY_VERIFIED and ASSEMBLED
        ok_out = assembler.assemble(
            asof_date="2026-12-18",
            raw_records=[_sample_record("GOOGL", 284.38)],
            sanity_checks_by_symbol={
                "GOOGL": {
                    "prev_close_split_adj": 283.50,
                    "curr_close_split_adj": 284.38,
                    "r_60_valid_history": r60,
                }
            },
            snapshot_id="snap-ok",
        )
        self.assertEqual(ok_out["status"], "ASSEMBLED")
        self.assertEqual(ok_out["quarantined_symbols"], [])
        self.assertEqual(ok_out["snapshot"]["records"][0]["quality_status"], "PARTIALLY_VERIFIED")

        # 4:1 split anomaly triggers quarantine and blocks require_price()
        q_out = assembler.assemble(
            asof_date="2026-12-18",
            raw_records=[_sample_record("NVDA", 25.00)],
            sanity_checks_by_symbol={
                "NVDA": {
                    "prev_close_split_adj": 100.0,
                    "curr_close_split_adj": 25.0,
                    "r_60_valid_history": r60,
                    "corporate_action_split_ratio": 4.0,
                }
            },
            snapshot_id="snap-q",
        )
        self.assertEqual(q_out["status"], "ASSEMBLED_WITH_QUARANTINE")
        self.assertEqual(q_out["quarantined_symbols"], ["NVDA"])
        self.assertEqual(q_out["snapshot"]["records"][0]["quality_status"], "QUARANTINED")

        snap_q = CanonicalSnapshot.from_payload(q_out["snapshot"])
        with self.assertRaises(ContractValidationError):
            snap_q.require_price("NVDA")

        with self.assertRaises(ContractValidationError):
            assembler.assemble(asof_date="2026-12-18", raw_records=[])

    def test_stage2_http_endpoints(self) -> None:
        code, prov = self._get("/api/data/providers")
        self.assertEqual(code, 200)
        self.assertFalse(prov["live_feeds_verified"])
        self.assertEqual(len(prov["providers"]), 6)
        names = {p["provider_name"] for p in prov["providers"]}
        self.assertTrue(
            {
                "SEC_EDGAR",
                "OHLCV_MARKET_FEED",
                "NEWS_EVENTS_FEED",
                "MACRO_CALENDAR_FEED",
                "ANALYST_ESTIMATES_FEED",
                "L1_NBBO_QUOTE_FEED",
            }.issubset(names)
        )

        # Sanity endpoint: valid & bad request
        r60 = [0.002 * ((-1) ** i) for i in range(60)]
        code_s, sanity_ok = self._post(
            "/api/data/sanity",
            {"prev_close_split_adj": 100.0, "curr_close_split_adj": 100.5, "r_60_valid_history": r60},
        )
        self.assertEqual(code_s, 200)
        self.assertFalse(sanity_ok["auto_order_sent"])

        code_bad, _ = self._post("/api/data/sanity", {"curr_close_split_adj": 100.5})
        self.assertEqual(code_bad, 400)

        # Assemble endpoint: valid, quarantine, empty -> 422, missing asof_date -> 400
        code_a, asm_ok = self._post(
            "/api/data/assemble",
            {
                "asof_date": "2026-12-18",
                "records": [_sample_record("GOOGL", 284.38)],
            },
        )
        self.assertEqual(code_a, 200)
        self.assertEqual(asm_ok["status"], "ASSEMBLED")

        code_empty, _ = self._post("/api/data/assemble", {"asof_date": "2026-12-18", "records": []})
        self.assertEqual(code_empty, 422)

        code_no_date, _ = self._post("/api/data/assemble", {"records": [_sample_record()]})
        self.assertEqual(code_no_date, 400)


if __name__ == "__main__":
    unittest.main()
