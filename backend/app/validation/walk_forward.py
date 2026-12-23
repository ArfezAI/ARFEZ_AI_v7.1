"""ARFEZ AI v7.1 — P1-1..P1-4 & P1-8 Walk-Forward Engine (189 IS / 63 OOS, Real Embargo, Panel Support, Verified Retraining & Strict PIT)."""
from __future__ import annotations

import hashlib
import json
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Set, Tuple

_ARFEZ_ROOT = str(Path(__file__).resolve().parents[3] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)

from arfez.core.financial_engines import analyze_12m_oos_sharpe_compatibility
from backend.app.validation.benchmarks import (
    compare_strategy_to_benchmarks,
    evaluate_equal_weight_benchmark,
    evaluate_spy_benchmark,
)
from backend.app.validation.pit_contract_checks import PITViolationError
from backend.app.validation.pit_dataset import verify_survivorship_evidence
from backend.app.validation.pit_enforcer import verify_slice_pit
from backend.app.validation.statistics import (
    compute_autocorrelations,
    evaluate_statistical_suite,
)
from backend.app.validation.strategy_protocol import FoldStrategy, LookaheadError

SPEC_IS_WINDOW = 189  # 9 months * 21 trading days (thresholds.yaml WALK_FORWARD_IS_MONTHS: 9)
SPEC_OOS_WINDOW = 63  # 3 months * 21 trading days (thresholds.yaml WALK_FORWARD_OOS_MONTHS: 3)
SPEC_MIN_OOS_FOLDS = 4  # >= 12 months total OOS (252 trading days)


def _row_date(row: Dict[str, Any]) -> str:
    return str(row.get("date") or row.get("asof_date") or "").strip()


def _row_entity_key(row: Dict[str, Any]) -> str:
    ent = row.get("security_id") or row.get("symbol")
    return str(ent).strip().upper() if ent not in (None, "") else "__SINGLE__"


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


_PERTURB_TARGET_FIELDS = (
    "raw_return",
    "strategy_return",
    "total_return",
    "return",
    "forward_return",
    "target",
    "label",
    "y",
    "close",
)


