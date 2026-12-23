"""ARFEZ AI v7.1 — Stage 1 Application Services wrapping canonical arfez_repo/."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
ARFEZ_REPO_PATH = REPO_ROOT / "arfez_repo"
THRESHOLDS_PATH = ARFEZ_REPO_PATH / "config" / "thresholds.yaml"
PROMPTS_DIR = REPO_ROOT / "prompts"
MANIFEST_PATH = PROMPTS_DIR / "PROMPT_MANIFEST.json"

if str(ARFEZ_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(ARFEZ_REPO_PATH))

from arfez.core import config_loader, gates, pit_guard  # noqa: E402
from backend.app.contracts import (  # noqa: E402
    CanonicalSnapshot,
    ContractValidationError,
    DecisionSnapshot,
)
from backend.app.agent_archive_service import AgentReportArchiveService  # noqa: E402
from backend.app.buy_scanner import BuyScannerService  # noqa: E402
from backend.app.cycle_service import UnifiedCycleService  # noqa: E402
from backend.app.data_assembler import SnapshotAssembler  # noqa: E402
from backend.app.db.config import DatabaseUnavailableError  # noqa: E402
from backend.app.evaluation_service import EvaluationAndPaperService  # noqa: E402
from backend.app.portfolio_service import PortfolioLedgerService  # noqa: E402
from backend.app.providers import build_default_providers  # noqa: E402


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


class ArfezStage1Service:
    """Read-only Stage 1 facade over canonical arfez_repo core modules."""

    def __init__(
        self,
        *,
        env: str | None = None,
        database_url: str | None = None,
        sqlite_db_path: str | None = None,
        auto_migrate: bool = False,
    ) -> None:
        self._bundle = config_loader.load_thresholds(THRESHOLDS_PATH, enforce_locks=True)
        self._assembler = SnapshotAssembler()
        self._providers = build_default_providers()
        locks = config_loader.verify_immutable_security_locks(self._bundle.raw)
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        self._buy_scanner = BuyScannerService(self._bundle.raw)
        self._cycle_service = UnifiedCycleService(
            cfg=self._bundle.raw,
            config_hash=self._bundle.config_hash,
            active_locks=locks,
            prompt_manifest_version=str(manifest.get("manifest_version", "UNKNOWN")),
        )
        self._degraded_reason: str | None = None
        self._portfolio: PortfolioLedgerService | None = None
        self._evaluation: EvaluationAndPaperService | None = None
        self._agent_archive: AgentReportArchiveService | None = None
        try:
            self._portfolio = PortfolioLedgerService(
                self._bundle.raw,
                db_path=sqlite_db_path,
                env=env,
                database_url=database_url,
                auto_migrate=auto_migrate,
            )
            sqlite_conn = self._portfolio._store.conn if self._portfolio._store is not None else None
            self._evaluation = EvaluationAndPaperService(
                conn=sqlite_conn,
                lock=self._portfolio._lock,
                cfg=self._bundle.raw,
                db_adapter=self._portfolio.adapter,
            )
            self._agent_archive = AgentReportArchiveService(
                conn=sqlite_conn,
                lock=self._portfolio._lock,
                prompts_dir=PROMPTS_DIR,
                manifest_path=MANIFEST_PATH,
                db_adapter=self._portfolio.adapter,
            )
        except DatabaseUnavailableError as exc:
            # Strict fail-closed policy: NEVER fall back to SQLite ':memory:'.
            self._degraded_reason = str(exc)

    def is_degraded_halt(self) -> bool:
        return self._degraded_reason is not None or self._portfolio is None

    def close(self) -> None:
        if self._portfolio is not None:
            self._portfolio.close()

    def _require_portfolio(self) -> PortfolioLedgerService:
        if self._portfolio is None:
            raise DatabaseUnavailableError(self._degraded_reason or "DEGRADED_HALT: Database unavailable")
        return self._portfolio

    def _require_evaluation(self) -> EvaluationAndPaperService:
        if self._evaluation is None:
            raise DatabaseUnavailableError(self._degraded_reason or "DEGRADED_HALT: Evaluation service unavailable")
        return self._evaluation

    def _require_agent_archive(self) -> AgentReportArchiveService:
        if self._agent_archive is None:
            raise DatabaseUnavailableError(self._degraded_reason or "DEGRADED_HALT: Agent archive service unavailable")
        return self._agent_archive

    def get_health(self) -> Dict[str, Any]:
        locks = config_loader.verify_immutable_security_locks(self._bundle.raw)
        locks_ok = all(
            locks.get(k) == v
            for k, v in {
                "LIVE_EXECUTION_ALLOWED": False,
                "AUTO_EXECUTE_DEFAULT": False,
                "PHASE_1_CORE_ONLY": True,
                "ENABLE_PYRAMIDING": False,
                "ENABLE_ASYMMETRIC_TPSL": False,
                "ENABLE_CAPITAL_ROTATION": False,
                "ENABLE_S_VOLUME_INST": False,
                "ENABLE_S_VALUATION": False,
            }.items()
        )
        if self.is_degraded_halt():
            return {
                "status": "DEGRADED_HALT",
                "stage": "TASK_1_POSTGRES_PERSISTENCE",
                "canonical_python_root": "arfez_repo/",
                "config_hash": self._bundle.config_hash,
                "locks_verified": locks_ok,
                "live_execution_allowed": False,
                "auto_execute_default": False,
                "database_mode": "POSTGRES_REQUIRED_UNAVAILABLE",
                "database_status": "UNAVAILABLE",
                "fallback_to_memory_used": False,
                "detail": self._degraded_reason,
            }
        portfolio = self._require_portfolio()
        db_ok = portfolio.adapter.ping()
        return {
            "status": "OK" if db_ok else "DEGRADED_HALT",
            "stage": "TASK_1_POSTGRES_PERSISTENCE",
            "canonical_python_root": "arfez_repo/",
            "config_hash": self._bundle.config_hash,
            "locks_verified": locks_ok,
            "live_execution_allowed": False,
            "auto_execute_default": False,
            "database_mode": portfolio.db_config.database_mode_label,
            "database_status": "OK" if db_ok else "UNAVAILABLE",
            "database_target": portfolio.db_config.redacted_target,
            "fallback_to_memory_used": False,
        }

    def get_locks_and_config(self) -> Dict[str, Any]:
        locks = config_loader.verify_immutable_security_locks(self._bundle.raw)
        return {
            "source_path": str(THRESHOLDS_PATH.relative_to(REPO_ROOT)),
            "config_hash": self._bundle.config_hash,
            "immutable_security_locks": locks,
            "null_policy": "null == OWNER_APPROVAL_PENDING == LOCKED",
            "live_execution_allowed": False,
        }

    def get_rotation_status(self) -> Dict[str, Any]:
        locks = config_loader.verify_immutable_security_locks(self._bundle.raw)
        enabled = bool(locks.get("ENABLE_CAPITAL_ROTATION", False))
        return {
            "module": "arfez.core.rotation_engine",
            "enable_capital_rotation": enabled,
            "status": "LOCKED" if not enabled else "ENABLED",
            "note": "Phase-1 core lock keeps capital rotation disabled unless PROJECT_OWNER approves.",
        }

    def get_paper_gate_status(self, kill_switch_state: str = "NORMAL") -> Dict[str, Any]:
        gate = gates.PaperTradingGate()
        can_unlock, reason = gate.can_unlock_live(kill_switch_state=kill_switch_state)
        return {
            "module": "arfez.core.gates.PaperTradingGate",
            "kill_switch_state": kill_switch_state,
            "can_unlock_live": can_unlock,
            "reason": reason,
            "live_execution_lock": False,
            "signals_recorded": len(getattr(gate, "signals", [])),
        }

    def get_prompt_manifest_verification(self) -> Dict[str, Any]:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        checks: List[Dict[str, Any]] = []
        all_match = True
        for item in manifest.get("prompts", []):
            fn = item["new_prompt_file"]
            path = PROMPTS_DIR / fn
            exists = path.exists()
            actual_sha = _sha256_file(path) if exists else None
            expected_sha = item.get("new_prompt_sha256")
            matched = bool(exists and actual_sha == expected_sha)
            if not matched:
                all_match = False
            checks.append(
                {
                    "agent_id": item["agent_id"],
                    "prompt_file": fn,
                    "exists": exists,
                    "expected_sha256": expected_sha,
                    "actual_sha256": actual_sha,
                    "sha256_match": matched,
                }
            )
        return {
            "manifest_version": manifest.get("manifest_version"),
            "dispatch_mode": manifest.get("dispatch_mode"),
            "auto_orchestration": manifest.get("auto_orchestration"),
            "workflows": manifest.get("workflows"),
            "a0_report_standard": manifest.get("a0_report_standard"),
            "all_prompt_hashes_verified": all_match,
            "checks": checks,
        }

    def get_governance_agents(self) -> Dict[str, Any]:
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        return {
            "dispatch_mode": manifest.get("dispatch_mode", "MANUAL_AGENT_DISPATCH"),
            "auto_orchestration": manifest.get("auto_orchestration", "DISABLED"),
            "normative_authority": manifest.get("normative_authority", "PROJECT_OWNER"),
            "workflows": manifest.get("workflows", {}),
            "agents": [
                {
                    "agent_id": p["agent_id"],
                    "prompt_file": f"prompts/{p['new_prompt_file']}",
                    "fixed_output_report": p["fixed_output_report"],
                    "role_in_mod2": p.get("role_in_mod2", "CORE_CHAIN"),
                    "next_agent": p.get("next_agent"),
                }
                for p in manifest.get("prompts", [])
            ],
        }

    def validate_canonical_snapshot(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        snapshot = CanonicalSnapshot.from_payload(payload)
        return {
            "status": "VALID",
            "snapshot": snapshot.to_dict(),
        }

    def save_canonical_snapshot(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        snap_payload = payload.get("snapshot", payload)
        if not isinstance(snap_payload, dict):
            raise ValueError("snapshot payload must be a JSON object")
        snapshot = CanonicalSnapshot.from_payload(snap_payload)
        return self._require_portfolio().save_canonical_snapshot(snapshot.to_dict())

    def run_pit_check(self, packet: Dict[str, Any], stale_threshold_hours: float = 24.0) -> Dict[str, Any]:
        result = pit_guard.validate_central_data_packet(
            packet,
            stale_threshold_hours=stale_threshold_hours,
            require_timezone=True,
        )
        return {
            "module": "arfez.core.pit_guard.validate_central_data_packet",
            "is_valid": getattr(result, "is_valid", False),
            "status": getattr(result, "status", "UNKNOWN"),
            "reasons": list(getattr(result, "reasons", [])),
            "stale_threshold_hours": stale_threshold_hours,
            "open_note": "Weekend (Sunday) 24h stale rule remains OWNER_DECISION_REQUIRED per spec.",
        }

    def get_data_providers_status(self) -> Dict[str, Any]:
        return {
            "providers": [p.readiness_dict() for p in self._providers],
            "live_feeds_verified": False,
        }

    def evaluate_bar_sanity(self, bar_input: Dict[str, Any]) -> Dict[str, Any]:
        if not isinstance(bar_input, dict):
            raise ValueError("bar_input must be a JSON object")
        return self._assembler.evaluate_bar_sanity(bar_input)

    def assemble_canonical_snapshot(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        asof_date = str(payload.get("asof_date") or "").strip()
        if not asof_date:
            raise ValueError("asof_date is required")
        raw_records = payload.get("records", [])
        if not isinstance(raw_records, list):
            raise ValueError("records must be a list")
        sanity_map = payload.get("sanity_checks_by_symbol")
        if sanity_map is not None and not isinstance(sanity_map, dict):
            raise ValueError("sanity_checks_by_symbol must be an object")
        snapshot_id = payload.get("snapshot_id")
        return self._assembler.assemble(
            asof_date=asof_date,
            raw_records=raw_records,
            sanity_checks_by_symbol=sanity_map,
            snapshot_id=str(snapshot_id) if snapshot_id else None,
        )

    def run_buy_scan(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        snap_payload = payload.get("snapshot")
        if not isinstance(snap_payload, dict):
            raise ValueError("snapshot object is required")
        snapshot = CanonicalSnapshot.from_payload(snap_payload)
        candidates = payload.get("candidates_by_symbol")
        if not isinstance(candidates, dict):
            raise ValueError("candidates_by_symbol object is required")
        ks = str(payload.get("kill_switch_state", "NORMAL"))
        equity = payload.get("equity_usd")
        return self._buy_scanner.scan_snapshot(
            snapshot=snapshot,
            candidates_by_symbol=candidates,
            kill_switch_state=ks,
            equity_usd=float(equity) if equity is not None else None,
        )

    def run_unified_cycle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        snap_payload = payload.get("snapshot")
        if not isinstance(snap_payload, dict):
            raise ValueError("snapshot object is required")
        snapshot = CanonicalSnapshot.from_payload(snap_payload)
        equity = payload.get("equity_usd")
        result = self._cycle_service.run_cycle(
            snapshot=snapshot,
            candidates_by_symbol=payload.get("candidates_by_symbol"),
            positions_by_symbol=payload.get("positions_by_symbol"),
            market_data_by_symbol=payload.get("market_data_by_symbol"),
            cooldown_symbols=payload.get("cooldown_symbols"),
            kill_switch_state=str(payload.get("kill_switch_state", "NORMAL")),
            equity_usd=float(equity) if equity is not None else None,
            var_es_payload=payload.get("var_es") if isinstance(payload.get("var_es"), dict) else None,
            kill_switch_payload=payload.get("kill_switch") if isinstance(payload.get("kill_switch"), dict) else None,
        )
        if bool(payload.get("persist_decisions", False)):
            portfolio = self._require_portfolio()
            snap_res = portfolio.save_canonical_snapshot(snapshot.to_dict())
            decision_ids: List[str] = []
            for env in result.get("decision_envelopes", []):
                dec_res = portfolio.record_decision_snapshot(env)
                decision_ids.append(str(dec_res["decision_id"]))
            result["persisted"] = {
                "snapshot": snap_res,
                "decision_ids": decision_ids,
            }
        return result

    def get_portfolio(self) -> Dict[str, Any]:
        return self._require_portfolio().get_portfolio_summary()

    def get_portfolio_reconciliation(self) -> Dict[str, Any]:
        return self._require_portfolio().get_reconciliation_snapshot()

    def open_position_manual(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().open_position_manual(payload)

    def record_forecast(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().record_forecast(payload)

    def register_order_intent(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().register_order_intent(payload)

    def apply_fill_event(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().apply_fill(payload)

    def evaluate_var_es(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().evaluate_var_es(payload)

    def evaluate_kill_switch(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_portfolio().evaluate_kill_switch(payload)

    def evaluate_forecasts_vs_realized(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        pairs = payload.get("pairs", [])
        if not isinstance(pairs, list):
            raise ValueError("pairs must be a list")
        return self._require_evaluation().evaluate_forecasts_vs_realized(pairs)

    def run_walk_forward_check(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        obs = payload.get("observations", [])
        if not isinstance(obs, list):
            raise ValueError("observations must be a list")
        is_w = int(payload.get("is_window", 189))
        oos_w = int(payload.get("oos_window", 63))
        horizon = int(payload.get("label_horizon_bars", 1))
        embargo_raw = payload.get("embargo_bars")
        embargo = int(embargo_raw) if embargo_raw is not None else None
        n_trials_raw = payload.get("n_trials")
        n_trials = int(n_trials_raw) if n_trials_raw is not None else None
        trial_p_vals = payload.get("trial_p_values")
        obs_trial_idx = int(payload.get("observed_trial_index", 0))
        u_status = str(payload.get("universe_status", "LIMITED_DATA"))
        surv_ev = payload.get("survivorship_evidence")
        strict_pit = bool(payload.get("strict_pit", False))
        return self._require_evaluation().run_walk_forward(
            obs,
            is_window=is_w,
            oos_window=oos_w,
            label_horizon_bars=horizon,
            embargo_bars=embargo,
            n_trials=n_trials,
            trial_p_values=trial_p_vals,
            observed_trial_index=obs_trial_idx,
            universe_status=u_status,
            survivorship_evidence=surv_ev,
            strict_pit=strict_pit,
        )

    def record_paper_signal(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_evaluation().record_paper_signal(payload)

    def get_paper_gate_evaluation(self, kill_switch_state: str = "NORMAL") -> Dict[str, Any]:
        return self._require_evaluation().get_paper_gate_evaluation(kill_switch_state=kill_switch_state)

    def build_agent_dispatch_packet(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_agent_archive().build_dispatch_packet(payload)

    def archive_agent_report(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return self._require_agent_archive().archive_report(payload)

    def list_agent_reports(self, agent_id: str | None = None, workflow_mode: str | None = None) -> Dict[str, Any]:
        return self._require_agent_archive().list_reports(agent_id=agent_id, workflow_mode=workflow_mode)

    def get_agent_report(self, report_id: str) -> Dict[str, Any] | None:
        return self._require_agent_archive().get_report(report_id)

    def build_reproducible_decision_envelope(
        self,
        decision_id: str,
        snapshot: CanonicalSnapshot,
        gate_results: Dict[str, Any],
        decision: str,
        model_version: str = "NONE_DETERMINISTIC_RULE_ENGINE",
        engine_version: str = "STAGE_1_LOCAL",
    ) -> DecisionSnapshot:
        locks = config_loader.verify_immutable_security_locks(self._bundle.raw)
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        return DecisionSnapshot(
            decision_id=decision_id,
            snapshot_id=snapshot.snapshot_id,
            data_snapshot_sha256=snapshot.data_snapshot_sha256,
            config_hash=self._bundle.config_hash,
            engine_version=engine_version,
            prompt_manifest_version=str(manifest.get("manifest_version", "UNKNOWN")),
            model_version=model_version,
            active_locks=locks,
            gate_results=gate_results,
            decision=decision,
        )

    def get_ops_halt_status(self) -> Dict[str, Any]:
        """Return safe read-only global HALT state and hash-chain audit integrity summary."""
        from backend.app.ops.watchdog import get_ops_halt_state, verify_ops_halt_audit_chain

        adapter = self._require_portfolio().adapter
        state = get_ops_halt_state(adapter)
        chain = verify_ops_halt_audit_chain(adapter)
        return {
            "gate_id": state.get("gate_id"),
            "halted": bool(state.get("halted")),
            "status": state.get("status"),
            "reason": state.get("reason"),
            "source": state.get("source"),
            "halted_at_utc": state.get("halted_at_utc"),
            "cleared_by": state.get("cleared_by"),
            "cleared_at_utc": state.get("cleared_at_utc"),
            "updated_at_utc": state.get("updated_at_utc"),
            "audit_chain": {
                "ok": bool(chain.get("ok")),
                "event_count": int(chain.get("event_count", 0)),
                "broken_event_id": chain.get("broken_event_id"),
                "reason": chain.get("reason"),
            },
            "live_execution_allowed": False,
        }

    def clear_ops_halt_with_auth(
        self,
        payload: Dict[str, Any],
        *,
        authorization_header: str | None,
        security_config: Any,
    ) -> Dict[str, Any]:
        """Clear persistent DEGRADED_HALT strictly via server-verified ARFEZ_ADMIN_TOKEN OpsAuthContext.

        Never trusts client-supplied role/approval/signature fields and never echoes tokens or HMACs.
        """
        from backend.app.ops.watchdog import clear_ops_halt, issue_halt_clear_auth_context

        if not isinstance(payload, dict):
            raise ValueError("JSON body must be an object")

        forbidden_client_keys = {
            "actor_role",
            "role",
            "approved_by",
            "is_admin",
            "admin",
            "auth_context",
            "verification_hmac",
            "cleared_by",
            "admin_token",
            "token",
            "authorization",
        }
        present_forbidden = sorted(k for k in payload.keys() if str(k).strip().lower() in forbidden_client_keys)
        if present_forbidden:
            raise ValueError(
                f"SPOOFED_AUTH_FIELDS_REJECTED: Client may not supply {present_forbidden}; "
                "authorization is derived strictly from server-verified Bearer token."
            )

        if payload.get("manual_approval_confirmed") is not True:
            raise PermissionError("HALT_CLEAR_DENIED: manual_approval_confirmed must be boolean true")

        actor_id = str(payload.get("actor_id") or "").strip()
        approval_ticket_id = str(payload.get("approval_ticket_id") or "").strip()
        approval_reason = str(payload.get("approval_reason") or "").strip()
        if not actor_id or not approval_ticket_id or not approval_reason:
            raise ValueError("actor_id, approval_ticket_id, and approval_reason are required")

        auth_ctx = issue_halt_clear_auth_context(
            authorization_header=authorization_header,
            actor_id=actor_id,
            approval_ticket_id=approval_ticket_id,
            security_config=security_config,
        )
        adapter = self._require_portfolio().adapter
        result = clear_ops_halt(
            adapter,
            auth_context=auth_ctx,
            approval_reason=approval_reason,
            manual_approval_confirmed=True,
            security_config=security_config,
        )
        # Return minimal non-sensitive audit receipt (no tokens, headers, or verification_hmac).
        return {
            "gate_id": result["gate_id"],
            "halted": result["halted"],
            "status": result["status"],
            "cleared_by": result["cleared_by"],
            "role": result["role"],
            "approval_ticket_id": result["approval_ticket_id"],
            "reason": result["reason"],
            "event_id": result["event_id"],
            "record_hash": result["record_hash"],
            "live_execution_allowed": False,
        }
