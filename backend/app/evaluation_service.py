"""ARFEZ AI v7.1 — Stage 5 Forecast Evaluation, Walk-Forward & PaperTradingGate Service.

Wraps canonical arfez_repo functions without modifying thresholds or locks:
  - financial_engines.compute_paper_signal_quality
  - financial_engines.compute_execution_fidelity
  - financial_engines.analyze_12m_oos_sharpe_compatibility
  - gates.PaperTradingGate (ODR-02 null locks stay LOCKED)
"""
from __future__ import annotations

import hashlib
import json
import math
import sqlite3
import threading
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Sequence

from arfez.core.financial_engines import (
    analyze_12m_oos_sharpe_compatibility,
    compute_execution_fidelity,
    compute_paper_signal_quality,
)
from arfez.core.gates import PaperTradingGate


def _max_drawdown(returns: Sequence[float]) -> float:
    equity = 1.0
    peak = 1.0
    max_dd = 0.0
    for r in returns:
        equity *= 1.0 + float(r)
        if equity > peak:
            peak = equity
        dd = (equity - peak) / peak if peak > 0 else 0.0
        if dd < max_dd:
            max_dd = dd
    return max_dd


def _annualized_sharpe(returns: Sequence[float], periods_per_year: float = 252.0) -> float:
    n = len(returns)
    if n < 2:
        return 0.0
    mean_r = sum(returns) / n
    var = sum((r - mean_r) ** 2 for r in returns) / (n - 1)
    std = math.sqrt(var)
    if std <= 1e-12:
        return 0.0
    return (mean_r / std) * math.sqrt(periods_per_year)


