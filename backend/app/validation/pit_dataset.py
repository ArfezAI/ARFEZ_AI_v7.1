"""ARFEZ AI v7.1 — P0-5 PIT-Safe Dataset Builder & Reproducible SHA-256 Manifest.

Reuses read-only arfez_repo/arfez/core/pit_guard.py without modifying it.
"""
from __future__ import annotations

import hashlib
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

_ARFEZ_ROOT = str(Path(__file__).resolve().parents[3] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)

from arfez.core.pit_guard import filter_pit_records
from backend.app.contracts import parse_utc_datetime
from backend.app.validation.pit_contract_checks import (
    PITViolationError,
    select_latest_pit_revision,
    validate_pit_bar_invariants,
)


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


@dataclass(frozen=True)
class PitDataset:
    rows: Tuple[Dict[str, Any], ...]
    manifest: Dict[str, Any] = field(default_factory=dict)

    @property
    def dataset_sha256(self) -> str:
        return str(self.manifest.get("dataset_sha256", ""))

    @property
    def universe_status(self) -> str:
        return str(self.manifest.get("universe_status", "LIMITED_DATA"))


def resolve_universe_members_pit(
    membership_rows: Sequence[Dict[str, Any]],
    index_code: str,
    asof_date: str,
    decision_time: datetime,
) -> Tuple[Optional[set[str]], str]:
    """Return active security_ids for index_code at asof_date visible at decision_time.

    If membership_rows has no rows for index_code, returns (None, 'LIMITED_DATA').
    """
    scoped = [r for r in membership_rows if str(r.get("index_code", "")).upper() == index_code.upper()]
    if not scoped:
        return None, "LIMITED_DATA"

    visible = filter_pit_records(
        scoped,
        decision_time,
        ts_key="available_at",
        strict=True,
        require_timezone=True,
    )
    active: set[str] = set()
    for row in visible:
        eff_from = str(row.get("effective_from", ""))
        eff_to = row.get("effective_to")
        if eff_from <= asof_date and (eff_to is None or str(eff_to) >= asof_date):
            active.add(str(row["security_id"]))
    return active, "SURVIVORSHIP_FREE"


