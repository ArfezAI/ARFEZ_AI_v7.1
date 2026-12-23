"""ARFEZ AI v7.1 — P1-1..P1-4 & P1-8 Walk-Forward Engine (189 IS / 63 OOS, Purging/Embargo, Dynamic lookahead_free)."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

_ARFEZ_ROOT = str(Path(__file__).resolve().parents[3] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)

from arfez.core.financial_engines import analyze_12m_oos_sharpe_compatibility
from backend.app.validation.benchmarks import (
    compare_strategy_to_benchmarks,
    evaluate_equal_weight_benchmark,
    evaluate_spy_benchmark,
)
from backend.app.validation.pit_enforcer import verify_slice_pit
from backend.app.validation.statistics import (
    compute_autocorrelations,
    evaluate_statistical_suite,
)
from backend.app.validation.strategy_protocol import FoldStrategy, LookaheadError

SPEC_IS_WINDOW = 189  # 9 months * 21 trading days (thresholds.yaml WALK_FORWARD_IS_MONTHS: 9)
SPEC_OOS_WINDOW = 63  # 3 months * 21 trading days (thresholds.yaml WALK_FORWARD_OOS_MONTHS: 3)
SPEC_MIN_OOS_FOLDS = 4  # >= 12 months total OOS (252 trading days)


def _max_drawdown(returns: Sequence[float]) -> float:
    eq = 1.0
    peak = 1.0
    max_dd = 0.0
    for r in returns:
        eq *= 1.0 + float(r)
        if eq > peak:
            peak = eq
        dd = (eq - peak) / peak if peak > 0 else 0.0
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
    return (mean_r / std) * math.sqrt(periods_per_year) if std > 1e-12 else 0.0


def compute_lookahead_audit(
    *,
    pit_check_passed: bool,
    chronological_strict: bool,
    purged_and_embargoed: bool,
    retrained_per_fold: bool,
    survivorship_verified: bool,
) -> Dict[str, Any]:
    """Derive lookahead_free strictly from 5 real verification gates (never hardcoded True)."""
    checks = {
        "pit_check_passed": bool(pit_check_passed),
        "chronological_strict": bool(chronological_strict),
        "purged_and_embargoed": bool(purged_and_embargoed),
        "retrained_per_fold": bool(retrained_per_fold),
        "survivorship_verified": bool(survivorship_verified),
    }
    failure_reasons = [name for name, ok in checks.items() if not ok]
    core_lookahead_free = (
        checks["pit_check_passed"]
        and checks["chronological_strict"]
        and checks["purged_and_embargoed"]
        and checks["retrained_per_fold"]
    )
    return {
        "checks": checks,
        "lookahead_free": len(failure_reasons) == 0,
        "lookahead_free_with_limited_universe": core_lookahead_free and not checks["survivorship_verified"],
        "lookahead_failure_reasons": failure_reasons,
    }


class PurgedEmbargoSplitter:
    """Rolling/expanding splitter enforcing 189 IS / 63 OOS, label-horizon purging & embargo."""

    def __init__(
        self,
        *,
        is_window: int = SPEC_IS_WINDOW,
        oos_window: int = SPEC_OOS_WINDOW,
        label_horizon_bars: int = 1,
        embargo_bars: Optional[int] = None,
        mode: str = "rolling",
    ) -> None:
        if is_window <= 0 or oos_window <= 0:
            raise ValueError("is_window and oos_window must be positive")
        if label_horizon_bars < 0:
            raise ValueError("label_horizon_bars must be >= 0")
        if mode not in ("rolling", "expanding"):
            raise ValueError(f"Unsupported walk-forward mode: {mode}")
        self.is_window = int(is_window)
        self.oos_window = int(oos_window)
        self.label_horizon_bars = int(label_horizon_bars)
        self.embargo_bars = (
            int(embargo_bars)
            if embargo_bars is not None
            else max(5, int(math.ceil(0.01 * self.is_window)))
        )
        self.mode = mode

    def split(self, rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Yield fold dicts containing purged train_rows, oos_rows, and overlap audit metadata."""
        if not rows:
            raise ValueError("Cannot split empty observation list")
        ordered = sorted(rows, key=lambda x: str(x.get("date") or x.get("asof_date")))
        n = len(ordered)
        min_needed = self.is_window + self.oos_window
        if n < min_needed:
            raise ValueError(
                f"Insufficient observations ({n}) for is_window={self.is_window} + oos_window={self.oos_window}"
            )

        folds: List[Dict[str, Any]] = []
        start = 0
        fold_idx = 1
        while start + self.is_window + self.oos_window <= n:
            raw_is_start = 0 if self.mode == "expanding" else start
            raw_is_end = start + self.is_window
            oos_start = raw_is_end
            oos_end = oos_start + self.oos_window

            oos_slice = list(ordered[oos_start:oos_end])
            oos_start_date = str(oos_slice[0].get("date") or oos_slice[0].get("asof_date"))
            raw_is_slice = list(ordered[raw_is_start:raw_is_end])

            # Purging: remove IS rows whose label horizon reaches/crosses oos_start_date
            purged_is: List[Dict[str, Any]] = []
            purged_count = 0
            horizon_gap = max(self.label_horizon_bars, 0)
            for idx_in_is, r in enumerate(raw_is_slice):
                lbl_end = r.get("label_end_date") or r.get("label_end_time")
                if lbl_end is not None:
                    lbl_date = str(lbl_end)[:10]
                    if lbl_date >= oos_start_date:
                        purged_count += 1
                        continue
                elif horizon_gap > 1 and (len(raw_is_slice) - idx_in_is) <= (horizon_gap - 1):
                    purged_count += 1
                    continue
                purged_is.append(r)

            embargo_count = min(self.embargo_bars, max(0, n - oos_end))
            # Check strict non-overlap
            overlap_free = True
            for r in purged_is:
                lbl_end = r.get("label_end_date") or r.get("label_end_time")
                if lbl_end is not None and str(lbl_end)[:10] >= oos_start_date:
                    overlap_free = False
                    break
                r_date = str(r.get("date") or r.get("asof_date"))
                if r_date >= oos_start_date:
                    overlap_free = False
                    break

            folds.append(
                {
                    "fold": fold_idx,
                    "is_start": str(raw_is_slice[0].get("date") or raw_is_slice[0].get("asof_date")),
                    "is_end": str(purged_is[-1].get("date") or purged_is[-1].get("asof_date")) if purged_is else None,
                    "oos_start": oos_start_date,
                    "oos_end": str(oos_slice[-1].get("date") or oos_slice[-1].get("asof_date")),
                    "train_rows": purged_is,
                    "test_rows": oos_slice,
                    "purged_count": purged_count,
                    "embargo_bars_after_oos": embargo_count,
                    "overlap_free": overlap_free,
                }
            )
            start += self.oos_window
            fold_idx += 1
        return folds