def _perturb_train_rows(train_rows: Sequence[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], bool]:
    """Deterministically perturb numeric target/return fields while keeping dates identical.

    Returns (perturbed_rows, signal_changed).
    """
    perturbed: List[Dict[str, Any]] = []
    changed = False
    for row in train_rows:
        nr = dict(row)
        for field in _PERTURB_TARGET_FIELDS:
            val = nr.get(field)
            if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val)):
                fval = float(val)
                if field == "close":
                    new_val = fval * 0.5 + 1.0
                else:
                    # Negate (and shift if exact zero so zero-only targets still change)
                    new_val = -fval if abs(fval) > 1e-12 else 0.01
                if new_val != fval:
                    nr[field] = new_val
                    changed = True
        perturbed.append(nr)
    return perturbed, changed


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
    """Rolling/expanding splitter over unique trading dates (panel-safe) enforcing real purging & post-OOS embargo."""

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
        if self.embargo_bars < 0:
            raise ValueError("embargo_bars must be >= 0")
        self.mode = mode

    def split(self, rows: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Split observations by unique trading dates while keeping cross-sectional panel rows intact.

        Enforces:
          1. Pre-OOS label purging: removes IS rows whose label_end_date/time >= oos_start_date
             (or within label_horizon_bars before oos_start when label_end is absent).
          2. Post-OOS embargo: removes any training row whose trading date falls inside
             (prior_oos_end_idx, prior_oos_end_idx + embargo_bars] for every prior fold.
        """
        if not rows:
            raise ValueError("Cannot split empty observation list")

        by_date: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for r in rows:
            d_str = _row_date(r)
            if not d_str:
                raise ValueError("Every observation must contain a non-empty date/asof_date")
            by_date[d_str].append(r)

        unique_dates = sorted(by_date.keys())
        date_to_idx = {d: i for i, d in enumerate(unique_dates)}
        n_dates = len(unique_dates)
        min_needed = self.is_window + self.oos_window
        if n_dates < min_needed:
            raise ValueError(
                f"Insufficient unique trading dates ({n_dates}) for is_window={self.is_window} + oos_window={self.oos_window}"
            )

        folds: List[Dict[str, Any]] = []
        prior_embargoed_dates: Set[str] = set()
        start = 0
        fold_idx = 1

        while start + self.is_window + self.oos_window <= n_dates:
            raw_is_start = 0 if self.mode == "expanding" else start
            raw_is_end = start + self.is_window
            oos_start_idx = raw_is_end
            oos_end_idx = oos_start_idx + self.oos_window  # exclusive

            is_dates = unique_dates[raw_is_start:raw_is_end]
            oos_dates = unique_dates[oos_start_idx:oos_end_idx]
            oos_start_date = oos_dates[0]
            oos_end_date = oos_dates[-1]

            # Build deterministic sorted rows for IS & OOS (keeping panel entities together per date)
            raw_is_slice: List[Dict[str, Any]] = []
            for d in is_dates:
                raw_is_slice.extend(sorted(by_date[d], key=_row_entity_key))
            oos_slice: List[Dict[str, Any]] = []
            for d in oos_dates:
                oos_slice.extend(sorted(by_date[d], key=_row_entity_key))

            # Fallback purge date cutoff when label_end_date/time is absent
            fallback_purge_cutoff_idx = max(0, oos_start_idx - max(self.label_horizon_bars, 0))

            purged_is: List[Dict[str, Any]] = []
            purged_count = 0
            embargo_removed_count = 0
            embargo_removed_dates: Set[str] = set()

            for r in raw_is_slice:
                r_date = _row_date(r)
                r_idx = date_to_idx[r_date]

                # 1. Post-OOS embargo enforcement against all prior OOS folds
                if r_date in prior_embargoed_dates:
                    embargo_removed_count += 1
                    embargo_removed_dates.add(r_date)
                    continue

                # 2. Pre-OOS label purging
                lbl_end = r.get("label_end_date") or r.get("label_end_time")
                if lbl_end is not None:
                    if str(lbl_end)[:10] >= oos_start_date:
                        purged_count += 1
                        continue
                elif self.label_horizon_bars > 0 and r_idx >= fallback_purge_cutoff_idx:
                    purged_count += 1
                    continue

                purged_is.append(r)

            # Compute this fold's post-OOS embargoed dates: (oos_end_idx - 1, oos_end_idx - 1 + embargo_bars]
            this_fold_embargo_end = min(n_dates, oos_end_idx + self.embargo_bars)
            this_fold_embargo_dates = unique_dates[oos_end_idx:this_fold_embargo_end]

            # Strict post-filter overlap & embargo verification
            overlap_free = True
            embargo_free = True
            for r in purged_is:
                r_date = _row_date(r)
                lbl_end = r.get("label_end_date") or r.get("label_end_time")
                if lbl_end is not None and str(lbl_end)[:10] >= oos_start_date:
                    overlap_free = False
                if r_date >= oos_start_date:
                    overlap_free = False
                if r_date in prior_embargoed_dates:
                    embargo_free = False

            folds.append(
                {
                    "fold": fold_idx,
                    "is_start": is_dates[0],
                    "is_end": _row_date(purged_is[-1]) if purged_is else None,
                    "oos_start": oos_start_date,
                    "oos_end": oos_end_date,
                    "oos_dates": oos_dates,
                    "train_rows": purged_is,
                    "test_rows": oos_slice,
                    "purged_count": purged_count,
                    "embargo_bars_after_oos": len(this_fold_embargo_dates),
                    "embargo_window_dates": this_fold_embargo_dates,
                    "embargo_removed_count": embargo_removed_count,
                    "embargo_removed_dates": sorted(embargo_removed_dates),
                    "overlap_free": overlap_free,
                    "embargo_free": embargo_free,
                }
            )

            prior_embargoed_dates.update(this_fold_embargo_dates)
            start += self.oos_window
            fold_idx += 1
        return folds


class WalkForwardRunner:
    """Executes PIT-enforced, panel-safe, fold-retrained walk-forward + benchmarks + HAC/DSR/PBO/FDR/bootstrap."""

    def __init__(self, splitter: Optional[PurgedEmbargoSplitter] = None) -> None:
        self.splitter = splitter or PurgedEmbargoSplitter()

    def run(
        self,
        rows: Sequence[Dict[str, Any]],
        *,
        strategy_factory: Optional[Callable[[], FoldStrategy]] = None,
        universe_status: str = "LIMITED_DATA",
        survivorship_evidence: Optional[Dict[str, Any]] = None,
        spy_returns: Optional[Sequence[Dict[str, Any]]] = None,
        universe_bars_by_date: Optional[Dict[str, List[Dict[str, Any]]]] = None,
        n_trials: Optional[int] = None,
        trial_p_values: Optional[Sequence[float]] = None,
        observed_trial_index: int = 0,
        bootstrap_n: int = 10000,
        bootstrap_block: int = 20,
        seed: int = 42,
        strategy_matrix: Optional[Sequence[Sequence[float]]] = None,
        enforce_pit: bool = True,
        require_decision_time_on_predict: bool = True,
        precomputed_mode: bool = False,
        strict_pit_raise: bool = True,
    ) -> Dict[str, Any]:
        if not enforce_pit:
            raise PITViolationError("PIT_ENFORCEMENT_CANNOT_BE_DISABLED")
        if not precomputed_mode and strategy_factory is None:
            raise ValueError("strategy_factory is required unless precomputed_mode=True")

        # Chronological strict check: valid non-empty dates & zero duplicate (date, entity) keys
        seen_keys: Set[Tuple[str, str]] = set()
        chronological_strict = True
        entity_ids: Set[str] = set()
        for r in rows:
            d_str = _row_date(r)
            ent = _row_entity_key(r)
            entity_ids.add(ent)
            if not d_str:
                chronological_strict = False
                break
            k = (d_str, ent)
            if k in seen_keys:
                chronological_strict = False
                break
            seen_keys.add(k)

        ordered = sorted(rows, key=lambda x: (_row_date(x), _row_entity_key(x)))
        folds = self.splitter.split(ordered)

        pit_all_passed = True
        pit_violations: List[str] = []
        all_purged_clean = True
        all_embargo_clean = True
        total_embargo_removed = 0

        seen_instances: List[FoldStrategy] = []
        fold_fingerprints: List[str] = []
        all_fresh_instances = True
        all_fingerprints_valid = True
        all_train_hashes_distinct = True
        all_deterministic_repeat = True
        all_data_sensitive = True
        all_perturbable = True
        seen_train_hashes: Set[str] = set()

        fold_summaries: List[Dict[str, Any]] = []
        oos_concat: List[float] = []
        oos_dates_agg: List[str] = []

        for f in folds:
            train_rows = f["train_rows"]
            test_rows = f["test_rows"]
            if not train_rows:
                raise ValueError(f"Fold {f['fold']} has empty train_rows after purging/embargo")
            if not f["overlap_free"]:
                all_purged_clean = False
            if not f["embargo_free"]:
                all_embargo_clean = False
            total_embargo_removed += int(f["embargo_removed_count"])

            oos_start_str = str(f["oos_start"])
            oos_cut_dt = datetime.fromisoformat(f"{oos_start_str}T00:00:00+00:00")

            # Strict PIT check on both FIT and PREDICT slices (mandatory decision_time on PREDICT)
            try:
                verify_slice_pit(
                    train_rows,
                    cutoff_decision_time=oos_cut_dt,
                    stage="FIT",
                )
            except PITViolationError as exc:
                pit_all_passed = False
                pit_violations.append(f"fold_{f['fold']}_FIT:{exc}")
                if strict_pit_raise:
                    raise

            try:
                verify_slice_pit(
                    test_rows,
                    cutoff_decision_time=None,
                    stage="PREDICT",
                    require_decision_time=require_decision_time_on_predict,
                )
            except PITViolationError as exc:
                pit_all_passed = False
                pit_violations.append(f"fold_{f['fold']}_PREDICT:{exc}")
                if strict_pit_raise:
                    raise

            train_slice_sha = _sha256_canonical(
                [(_row_date(r), _row_entity_key(r), r.get("revision_no", 1)) for r in train_rows]
            )
            if train_slice_sha in seen_train_hashes:
                all_train_hashes_distinct = False
            seen_train_hashes.add(train_slice_sha)

            if precomputed_mode:
                # Legacy replay mode (no FoldStrategy fit/predict) — aggregate equal-weighted per date for panels
                date_buckets: Dict[str, List[float]] = defaultdict(list)
                for r in test_rows:
                    ret_val = float(r["strategy_return"] if "strategy_return" in r else r["raw_return"])
                    date_buckets[_row_date(r)].append(ret_val)
                fold_oos_dates = sorted(date_buckets.keys())
                fold_rets = [sum(date_buckets[d]) / len(date_buckets[d]) for d in fold_oos_dates]
                fp_str = "PRECOMPUTED_REPLAY_NO_RETRAIN"
                inst_fresh = False
                fp_valid = False
                det_repeat_ok = False
                data_sens_ok = False
                probe_status = "PRECOMPUTED_REPLAY"
                inst_hash = None
            else:
                assert strategy_factory is not None
                strategy = strategy_factory()
                inst_fresh = all(strategy is not prev for prev in seen_instances)
                if not inst_fresh:
                    all_fresh_instances = False
                seen_instances.append(strategy)
                inst_hash = hashlib.sha256(
                    f"fold:{f['fold']}:idx:{len(seen_instances)}:{id(strategy)}".encode("utf-8")
                ).hexdigest()[:16]

                is_cutoff_date = str(f["is_end"])
                strategy.fit(train_rows, is_cutoff_date=is_cutoff_date)
                for tr in train_rows:
                    if _row_date(tr) >= oos_start_str:
                        raise LookaheadError(f"Fold {f['fold']} fit() received OOS date >= {oos_start_str}")

                raw_fp = strategy.get_artifact_fingerprint()
                fp_str = str(raw_fp).strip() if raw_fp is not None else ""
                fp_valid = bool(fp_str) and fp_str.upper() not in ("UNFITTED", "STATIC", "NONE")
                if not fp_valid:
                    all_fingerprints_valid = False
                fold_fingerprints.append(fp_str)

                preds = strategy.predict(test_rows)
                if len(preds) != len(test_rows):
                    raise ValueError(
                        f"Fold {f['fold']} predict() returned {len(preds)} rows for {len(test_rows)} inputs"
                    )

                # Empirical Probe 1: Determinism / Repeatability on identical train_rows
                # Catches random nonces, counters, UUIDs, and non-deterministic fake fingerprints.
                s_repeat = strategy_factory()
                if s_repeat is strategy:
                    det_repeat_ok = False
                    all_fresh_instances = False
                else:
                    s_repeat.fit(train_rows, is_cutoff_date=is_cutoff_date)
                    fp_repeat = str(s_repeat.get_artifact_fingerprint() or "").strip()
                    preds_repeat = s_repeat.predict(test_rows)
                    det_repeat_ok = (fp_repeat == fp_str) and (preds_repeat == preds)
                if not det_repeat_ok:
                    all_deterministic_repeat = False

                # Empirical Probe 2: Data/Label Sensitivity on perturbed train_rows (dates unchanged)
                # Catches no-op fit() and date-only/cutoff-only fake fingerprints.
                perturbed_train, has_signal = _perturb_train_rows(train_rows)
                if not has_signal:
                    all_perturbable = False
                    data_sens_ok = False
                    probe_status = "PROBE_INCONCLUSIVE_NO_PERTURBABLE_SIGNAL"
                else:
                    s_pert = strategy_factory()
                    if s_pert is strategy:
                        data_sens_ok = False
                        all_fresh_instances = False
                        probe_status = "FAILED_SINGLETON_INSTANCE"
                    else:
                        s_pert.fit(perturbed_train, is_cutoff_date=is_cutoff_date)
                        fp_pert = str(s_pert.get_artifact_fingerprint() or "").strip()
                        preds_pert = s_pert.predict(test_rows)
                        data_sens_ok = (fp_pert != fp_str) or (preds_pert != preds)
                        probe_status = "PASSED" if (det_repeat_ok and data_sens_ok) else "FAILED_SENSITIVITY_OR_REPEATABILITY"
                if not data_sens_ok:
                    all_data_sensitive = False

                # Aggregate panel predictions by date (equal-weighted) for portfolio-level daily return series
                date_buckets = defaultdict(list)
                for r, p in zip(test_rows, preds):
                    p_date = str(p.get("date") or _row_date(r))
                    date_buckets[p_date].append(float(p["net_return"]))
                fold_oos_dates = sorted(date_buckets.keys())
                fold_rets = [sum(date_buckets[d]) / len(date_buckets[d]) for d in fold_oos_dates]

            oos_concat.extend(fold_rets)
            oos_dates_agg.extend(fold_oos_dates)

            fold_summaries.append(
                {
                    "fold": f["fold"],
                    "is_start": f["is_start"],
                    "is_end": f["is_end"],
                    "oos_start": f["oos_start"],
                    "oos_end": f["oos_end"],
                    "train_count": len(train_rows),
                    "oos_count": len(test_rows),
                    "oos_unique_dates": len(fold_oos_dates),
                    "purged_count": f["purged_count"],
                    "embargo_bars_after_oos": f["embargo_bars_after_oos"],
                    "embargo_removed_count": f["embargo_removed_count"],
                    "embargo_removed_dates": f["embargo_removed_dates"],
                    "overlap_free": f["overlap_free"],
                    "embargo_free": f["embargo_free"],
                    "strategy_instance_fresh": inst_fresh,
                    "strategy_instance_hash": inst_hash,
                    "train_slice_sha256": train_slice_sha,
                    "train_state_sha256": fp_str,
                    "fingerprint_valid": fp_valid,
                    "deterministic_repeat_ok": det_repeat_ok,
                    "data_sensitive_ok": data_sens_ok,
                    "retrain_probe_status": probe_status,
                    "oos_sharpe": round(_annualized_sharpe(fold_rets), 4),
                    "oos_max_dd": round(_max_drawdown(fold_rets), 4),
                }
            )

        # Evidence-based retraining verification (never hardcoded True)
        if precomputed_mode:
            retrained_verified = False
            proof_strength = "NONE_PRECOMPUTED_REPLAY"
        else:
            distinct_fp_ok = (len(folds) == 1) or (len(set(fold_fingerprints)) > 1)
            retrained_verified = (
                all_fresh_instances
                and all_fingerprints_valid
                and all_train_hashes_distinct
                and distinct_fp_ok
                and all_deterministic_repeat
                and all_perturbable
                and all_data_sensitive
            )
            proof_strength = "EMPIRICAL_REPEATABILITY_AND_PERTURBATION_PROBE"

        # Honest purge+embargo verification: requires both pre-OOS purging AND real post-OOS embargo enforcement
        if precomputed_mode:
            # Precomputed returns cannot prove underlying strategy labels had no overlap unless supplied per row
            has_label_bounds = all(
                (r.get("label_end_date") or r.get("label_end_time")) is not None for r in ordered
            )
            purged_and_embargoed_ok = (
                has_label_bounds
                and all_purged_clean
                and all_embargo_clean
                and self.splitter.label_horizon_bars > 0
                and self.splitter.embargo_bars > 0
            )
        else:
            purged_and_embargoed_ok = (
                all_purged_clean
                and all_embargo_clean
                and self.splitter.label_horizon_bars > 0
                and self.splitter.embargo_bars > 0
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
            trial_p_values=trial_p_values,
            observed_trial_index=observed_trial_index,
            block_length=bootstrap_block,
            n_boot=bootstrap_n,
            seed=seed,
            strategy_matrix=strategy_matrix,
            purge_bars=self.splitter.label_horizon_bars,
            embargo_bars=self.splitter.embargo_bars,
        )

        benchmarks: Optional[Dict[str, Any]] = None
        if spy_returns is not None or universe_bars_by_date is not None:
            spy_res = (
                evaluate_spy_benchmark(spy_returns, oos_dates=oos_dates_agg)
                if spy_returns is not None
                else {"status": "BENCHMARK_LIMITED_DATA", "net_cumulative_return": None}
            )
            eqw_res = (
                evaluate_equal_weight_benchmark(universe_bars_by_date, oos_dates=oos_dates_agg)
                if universe_bars_by_date is not None
                else {"status": "BENCHMARK_LIMITED_DATA", "net_cumulative_return": None}
            )
            benchmarks = compare_strategy_to_benchmarks(
                oos_concat,
                spy_result=spy_res,
                equal_weight_result=eqw_res,
            )

        survivorship_audit = verify_survivorship_evidence(
            universe_status=universe_status,
            survivorship_evidence=survivorship_evidence,
        )
        audit = compute_lookahead_audit(
            pit_check_passed=pit_all_passed,
            chronological_strict=chronological_strict,
            purged_and_embargoed=purged_and_embargoed_ok,
            retrained_per_fold=retrained_verified,
            survivorship_verified=survivorship_audit["verified"],
        )
        spec_compliant = (
            self.splitter.is_window == SPEC_IS_WINDOW
            and self.splitter.oos_window == SPEC_OOS_WINDOW
        )
        out: Dict[str, Any] = {
            "is_window": self.splitter.is_window,
            "oos_window": self.splitter.oos_window,
            "embargo_bars": self.splitter.embargo_bars,
            "total_embargo_rows_removed": total_embargo_removed,
            "panel_entity_count": len(entity_ids),
            "spec_compliant_189_63": spec_compliant,
            "min_oos_folds_met": len(fold_summaries) >= SPEC_MIN_OOS_FOLDS,
            "universe_status": universe_status.upper(),
            "survivorship_audit": survivorship_audit,
            "fold_count": len(fold_summaries),
            "oos_observation_count": len(oos_concat),
            "oos_sharpe_annualized": round(agg_sharpe, 4),
            "oos_max_drawdown": round(_max_drawdown(oos_concat), 4),
            "lo_compatibility": lo_compat,
            "statistics": stats,
            "benchmarks": benchmarks,
            "folds": fold_summaries,
            "pit_violations": pit_violations,
            "retrained_per_fold": retrained_verified,
            "retrain_evidence": {
                "proof_strength": proof_strength,
                "all_fresh_instances": all_fresh_instances,
                "all_fingerprints_valid": all_fingerprints_valid,
                "all_train_hashes_distinct": all_train_hashes_distinct,
                "all_deterministic_repeat": (not precomputed_mode) and all_deterministic_repeat,
                "all_perturbable": (not precomputed_mode) and all_perturbable,
                "all_data_sensitive": (not precomputed_mode) and all_data_sensitive,
                "unique_fingerprint_count": len(set(fold_fingerprints)),
            },
            **audit,
            "live_execution_allowed": False,
        }
        out["validation_sha256"] = _sha256_canonical(out)
        return out