class EvaluationAndPaperService:
    """Reproducible forecast scoring, zero-lookahead walk-forward & persistent paper gate tracker."""

    def __init__(
        self,
        conn: sqlite3.Connection | None,
        lock: threading.RLock,
        cfg: Dict[str, Any],
        *,
        db_adapter: Any = None,
    ) -> None:
        self._conn = conn
        self._lock = lock
        self._adapter = db_adapter
        self._backend = getattr(db_adapter, "backend", "sqlite")
        self._ph = "%s" if self._backend == "postgres" else "?"
        rollout = cfg.get("rollout_gates", {})
        self._min_signals = int(rollout.get("PAPER_MIN_SAT_SIGNALS", 50))
        self._target_signals = int(rollout.get("PAPER_TARGET_SAT_SIGNALS", 75))
        self._max_signals = int(rollout.get("PAPER_MAX_SAT_SIGNALS", 100))
        self._min_avg_quality = float(rollout.get("PAPER_MIN_AVG_QUALITY", 0.70))
        self._init_schema()

    def _init_schema(self) -> None:
        if self._backend == "postgres":
            # Managed via backend/migrations/0001_arfez_v71_postgres_schema.sql
            return
        with self._lock:
            self._conn.execute(
                """
                CREATE TABLE IF NOT EXISTS paper_gate_signals (
                    signal_id TEXT PRIMARY KEY,
                    decision_id TEXT,
                    q_signal REAL,
                    ef_status TEXT NOT NULL,
                    ef_score REAL,
                    cohort_label TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            self._conn.commit()

    def evaluate_forecasts_vs_realized(self, pairs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
        if not pairs:
            raise ValueError("pairs list must not be empty")

        brier_terms: List[float] = []
        hit_count = 0
        dir_total = 0
        slippage_bps: List[float] = []
        signal_results: List[Dict[str, Any]] = []

        for item in pairs:
            sym = str(item.get("symbol", "")).strip().upper()
            raw_prob = item.get("predicted_prob_up")
            realized_ret = float(item["realized_return"])
            y_up = 1.0 if realized_ret > 0 else 0.0

            brier_i: Optional[float] = None
            if raw_prob is not None:
                p_val = float(raw_prob)
                if p_val > 1.0:
                    p_val = p_val / 100.0
                if not (0.0 <= p_val <= 1.0):
                    raise ValueError(f"predicted_prob_up out of [0,1] range for {sym}")
                brier_i = (p_val - y_up) ** 2
                brier_terms.append(brier_i)

            pred_dir = str(item.get("predicted_direction") or "").upper()
            actual_dir = "BULLISH" if realized_ret > 0 else ("BEARISH" if realized_ret < 0 else "NEUTRAL")
            hit: Optional[bool] = None
            if pred_dir in ("BULLISH", "BEARISH", "NEUTRAL"):
                dir_total += 1
                hit = pred_dir == actual_dir
                if hit:
                    hit_count += 1

            # Optional execution fidelity (never fabricates EF=1.0 in PAPER mode)
            ef_res = compute_execution_fidelity(
                spread_usd=item.get("spread_usd"),
                p_ref=item.get("p_ref"),
                commission_usd=item.get("commission_usd"),
                p_fill=item.get("p_fill"),
                execution_mode=str(item.get("execution_mode", "PAPER")),
            )
            if item.get("p_ref") is not None and item.get("p_fill") is not None and float(item["p_ref"]) > 0:
                slip_bp = abs(float(item["p_fill"]) - float(item["p_ref"])) / float(item["p_ref"]) * 10000.0
                slippage_bps.append(slip_bp)

            # Optional canonical paper signal quality
            q_res: Optional[Dict[str, Any]] = None
            if item.get("p_exec_t0") is not None and item.get("p_close_tk") is not None:
                q_res = compute_paper_signal_quality(
                    p_exec_t0=float(item["p_exec_t0"]),
                    atr_14_t0=item.get("atr_14_t0"),
                    p_close_tk=float(item["p_close_tk"]),
                    split_factor_t0_to_tk=float(item.get("split_factor_t0_to_tk", 1.0)),
                    cum_cash_div_per_share_tk=float(item.get("cum_cash_div_per_share_tk", 0.0)),
                    wf_i=float(item.get("wf_i", 1.0)),
                    di_i=float(item.get("di_i", 1.0)),
                    ra_i=float(item.get("ra_i", 1.0)),
                )

            signal_results.append(
                {
                    "symbol": sym,
                    "realized_return": round(realized_ret, 6),
                    "actual_direction": actual_dir,
                    "brier_i": round(brier_i, 6) if brier_i is not None else None,
                    "hit": hit,
                    "execution_fidelity": ef_res,
                    "paper_signal_quality": q_res,
                }
            )

        summary = {
            "sample_count": len(pairs),
            "brier_score": round(sum(brier_terms) / len(brier_terms), 6) if brier_terms else None,
            "hit_rate": round(hit_count / dir_total, 6) if dir_total > 0 else None,
            "avg_slippage_bp": round(sum(slippage_bps) / len(slippage_bps), 4) if slippage_bps else None,
            "results": signal_results,
            "live_execution_allowed": False,
        }
        canonical = json.dumps(summary, sort_keys=True, ensure_ascii=False)
        summary["evaluation_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return summary

    def run_walk_forward(
        self,
        observations: Sequence[Dict[str, Any]],
        is_window: int = 189,
        oos_window: int = 63,
        *,
        label_horizon_bars: int = 1,
        n_trials: int = 1,
        bootstrap_n: int = 2000,
        universe_status: str = "LIMITED_DATA",
    ) -> Dict[str, Any]:
        from backend.app.validation.statistics import (
            compute_autocorrelations,
            evaluate_statistical_suite,
        )
        from backend.app.validation.walk_forward import (
            SPEC_OOS_WINDOW,
            SPEC_IS_WINDOW,
            compute_lookahead_audit,
        )

        if is_window <= 0 or oos_window <= 0:
            raise ValueError("is_window and oos_window must be positive")
        if len(observations) < is_window + oos_window:
            raise ValueError(
                f"Insufficient observations ({len(observations)}) for is_window={is_window} + oos_window={oos_window}"
            )

        raw_dates = [str(x.get("date") or "") for x in observations]
        chronological_strict = all(bool(d) for d in raw_dates) and len(raw_dates) == len(set(raw_dates))
        ordered = sorted(observations, key=lambda x: str(x["date"]))
        returns = [float(x["strategy_return"]) for x in ordered]
        dates = [str(x["date"]) for x in ordered]

        # Check whether caller actually provided PIT timestamps on observations
        pit_present_all = all(
            x.get("available_at") not in (None, "") and x.get("published_at") not in (None, "")
            for x in ordered
        )

        folds: List[Dict[str, Any]] = []
        oos_concat: List[float] = []
        start = 0
        fold_idx = 1
        while start + is_window + oos_window <= len(returns):
            is_slice = returns[start : start + is_window]
            oos_slice = returns[start + is_window : start + is_window + oos_window]
            oos_concat.extend(oos_slice)
            folds.append(
                {
                    "fold": fold_idx,
                    "is_start": dates[start],
                    "is_end": dates[start + is_window - 1],
                    "oos_start": dates[start + is_window],
                    "oos_end": dates[start + is_window + oos_window - 1],
                    "is_sharpe": round(_annualized_sharpe(is_slice), 4),
                    "oos_sharpe": round(_annualized_sharpe(oos_slice), 4),
                    "oos_max_dd": round(_max_drawdown(oos_slice), 4),
                }
            )
            start += oos_window
            fold_idx += 1

        agg_sharpe = _annualized_sharpe(oos_concat)
        years_t = len(oos_concat) / 252.0
        autocorr = compute_autocorrelations(oos_concat)
        lo_compat = analyze_12m_oos_sharpe_compatibility(
            sharpe_hat=agg_sharpe,
            years_T=max(years_t, 1e-6),
            autocorr_lags=autocorr,
            n_obs=len(oos_concat),
        )
        stats = evaluate_statistical_suite(
            oos_concat,
            n_trials=n_trials,
            n_boot=bootstrap_n,
            purge_bars=label_horizon_bars,
        )
        audit = compute_lookahead_audit(
            pit_check_passed=pit_present_all,
            chronological_strict=chronological_strict,
            purged_and_embargoed=False,  # Legacy precomputed series has no per-row label_end_time purge proof
            retrained_per_fold=False,  # Legacy mode does not invoke FoldStrategy fit()/predict()
            survivorship_verified=(universe_status.upper() == "SURVIVORSHIP_FREE"),
        )
        out = {
            "is_window": is_window,
            "oos_window": oos_window,
            "spec_compliant_189_63": (is_window == SPEC_IS_WINDOW and oos_window == SPEC_OOS_WINDOW),
            "fold_count": len(folds),
            "oos_observation_count": len(oos_concat),
            "oos_sharpe_annualized": round(agg_sharpe, 4),
            "oos_max_drawdown": round(_max_drawdown(oos_concat), 4),
            "lo_compatibility": lo_compat,
            "statistics": stats,
            "folds": folds,
            "retrained_per_fold": False,
            **audit,
            "live_execution_allowed": False,
        }
        canonical = json.dumps(out, sort_keys=True, ensure_ascii=False)
        out["walk_forward_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return out

    def record_paper_signal(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        sig_id = str(payload.get("signal_id") or f"psig-{uuid.uuid4().hex[:12]}")
        dec_id = payload.get("decision_id")
        cohort = str(payload.get("cohort_label", "PAPER_COHORT_OPEN"))
        exec_mode = str(payload.get("execution_mode", "PAPER"))

        # Compute canonical signal quality if price/ATR inputs provided; else require explicit finite q_signal
        if payload.get("p_exec_t0") is not None and payload.get("p_close_tk") is not None:
            q_info = compute_paper_signal_quality(
                p_exec_t0=float(payload["p_exec_t0"]),
                atr_14_t0=payload.get("atr_14_t0"),
                p_close_tk=float(payload["p_close_tk"]),
                split_factor_t0_to_tk=float(payload.get("split_factor_t0_to_tk", 1.0)),
                cum_cash_div_per_share_tk=float(payload.get("cum_cash_div_per_share_tk", 0.0)),
                wf_i=float(payload.get("wf_i", 1.0)),
                di_i=float(payload.get("di_i", 1.0)),
                ra_i=float(payload.get("ra_i", 1.0)),
            )
            q_val = q_info.get("q_signal_i")
            if q_val is None:
                raise ValueError(f"Signal quality failed closed: {q_info.get('status')}")
        else:
            if payload.get("q_signal") is None:
                raise ValueError("Provide either (p_exec_t0, p_close_tk, atr_14_t0) or q_signal")
            q_val = float(payload["q_signal"])
            if not (0.0 <= q_val <= 1.0):
                raise ValueError("q_signal must be in [0.0, 1.0]")

        ef_info = compute_execution_fidelity(
            spread_usd=payload.get("spread_usd"),
            p_ref=payload.get("p_ref"),
            commission_usd=payload.get("commission_usd"),
            p_fill=payload.get("p_fill"),
            execution_mode=exec_mode,
        )
        now_iso = datetime.now(timezone.utc).isoformat()
        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(
                        "SELECT 1 FROM paper_gate_signals WHERE signal_id = %s",
                        (sig_id,),
                    )
                    if cur.fetchone() is not None:
                        return {"status": "DUPLICATE_NOOP", "signal_id": sig_id, "gate": self.get_paper_gate_evaluation()}
                    cur.execute(
                        """
                        INSERT INTO paper_gate_signals (
                            signal_id, decision_id, q_signal, ef_status, ef_score, cohort_label, created_at
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            sig_id,
                            str(dec_id) if dec_id else None,
                            float(q_val),
                            str(ef_info["ef_status"]),
                            float(ef_info["ef_i"]) if ef_info.get("ef_i") is not None else None,
                            cohort,
                            now_iso,
                        ),
                    )
        else:
            with self._lock:
                existing = self._conn.execute(
                    "SELECT 1 FROM paper_gate_signals WHERE signal_id = ?",
                    (sig_id,),
                ).fetchone()
                if existing is not None:
                    return {"status": "DUPLICATE_NOOP", "signal_id": sig_id, "gate": self.get_paper_gate_evaluation()}
                self._conn.execute(
                    """
                    INSERT INTO paper_gate_signals (
                        signal_id, decision_id, q_signal, ef_status, ef_score, cohort_label, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        sig_id,
                        str(dec_id) if dec_id else None,
                        float(q_val),
                        str(ef_info["ef_status"]),
                        float(ef_info["ef_i"]) if ef_info.get("ef_i") is not None else None,
                        cohort,
                        now_iso,
                    ),
                )
                self._conn.commit()
        return {
            "status": "PAPER_SIGNAL_RECORDED",
            "signal_id": sig_id,
            "q_signal": round(float(q_val), 6),
            "ef_status": ef_info["ef_status"],
            "ef_score": ef_info.get("ef_i"),
            "gate": self.get_paper_gate_evaluation(),
        }

    def get_paper_gate_evaluation(self, kill_switch_state: str = "NORMAL") -> Dict[str, Any]:
        if self._adapter is not None and self._backend == "postgres":
            with self._adapter.transaction() as pg_conn:
                with pg_conn.cursor() as cur:
                    cur.execute(
                        "SELECT signal_id, q_signal, ef_status, ef_score FROM paper_gate_signals ORDER BY created_at ASC"
                    )
                    rows = cur.fetchall()
        else:
            with self._lock:
                rows = self._conn.execute(
                    "SELECT signal_id, q_signal, ef_status, ef_score FROM paper_gate_signals ORDER BY created_at ASC"
                ).fetchall()

        gate = PaperTradingGate(
            min_signals=self._min_signals,
            target_signals=self._target_signals,
            max_signals=self._max_signals,
            min_avg_quality=self._min_avg_quality,
            # ODR-02: null thresholds stay LOCKED; never fabricate numbers
            persistent_store_verified=True,
        )
        for sig_id, q_val, _ef_st, _ef_sc in rows:
            if q_val is not None:
                gate.record_signal(str(sig_id), float(q_val))

        avg_q = round(sum(gate.qualities) / len(gate.qualities), 6) if gate.qualities else None
        ef_scores = [float(r[3]) for r in rows if r[3] is not None]
        can_unlock, reason = gate.can_unlock_live(kill_switch_state=kill_switch_state)
        return {
            "signal_count": len(gate.unique_signal_ids),
            "target_signals": self._target_signals,
            "avg_quality": avg_q,
            "ef_observed_count": len(ef_scores),
            "avg_ef": round(sum(ef_scores) / len(ef_scores), 6) if ef_scores else None,
            "can_unlock_live": can_unlock,
            "reason": reason,
            "live_execution_allowed": False,
        }
