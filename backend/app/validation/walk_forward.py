"""ARFEZ AI v7.1 — P1-1..P1-4 & P1-8 Walk-Forward Engine (Round 4 P0-1/P0-2/P0-3 Hardened).

Enforces:
  - Strict separation of train features, train labels, OOS causal features, and isolated eval labels.
  - predict() receives ONLY allowlisted flat scalar causal features (zero realized returns/labels).
  - predict() must emit causal positions/signals/weights; returning 'net_return' fails closed.
  - Realized returns are multiplied strictly in the post-prediction evaluation phase by the runner.
  - Retraining verification never trusts fingerprint change alone; requires inspectable finite
    numeric learned parameters, determinism, dual-perturbation parameter & prediction sensitivity,
    and cross-fold parameter change. Unsupported strategies fail closed as UNVERIFIED.
  - Survivorship verification recomputes canonical SHA-256 over dataset_rows and checks trusted
    provider attestation (never accepts bare strings or caller self-attested 'VERIFIED').
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import random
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

# Explicit, auditable allowlist of causal fields permitted in OOS predict() inputs.
ALLOWED_PREDICT_FEATURE_FIELDS: frozenset[str] = frozenset(
    {
        "date",
        "asof_date",
        "bar_date",
        "symbol",
        "security_id",
        "decision_time",
        "available_at",
        "published_at",
        "retrieved_at",
        "revision_no",
        "open",
        "high",
        "low",
        "close",
        "volume",
        "adv_usd_20d",
        "spread_pct",
        "spread_bps",
        "market_cap_usd",
        "arfez_score",
        "regime",
        "sector",
        "momentum_20d",
        "vol_20d",
        "atr_14",
    }
)

# Explicit denylist of realized returns, labels, targets, and future-derived fields.
FORBIDDEN_TARGET_AND_FUTURE_FIELDS: frozenset[str] = frozenset(
    {
        "raw_return",
        "strategy_return",
        "total_return",
        "return",
        "forward_return",
        "next_return",
        "future_return",
        "realized_return",
        "target",
        "label",
        "y",
        "label_end_date",
        "label_end_time",
        "net_return",
        "gross_return",
        "outcome",
        "next_close",
        "future_close",
        "exit_price",
        "fwd_ret",
        "fwd_return",
        "ret_1d",
        "ret_5d",
        "ret_20d",
    }
)

# Explicit allowlist of valid evaluation target fields (Round 4.2 P0-3).
# Causal features such as 'close', 'volume', 'arfez_score' and unknown names are strictly rejected.
ALLOWED_TARGET_FIELDS: frozenset[str] = frozenset(
    {
        "raw_return",
        "total_return",
        "forward_return",
        "strategy_return",
        "label",
        "y",
    }
)

_FORBIDDEN_KEY_PREFIXES = ("label_", "target_", "forward_", "future_", "realized_", "fwd_", "next_")
_FORBIDDEN_PARAM_NAME_TOKENS = ("hash", "nonce", "fp", "fingerprint", "cutoff", "date", "counter", "uuid", "seed", "token", "timestamp")
_FORBIDDEN_PRED_OUTPUT_KEYS = frozenset({"net_return", "gross_return", "realized_return", "raw_return", "total_return", "forward_return"})


def _validate_target_field(target_field: str) -> str:
    tf = str(target_field or "").strip()
    if not tf or tf not in ALLOWED_TARGET_FIELDS:
        raise LookaheadError(f"INVALID_OR_DISALLOWED_TARGET_FIELD:{tf or '<empty>'}")
    return tf


def _is_forbidden_field(key: str) -> bool:
    lk = key.strip().lower()
    return lk in FORBIDDEN_TARGET_AND_FUTURE_FIELDS or lk.startswith(_FORBIDDEN_KEY_PREFIXES)


def _is_scalar(val: Any) -> bool:
    return val is None or isinstance(val, (str, int, float, bool))


def _row_date(row: Dict[str, Any]) -> str:
    return str(row.get("date") or row.get("asof_date") or "").strip()


def _row_entity_key(row: Dict[str, Any]) -> str:
    ent = row.get("security_id") or row.get("symbol")
    return str(ent).strip().upper() if ent not in (None, "") else "__SINGLE__"


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _resolve_feature_allowlist(feature_fields: Optional[Sequence[str]]) -> frozenset[str]:
    if feature_fields is None:
        return ALLOWED_PREDICT_FEATURE_FIELDS
    resolved: Set[str] = {"date", "asof_date", "symbol", "security_id", "decision_time", "available_at"}
    for f in feature_fields:
        fname = str(f).strip()
        if not fname:
            continue
        if _is_forbidden_field(fname):
            raise LookaheadError(f"FORBIDDEN_FEATURE_FIELD_REQUESTED:{fname}")
        if fname not in ALLOWED_PREDICT_FEATURE_FIELDS:
            raise LookaheadError(f"UNALLOWLISTED_FEATURE_FIELD_REQUESTED:{fname}")
        resolved.add(fname)
    return frozenset(resolved)


def _build_isolated_oos_view(
    test_rows: Sequence[Dict[str, Any]],
    *,
    allowlist: frozenset[str],
    target_field: str = "raw_return",
    reject_unknown_fields: bool = True,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[str], List[str]]:
    """Strictly separate causal OOS feature view from isolated realized evaluation labels.

    Returns:
      (oos_features, eval_labels, stripped_forbidden_fields, dropped_unknown_fields)
    """
    validated_target = _validate_target_field(target_field)
    effective_allowlist = allowlist - {validated_target}

    oos_features: List[Dict[str, Any]] = []
    eval_labels: List[Dict[str, Any]] = []
    stripped_forbidden: Set[str] = set()
    dropped_unknown: Set[str] = set()

    for r in test_rows:
        feat: Dict[str, Any] = {}
        for k, v in r.items():
            if k == validated_target or _is_forbidden_field(k):
                stripped_forbidden.add(str(k))
                continue
            if k not in effective_allowlist:
                dropped_unknown.add(str(k))
                if reject_unknown_fields:
                    raise LookaheadError(f"UNKNOWN_OOS_FIELD_REJECTED:{k}")
                continue
            # Block nested containers inside allowlisted keys (prevents hidden future payloads)
            if not _is_scalar(v):
                dropped_unknown.add(f"{k}:non_scalar")
                if reject_unknown_fields:
                    raise LookaheadError(f"NON_SCALAR_OOS_FEATURE_REJECTED:{k}")
                continue
            feat[k] = v

        # Isolate realized target strictly for runner-side post-prediction evaluation.
        raw_target = r.get(validated_target)
        realized_ret = float(raw_target) if raw_target is not None else 0.0
        oos_features.append(feat)
        eval_labels.append(
            {
                "date": _row_date(r),
                "entity": _row_entity_key(r),
                "target_field": validated_target,
                "realized_return": realized_ret,
                "has_realized_return": raw_target is not None,
            }
        )
    return oos_features, eval_labels, sorted(stripped_forbidden), sorted(dropped_unknown)


def _split_train_features_and_labels(
    train_rows: Sequence[Dict[str, Any]],
    *,
    allowlist: frozenset[str],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Build explicit deep-copied separated train_features and train_labels audit views."""
    feats: List[Dict[str, Any]] = []
    labels: List[Dict[str, Any]] = []
    for r in train_rows:
        f_row = {k: v for k, v in r.items() if k in allowlist and _is_scalar(v)}
        l_row = {k: v for k, v in r.items() if _is_forbidden_field(k)}
        feats.append(f_row)
        labels.append(l_row)
    return feats, labels


