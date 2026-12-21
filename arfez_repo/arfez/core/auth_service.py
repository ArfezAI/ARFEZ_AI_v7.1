"""Simulated PKI/Quorum AuthorizationService design (P0-02 / AK-01 / ODR-01).

NOTE ON SCOPE:
  - LIVE_EXECUTION_ALLOWED defaults to False and HSM_ED25519_CAPABILITY_VERIFIED
    defaults to False. Real hardware HSM custody and network committee ceremonies
    are intentionally deferred; this module provides the deterministic policy,
    RFC 8785 JCS canonicalization, SQLite atomic replay-nonce store, TTL,
    emergency revoke, anti-flapping, key-loss/departure/compromise state machine,
    and simulated Ed25519 verification tests.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import json
import sqlite3
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple


def canonicalize_jcs(obj: Any) -> bytes:
    """Deterministic RFC 8785-style JCS canonical JSON encoding (sorted keys, no whitespace)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class Ed25519Backend:
    """Interface for Ed25519 verification (hardware HSM or simulated PKI)."""

    def verify(self, public_key_hex: str, message: bytes, signature_hex: str) -> bool:
        raise NotImplementedError


class SimulatedEd25519Backend(Ed25519Backend):
    """Deterministic domain-separated Ed25519-like simulator for offline unit tests ONLY.

    Production deployments MUST replace this with real Ed25519 + hardware HSM verification
    after HSM_ED25519_CAPABILITY_VERIFIED=True and ODR-01 owner sign-off.
    """

    @staticmethod
    def sign(private_seed_hex: str, message: bytes) -> Tuple[str, str]:
        pub_key = hashlib.sha256(b"ARFEZ_ED25519_PUB:" + private_seed_hex.encode("utf-8")).hexdigest()
        sig = hmac.new(
            pub_key.encode("utf-8"),
            b"ARFEZ_ED25519_SIM_SIG_V1:" + message,
            hashlib.sha512,
        ).hexdigest()  # 128 hex chars = 64 bytes
        return pub_key, sig

    def verify(self, public_key_hex: str, message: bytes, signature_hex: str) -> bool:
        if len(signature_hex) != 128:
            return False
        expected = hmac.new(
            public_key_hex.encode("utf-8"),
            b"ARFEZ_ED25519_SIM_SIG_V1:" + message,
            hashlib.sha512,
        ).hexdigest()
        return hmac.compare_digest(expected, signature_hex)


@dataclass
class CustodianKeyRecord:
    member_id: str
    role: str  # e.g. "ROLE_OWNER", "ROLE_RISK_OFFICER", "ROLE_SECURITY_OFFICER"
    key_id: str
    public_key_hex: str
    status: str = "ACTIVE"  # ACTIVE, REVOKED_LOST, REVOKED_DEPARTED, COMPROMISED, SUSPENDED
    created_at: Optional[datetime] = None
    suspended_until: Optional[datetime] = None


@dataclass
class AuthorizationRequest:
    request_id: str
    action_type: str  # ENABLE_LIVE_SESSION, OVERRIDE, SHORTFALL_RESOLVE, REVOKE_SESSION, REVOKE_DISPUTE_SUSPEND, KEY_ROTATE, ROLE_TRANSFER
    config_hash: str
    nonce: str
    issued_at: datetime
    payload: Dict[str, Any] = field(default_factory=dict)
    nyse_sessions_elapsed: int = 0


@dataclass
class SignedApproval:
    member_id: str
    key_id: str
    algorithm: str  # Must be "Ed25519"
    signature_hex: str
    proof_of_possession: bool = False
    oob_verified_channels: int = 0


@dataclass
class AuthDecision:
    authorized: bool
    reason_code: str
    session_status: str
    kill_switch_state: str
    details: Dict[str, Any] = field(default_factory=dict)


