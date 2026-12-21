from dataclasses import dataclass, field
from typing import List, Optional, Tuple
from arfez.core import _compat as _np


@dataclass
class PaperTradingGate:
    min_signals: int = 50
    target_signals: int = 75
    max_signals: int = 100
    min_avg_quality: float = 0.70
    # ODR-02 (P1-04): null eşikler onaylanana kadar LOCKED kalır; fallback sayı kullanılmaz
    paper_quality_lcb95_min: Optional[float] = None
    execution_fidelity_min: Optional[float] = None
    min_closed_for_void_check: Optional[int] = None
    min_ef_observed_signals: Optional[int] = None
    min_avg_ef: Optional[float] = None
    min_lcb95_ef: Optional[float] = None
    persistent_store_verified: bool = False
    unique_signal_ids: set = field(default_factory=set)
    qualities: List[float] = field(default_factory=list)
    lcb95_quality: Optional[float] = None
    closed_cohort_count: int = 0
    ef_observed_count: int = 0
    avg_ef: Optional[float] = None
    lcb95_ef: Optional[float] = None
    backtest_passed: bool = False
    audit_ok: bool = False
    committee_approved: bool = False

    def record_signal(self, signal_id: str, quality: float) -> None:
        if not signal_id or signal_id in self.unique_signal_ids:
            return
        self.unique_signal_ids.add(signal_id)
        self.qualities.append(float(_np.clip(quality, 0.0, 1.0)))

    def can_unlock_live(self, kill_switch_state: str) -> Tuple[bool, str]:
        if not self.persistent_store_verified:
            return False, "PERSISTENT_SIGNAL_STORE_REQUIRED"
        missing_locked = [
            name
            for name, val in (
                ("PAPER_QUALITY_LCB95_MIN", self.paper_quality_lcb95_min),
                ("EXECUTION_FIDELITY_MIN", self.execution_fidelity_min),
                ("PAPER_MIN_CLOSED_FOR_VOID_CHECK", self.min_closed_for_void_check),
                ("PAPER_MIN_EF_OBSERVED_SIGNALS", self.min_ef_observed_signals),
                ("PAPER_MIN_AVG_EF", self.min_avg_ef),
                ("PAPER_MIN_LCB95_EF", self.min_lcb95_ef),
            )
            if val is None
        ]
        if missing_locked:
            return False, f"OWNER_APPROVAL_PENDING_LOCKED:{','.join(missing_locked)}"
        n = len(self.unique_signal_ids)
        avg_q = float(_np.mean(self.qualities)) if self.qualities else 0.0
        if kill_switch_state != "NORMAL":
            return False, f"KILL_SWITCH_{kill_switch_state}"
        if not self.backtest_passed:
            return False, "BACKTEST_GATE_FAILED"
        if n < self.min_signals or n < self.target_signals:
            return False, f"PAPER_SIGNAL_COUNT_INSUFFICIENT:{n}/{self.target_signals}"
        if avg_q < self.min_avg_quality:
            return False, f"PAPER_AVG_QUALITY_LOW:{avg_q:.2f}"
        if self.lcb95_quality is None or self.lcb95_quality < self.paper_quality_lcb95_min:
            return False, "PAPER_QUALITY_LCB95_FAILED"
        if self.closed_cohort_count < self.min_closed_for_void_check:
            return False, "COHORT_CLOSED_INSUFFICIENT"
        if self.ef_observed_count < self.min_ef_observed_signals or self.avg_ef is None or self.avg_ef < self.min_avg_ef:
            return False, "EXECUTION_FIDELITY_GATE_FAILED"
        if self.lcb95_ef is None or self.lcb95_ef < self.min_lcb95_ef:
            return False, "EXECUTION_FIDELITY_LCB95_FAILED"
        if not self.audit_ok:
            return False, "AUDIT_TRAIL_FAILED"
        if not self.committee_approved:
            return False, "COMMITTEE_APPROVAL_MISSING"
        return True, "LIVE_EXECUTION_UNLOCK_READY"  # Salt-okunur uygunluk; LIVE_EXECUTION_ALLOWED + AuthorizationService gerektirir (P0-02)