def _validate_and_score_predictions(
    preds: Sequence[Dict[str, Any]],
    oos_features: Sequence[Dict[str, Any]],
    eval_labels: Sequence[Dict[str, Any]],
    *,
    fold_num: int,
) -> Tuple[List[str], List[float], List[float]]:
    """Fail-closed validation of causal strategy outputs and isolated realized-return scoring."""
    if len(preds) != len(oos_features):
        raise ValueError(
            f"Fold {fold_num} predict() returned {len(preds)} rows for {len(oos_features)} feature inputs"
        )
    date_buckets: Dict[str, List[float]] = defaultdict(list)
    positions_vec: List[float] = []
    for p, feat, lbl in zip(preds, oos_features, eval_labels):
        if not isinstance(p, dict):
            raise LookaheadError(f"Fold {fold_num} predict() output item must be a dict")
        bad_keys = [k for k in p.keys() if str(k).lower() in _FORBIDDEN_PRED_OUTPUT_KEYS]
        if bad_keys:
            raise LookaheadError(
                f"STRATEGY_RETURNED_REALIZED_RETURN_FORBIDDEN: fold={fold_num} keys={sorted(bad_keys)}"
            )
        p_date = str(p.get("date") or feat.get("date") or feat.get("asof_date") or "").strip()
        if p_date != lbl["date"]:
            raise LookaheadError(f"Fold {fold_num} predict() date mismatch: got={p_date} expected={lbl['date']}")

        raw_pos = None
        for key in ("position", "signal", "weight"):
            if key in p and p[key] is not None:
                raw_pos = p[key]
                break
        if raw_pos is None:
            raise LookaheadError(
                f"Fold {fold_num} predict() must emit causal 'position', 'signal', or 'weight' (never realized 'net_return')"
            )
        if isinstance(raw_pos, bool) or not isinstance(raw_pos, (int, float)) or not math.isfinite(float(raw_pos)):
            raise LookaheadError(f"Fold {fold_num} predict() position must be a finite number, got {raw_pos!r}")
        pos = float(raw_pos)
        if pos < -1.0 or pos > 1.0:
            raise LookaheadError(f"Fold {fold_num} predict() position out of [-1.0, 1.0] bounds: {pos}")
        if not lbl["has_realized_return"]:
            raise ValueError(f"Fold {fold_num} evaluation label missing realized return for {lbl['date']}:{lbl['entity']}")

        positions_vec.append(pos)
        # Runner computes realized return STRICTLY after predict() completes.
        date_buckets[lbl["date"]].append(pos * float(lbl["realized_return"]))

    fold_oos_dates = sorted(date_buckets.keys())
    fold_rets = [sum(date_buckets[d]) / len(date_buckets[d]) for d in fold_oos_dates]
    return fold_oos_dates, fold_rets, positions_vec


