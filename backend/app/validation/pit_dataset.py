"""ARFEZ AI v7.1 — P0-5 PIT-Safe Dataset Builder, SHA-256 Integrity & Verifiable Survivorship Proof.

Reuses read-only arfez_repo/arfez/core/pit_guard.py without modifying it.
Never trusts bare strings, fabricated hashes, wrong date ranges, or caller self-attestation.
"""
from __future__ import annotations

import hashlib
import hmac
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

# Authoritative registry of external providers whose survivorship-free attestations
# can be cryptographically verified. Intentionally EMPTY until real signed external
# provider keys are provisioned in a secret store.
TRUSTED_SURVIVORSHIP_PROVIDERS: Dict[str, str] = {}

_DISALLOWED_SOURCE_TOKENS = frozenset({"CALLER_CLAIM", "UNVERIFIED", "UNKNOWN", "NONE", "FAKE", "LOCAL_UNVERIFIED_INPUT"})


def _sha256_canonical(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _extract_row_date(row: Dict[str, Any]) -> str:
    return str(row.get("date") or row.get("asof_date") or row.get("bar_date") or "").strip()


def _extract_row_entity(row: Dict[str, Any]) -> str:
    ent = row.get("security_id") or row.get("symbol")
    return str(ent).strip().upper() if ent not in (None, "") else "__SINGLE__"


def compute_dataset_canonical_sha256(rows: Sequence[Dict[str, Any]]) -> str:
    """Compute deterministic canonical SHA-256 over dataset rows ordered by (date, entity)."""
    canonical_rows = sorted(
        (dict(r) for r in rows),
        key=lambda r: (_extract_row_date(r), _extract_row_entity(r)),
    )
    return _sha256_canonical(canonical_rows)


def compute_dataset_date_range(rows: Sequence[Dict[str, Any]]) -> Optional[List[str]]:
    """Return [min_date, max_date] derived directly from actual dataset rows."""
    dates = sorted({d for d in (_extract_row_date(r) for r in rows) if d})
    if not dates:
        return None
    return [dates[0], dates[-1]]


def sign_survivorship_attestation(
    *,
    source: str,
    index_code: str,
    date_range: Sequence[str],
    membership_row_count: int,
    corporate_action_row_count: int,
    delisting_coverage_verified: bool,
    dataset_sha256: str,
    signing_secret: str,
) -> str:
    """Compute HMAC-SHA256 attestation signature over canonical survivorship manifest fields."""
    payload = {
        "source": str(source).strip().upper(),
        "index_code": str(index_code).strip().upper(),
        "date_range": [str(date_range[0]).strip(), str(date_range[1]).strip()],
        "membership_row_count": int(membership_row_count),
        "corporate_action_row_count": int(corporate_action_row_count),
        "delisting_coverage_verified": bool(delisting_coverage_verified),
        "dataset_sha256": str(dataset_sha256).strip().lower(),
    }
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return hmac.new(signing_secret.encode("utf-8"), canonical, hashlib.sha256).hexdigest()


def _is_valid_non_degenerate_sha256(sha: Optional[str]) -> bool:
    if not sha or len(sha) != 64:
        return False
    if not all(c in "0123456789abcdef" for c in sha):
        return False
    # Reject placeholder hashes like "0"*64 or "a"*64
    if len(set(sha)) <= 2:
        return False
    return True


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
    dataset_rows: Optional[Sequence[Dict[str, Any]]] = None,
    membership_rows: Optional[Sequence[Dict[str, Any]]] = None,
    actual_date_range: Optional[Sequence[str]] = None,
    trusted_provider_registry: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Verify survivorship-free claim via canonical SHA-256 recomputation, date match & signed provider attestation.

    Fail-closed guarantees:
      - Bare string 'SURVIVORSHIP_FREE' without evidence is rejected.
      - Caller-supplied provider_verification_status='VERIFIED' is NEVER trusted alone.
      - dataset_sha256 MUST match recomputed SHA-256 of dataset_rows (and degenerate hashes rejected).
      - Manifest date_range MUST match actual dataset date range.
      - Provider MUST exist in trusted_provider_registry and carry a valid HMAC-SHA256 attestation signature.
      - Membership, corporate actions, and delisting coverage MUST be verifiable.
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
            "corporate_action_row_count": 0,
            "delisting_coverage_verified": False,
            "corporate_actions_verified": False,
            "provider_verification_status": "NOT_PROVIDED",
            "provider_signature_verified": False,
            "dataset_sha256": None,
            "recomputed_sha256": None,
            "sha256_verified": False,
            "date_range_verified": False,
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
            "corporate_action_row_count": 0,
            "delisting_coverage_verified": False,
            "corporate_actions_verified": False,
            "provider_verification_status": "DATA_UNAVAILABLE",
            "provider_signature_verified": False,
            "dataset_sha256": None,
            "recomputed_sha256": None,
            "sha256_verified": False,
            "date_range_verified": False,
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
    source_norm = source.upper() if source else ""
    if not source or source_norm in _DISALLOWED_SOURCE_TOKENS:
        missing.append("verified_source_missing")

    # 1. Extract & validate manifest date_range against actual dataset date range
    date_range_raw = survivorship_evidence.get("date_range")
    asof_date = str(survivorship_evidence.get("asof_date") or "").strip() or None
    ev_date_range: Optional[List[str]] = None
    if isinstance(date_range_raw, (list, tuple)) and len(date_range_raw) == 2 and all(bool(str(x).strip()) for x in date_range_raw):
        ev_date_range = [str(date_range_raw[0]).strip(), str(date_range_raw[1]).strip()]
    elif asof_date:
        ev_date_range = [asof_date, asof_date]
    else:
        missing.append("date_scope_missing")

    derived_range: Optional[List[str]] = None
    if dataset_rows is not None and len(dataset_rows) > 0:
        derived_range = compute_dataset_date_range(dataset_rows)
    elif actual_date_range is not None and len(actual_date_range) == 2:
        derived_range = [str(actual_date_range[0]).strip(), str(actual_date_range[1]).strip()]

    date_range_verified = False
    if ev_date_range is None:
        pass
    elif derived_range is None:
        missing.append("actual_dataset_date_range_unavailable")
    elif ev_date_range != derived_range:
        missing.append(f"date_range_mismatch:manifest={ev_date_range}:actual={derived_range}")
    else:
        date_range_verified = True

    # 2. Membership, corporate actions & delisting coverage checks
    raw_mcount = survivorship_evidence.get("membership_row_count")
    mcount = int(raw_mcount) if (isinstance(raw_mcount, int) and not isinstance(raw_mcount, bool)) else 0
    if mcount <= 0:
        missing.append("membership_row_count_must_be_positive")
    elif membership_rows is not None and index_code is not None:
        scoped_actual = [r for r in membership_rows if str(r.get("index_code", "")).upper() == index_code]
        if len(scoped_actual) != mcount:
            missing.append(f"membership_row_count_mismatch:manifest={mcount}:actual={len(scoped_actual)}")

    raw_cacount = survivorship_evidence.get("corporate_action_row_count")
    cacount = int(raw_cacount) if (isinstance(raw_cacount, int) and not isinstance(raw_cacount, bool)) else 0
    if cacount <= 0:
        missing.append("corporate_action_row_count_must_be_positive")

    delist_flag = survivorship_evidence.get("delisting_coverage_verified") is True
    if not delist_flag:
        missing.append("delisting_coverage_not_verified")

    ca_flag = survivorship_evidence.get("corporate_actions_verified") is True
    if not ca_flag:
        missing.append("corporate_actions_not_verified")

    # 3. SHA-256 integrity: MUST reject degenerate hashes and recompute from actual rows
    sha = str(survivorship_evidence.get("dataset_sha256") or "").strip().lower() or None
    recomputed_sha: Optional[str] = None
    sha_verified = False
    if not _is_valid_non_degenerate_sha256(sha):
        missing.append("valid_non_degenerate_dataset_sha256_missing")
    elif dataset_rows is None or len(dataset_rows) == 0:
        missing.append("dataset_rows_required_for_sha256_recomputation")
    else:
        recomputed_rows_sha = compute_dataset_canonical_sha256(dataset_rows)
        # Support either direct canonical row hash OR PitDatasetBuilder manifest hash
        ev_rows_sha = str(survivorship_evidence.get("rows_sha256") or "").strip().lower() or None
        if ev_rows_sha is not None:
            manifest_body = {k: v for k, v in survivorship_evidence.items() if k not in ("dataset_sha256", "provider_attestation_signature")}
            recomputed_manifest_sha = _sha256_canonical(manifest_body)
            recomputed_sha = recomputed_manifest_sha
            if ev_rows_sha != recomputed_rows_sha:
                missing.append("rows_sha256_mismatch")
            elif sha != recomputed_manifest_sha:
                missing.append("dataset_sha256_mismatch")
            else:
                sha_verified = True
        else:
            recomputed_sha = recomputed_rows_sha
            if sha != recomputed_rows_sha:
                missing.append("dataset_sha256_mismatch")
            else:
                sha_verified = True

    # 4. Provider trust & cryptographic attestation (NEVER accept bare caller 'VERIFIED')
    registry = trusted_provider_registry if trusted_provider_registry is not None else TRUSTED_SURVIVORSHIP_PROVIDERS
    norm_registry = {k.strip().upper(): v for k, v in registry.items() if v}
    raw_prov_status = str(survivorship_evidence.get("provider_verification_status") or "NOT_VERIFIED").strip().upper()
    signature = str(survivorship_evidence.get("provider_attestation_signature") or "").strip().lower() or None
    provider_sig_verified = False

    if source_norm not in norm_registry:
        missing.append("provider_not_in_trusted_registry")
    elif not signature or not ev_date_range or not index_code or not sha:
        missing.append("provider_attestation_signature_missing")
    else:
        expected_sig = sign_survivorship_attestation(
            source=source_norm,
            index_code=index_code,
            date_range=ev_date_range,
            membership_row_count=mcount,
            corporate_action_row_count=cacount,
            delisting_coverage_verified=delist_flag,
            dataset_sha256=sha,
            signing_secret=norm_registry[source_norm],
        )
        if not hmac.compare_digest(signature, expected_sig):
            missing.append("provider_attestation_signature_invalid")
        else:
            provider_sig_verified = True

    # Coerce provider verification status honestly: caller claims are ignored without signature.
    if provider_sig_verified and raw_prov_status == "VERIFIED":
        effective_prov_status = "VERIFIED"
    elif raw_prov_status in ("DATA_UNAVAILABLE", "LICENSE_BLOCKED"):
        effective_prov_status = raw_prov_status
    else:
        effective_prov_status = "NOT_VERIFIED"
        if raw_prov_status == "VERIFIED" and not provider_sig_verified:
            missing.append("caller_self_attested_verified_rejected")

    verified = len(missing) == 0 and sha_verified and date_range_verified and provider_sig_verified
    if verified:
        final_status = "VERIFIED_SURVIVORSHIP_FREE"
    elif effective_prov_status in ("DATA_UNAVAILABLE", "LICENSE_BLOCKED"):
        final_status = effective_prov_status
    else:
        final_status = "NOT_VERIFIED"

    return {
        "verified": verified,
        "requested_status": req_status,
        "status": final_status,
        "source": source,
        "index_code": index_code,
        "date_range": ev_date_range,
        "membership_row_count": mcount,
        "corporate_action_row_count": cacount,
        "delisting_coverage_verified": delist_flag and provider_sig_verified,
        "corporate_actions_verified": ca_flag and provider_sig_verified,
        "provider_verification_status": effective_prov_status,
        "provider_signature_verified": provider_sig_verified,
        "dataset_sha256": sha,
        "recomputed_sha256": recomputed_sha,
        "sha256_verified": sha_verified,
        "date_range_verified": date_range_verified,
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
        provider_attestation_signature: Optional[str] = None,
        trusted_provider_registry: Optional[Dict[str, str]] = None,
        decision_time_fn: Optional[Callable[[str], datetime]] = None,
        require_retrieved_at: bool = True,
        fail_on_future_leak: bool = True,
    ) -> PitDataset:
        if not records:
            raise PITViolationError("PIT_DATASET_EMPTY")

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

        final_rows.sort(key=lambda r: (_extract_row_date(r), _extract_row_entity(r)))
        scoped_members = [r for r in membership_rows if str(r.get("index_code", "")).upper() == index_code.upper()]
        overall_universe_status = (
            "SURVIVORSHIP_FREE"
            if universe_statuses == {"SURVIVORSHIP_FREE"}
            else "LIMITED_DATA"
        )
        rows_sha = _sha256_canonical(final_rows)

        # Never allow caller self-attestation of VERIFIED without trusted registry + valid HMAC signature.
        registry = trusted_provider_registry if trusted_provider_registry is not None else TRUSTED_SURVIVORSHIP_PROVIDERS
        norm_registry = {k.strip().upper(): v for k, v in registry.items() if v}
        source_clean = str(source).strip()
        source_norm = source_clean.upper()
        req_prov_status = str(provider_verification_status).strip().upper()

        sig_ok = False
        if (
            req_prov_status == "VERIFIED"
            and source_norm in norm_registry
            and source_norm not in _DISALLOWED_SOURCE_TOKENS
            and provider_attestation_signature
        ):
            # Re-build draft manifest with verified flags strictly to verify HMAC against final dataset_sha256
            draft_manifest = {
                "index_code": index_code.upper(),
                "source": source_clean,
                "provider_verification_status": "VERIFIED",
                "universe_status": overall_universe_status,
                "membership_row_count": len(scoped_members),
                "corporate_action_row_count": len(corporate_action_rows),
                "corporate_actions_verified": len(corporate_action_rows) > 0,
                "delisting_coverage_verified": bool(delisting_coverage_verified),
                "date_range": [dates[0], dates[-1]],
                "row_count": len(final_rows),
                "pit_max_lag_sec": round(max_lag_sec, 3),
                "pit_violations_count": violations,
                "revision_count": len(revisions_seen),
                "rows_sha256": rows_sha,
            }
            draft_sha = _sha256_canonical(draft_manifest)
            expected_sig = sign_survivorship_attestation(
                source=source_norm,
                index_code=index_code.upper(),
                date_range=[dates[0], dates[-1]],
                membership_row_count=len(scoped_members),
                corporate_action_row_count=len(corporate_action_rows),
                delisting_coverage_verified=bool(delisting_coverage_verified),
                dataset_sha256=draft_sha,
                signing_secret=norm_registry[source_norm],
            )
            if hmac.compare_digest(provider_attestation_signature.strip().lower(), expected_sig):
                sig_ok = True

        effective_prov_status = "VERIFIED" if sig_ok else "NOT_VERIFIED"
        manifest_body: Dict[str, Any] = {
            "index_code": index_code.upper(),
            "source": source_clean,
            "provider_verification_status": effective_prov_status,
            "universe_status": overall_universe_status,
            "membership_row_count": len(scoped_members),
            "corporate_action_row_count": len(corporate_action_rows),
            "corporate_actions_verified": len(corporate_action_rows) > 0 and sig_ok,
            "delisting_coverage_verified": bool(delisting_coverage_verified) and sig_ok,
            "date_range": [dates[0], dates[-1]],
            "row_count": len(final_rows),
            "pit_max_lag_sec": round(max_lag_sec, 3),
            "pit_violations_count": violations,
            "revision_count": len(revisions_seen),
            "rows_sha256": rows_sha,
        }
        manifest_body["dataset_sha256"] = _sha256_canonical(manifest_body)
        if sig_ok and provider_attestation_signature:
            manifest_body["provider_attestation_signature"] = provider_attestation_signature.strip().lower()
        return PitDataset(rows=tuple(final_rows), manifest=manifest_body)
