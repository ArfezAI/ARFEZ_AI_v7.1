"""ARFEZ AI v7.1 — Stage 6 Manual Agent Dispatch & Report Archive Service.

Enforces:
  - MANUAL_AGENT_DISPATCH (auto_orchestration: DISABLED, authority: PROJECT_OWNER)
  - Live SHA-256 verification against prompts/PROMPT_MANIFEST.json
  - Canonical YYYYMMDD_AGENT_ID_REPORT.md naming (rejects legacy 2112026_ / traversal)
  - Append-only SQLite persistence (no localStorage dependency; matches PG migration)
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

ALLOWED_WORKFLOWS = ("MOD_1_SPEC_REVIEW", "MOD_2_INVESTMENT_ANALYSIS")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class AgentReportArchiveService:
    """SHA-verified archive & manual dispatch packet builder for A0–A5, A_GITHUB, GITHUB_2."""

    def __init__(
        self,
        conn: sqlite3.Connection | None,
        lock: threading.RLock,
        prompts_dir: Path,
        manifest_path: Path,
        *,
        db_adapter: Any = None,
    ) -> None:
        self._conn = conn
        self._lock = lock
        self._adapter = db_adapter
        self._backend = getattr(db_adapter, "backend", "sqlite")
        self._prompts_dir = prompts_dir
        self._manifest_path = manifest_path
        self._init_schema()

    def _init_schema(self) -> None:
        if self._backend == "postgres":
            # Managed via backend/migrations/0001_arfez_v71_postgres_schema.sql
            return
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_reports (
                    report_id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    workflow_mode TEXT NOT NULL,
                    report_filename TEXT NOT NULL,
                    prompt_manifest_version TEXT NOT NULL,
                    prompt_sha256 TEXT NOT NULL,
                    content_sha256 TEXT NOT NULL,
                    content_markdown TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._conn.commit()

    def _load_manifest(self) -> Dict[str, Any]:
        return json.loads(self._manifest_path.read_text(encoding="utf-8"))

    def _verify_agent_prompt(self, manifest: Dict[str, Any], agent_id: str) -> Dict[str, Any]:
        entry = next((p for p in manifest.get("prompts", []) if p.get("agent_id") == agent_id), None)
        if entry is None:
            raise ValueError(f"Unknown agent_id: {agent_id}")
        prompt_file = str(entry["new_prompt_file"])
        prompt_path = self._prompts_dir / prompt_file
        if not prompt_path.exists():
            raise ValueError(f"PROMPT_FILE_MISSING: {prompt_file}")
        actual_sha = _sha256_bytes(prompt_path.read_bytes())
        expected_sha = str(entry["new_prompt_sha256"])
        if actual_sha != expected_sha:
            raise ValueError(f"PROMPT_HASH_MISMATCH for {agent_id}: expected {expected_sha}, got {actual_sha}")
        return {
            "agent_id": agent_id,
            "prompt_file": f"prompts/{prompt_file}",
            "prompt_sha256": actual_sha,
            "next_agent": entry.get("next_agent"),
            "role_in_mod2": entry.get("role_in_mod2", "CORE_CHAIN"),
        }

    @staticmethod
    def _validate_filename(agent_id: str, filename: str) -> None:
        if not filename or "/" in filename or "\\" in filename or ".." in filename:
            raise ValueError("Invalid report_filename (path traversal prohibited)")
        if agent_id == "A0":
            pattern = r"^\d{8}_A0_(DISPATCH|FINAL)_REPORT(_S\d{2})?(_R\d{2})?\.md$"
        else:
            pattern = rf"^\d{{8}}_{re.escape(agent_id)}_REPORT(_S\d{{2}})?(_R\d{{2}})?\.md$"
        if not re.match(pattern, filename):
            raise ValueError(
                f"report_filename '{filename}' violates canonical standard for {agent_id} (expected YYYYMMDD_{agent_id}_...REPORT.md)"
            )

    def build_dispatch_packet(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        workflow_mode = str(payload.get("workflow_mode", "MOD_2_INVESTMENT_ANALYSIS")).strip().upper()
        if workflow_mode not in ALLOWED_WORKFLOWS:
            raise ValueError(f"Invalid workflow_mode: {workflow_mode}")

        agent_id = str(payload.get("agent_id", "")).strip().upper()
        manifest = self._load_manifest()
        prompt_info = self._verify_agent_prompt(manifest, agent_id)

        raw_date = str(payload.get("date_utc") or datetime.now(timezone.utc).strftime("%Y%m%d")).strip()
        if not re.match(r"^\d{8}$", raw_date):
            raise ValueError("date_utc must be YYYYMMDD (8 digits UTC)")

        a0_phase = str(payload.get("a0_phase", "DISPATCH")).strip().upper()
        session_no = payload.get("session_no")
        revision_no = payload.get("revision_no")
        suffix = ""
        if session_no is not None:
            suffix += f"_S{int(session_no):02d}"
        if revision_no is not None:
            suffix += f"_R{int(revision_no):02d}"

        if agent_id == "A0":
            if a0_phase not in ("DISPATCH", "FINAL"):
                raise ValueError("a0_phase must be DISPATCH or FINAL")
            expected_filename = f"{raw_date}_A0_{a0_phase}_REPORT{suffix}.md"
        else:
            expected_filename = f"{raw_date}_{agent_id}_REPORT{suffix}.md"

        # List already-archived reports matching this date for explicit read-proof chaining
        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(
                        "SELECT report_id, agent_id, report_filename, content_sha256, created_at "
                        "FROM agent_reports WHERE report_filename LIKE %s ORDER BY created_at ASC",
                        (f"{raw_date}_%",),
                    )
                    rows = cur.fetchall()
        else:
            with self._lock:
                rows = self._conn.execute(
                    "SELECT report_id, agent_id, report_filename, content_sha256, created_at "
                    "FROM agent_reports WHERE report_filename LIKE ? ORDER BY created_at ASC",
                    (f"{raw_date}_%",),
                ).fetchall()
        archived_same_day = [
            {
                "report_id": r[0],
                "agent_id": r[1],
                "report_filename": r[2],
                "content_sha256": r[3],
                "created_at": r[4].isoformat() if hasattr(r[4], "isoformat") else r[4],
            }
            for r in rows
        ]

        return {
            "dispatch_mode": manifest.get("dispatch_mode", "MANUAL_AGENT_DISPATCH"),
            "auto_orchestration": manifest.get("auto_orchestration", "DISABLED"),
            "normative_authority": manifest.get("normative_authority", "PROJECT_OWNER"),
            "manifest_version": manifest.get("manifest_version"),
            "workflow_mode": workflow_mode,
            "agent_id": agent_id,
            "verified_prompt": prompt_info,
            "expected_output_filename": expected_filename,
            "canonical_spec": manifest.get("canonical_spec", "ARFEZ_AI_v7.1.md"),
            "archived_inputs_same_day": archived_same_day,
            "immutable_locks": manifest.get("immutable_locks", {}),
        }

    def archive_report(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        agent_id = str(payload["agent_id"]).strip().upper()
        workflow_mode = str(payload["workflow_mode"]).strip().upper()
        if workflow_mode not in ALLOWED_WORKFLOWS:
            raise ValueError(f"Invalid workflow_mode: {workflow_mode}")

        filename = str(payload["report_filename"]).strip()
        self._validate_filename(agent_id, filename)

        content_md = str(payload.get("content_markdown") or "")
        if not content_md.strip():
            raise ValueError("content_markdown must not be empty")

        manifest = self._load_manifest()
        prompt_info = self._verify_agent_prompt(manifest, agent_id)
        content_sha = _sha256_bytes(content_md.encode("utf-8"))
        manifest_ver = str(manifest.get("manifest_version", "UNKNOWN"))
        report_id = str(payload.get("report_id") or f"rep-{uuid.uuid4().hex[:12]}")
        now_iso = datetime.now(timezone.utc).isoformat()

        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(
                        "SELECT report_id FROM agent_reports "
                        "WHERE report_id = %s OR (agent_id = %s AND report_filename = %s AND content_sha256 = %s)",
                        (report_id, agent_id, filename, content_sha),
                    )
                    dup = cur.fetchone()
                    if dup is not None:
                        return {
                            "status": "DUPLICATE_NOOP",
                            "report_id": dup[0],
                            "content_sha256": content_sha,
                            "prompt_sha256_verified": True,
                        }
                    cur.execute(
                        """
                        INSERT INTO agent_reports (
                            report_id, agent_id, workflow_mode, report_filename,
                            prompt_manifest_version, prompt_sha256, content_sha256,
                            content_markdown, created_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            report_id,
                            agent_id,
                            workflow_mode,
                            filename,
                            manifest_ver,
                            prompt_info["prompt_sha256"],
                            content_sha,
                            content_md,
                            now_iso,
                        ),
                    )
        else:
            with self._lock:
                dup = self._conn.execute(
                    "SELECT report_id FROM agent_reports WHERE report_id = ? OR (agent_id = ? AND report_filename = ? AND content_sha256 = ?)",
                    (report_id, agent_id, filename, content_sha),
                ).fetchone()
                if dup is not None:
                    return {
                        "status": "DUPLICATE_NOOP",
                        "report_id": dup[0],
                        "content_sha256": content_sha,
                        "prompt_sha256_verified": True,
                    }
                self._conn.execute(
                    """
                    INSERT INTO agent_reports (
                        report_id, agent_id, workflow_mode, report_filename,
                        prompt_manifest_version, prompt_sha256, content_sha256,
                        content_markdown, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        report_id,
                        agent_id,
                        workflow_mode,
                        filename,
                        manifest_ver,
                        prompt_info["prompt_sha256"],
                        content_sha,
                        content_md,
                        now_iso,
                    ),
                )
                self._conn.commit()

        return {
            "status": "REPORT_ARCHIVED",
            "report_id": report_id,
            "agent_id": agent_id,
            "workflow_mode": workflow_mode,
            "report_filename": filename,
            "prompt_manifest_version": manifest_ver,
            "prompt_sha256": prompt_info["prompt_sha256"],
            "prompt_sha256_verified": True,
            "content_sha256": content_sha,
            "created_at": now_iso,
        }

    def list_reports(
        self,
        agent_id: Optional[str] = None,
        workflow_mode: Optional[str] = None,
    ) -> Dict[str, Any]:
        ph = "%s" if self._backend == "postgres" else "?"
        clauses: List[str] = []
        params: List[Any] = []
        if agent_id:
            clauses.append(f"agent_id = {ph}")
            params.append(agent_id.strip().upper())
        if workflow_mode:
            clauses.append(f"workflow_mode = {ph}")
            params.append(workflow_mode.strip().upper())
        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = (
            "SELECT report_id, agent_id, workflow_mode, report_filename, "
            "prompt_manifest_version, prompt_sha256, content_sha256, created_at "
            f"FROM agent_reports {where} ORDER BY created_at DESC"
        )
        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(sql, tuple(params))
                    rows = cur.fetchall()
        else:
            with self._lock:
                rows = self._conn.execute(sql, tuple(params)).fetchall()
        reports = [
            {
                "report_id": r[0],
                "agent_id": r[1],
                "workflow_mode": r[2],
                "report_filename": r[3],
                "prompt_manifest_version": r[4],
                "prompt_sha256": r[5],
                "content_sha256": r[6],
                "created_at": r[7].isoformat() if hasattr(r[7], "isoformat") else r[7],
            }
            for r in rows
        ]
        return {
            "storage_mode": "APPEND_ONLY_DB_TABLE_NO_LOCALSTORAGE",
            "dispatch_mode": "MANUAL_AGENT_DISPATCH",
            "auto_orchestration": "DISABLED",
            "count": len(reports),
            "reports": reports,
        }

    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT report_id, agent_id, workflow_mode, report_filename,
                               prompt_manifest_version, prompt_sha256, content_sha256,
                               content_markdown, created_at
                        FROM agent_reports WHERE report_id = %s
                        """,
                        (report_id,),
                    )
                    row = cur.fetchone()
        else:
            with self._lock:
                row = self._conn.execute(
                    """
                    SELECT report_id, agent_id, workflow_mode, report_filename,
                           prompt_manifest_version, prompt_sha256, content_sha256,
                           content_markdown, created_at
                    FROM agent_reports WHERE report_id = ?
                    """,
                    (report_id,),
                ).fetchone()
        if row is None:
            return None
        return {
            "report_id": row[0],
            "agent_id": row[1],
            "workflow_mode": row[2],
            "report_filename": row[3],
            "prompt_manifest_version": row[4],
            "prompt_sha256": row[5],
            "content_sha256": row[6],
            "content_markdown": row[7],
            "created_at": row[8].isoformat() if hasattr(row[8], "isoformat") else row[8],
        }