def _validate_learned_parameters(raw_params: Any) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """Validate structured finite numeric learned model parameters (reject hashes/nonces/strings/dates)."""
    if raw_params is None:
        return False, None, "PARAMS_NOT_EXPOSED_UNVERIFIED"
    if not isinstance(raw_params, dict) or len(raw_params) == 0:
        return False, None, "PARAMS_EMPTY_OR_INVALID"
    clean: Dict[str, Any] = {}
    for k, v in raw_params.items():
        ks = str(k).strip()
        lk = ks.lower()
        if not ks or any(tok in lk for tok in _FORBIDDEN_PARAM_NAME_TOKENS):
            return False, None, f"PARAMS_DISALLOWED_KEY:{ks}"
        if isinstance(v, bool):
            return False, None, f"PARAMS_BOOL_NOT_ALLOWED:{ks}"
        if isinstance(v, (int, float)):
            fv = float(v)
            if not math.isfinite(fv):
                return False, None, f"PARAMS_NON_FINITE:{ks}"
            clean[ks] = round(fv, 12)
        elif isinstance(v, list) and len(v) > 0:
            nums: List[float] = []
            for item in v:
                if isinstance(item, bool) or not isinstance(item, (int, float)) or not math.isfinite(float(item)):
                    return False, None, f"PARAMS_LIST_NON_NUMERIC:{ks}"
                nums.append(round(float(item), 12))
            clean[ks] = nums
        else:
            return False, None, f"PARAMS_NON_NUMERIC_VALUE:{ks}"
    return True, clean, "OK"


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


