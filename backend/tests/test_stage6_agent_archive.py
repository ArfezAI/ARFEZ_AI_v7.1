"""Executable Stage 6 verification suite (manual dispatch, SHA-256 prompt proofs & DB report archive)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from backend.app.http_server import create_server


class TestStage6AgentArchive(unittest.TestCase):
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
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read().decode("utf-8"))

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

    def test_postgres_migration_matches_mod1_spec_review_enum(self) -> None:
        sql = (Path(__file__).resolve().parents[1] / "migrations" / "0001_arfez_v71_postgres_schema.sql").read_text(encoding="utf-8")
        self.assertIn("MOD_1_SPEC_REVIEW", sql)
        self.assertNotIn("MOD_1_AUDIT", sql)

    def test_manual_dispatch_archive_chain_and_sha_verification(self) -> None:
        # 1. Dispatch packet for A0 DISPATCH
        code, d0 = self._post(
            "/api/agents/dispatch",
            {
                "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
                "agent_id": "A0",
                "a0_phase": "DISPATCH",
                "date_utc": "20261221",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(d0["dispatch_mode"], "MANUAL_AGENT_DISPATCH")
        self.assertEqual(d0["auto_orchestration"], "DISABLED")
        self.assertEqual(d0["normative_authority"], "PROJECT_OWNER")
        self.assertEqual(d0["expected_output_filename"], "20261221_A0_DISPATCH_REPORT.md")
        self.assertEqual(len(d0["verified_prompt"]["prompt_sha256"]), 64)

        # 2. Archive A0 report
        a0_payload = {
            "report_id": "rep-s6-a0-001",
            "agent_id": "A0",
            "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
            "report_filename": "20261221_A0_DISPATCH_REPORT.md",
            "content_markdown": "# A0 Dispatch Report\nScope: GOOGL Class A check.",
        }
        code, ar0 = self._post("/api/agents/reports", a0_payload)
        self.assertEqual(code, 200)
        self.assertEqual(ar0["status"], "REPORT_ARCHIVED")
        self.assertTrue(ar0["prompt_sha256_verified"])

        # Duplicate report -> DUPLICATE_NOOP
        code, dup = self._post("/api/agents/reports", a0_payload)
        self.assertEqual(code, 200)
        self.assertEqual(dup["status"], "DUPLICATE_NOOP")

        # 3. Dispatch packet for A1 sees archived A0 report as same-day input
        code, d1 = self._post(
            "/api/agents/dispatch",
            {
                "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
                "agent_id": "A1",
                "date_utc": "20261221",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(d1["expected_output_filename"], "20261221_A1_REPORT.md")
        self.assertEqual(len(d1["archived_inputs_same_day"]), 1)
        self.assertEqual(d1["archived_inputs_same_day"][0]["report_filename"], "20261221_A0_DISPATCH_REPORT.md")

        # 4. Archive A1 report and verify list/filter/detail
        code, ar1 = self._post(
            "/api/agents/reports",
            {
                "report_id": "rep-s6-a1-001",
                "agent_id": "A1",
                "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
                "report_filename": "20261221_A1_REPORT.md",
                "content_markdown": "# A1 Technical Analysis\nRead A0 dispatch.",
            },
        )
        self.assertEqual(code, 200)
        self.assertEqual(ar1["status"], "REPORT_ARCHIVED")

        code, lst = self._get("/api/agents/reports?agent_id=A1&workflow_mode=MOD_2_INVESTMENT_ANALYSIS")
        self.assertEqual(code, 200)
        self.assertEqual(lst["storage_mode"], "APPEND_ONLY_DB_TABLE_NO_LOCALSTORAGE")
        self.assertEqual(lst["count"], 1)
        self.assertEqual(lst["reports"][0]["report_id"], "rep-s6-a1-001")

        code, detail = self._get("/api/agents/reports/rep-s6-a1-001")
        self.assertEqual(code, 200)
        self.assertIn("A1 Technical Analysis", detail["content_markdown"])

        code_404, _ = self._get("/api/agents/reports/does-not-exist")
        self.assertEqual(code_404, 404)

    def test_rejects_legacy_filenames_traversal_and_invalid_workflow(self) -> None:
        code_legacy, _ = self._post(
            "/api/agents/reports",
            {
                "agent_id": "A1",
                "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
                "report_filename": "2112026_GOOGLE_AI_1.md",
                "content_markdown": "legacy name",
            },
        )
        self.assertEqual(code_legacy, 400)

        code_trav, _ = self._post(
            "/api/agents/reports",
            {
                "agent_id": "A1",
                "workflow_mode": "MOD_2_INVESTMENT_ANALYSIS",
                "report_filename": "../20261221_A1_REPORT.md",
                "content_markdown": "traversal",
            },
        )
        self.assertEqual(code_trav, 400)

        code_wf, _ = self._post(
            "/api/agents/dispatch",
            {"workflow_mode": "MOD_1_AUDIT", "agent_id": "A2", "date_utc": "20261221"},
        )
        self.assertEqual(code_wf, 400)


if __name__ == "__main__":
    unittest.main()
