"""Executable Stage 1 verification suite (pure Python 3.11 unittest + live HTTP)."""
from __future__ import annotations

import json
import threading
import unittest
import urllib.error
import urllib.request

from backend.app.contracts import (
    CanonicalSnapshot,
    ContractValidationError,
    PriceBasis,
)
from backend.app.http_server import create_server
from backend.app.services import ArfezStage1Service


def _sample_snapshot_payload(available_at: str = "2026-12-18T21:05:00Z", published_at: str = "2026-12-18T21:00:00Z"):
    return {
        "snapshot_id": "snap-test-001",
        "asof_date": "2026-12-18",
        "records": [
            {
                "symbol": "GOOGL",
                "currency": "USD",
                "instrument_class": "CLASS_A",
                "price_basis": "LAST_CLOSE",
                "value": 284.38,
                "asof_date": "2026-12-18",
                "published_at": published_at,
                "available_at": available_at,
                "revision_no": 1,
                "source": "TEST_FIXTURE",
                "data_type": "DIRECT",
                "quality_status": "VERIFIED",
            }
        ],
    }


class TestStage1ContractsAndServices(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.service = ArfezStage1Service()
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

    def test_health_and_eight_immutable_locks(self) -> None:
        status, data = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(data["locks_verified"])
        self.assertFalse(data["live_execution_allowed"])
        self.assertFalse(data["auto_execute_default"])

        status, locks_res = self._get("/api/config/locks")
        self.assertEqual(status, 200)
        locks = locks_res["immutable_security_locks"]
        self.assertFalse(locks["LIVE_EXECUTION_ALLOWED"])
        self.assertFalse(locks["AUTO_EXECUTE_DEFAULT"])
        self.assertTrue(locks["PHASE_1_CORE_ONLY"])
        self.assertFalse(locks["ENABLE_PYRAMIDING"])
        self.assertFalse(locks["ENABLE_ASYMMETRIC_TPSL"])
        self.assertFalse(locks["ENABLE_CAPITAL_ROTATION"])
        self.assertFalse(locks["ENABLE_S_VOLUME_INST"])
        self.assertFalse(locks["ENABLE_S_VALUATION"])

    def test_rotation_locked_and_paper_gate_closed(self) -> None:
        status, rot = self._get("/api/rotation/status")
        self.assertEqual(status, 200)
        self.assertEqual(rot["status"], "LOCKED")
        self.assertFalse(rot["enable_capital_rotation"])

        status, gate = self._get("/api/gates/paper-status")
        self.assertEqual(status, 200)
        self.assertFalse(gate["can_unlock_live"])

    def test_prompt_manifest_sha256_all_verified(self) -> None:
        status, res = self._get("/api/governance/manifest")
        self.assertEqual(status, 200)
        self.assertEqual(res["manifest_version"], "v7.1-SYNC-2026-12-21-P0")
        self.assertTrue(res["all_prompt_hashes_verified"])
        self.assertEqual(len(res["checks"]), 8)

    def test_governance_agents_mod1_mod2(self) -> None:
        status, res = self._get("/api/governance/agents")
        self.assertEqual(status, 200)
        self.assertEqual(res["dispatch_mode"], "MANUAL_AGENT_DISPATCH")
        self.assertEqual(res["auto_orchestration"], "DISABLED")
        core_seq = res["workflows"]["MOD_2_INVESTMENT_ANALYSIS"]["core_sequence"]
        self.assertEqual(core_seq, ["A0_DISPATCH", "A1", "A2", "A3", "A4", "A5", "A0_FINAL_REVIEW"])

    def test_canonical_snapshot_single_price_and_hash_determinism(self) -> None:
        s1 = CanonicalSnapshot.from_payload(_sample_snapshot_payload())
        s2 = CanonicalSnapshot.from_payload(_sample_snapshot_payload())
        self.assertEqual(s1.data_snapshot_sha256, s2.data_snapshot_sha256)
        self.assertEqual(s1.require_price("GOOGL", PriceBasis.LAST_CLOSE), 284.38)

        # Reproducibility envelope links snapshot hash + config hash + locks
        env = self.service.build_reproducible_decision_envelope(
            decision_id="dec-001",
            snapshot=s1,
            gate_results={"pit": "PASS"},
            decision="NO_BUY_STAGE1_DRY_RUN",
        )
        self.assertEqual(env.data_snapshot_sha256, s1.data_snapshot_sha256)
        self.assertFalse(env.active_locks["LIVE_EXECUTION_ALLOWED"])

    def test_canonical_snapshot_rejects_pit_violation_and_duplicates(self) -> None:
        bad_pit = _sample_snapshot_payload(
            published_at="2026-12-18T21:10:00Z",
            available_at="2026-12-18T21:00:00Z",
        )
        code, body = self._post("/api/data/canonical/validate", bad_pit)
        self.assertEqual(code, 422)
        self.assertEqual(body["error"], "CONTRACT_VALIDATION_ERROR")

        dup = _sample_snapshot_payload()
        dup["records"].append(dict(dup["records"][0]))
        with self.assertRaises(ContractValidationError):
            CanonicalSnapshot.from_payload(dup)

    def test_canonical_snapshot_quarantined_fails_closed(self) -> None:
        p = _sample_snapshot_payload()
        p["records"][0]["quality_status"] = "QUARANTINED"
        snap = CanonicalSnapshot.from_payload(p)
        with self.assertRaises(ContractValidationError):
            snap.require_price("GOOGL")

    def test_pit_check_endpoint_returns_structured_response(self) -> None:
        code, body = self._post("/api/data/pit-check", {"packet": {}, "stale_threshold_hours": 24.0})
        self.assertEqual(code, 200)
        self.assertIn("is_valid", body)
        self.assertFalse(body["is_valid"])

    def test_valid_canonical_validate_endpoint(self) -> None:
        code, body = self._post("/api/data/canonical/validate", _sample_snapshot_payload())
        self.assertEqual(code, 200)
        self.assertEqual(body["status"], "VALID")
        self.assertEqual(body["snapshot"]["record_count"], 1)


if __name__ == "__main__":
    unittest.main()