def verify_survivorship_evidence(
    *,
    universe_status: str,
    survivorship_evidence: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Verify survivorship-free claim using traceable evidence — never trust bare strings.

    Returns a structured audit dict with `verified: bool`, `status: str`, and `missing_requirements`.
    """
    req_status = str(universe_status or "LIMITED_DATA").strip().upper()
    if req_status != "SURVIVORSHIP_FREE":
        return {
            "verified": False,
            "requested_status": req_status,
            "status": "LIMITED_DATA" if req_status == "LIMITED_DATA" else "NOT_VERIFIED",
            "source": None,
            "index_code": None,
            "date_range": None,
            "membership_row_count": 0,
            "delisting_coverage_verified": False,
            "corporate_actions_verified": False,
            "provider_verification_status": "NOT_PROVIDED",
            "dataset_sha256": None,
            "missing_requirements": ["universe_status_not_survivorship_free"],
        }

    if not isinstance(survivorship_evidence, dict) or not survivorship_evidence:
        return {
            "verified": False,
            "requested_status": req_status,
            "status": "NOT_VERIFIED_STRING_CLAIM_ONLY",
            "source": None,
            "index_code": None,
            "date_range": None,
            "membership_row_count": 0,
            "delisting_coverage_verified": False,
            "corporate_actions_verified": False,
            "provider_verification_status": "DATA_UNAVAILABLE",
            "dataset_sha256": None,
            "missing_requirements": ["survivorship_evidence_missing"],
        }

    missing: List[str] = []
    ev_status = str(survivorship_evidence.get("universe_status") or "").strip().upper()
    if ev_status != "SURVIVORSHIP_FREE":
        missing.append("evidence_universe_status_not_survivorship_free")

    index_code = str(survivorship_evidence.get("index_code") or "").strip().upper() or None
    if not index_code:
        missing.append("index_code_missing")

    source = str(survivorship_evidence.get("source") or "").strip() or None
    if not source or source.upper() in ("CALLER_CLAIM", "UNVERIFIED", "UNKNOWN", "NONE", "FAKE"):
        missing.append("verified_source_missing")

    date_range = survivorship_evidence.get("date_range")
    asof_date = str(survivorship_evidence.get("asof_date") or "").strip() or None
    has_valid_date = (
        (isinstance(date_range, (list, tuple)) and len(date_range) == 2 and all(bool(str(x).strip()) for x in date_range))
        or bool(asof_date)
    )
    if not has_valid_date:
        missing.append("date_scope_missing")

    raw_mcount = survivorship_evidence.get("membership_row_count")
    mcount = int(raw_mcount) if (isinstance(raw_mcount, int) and not isinstance(raw_mcount, bool)) else 0
    if mcount <= 0:
        missing.append("membership_row_count_must_be_positive")

    delist_ok = survivorship_evidence.get("delisting_coverage_verified") is True
    if not delist_ok:
        missing.append("delisting_coverage_not_verified")

    ca_ok = survivorship_evidence.get("corporate_actions_verified") is True
    if not ca_ok:
        missing.append("corporate_actions_not_verified")

    prov_status = str(survivorship_evidence.get("provider_verification_status") or "NOT_VERIFIED").strip().upper()
    if prov_status != "VERIFIED":
        missing.append(f"provider_verification_status:{prov_status}")

    sha = str(survivorship_evidence.get("dataset_sha256") or "").strip().lower() or None
    is_valid_sha = bool(sha) and len(sha) == 64 and all(c in "0123456789abcdef" for c in sha)
    if not is_valid_sha:
        missing.append("valid_dataset_sha256_missing")

    verified = len(missing) == 0
    if verified:
        final_status = "VERIFIED_SURVIVORSHIP_FREE"
    elif prov_status in ("DATA_UNAVAILABLE", "LICENSE_BLOCKED"):
        final_status = prov_status
    else:
        final_status = "NOT_VERIFIED"

    return {
        "verified": verified,
        "requested_status": req_status,
        "status": final_status,
        "source": source,
        "index_code": index_code,
        "date_range": list(date_range) if isinstance(date_range, (list, tuple)) else ([asof_date, asof_date] if asof_date else None),
        "membership_row_count": mcount,
        "delisting_coverage_verified": delist_ok,
        "corporate_actions_verified": ca_ok,
        "provider_verification_status": prov_status,
        "dataset_sha256": sha,
        "missing_requirements": missing,
    }


class PitDatasetBuilder:
    """Builds immutable, SHA-256-fingerprinted datasets enforcing feature_max_available_at <= decision_time."""

    def build(
        self,
        records: Sequence[Dict[str, Any]],
        *,
        index_code: str = "SP500",
        membership_rows: Sequence[Dict[str, Any]] = (),
        corporate_action_rows: Sequence[Dict[str, Any]] = (),
        source: str = "LOCAL_UNVERIFIED_INPUT",
        provider_verification_status: str = "NOT_VERIFIED",
        delisting_coverage_verified: bool = False,
        decision_time_fn: Optional[Callable[[str], datetime]] = None,
        require_retrieved_at: bool = True,
        fail_on_future_leak: bool = True,
    ) -> PitDataset:
        if not records:
            raise PITViolationError("PIT_DATASET_EMPTY")

        # Group by asof_date (chronological)
        dates = sorted({str(r.get("asof_date") or r.get("bar_date") or "").strip() for r in records})
        if "" in dates:
            raise PITViolationError("PIT_MISSING_ASOF_DATE")

        def _default_decision_time(d_str: str) -> datetime:
            return parse_utc_datetime(f"{d_str}T23:59:59+00:00", "decision_time")

        dt_fn = decision_time_fn or _default_decision_time
        final_rows: List[Dict[str, Any]] = []
        max_lag_sec = 0.0
        universe_statuses: set[str] = set()
        revisions_seen: List[Tuple[str, str, int]] = []
        violations = 0

        for d_str in dates:
            dec_dt = dt_fn(d_str)
            if dec_dt.tzinfo is None:
                raise PITViolationError("PIT_DECISION_TIME_TIMEZONE_MISSING")
            dec_utc = dec_dt.astimezone(timezone.utc)

            day_candidates = [r for r in records if str(r.get("asof_date") or r.get("bar_date")) == d_str]
            for raw in day_candidates:
                norm = validate_pit_bar_invariants(raw, decision_time=None, require_retrieved_at=require_retrieved_at)
                avl_dt = parse_utc_datetime(norm["available_at"], "available_at")
                if avl_dt > dec_utc:
                    violations += 1
                    if fail_on_future_leak:
                        raise PITViolationError(
                            f"PIT_FUTURE_LEAK:{norm.get('symbol')}:{d_str}:"
                            f"{avl_dt.isoformat()}>{dec_utc.isoformat()}"
                        )

            selected = select_latest_pit_revision(
                day_candidates,
                dec_utc,
                key_fields=("security_id", "asof_date"),
            )
            members, u_status = resolve_universe_members_pit(membership_rows, index_code, d_str, dec_utc)
            universe_statuses.add(u_status)

            for row in selected:
                sec_id = str(row.get("security_id") or row.get("symbol"))
                if members is not None and sec_id not in members:
                    continue
                avl_dt = parse_utc_datetime(row["available_at"], "available_at")
                pub_dt = parse_utc_datetime(row["published_at"], "published_at")
                lag_sec = max(0.0, (avl_dt - pub_dt).total_seconds())
                if lag_sec > max_lag_sec:
                    max_lag_sec = lag_sec

                label_end = row.get("label_end_time")
                if label_end is not None:
                    lbl_dt = parse_utc_datetime(str(label_end), "label_end_time")
                    if lbl_dt <= dec_utc:
                        raise PITViolationError(
                            f"PIT_LABEL_END_NOT_AFTER_DECISION:{sec_id}:{lbl_dt.isoformat()}<={dec_utc.isoformat()}"
                        )

                out_row = dict(row)
                out_row["decision_time"] = dec_utc.isoformat()
                out_row["feature_max_available_at"] = row["available_at"]
                final_rows.append(out_row)
                revisions_seen.append((sec_id, d_str, int(row["revision_no"])))

        final_rows.sort(key=lambda r: (str(r.get("asof_date")), str(r.get("security_id") or r.get("symbol"))))
        scoped_members = [r for r in membership_rows if str(r.get("index_code", "")).upper() == index_code.upper()]
        overall_universe_status = (
            "SURVIVORSHIP_FREE"
            if universe_statuses == {"SURVIVORSHIP_FREE"}
            else "LIMITED_DATA"
        )
        manifest_body: Dict[str, Any] = {
            "index_code": index_code.upper(),
            "source": str(source).strip(),
            "provider_verification_status": str(provider_verification_status).strip().upper(),
            "universe_status": overall_universe_status,
            "membership_row_count": len(scoped_members),
            "corporate_action_row_count": len(corporate_action_rows),
            "corporate_actions_verified": len(corporate_action_rows) > 0 and str(provider_verification_status).upper() == "VERIFIED",
            "delisting_coverage_verified": bool(delisting_coverage_verified) and str(provider_verification_status).upper() == "VERIFIED",
            "date_range": [dates[0], dates[-1]],
            "row_count": len(final_rows),
            "pit_max_lag_sec": round(max_lag_sec, 3),
            "pit_violations_count": violations,
            "revision_count": len(revisions_seen),
            "rows_sha256": _sha256_canonical(final_rows),
        }
        manifest_body["dataset_sha256"] = _sha256_canonical(manifest_body)
        return PitDataset(rows=tuple(final_rows), manifest=manifest_body)
