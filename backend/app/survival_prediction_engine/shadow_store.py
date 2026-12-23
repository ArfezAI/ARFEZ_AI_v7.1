"""ARFEZ AI v7.1 — Isolated Shadow-Only Persistence Store (Stage 3 Research Prototype).

STRICT ISOLATION:
  - Uses its OWN standalone SQLite research DB path (never touches production DB).
  - Explicitly ALLOWLISTS ONLY survival_eval_runs, survival_forecasts_shadow, survival_tie_sensitivity_runs.
  - Explicitly REJECTS any attempted write to forecasts, positions, order_intents, fill_ledger,
    cash_ledger, decision_snapshots, audit_trail, ops_halt_state, ops_halt_audit, paper_gate_signals.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any, Dict, Sequence

from backend.app.survival_prediction_engine.contracts import (
    ALLOWED_SHADOW_TABLES,
    FORBIDDEN_WRITE_TABLES,
    HorizonForecast,
    assert_no_decision_output,
)


class SurvivalShadowStore:
    """Standalone SQLite shadow persistence strictly barred from core ARFEZ tables."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self._db_path = db_path
        self._conn = sqlite3.connect(db_path)
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._init_schema()

    def close(self) -> None:
        self._conn.close()

    def _assert_table_allowed(self, table_name: str) -> str:
        t = str(table_name or "").strip().lower()
        if t in FORBIDDEN_WRITE_TABLES:
            raise PermissionError(f"SURVIVAL_WRITE_TO_CORE_TABLE_FORBIDDEN:{t}")
        if t not in ALLOWED_SHADOW_TABLES:
            raise PermissionError(f"SURVIVAL_TABLE_NOT_IN_SHADOW_ALLOWLIST:{t}")
        return t

    def _init_schema(self) -> None:
        self._conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS survival_eval_runs (
                run_id TEXT PRIMARY KEY,
                module_version TEXT NOT NULL,
                data_mode TEXT NOT NULL,
                tie_policy TEXT NOT NULL,
                trend_rule_id TEXT NOT NULL,
                trend_rule_approval TEXT NOT NULL,
                horizons_json TEXT NOT NULL,
                is_window INTEGER NOT NULL,
                oos_window INTEGER NOT NULL,
                purge_bars INTEGER NOT NULL,
                embargo_bars INTEGER NOT NULL,
                fold_count INTEGER NOT NULL,
                oos_obs_count INTEGER NOT NULL,
                metrics_json TEXT NOT NULL,
                novartis_v25_parity TEXT NOT NULL,
                decision_authority INTEGER NOT NULL CHECK (decision_authority = 0),
                live_execution_allowed INTEGER NOT NULL CHECK (live_execution_allowed = 0),
                run_sha256 TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS survival_forecasts_shadow (
                shadow_forecast_id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id TEXT NOT NULL REFERENCES survival_eval_runs(run_id),
                fold_num INTEGER NOT NULL,
                obs_id TEXT NOT NULL,
                symbol TEXT NOT NULL,
                entry_date TEXT NOT NULL,
                horizon_days INTEGER NOT NULL,
                model_id TEXT NOT NULL,
                group_key TEXT NOT NULL,
                tie_policy TEXT NOT NULL,
                p_tp REAL NOT NULL,
                p_sl REAL NOT NULL,
                p_timeout REAL NOT NULL,
                p_trend_breakdown REAL NOT NULL,
                p_survival REAL NOT NULL,
                rmst_days REAL NOT NULL,
                rmtl_tp_days REAL NOT NULL,
                rmtl_sl_days REAL NOT NULL,
                rmtl_timeout_days REAL NOT NULL,
                rmtl_trend_brk_days REAL NOT NULL,
                research_only INTEGER NOT NULL CHECK (research_only = 1),
                decision_authority INTEGER NOT NULL CHECK (decision_authority = 0),
                created_at_utc TEXT NOT NULL,
                UNIQUE (run_id, fold_num, obs_id, horizon_days, model_id)
            );

            CREATE TABLE IF NOT EXISTS survival_tie_sensitivity_runs (
                sensitivity_id TEXT PRIMARY KEY,
                parent_bundle_id TEXT NOT NULL,
                tie_policy TEXT NOT NULL,
                ambiguous_tie_count INTEGER NOT NULL,
                excluded_count INTEGER NOT NULL,
                run_id TEXT NOT NULL REFERENCES survival_eval_runs(run_id),
                summary_json TEXT NOT NULL,
                created_at_utc TEXT NOT NULL
            );
            """
        )
        self._conn.commit()

    def write_guarded_check(self, target_table: str) -> bool:
        """Public guard check used by adversarial isolation tests."""
        self._assert_table_allowed(target_table)
        return True

    def record_eval_run(self, run_id: str, report: Dict[str, Any]) -> None:
        self._assert_table_allowed("survival_eval_runs")
        assert_no_decision_output(report)
        now = datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            """
            INSERT INTO survival_eval_runs (
                run_id, module_version, data_mode, tie_policy, trend_rule_id, trend_rule_approval,
                horizons_json, is_window, oos_window, purge_bars, embargo_bars, fold_count,
                oos_obs_count, metrics_json, novartis_v25_parity, decision_authority,
                live_execution_allowed, run_sha256, created_at_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, 0, ?, ?)
            """,
            (
                run_id,
                str(report["module_version"]),
                str(report["data_mode"]),
                str(report["tie_policy"]),
                str(report["trend_rule_id"]),
                str(report["trend_rule_approval"]),
                json.dumps(report["horizons"]),
                int(report["is_window"]),
                int(report["oos_window"]),
                int(report["purge_bars"]),
                int(report["embargo_bars"]),
                int(report["fold_count"]),
                int(report["oos_observation_count"]),
                json.dumps(report["metrics"], sort_keys=True),
                "NOT_VERIFIED",
                str(report["run_sha256"]),
                now,
            ),
        )
        self._conn.commit()

    def record_forecasts(self, run_id: str, fold_num: int, forecasts: Sequence[HorizonForecast]) -> int:
        self._assert_table_allowed("survival_forecasts_shadow")
        now = datetime.now(timezone.utc).isoformat()
        rows = []
        for fc in forecasts:
            assert_no_decision_output(fc.to_dict())
            rows.append(
                (
                    run_id,
                    int(fold_num),
                    fc.obs_id,
                    fc.symbol,
                    fc.entry_date,
                    int(fc.horizon_days),
                    fc.model_id,
                    fc.group_key,
                    fc.tie_policy,
                    fc.p_tp,
                    fc.p_sl,
                    fc.p_timeout,
                    fc.p_trend_breakdown,
                    fc.p_survival,
                    fc.rmst_days,
                    fc.rmtl_tp_days,
                    fc.rmtl_sl_days,
                    fc.rmtl_timeout_days,
                    fc.rmtl_trend_breakdown_days,
                    1,
                    0,
                    now,
                )
            )
        self._conn.executemany(
            """
            INSERT INTO survival_forecasts_shadow (
                run_id, fold_num, obs_id, symbol, entry_date, horizon_days, model_id,
                group_key, tie_policy, p_tp, p_sl, p_timeout, p_trend_breakdown,
                p_survival, rmst_days, rmtl_tp_days, rmtl_sl_days, rmtl_timeout_days,
                rmtl_trend_brk_days, research_only, decision_authority, created_at_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rows,
        )
        self._conn.commit()
        return len(rows)

    def record_tie_sensitivity(
        self,
        *,
        sensitivity_id: str,
        parent_bundle_id: str,
        tie_policy: str,
        ambiguous_tie_count: int,
        excluded_count: int,
        run_id: str,
        summary: Dict[str, Any],
    ) -> None:
        self._assert_table_allowed("survival_tie_sensitivity_runs")
        assert_no_decision_output(summary)
        now = datetime.now(timezone.utc).isoformat()
        self._conn.execute(
            """
            INSERT INTO survival_tie_sensitivity_runs (
                sensitivity_id, parent_bundle_id, tie_policy, ambiguous_tie_count,
                excluded_count, run_id, summary_json, created_at_utc
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                sensitivity_id,
                parent_bundle_id,
                tie_policy,
                int(ambiguous_tie_count),
                int(excluded_count),
                run_id,
                json.dumps(summary, sort_keys=True),
                now,
            ),
        )
        self._conn.commit()

    def count_rows(self, table_name: str) -> int:
        t = self._assert_table_allowed(table_name)
        cur = self._conn.execute(f"SELECT COUNT(*) FROM {t}")
        return int(cur.fetchone()[0])

    def list_tables(self) -> Sequence[str]:
        cur = self._conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        return [str(r[0]) for r in cur.fetchall() if not str(r[0]).startswith("sqlite_")]