def _perturb_train_rows(
    train_rows: Sequence[Dict[str, Any]],
    *,
    mode: str,
    seed: int,
) -> Tuple[List[Dict[str, Any]], bool]:
    """Deterministically perturb numeric target/return fields using non-trivial scale+shift modes.

    mode='SCALE_SHIFT_POS': preserves sign of positive mean (defeats naive `mean < 0` detectors).
    mode='INVERT_SHIFT': reverses target distribution (must change real learned predictions).
    """
    rng = random.Random(seed)
    scale = (1.25 + rng.random() * 0.35) if mode == "SCALE_SHIFT_POS" else -(1.10 + rng.random() * 0.35)
    shift = (0.0015 + rng.random() * 0.0020) if mode == "SCALE_SHIFT_POS" else -(0.0025 + rng.random() * 0.0030)
    perturbed: List[Dict[str, Any]] = []
    changed = False
    for row in train_rows:
        nr = copy.deepcopy(row)
        for field in _PERTURB_TARGET_FIELDS:
            val = nr.get(field)
            if isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(float(val)):
                fval = float(val)
                if field == "close":
                    new_val = (fval * 1.13 + 2.5) if mode == "SCALE_SHIFT_POS" else (fval * 0.55 - 1.0)
                else:
                    new_val = fval * scale + shift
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
        """Split observations by unique trading dates while keeping cross-sectional panel rows intact."""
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
            oos_end_idx = oos_start_idx + self.oos_window

            is_dates = unique_dates[raw_is_start:raw_is_end]
            oos_dates = unique_dates[oos_start_idx:oos_end_idx]
            oos_start_date = oos_dates[0]
            oos_end_date = oos_dates[-1]

            raw_is_slice: List[Dict[str, Any]] = []
            for d in is_dates:
                raw_is_slice.extend(sorted(by_date[d], key=_row_entity_key))
            oos_slice: List[Dict[str, Any]] = []
            for d in oos_dates:
                oos_slice.extend(sorted(by_date[d], key=_row_entity_key))

            fallback_purge_cutoff_idx = max(0, oos_start_idx - max(self.label_horizon_bars, 0))

            purged_is: List[Dict[str, Any]] = []
            purged_count = 0
            embargo_removed_count = 0
            embargo_removed_dates: Set[str] = set()

            for r in raw_is_slice:
                r_date = _row_date(r)
                r_idx = date_to_idx[r_date]

                if r_date in prior_embargoed_dates:
                    embargo_removed_count += 1
                    embargo_removed_dates.add(r_date)
                    continue

                lbl_end = r.get("label_end_date") or r.get("label_end_time")
                if lbl_end is not None:
                    if str(lbl_end)[:10] >= oos_start_date:
                        purged_count += 1
                        continue
                elif self.label_horizon_bars > 0 and r_idx >= fallback_purge_cutoff_idx:
                    purged_count += 1
                    continue

                purged_is.append(r)

            this_fold_embargo_end = min(n_dates, oos_end_idx + self.embargo_bars)
            this_fold_embargo_dates = unique_dates[oos_end_idx:this_fold_embargo_end]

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
    """Executes PIT-enforced, OOS-isolated, parameter-verified walk-forward validation."""

    def __init__(self, splitter: Optional[PurgedEmbargoSplitter] = None) -> None:
        self.splitter = splitter or PurgedEmbargoSplitter()

    def run(
        self,
        rows: Sequence[Dict[str, Any]],
        *,
        strategy_factory: Optional[Callable[[], FoldStrategy]] = None,
        feature_fields: Optional[Sequence[str]] = None,
        reject_unknown_oos_fields: bool = True,
        target_field: str = "raw_return",
        universe_status: str = "LIMITED_DATA",
        survivorship_evidence: Optional[Dict[str, Any]] = None,
        membership_rows: Optional[Sequence[Dict[str, Any]]] = None,
        delisting_rows: Optional[Sequence[Dict[str, Any]]] = None,
        corporate_action_rows: Optional[Sequence[Dict[str, Any]]] = None,
        trusted_provider_registry: Optional[Dict[str, str]] = None,
        allow_test_registry: bool = False,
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

        validated_target_field = _validate_target_field(target_field)
        allowlist = _resolve_feature_allowlist(feature_fields) - {validated_target_field}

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
        fold_param_hashes: List[str] = []
        all_fresh_instances = True
        all_fingerprints_valid = True
        all_train_hashes_distinct = True
        all_params_valid = True
        all_deterministic_repeat = True
        all_params_sensitive_pos = True
        all_params_sensitive_inv = True
        all_preds_sensitive = True
        all_perturbable = True
        seen_train_hashes: Set[str] = set()

        stripped_forbidden_all: Set[str] = set()
        dropped_unknown_all: Set[str] = set()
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

            # Strict PIT check on both FIT and PREDICT slices
            try:
                verify_slice_pit(train_rows, cutoff_decision_time=oos_cut_dt, stage="FIT")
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

            # Separate train features/labels (audit view) and OOS features / isolated eval labels
            train_feats_sep, train_labels_sep = _split_train_features_and_labels(train_rows, allowlist=allowlist)

            if precomputed_mode:
                date_buckets: Dict[str, List[float]] = defaultdict(list)
                for r in test_rows:
                    ret_val = float(r["strategy_return"] if "strategy_return" in r else r["raw_return"])
                    date_buckets[_row_date(r)].append(ret_val)
                fold_oos_dates = sorted(date_buckets.keys())
                fold_rets = [sum(date_buckets[d]) / len(date_buckets[d]) for d in fold_oos_dates]
                fp_str = "PRECOMPUTED_REPLAY_NO_RETRAIN"
                inst_fresh = False
                fp_valid = False
                params_valid = False
                params_reason = "PRECOMPUTED_REPLAY"
                det_repeat_ok = False
                sens_pos_ok = False
                sens_inv_ok = False
                preds_sens_ok = False
                probe_status = "UNVERIFIED_PRECOMPUTED_REPLAY"
                inst_hash = None
                oos_stripped: List[str] = []
                oos_dropped: List[str] = []
            else:
                assert strategy_factory is not None
                oos_features, eval_labels, oos_stripped, oos_dropped = _build_isolated_oos_view(
                    test_rows,
                    allowlist=allowlist,
                    target_field=validated_target_field,
                    reject_unknown_fields=reject_unknown_oos_fields,
                )
                stripped_forbidden_all.update(oos_stripped)
                dropped_unknown_all.update(oos_dropped)

                strategy = strategy_factory()
                inst_fresh = all(strategy is not prev for prev in seen_instances)
                if not inst_fresh:
                    all_fresh_instances = False
                seen_instances.append(strategy)
                inst_hash = hashlib.sha256(
                    f"fold:{f['fold']}:idx:{len(seen_instances)}:{id(strategy)}".encode("utf-8")
                ).hexdigest()[:16]

                is_cutoff_date = str(f["is_end"])
                train_copy = copy.deepcopy(train_rows)
                for tr in train_copy:
                    if _row_date(tr) >= oos_start_str:
                        raise LookaheadError(f"Fold {f['fold']} fit() received OOS date >= {oos_start_str}")
                strategy.fit(train_copy, is_cutoff_date=is_cutoff_date)

                raw_fp = strategy.get_artifact_fingerprint()
                fp_str = str(raw_fp).strip() if raw_fp is not None else ""
                fp_valid = bool(fp_str) and fp_str.upper() not in ("UNFITTED", "STATIC", "NONE")
                if not fp_valid:
                    all_fingerprints_valid = False
                fold_fingerprints.append(fp_str)

                # Validate structured finite numeric learned parameters (never trust fingerprint alone)
                raw_params = strategy.get_learned_parameters() if hasattr(strategy, "get_learned_parameters") else None
                params_valid, clean_params, params_reason = _validate_learned_parameters(raw_params)
                if not params_valid:
                    all_params_valid = False
                else:
                    fold_param_hashes.append(_sha256_canonical(clean_params))

                # Call predict() STRICTLY with isolated allowlisted OOS features (zero future returns/labels!)
                preds = strategy.predict(copy.deepcopy(oos_features))
                fold_oos_dates, fold_rets, positions_vec = _validate_and_score_predictions(
                    preds,
                    oos_features,
                    eval_labels,
                    fold_num=f["fold"],
                )

                # Probe 1: Determinism / Repeatability on fresh instance (parameters + predictions)
                s_repeat = strategy_factory()
                if s_repeat is strategy:
                    det_repeat_ok = False
                    all_fresh_instances = False
                else:
                    s_repeat.fit(copy.deepcopy(train_rows), is_cutoff_date=is_cutoff_date)
                    p_rep_ok, p_rep_clean, _ = _validate_learned_parameters(
                        s_repeat.get_learned_parameters() if hasattr(s_repeat, "get_learned_parameters") else None
                    )
                    preds_rep = s_repeat.predict(copy.deepcopy(oos_features))
                    _, _, pos_rep = _validate_and_score_predictions(
                        preds_rep, oos_features, eval_labels, fold_num=f["fold"]
                    )
                    det_repeat_ok = (
                        params_valid
                        and p_rep_ok
                        and (p_rep_clean == clean_params)
                        and (pos_rep == positions_vec)
                    )
                if not det_repeat_ok:
                    all_deterministic_repeat = False

                # Probe 2: Dual non-trivial target perturbations (positive-preserving & sign-inverting)
                pert_pos, has_sig_pos = _perturb_train_rows(train_rows, mode="SCALE_SHIFT_POS", seed=seed + f["fold"] * 17)
                pert_inv, has_sig_inv = _perturb_train_rows(train_rows, mode="INVERT_SHIFT", seed=seed + f["fold"] * 31)
                if not (has_sig_pos and has_sig_inv):
                    all_perturbable = False
                    sens_pos_ok = False
                    sens_inv_ok = False
                    preds_sens_ok = False
                    probe_status = "UNVERIFIED_NO_PERTURBABLE_SIGNAL"
                elif not params_valid:
                    sens_pos_ok = False
                    sens_inv_ok = False
                    preds_sens_ok = False
                    probe_status = "UNVERIFIED"
                else:
                    s_pos = strategy_factory()
                    s_inv = strategy_factory()
                    if s_pos is strategy or s_inv is strategy or s_pos is s_inv:
                        sens_pos_ok = False
                        sens_inv_ok = False
                        preds_sens_ok = False
                        all_fresh_instances = False
                        probe_status = "FAILED_SINGLETON_INSTANCE"
                    else:
                        s_pos.fit(pert_pos, is_cutoff_date=is_cutoff_date)
                        ok_p, clean_pos, _ = _validate_learned_parameters(s_pos.get_learned_parameters())
                        sens_pos_ok = ok_p and (clean_pos != clean_params)

                        s_inv.fit(pert_inv, is_cutoff_date=is_cutoff_date)
                        ok_i, clean_inv, _ = _validate_learned_parameters(s_inv.get_learned_parameters())
                        preds_inv = s_inv.predict(copy.deepcopy(oos_features))
                        _, _, pos_inv = _validate_and_score_predictions(
                            preds_inv, oos_features, eval_labels, fold_num=f["fold"]
                        )
                        sens_inv_ok = ok_i and (clean_inv != clean_params) and (clean_inv != clean_pos)
                        # Real target-trained models MUST alter OOS predictions when training labels invert
                        preds_sens_ok = pos_inv != positions_vec
                        probe_status = (
                            "VERIFIED"
                            if (det_repeat_ok and sens_pos_ok and sens_inv_ok and preds_sens_ok)
                            else "UNVERIFIED_FAILED_PARAM_OR_PRED_PROBE"
                        )
                if not sens_pos_ok:
                    all_params_sensitive_pos = False
                if not sens_inv_ok:
                    all_params_sensitive_inv = False
                if not preds_sens_ok:
                    all_preds_sensitive = False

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
                    "train_feature_count": len(train_feats_sep),
                    "train_label_count": len(train_labels_sep),
                    "oos_count": len(test_rows),
                    "oos_unique_dates": len(fold_oos_dates),
                    "oos_stripped_forbidden_fields": oos_stripped,
                    "oos_dropped_unknown_fields": oos_dropped,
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
                    "learned_params_valid": params_valid,
                    "learned_params_reason": params_reason,
                    "deterministic_repeat_ok": det_repeat_ok,
                    "params_sensitive_pos_ok": sens_pos_ok,
                    "params_sensitive_inv_ok": sens_inv_ok,
                    "preds_sensitive_inv_ok": preds_sens_ok,
                    "retrain_probe_status": probe_status,
                    "oos_sharpe": round(_annualized_sharpe(fold_rets), 4),
                    "oos_max_dd": round(_max_drawdown(fold_rets), 4),
                }
            )

        # Evidence-based retraining verification (fingerprint NEVER sufficient alone)
        if precomputed_mode:
            retrained_verified = False
            retrain_verification_status = "UNVERIFIED"
            proof_strength = "NONE_PRECOMPUTED_REPLAY"
            distinct_params_ok = False
        else:
            distinct_params_ok = (len(folds) == 1 and all_params_valid) or (
                all_params_valid and len(set(fold_param_hashes)) > 1
            )
            retrained_verified = (
                all_fresh_instances
                and all_fingerprints_valid
                and all_train_hashes_distinct
                and all_params_valid
                and distinct_params_ok
                and all_deterministic_repeat
                and all_perturbable
                and all_params_sensitive_pos
                and all_params_sensitive_inv
                and all_preds_sensitive
            )
            retrain_verification_status = (
                "VERIFIED_EMPIRICAL_PARAM_AND_PRED_PROBES" if retrained_verified else "UNVERIFIED"
            )
            proof_strength = (
                "EMPIRICAL_PARAM_AND_PRED_PROBES" if retrained_verified else "UNVERIFIED"
            )

        if precomputed_mode:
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

        all_dates = sorted({_row_date(r) for r in ordered if _row_date(r)})
        actual_range = [all_dates[0], all_dates[-1]] if all_dates else None
        survivorship_audit = verify_survivorship_evidence(
            universe_status=universe_status,
            survivorship_evidence=survivorship_evidence,
            dataset_rows=ordered,
            membership_rows=membership_rows,
            delisting_rows=delisting_rows,
            corporate_action_rows=corporate_action_rows,
            actual_date_range=actual_range,
            trusted_provider_registry=trusted_provider_registry,
            allow_test_registry=allow_test_registry,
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
            "predict_feature_allowlist": sorted(allowlist),
            "oos_stripped_forbidden_fields": sorted(stripped_forbidden_all),
            "oos_dropped_unknown_fields": sorted(dropped_unknown_all),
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
            "retrain_verification_status": retrain_verification_status,
            "retrain_evidence": {
                "proof_strength": proof_strength,
                "status": retrain_verification_status,
                "all_fresh_instances": all_fresh_instances,
                "all_fingerprints_valid": all_fingerprints_valid,
                "all_train_hashes_distinct": all_train_hashes_distinct,
                "all_params_valid": (not precomputed_mode) and all_params_valid,
                "distinct_params_across_folds": (not precomputed_mode) and distinct_params_ok,
                "all_deterministic_repeat": (not precomputed_mode) and all_deterministic_repeat,
                "all_perturbable": (not precomputed_mode) and all_perturbable,
                "all_params_sensitive_pos": (not precomputed_mode) and all_params_sensitive_pos,
                "all_params_sensitive_inv": (not precomputed_mode) and all_params_sensitive_inv,
                "all_preds_sensitive": (not precomputed_mode) and all_preds_sensitive,
                "unique_fingerprint_count": len(set(fold_fingerprints)),
                "unique_param_hash_count": len(set(fold_param_hashes)),
                "proof_limitation": (
                    "Empirical black-box parameter and dual-perturbation checks block no-op, hash-only, "
                    "constant-prediction, and naive sign-detector strategies, but are not cryptographic "
                    "attestation against a maliciously sandbox-evading in-process Python adversary."
                ),
            },
            **audit,
            "live_execution_allowed": False,
        }
        out["validation_sha256"] = _sha256_canonical(out)
        return out