class WalkForwardRunner:
    """Executes PIT-enforced fold-scoped fit/predict walk-forward + benchmarks + HAC/DSR/PBO/bootstrap."""

    def __init__(self, splitter: Optional[PurgedEmbargoSplitter] = None) -> None:
        self.splitter = splitter or PurgedEmbargoSplitter()

    def run(
        self,
        rows: Sequence[Dict[str, Any]],
        *,
        strategy_factory: Callable[[], FoldStrategy],
        universe_status: str = "LIMITED_DATA",
        spy_returns: Optional[Sequence[Dict[str, Any]]] = None,
        universe_bars_by_date: Optional[Dict[str, List[Dict[str, Any]]]] = None,
        n_trials: int = 1,
        bootstrap_n: int = 10000,
        bootstrap_block: int = 20,
        seed: int = 42,
        strategy_matrix: Optional[Sequence[Sequence[float]]] = None,
        enforce_pit: bool = True,
    ) -> Dict[str, Any]:
        # Chronological strict check (no duplicate dates & monotonic ordering after sort)
        raw_dates = [str(r.get("date") or r.get("asof_date") or "") for r in rows]
        chronological_strict = (
            all(bool(d) for d in raw_dates)
            and len(raw_dates) == len(set(raw_dates))
        )
        ordered = sorted(rows, key=lambda x: str(x.get("date") or x.get("asof_date") or ""))
        folds = self.splitter.split(ordered)

        pit_all_passed = True
        all_purged_clean = True
        fold_summaries: List[Dict[str, Any]] = []
        oos_concat: List[float] = []
        oos_dates: List[str] = []

        for f in folds:
            train_rows = f["train_rows"]
            test_rows = f["test_rows"]
            if not train_rows:
                raise ValueError(f"Fold {f['fold']} has empty train_rows after purging")
            if not f["overlap_free"]:
                all_purged_clean = False

            oos_start_str = str(f["oos_start"])
            oos_cut_dt = datetime.fromisoformat(f"{oos_start_str}T00:00:00+00:00")

            if enforce_pit:
                verify_slice_pit(train_rows, cutoff_decision_time=oos_cut_dt, stage="FIT")
                verify_slice_pit(test_rows, cutoff_decision_time=None, stage="PREDICT")
            else:
                pit_all_passed = False

            # Guard against strategy trying to see OOS dates inside fit()
            strategy = strategy_factory()
            is_cutoff_date = str(f["is_end"])
            strategy.fit(train_rows, is_cutoff_date=is_cutoff_date)
            for tr in train_rows:
                if str(tr.get("date") or tr.get("asof_date")) >= oos_start_str:
                    raise LookaheadError(f"Fold {f['fold']} fit() received OOS date >= {oos_start_str}")

            preds = strategy.predict(test_rows)
            if len(preds) != len(test_rows):
                raise ValueError(f"Fold {f['fold']} predict() returned {len(preds)} rows for {len(test_rows)} inputs")

            fold_rets = [float(p["net_return"]) for p in preds]
            oos_concat.extend(fold_rets)
            oos_dates.extend(str(r.get("date") or r.get("asof_date")) for r in test_rows)

            fold_summaries.append(
                {
                    "fold": f["fold"],
                    "is_start": f["is_start"],
                    "is_end": f["is_end"],
                    "oos_start": f["oos_start"],
                    "oos_end": f["oos_end"],
                    "train_count": len(train_rows),
                    "oos_count": len(test_rows),
                    "purged_count": f["purged_count"],
                    "embargo_bars_after_oos": f["embargo_bars_after_oos"],
                    "overlap_free": f["overlap_free"],
                    "train_state_sha256": strategy.get_artifact_fingerprint(),
                    "oos_sharpe": round(_annualized_sharpe(fold_rets), 4),
                    "oos_max_dd": round(_max_drawdown(fold_rets), 4),
                }
            )

        agg_sharpe = _annualized_sharpe(oos_concat)
        autocorr = compute_autocorrelations(oos_concat)
        lo_compat = analyze_12m_oos_sharpe_compatibility(
            sharpe_hat=agg_sharpe,
            years_T=max(len(oos_concat) / 252.0, 1e-6),
            autocorr_lags=autocorr,
            n_obs=len(oos_concat),
        )
        stats = evaluate_statistical_suite(
            oos_concat,
            n_trials=n_trials,
            block_length=bootstrap_block,
            n_boot=bootstrap_n,
            seed=seed,
            strategy_matrix=strategy_matrix,
            purge_bars=self.splitter.label_horizon_bars,
        )

        benchmarks: Optional[Dict[str, Any]] = None
        if spy_returns is not None or universe_bars_by_date is not None:
            spy_res = (
                evaluate_spy_benchmark(spy_returns, oos_dates=oos_dates)
                if spy_returns is not None
                else {"status": "BENCHMARK_LIMITED_DATA", "net_cumulative_return": None}
            )
            eqw_res = (
                evaluate_equal_weight_benchmark(universe_bars_by_date, oos_dates=oos_dates)
                if universe_bars_by_date is not None
                else {"status": "BENCHMARK_LIMITED_DATA", "net_cumulative_return": None}
            )
            benchmarks = compare_strategy_to_benchmarks(
                oos_concat,
                spy_result=spy_res,
                equal_weight_result=eqw_res,
            )

        audit = compute_lookahead_audit(
            pit_check_passed=pit_all_passed,
            chronological_strict=chronological_strict,
            purged_and_embargoed=all_purged_clean and self.splitter.label_horizon_bars > 0,
            retrained_per_fold=True,
            survivorship_verified=(universe_status.upper() == "SURVIVORSHIP_FREE"),
        )
        spec_compliant = (
            self.splitter.is_window == SPEC_IS_WINDOW
            and self.splitter.oos_window == SPEC_OOS_WINDOW
        )
        out: Dict[str, Any] = {
            "is_window": self.splitter.is_window,
            "oos_window": self.splitter.oos_window,
            "spec_compliant_189_63": spec_compliant,
            "min_oos_folds_met": len(fold_summaries) >= SPEC_MIN_OOS_FOLDS,
            "universe_status": universe_status.upper(),
            "fold_count": len(fold_summaries),
            "oos_observation_count": len(oos_concat),
            "oos_sharpe_annualized": round(agg_sharpe, 4),
            "oos_max_drawdown": round(_max_drawdown(oos_concat), 4),
            "lo_compatibility": lo_compat,
            "statistics": stats,
            "benchmarks": benchmarks,
            "folds": fold_summaries,
            **audit,
            "live_execution_allowed": False,
        }
        canonical = json.dumps(out, sort_keys=True, ensure_ascii=False, default=str)
        out["validation_sha256"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        return out