class AuthorizationService:
    """Enforces AK-01 PKI/Quorum, replay protection, CRL/rotation & security locks."""

    def __init__(
        self,
        expected_config_hash: str,
        feature_flags: Dict[str, Any],
        auth_cfg: Dict[str, Any],
        roster: Dict[str, CustodianKeyRecord],
        designated_succession_authority_id: Optional[str] = None,
        backend: Optional[Ed25519Backend] = None,
        db_path: str = ":memory:",
    ):
        self.expected_config_hash = str(expected_config_hash)
        self.feature_flags = dict(feature_flags)
        self.auth_cfg = dict(auth_cfg)
        self.roster: Dict[str, CustodianKeyRecord] = dict(roster)
        self.designated_succession_authority_id = designated_succession_authority_id
        self.backend: Ed25519Backend = backend or SimulatedEd25519Backend()

        self.session_status = "DISABLED"  # DISABLED, ACTIVE, REVOKED, LATCHED
        self.kill_switch_state = "NORMAL"
        self.false_revoke_log: Dict[str, List[datetime]] = {}
        self.audit_log: List[Dict[str, Any]] = []

        self.conn = sqlite3.connect(db_path)
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS auth_nonces (
                nonce TEXT PRIMARY KEY,
                key_id TEXT NOT NULL,
                purpose TEXT NOT NULL,
                status TEXT NOT NULL,
                issued_at TEXT NOT NULL,
                consumed_at TEXT
            )
            """
        )
        self.conn.commit()

    def register_pending_nonce(self, nonce: str, key_id: str, purpose: str, issued_at: datetime) -> None:
        self.conn.execute(
            """
            INSERT OR IGNORE INTO auth_nonces (nonce, key_id, purpose, status, issued_at, consumed_at)
            VALUES (?, ?, ?, 'PENDING', ?, NULL)
            """,
            (nonce, key_id, purpose, issued_at.isoformat()),
        )
        self.conn.commit()

    def _consume_nonce_atomic(self, nonce: str, key_id: str, purpose: str, now: datetime) -> Tuple[bool, str]:
        cur = self.conn.cursor()
        try:
            cur.execute("BEGIN IMMEDIATE")
            row = cur.execute(
                "SELECT status FROM auth_nonces WHERE nonce = ?",
                (nonce,),
            ).fetchone()
            if row is not None:
                status = row[0]
                if status in ("CONSUMED", "INVALIDATED"):
                    self.conn.rollback()
                    return False, "REPLAY_NONCE_DETECTED"
                cur.execute(
                    "UPDATE auth_nonces SET status = 'CONSUMED', consumed_at = ? WHERE nonce = ?",
                    (now.isoformat(), nonce),
                )
            else:
                cur.execute(
                    """
                    INSERT INTO auth_nonces (nonce, key_id, purpose, status, issued_at, consumed_at)
                    VALUES (?, ?, ?, 'CONSUMED', ?, ?)
                    """,
                    (nonce, key_id, purpose, now.isoformat(), now.isoformat()),
                )
            self.conn.commit()
            return True, "NONCE_CONSUMED"
        except Exception as exc:
            self.conn.rollback()
            return False, f"NONCE_TX_FAILED:{exc}"

    def _ttl_hours(self, key: str) -> Optional[float]:
        val = self.auth_cfg.get(key)
        if val is None:
            return None
        return float(val)

    def _verify_signature_envelope(
        self,
        req: AuthorizationRequest,
        sig: SignedApproval,
        now: datetime,
    ) -> Tuple[bool, str]:
        # Strictly ban HMAC for committee & legacy 16-char sig-length check
        if sig.algorithm.upper() != "ED25519":
            if "HMAC" in sig.algorithm.upper():
                return False, "HMAC_COMMITTEE_REJECTED"
            return False, "UNSUPPORTED_SIGNATURE_ALGORITHM"

        if len(sig.signature_hex) == 16 or len(sig.signature_hex) < 64:
            return False, "LEGACY_SIG_LEN_16_BANNED"

        rec = self.roster.get(sig.member_id)
        if rec is None:
            return False, "UNKNOWN_CUSTODIAN"
        if rec.key_id != sig.key_id:
            return False, "KEY_ID_MISMATCH"
        if rec.status in ("REVOKED_LOST", "REVOKED_DEPARTED", "COMPROMISED"):
            return False, f"KEY_NOT_ACTIVE:{rec.status}"
        if rec.status == "SUSPENDED":
            if rec.suspended_until is None or now < rec.suspended_until:
                return False, "CUSTODIAN_SUSPENDED"
        # Key rotation expiry (ODR-01 lock when None)
        rot_days = self._ttl_hours("KEY_ROTATION_MAX_DAYS")
        if rot_days is not None and rec.created_at is not None:
            if (now - rec.created_at) > timedelta(days=rot_days):
                return False, "KEY_ROTATION_EXPIRED"

        jcs_msg = canonicalize_jcs(
            {
                "request_id": req.request_id,
                "action_type": req.action_type,
                "config_hash": req.config_hash,
                "nonce": req.nonce,
                "issued_at": req.issued_at.isoformat(),
                "payload": req.payload,
            }
        )
        if not self.backend.verify(rec.public_key_hex, jcs_msg, sig.signature_hex):
            return False, "INVALID_ED25519_SIGNATURE"
        return True, "OK"

    def evaluate_live_session_authorization(
        self,
        req: AuthorizationRequest,
        approvals: Sequence[SignedApproval],
        now: datetime,
    ) -> AuthDecision:
        # 1. Static safety locks & HSM lock ALWAYS win
        if not bool(self.feature_flags.get("LIVE_EXECUTION_ALLOWED", False)):
            return AuthDecision(False, "STATIC_LIVE_EXECUTION_LOCKED", self.session_status, self.kill_switch_state)
        if bool(self.feature_flags.get("AUTO_EXECUTE_DEFAULT", False)):
            return AuthDecision(False, "AUTO_EXECUTE_DEFAULT_MUST_BE_FALSE", self.session_status, self.kill_switch_state)
        if not bool(self.auth_cfg.get("HSM_ED25519_CAPABILITY_VERIFIED", False)):
            return AuthDecision(False, "HSM_ED25519_UNVERIFIED_DENY", self.session_status, self.kill_switch_state)
        if self.kill_switch_state == "LATCHED":
            return AuthDecision(False, "KILL_SWITCH_LATCHED_DENY", self.session_status, self.kill_switch_state)

        # 2. Config hash lock
        if not hmac.compare_digest(req.config_hash, self.expected_config_hash):
            return AuthDecision(False, "CONFIG_HASH_MISMATCH", self.session_status, self.kill_switch_state)

        # 3. Null TTLs == OWNER_APPROVAL_PENDING -> LOCKED (never invent fallback numbers)
        consume_ttl = self._ttl_hours("APPROVAL_CONSUME_TTL_HOURS")
        max_sessions = self._ttl_hours("EXECUTION_SESSION_MAX_NYSE_SESSIONS")
        override_ttl = self._ttl_hours("OVERRIDE_TTL_HOURS")
        shortfall_ttl = self._ttl_hours("SHORTFALL_RESOLVE_TTL_HOURS")
        if None in (consume_ttl, max_sessions, override_ttl, shortfall_ttl):
            return AuthDecision(False, "OWNER_APPROVAL_PENDING_TTL_LOCKED", self.session_status, self.kill_switch_state)

        age_hours = (now - req.issued_at).total_seconds() / 3600.0
        if age_hours < 0 or age_hours > float(consume_ttl):
            return AuthDecision(False, "APPROVAL_CONSUME_TTL_EXPIRED", self.session_status, self.kill_switch_state)
        if req.action_type == "OVERRIDE" and age_hours > float(override_ttl):
            return AuthDecision(False, "OVERRIDE_TTL_EXPIRED", self.session_status, self.kill_switch_state)
        if req.action_type == "SHORTFALL_RESOLVE" and age_hours > float(shortfall_ttl):
            return AuthDecision(False, "SHORTFALL_TTL_EXPIRED", self.session_status, self.kill_switch_state)
        if req.nyse_sessions_elapsed >= int(max_sessions):
            return AuthDecision(False, "EXECUTION_SESSION_NYSE_LIMIT_EXPIRED", self.session_status, self.kill_switch_state)

        # 4. Verify quorum signatures (distinct custodians)
        valid_members: Set[str] = set()
        first_rejection: Optional[str] = None
        for sig in approvals:
            ok, msg = self._verify_signature_envelope(req, sig, now)
            if not ok:
                if first_rejection is None:
                    first_rejection = msg
                continue
            valid_members.add(sig.member_id)

        quorum = int(self.auth_cfg.get("COMMITTEE_QUORUM", 2))
        if len(valid_members) < quorum:
            code = first_rejection or "INSUFFICIENT_QUORUM"
            return AuthDecision(False, code, self.session_status, self.kill_switch_state, {"valid_signers": sorted(valid_members)})

        # 5. Atomic replay nonce consumption
        ok_nonce, nonce_msg = self._consume_nonce_atomic(req.nonce, ",".join(sorted(valid_members)), req.action_type, now)
        if not ok_nonce:
            return AuthDecision(False, nonce_msg, self.session_status, self.kill_switch_state)

        self.session_status = "ACTIVE"
        self.audit_log.append(
            {
                "event": "LIVE_SESSION_AUTHORIZED",
                "request_id": req.request_id,
                "signers": sorted(valid_members),
                "at": now.isoformat(),
            }
        )
        return AuthDecision(True, "AUTHORIZED_2OF3_QUORUM", self.session_status, self.kill_switch_state, {"valid_signers": sorted(valid_members)})

    def emergency_revoke_1of3(
        self,
        req: AuthorizationRequest,
        approval: SignedApproval,
        now: datetime,
        is_false_dispute: bool = False,
    ) -> AuthDecision:
        ok, msg = self._verify_signature_envelope(req, approval, now)
        if not ok:
            return AuthDecision(False, msg, self.session_status, self.kill_switch_state)

        # 1/3 signed revoke IMMEDIATELY stops live execution while protective SAT remains active
        self.session_status = "REVOKED"
        self.audit_log.append(
            {
                "event": "EMERGENCY_REVOKE_1OF3",
                "member_id": approval.member_id,
                "protective_sat_remains_active": True,
                "is_false_dispute": is_false_dispute,
                "at": now.isoformat(),
            }
        )
        if is_false_dispute:
            history = self.false_revoke_log.setdefault(approval.member_id, [])
            window_days = int(self.auth_cfg.get("FALSE_REVOKE_DISPUTE_WINDOW_DAYS", 7))
            cutoff = now - timedelta(days=window_days)
            history = [t for t in history if t >= cutoff]
            history.append(now)
            self.false_revoke_log[approval.member_id] = history

        return AuthDecision(
            True,
            "LIVE_SESSION_REVOKED_PROTECTIVE_SAT_ACTIVE",
            self.session_status,
            self.kill_switch_state,
            {"protective_sat_active": True},
        )

    def suspend_flapping_member(
        self,
        target_member_id: str,
        req: AuthorizationRequest,
        approvals: Sequence[SignedApproval],
        now: datetime,
        suspend_days: int = 7,
    ) -> AuthDecision:
        threshold = int(self.auth_cfg.get("FALSE_REVOKE_DISPUTE_SUSPEND_COUNT", 2))
        window_days = int(self.auth_cfg.get("FALSE_REVOKE_DISPUTE_WINDOW_DAYS", 7))
        cutoff = now - timedelta(days=window_days)
        disputes = [t for t in self.false_revoke_log.get(target_member_id, []) if t >= cutoff]
        if len(disputes) < threshold:
            return AuthDecision(False, "DISPUTE_COUNT_BELOW_THRESHOLD", self.session_status, self.kill_switch_state)

        valid_signers: Set[str] = set()
        for sig in approvals:
            if sig.member_id == target_member_id:
                continue
            ok, _ = self._verify_signature_envelope(req, sig, now)
            if ok:
                valid_signers.add(sig.member_id)
        if len(valid_signers) < 2:
            return AuthDecision(False, "SUSPEND_REQUIRES_2OF3_QUORUM", self.session_status, self.kill_switch_state)

        rec = self.roster[target_member_id]
        rec.status = "SUSPENDED"
        rec.suspended_until = now + timedelta(days=suspend_days)
        return AuthDecision(True, "CUSTODIAN_SUSPENDED_BY_2OF3", self.session_status, self.kill_switch_state)

    def rotate_lost_key(
        self,
        target_member_id: str,
        new_key_id: str,
        new_public_key_hex: str,
        custodian_present_pop: bool,
        oob_verified_count: int,
        req: AuthorizationRequest,
        approvals: Sequence[SignedApproval],
        now: datetime,
    ) -> AuthDecision:
        """KEY_LOST_CUSTODIAN_PRESENT: requires PoP + 2 OOB + 2/2 remaining quorum."""
        if not custodian_present_pop:
            return AuthDecision(False, "KEY_LOST_REQUIRES_POP", self.session_status, self.kill_switch_state)
        if oob_verified_count < 2:
            return AuthDecision(False, "KEY_LOST_REQUIRES_2_OOB", self.session_status, self.kill_switch_state)

        valid_others: Set[str] = set()
        for sig in approvals:
            if sig.member_id == target_member_id:
                continue
            ok, _ = self._verify_signature_envelope(req, sig, now)
            if ok:
                valid_others.add(sig.member_id)
        if len(valid_others) < 2:
            return AuthDecision(False, "KEY_LOST_REQUIRES_2OF2_QUORUM", self.session_status, self.kill_switch_state)

        old_rec = self.roster[target_member_id]
        old_rec.status = "REVOKED_LOST"
        self.roster[target_member_id] = CustodianKeyRecord(
            member_id=target_member_id,
            role=old_rec.role,
            key_id=new_key_id,
            public_key_hex=new_public_key_hex,
            status="ACTIVE",
            created_at=now,
        )
        return AuthDecision(True, "KEY_ROTATED_REVOKED_LOST", self.session_status, self.kill_switch_state)

    def handle_custodian_temp_unavailable(self, target_member_id: str, attempt_force_transfer: bool = False) -> AuthDecision:
        """CUSTODIAN_TEMP_UNAVAILABLE: no CRL revoke, no forced transfer, fail-closed if quorum unreachable."""
        if attempt_force_transfer:
            return AuthDecision(False, "FORCE_TRANSFER_PROHIBITED_TEMP_UNAVAILABLE", self.session_status, self.kill_switch_state)
        return AuthDecision(False, "CUSTODIAN_TEMP_UNAVAILABLE_FAIL_CLOSED", self.session_status, self.kill_switch_state)

    def transfer_departed_role(
        self,
        departing_member_id: str,
        successor_member_id: str,
        successor_key_id: str,
        successor_public_key_hex: str,
        req: AuthorizationRequest,
        approvals: Sequence[SignedApproval],
        now: datetime,
        succession_authority_signed: bool = False,
    ) -> AuthDecision:
        departing = self.roster.get(departing_member_id)
        if departing is None:
            return AuthDecision(False, "UNKNOWN_MEMBER", self.session_status, self.kill_switch_state)

        valid_others: Set[str] = set()
        has_owner_sig = False
        for sig in approvals:
            if sig.member_id == departing_member_id:
                continue
            ok, _ = self._verify_signature_envelope(req, sig, now)
            if ok:
                valid_others.add(sig.member_id)
                if self.roster[sig.member_id].role == "ROLE_OWNER":
                    has_owner_sig = True

        # Loss/departure of ROLE_OWNER locks unless Designated_Succession_Authority + 2/2 signs
        if departing.role == "ROLE_OWNER":
            if not succession_authority_signed or len(valid_others) < 2:
                self.session_status = "REVOKED"
                return AuthDecision(False, "EMERGENCY_OWNER_SUCCESSION_LOCK", self.session_status, self.kill_switch_state)
        else:
            if len(valid_others) < 2 or not has_owner_sig:
                return AuthDecision(False, "DEPARTED_TRANSFER_REQUIRES_2OF2_AND_OWNER", self.session_status, self.kill_switch_state)

        departing.status = "REVOKED_DEPARTED"
        self.roster[successor_member_id] = CustodianKeyRecord(
            member_id=successor_member_id,
            role=departing.role,
            key_id=successor_key_id,
            public_key_hex=successor_public_key_hex,
            status="ACTIVE",
            created_at=now,
        )
        return AuthDecision(True, "ROLE_TRANSFERRED_WITHOUT_OLD_POP", self.session_status, self.kill_switch_state)

    def report_key_compromised(self, compromised_member_id: str, now: datetime) -> AuthDecision:
        rec = self.roster.get(compromised_member_id)
        if rec is None:
            return AuthDecision(False, "UNKNOWN_MEMBER", self.session_status, self.kill_switch_state)

        rec.status = "COMPROMISED"
        self.session_status = "LATCHED"
        self.kill_switch_state = "LATCHED"

        # Atomically invalidate ALL active/unconsumed nonces issued to compromised key_id
        self.conn.execute(
            "UPDATE auth_nonces SET status = 'INVALIDATED' WHERE key_id = ? AND status != 'CONSUMED'",
            (rec.key_id,),
        )
        self.conn.commit()
        self.audit_log.append(
            {
                "event": "KEY_COMPROMISED_LATCHED",
                "member_id": compromised_member_id,
                "key_id": rec.key_id,
                "at": now.isoformat(),
            }
        )
        return AuthDecision(False, "KEY_COMPROMISED_LATCHED", self.session_status, self.kill_switch_state)
