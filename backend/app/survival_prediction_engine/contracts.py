"""ARFEZ AI v7.1 — Isolated Survival Prediction Engine Contracts (Stage 3 Research Prototype).

STRICT BOUNDARIES:
  - Read-only research/shadow module; ZERO decision authority.
  - NEVER imports or mutates arfez_repo decision engines, thresholds.yaml, or security locks.
  - NEVER writes to forecasts, positions, order_intents, cash_ledger, decision_snapshots, or audit_trail.
  - Novartis V25 / Exp24 / Rank Movement = 0.00000 parity remains NOT_VERIFIED until source text is supplied.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

MODULE_VERSION = "0.2.2-stage323-integrity"
DEFAULT_HORIZONS: Tuple[int, ...] = (1, 3, 5, 10, 20)
NOVARTIS_V25_PARITY_STATUS = "NOT_VERIFIED"


class SurvivalDataValidationError(ValueError):
    """Fail-closed error raised on corrupt/non-finite/inconsistent OHLCV or feature inputs."""


class ModelConvergenceError(RuntimeError):
    """Fail-closed error raised when a survival sub-model fails to converge."""

# Hard governance boundaries (immutable in prototype)
RESEARCH_ONLY = True
DECISION_AUTHORITY = False
LIVE_EXECUTION_ALLOWED = False

FORBIDDEN_WRITE_TABLES: FrozenSet[str] = frozenset(
    {
        "forecasts",
        "positions",
        "order_intents",
        "fill_ledger",
        "cash_ledger",
        "decision_snapshots",
        "audit_trail",
        "ops_halt_state",
        "ops_halt_audit",
        "paper_gate_signals",
    }
)

ALLOWED_SHADOW_TABLES: FrozenSet[str] = frozenset(
    {
        "survival_eval_runs",
        "survival_forecasts_shadow",
        "survival_tie_sensitivity_runs",
    }
)

FORBIDDEN_ACTION_FIELDS: FrozenSet[str] = frozenset(
    {
        "action",
        "order_action",
        "recommended_action",
        "trade_signal",
        "order_intent",
        "decision",
    }
)

FORBIDDEN_ACTION_VALUES: FrozenSet[str] = frozenset(
    {
        "BUY",
        "SELL",
        "HOLD",
        "TRIM",
        "TRIM_25",
        "TRIM_50",
        "TRIM_75",
        "EXIT",
        "BUY_CANDIDATE",
    }
)


class SurvivalEvent(IntEnum):
    """Mutually exclusive competing-risks event codes."""

    CENSORED = 0          # Observation window ended or active/non-adverse exit before event
    TP = 1                # Event A: Take-profit level reached
    SL = 2                # Event B: Stop-loss hit (incl. gap-through or bankruptcy/adverse delist)
    TIMEOUT = 3           # Event C: Explicit rule-based time exit ONLY (never window truncation)
    TREND_BREAKDOWN = 4   # Event D: Independent research definition (NOT frozen until owner sign-off)


COMPETING_EVENTS: Tuple[SurvivalEvent, ...] = (
    SurvivalEvent.TP,
    SurvivalEvent.SL,
    SurvivalEvent.TIMEOUT,
    SurvivalEvent.TREND_BREAKDOWN,
)

EVENT_NAMES: Dict[int, str] = {
    0: "CENSORED",
    1: "TP",
    2: "SL",
    3: "TIMEOUT",
    4: "TREND_BREAKDOWN",
}


class TiePolicy(str, Enum):
    """Mandatory 3-scenario handling for daily OHLC same-bar TP+SL ties."""

    CONSERVATIVE_SL_FIRST = "CONSERVATIVE_SL_FIRST"
    OPTIMISTIC_TP_FIRST = "OPTIMISTIC_TP_FIRST"
    EXCLUDE_AMBIGUOUS = "EXCLUDE_AMBIGUOUS"


class TrendBreakdownRule(str, Enum):
    """Unfrozen candidate Event D research definitions independent of arfez_repo SellEngine."""

    NONE = "NONE"
    CLOSE_BELOW_SMA50 = "CLOSE_BELOW_SMA50"
    CLOSE_BELOW_SMA20_2D = "CLOSE_BELOW_SMA20_2D"
    DRAWDOWN_FROM_ENTRY_PCT = "DRAWDOWN_FROM_ENTRY_PCT"


@dataclass(frozen=True)
class TrendBreakdownConfig:
    """Explicitly unfrozen Event D hypothesis parameters for sensitivity testing."""

    rule: TrendBreakdownRule = TrendBreakdownRule.CLOSE_BELOW_SMA50
    drawdown_pct: float = 0.06
    sma_fast_window: int = 20
    sma_slow_window: int = 50
    consecutive_bars: int = 2
    approval_status: str = "RESEARCH_HYPOTHESIS_UNFROZEN"


@dataclass(frozen=True)
class SurvivalObservation:
    """Single point-in-time entry record with strictly isolated causal features & target fields."""

    obs_id: str
    symbol: str
    security_id: str
    entry_date: str
    decision_time: str
    available_at: str
    revision_no: int
    group_key: str                      # e.g., regime or sector for Grouped Cox stratification
    regime: str
    features: Dict[str, float]          # Causal PIT scalar features ONLY (no future/label keys)
    duration_days: int                  # T >= 1 trading days until first event or censoring
    event_code: int                     # SurvivalEvent int code (0..4)
    label_end_date: str                 # Exact date of event/censoring for purge/embargo checks
    published_at: Optional[str] = None
    retrieved_at: Optional[str] = None
    tie_status: str = "CLEAR"           # CLEAR | AMBIGUOUS_INTRABAR_TIE
    delist_flag: bool = False
    timeout_rule_applied: bool = False
    trend_rule_id: str = "NONE"
    is_excluded_for_tie: bool = False
    is_excluded_for_data: bool = False
    data_status: str = "OK"             # OK | UNKNOWN_MERGER_CONSIDERATION | PRE_MERGER_DELISTING_AMBIGUOUS | FORCED_MERGER_NEGATIVE_RETURN_UNFROZEN | UNVERIFIED_BANKRUPTCY_SETTLEMENT
    total_return_pct: Optional[float] = None
    corporate_action_details: Dict[str, Any] = field(default_factory=dict)
    gap_through_sl: bool = False
    realized_exit_price: Optional[float] = None


@dataclass(frozen=True)
class HorizonForecast:
    """Multi-horizon competing-risks probability & RMST output (zero trading decision)."""

    obs_id: str
    symbol: str
    entry_date: str
    horizon_days: int
    p_tp: float
    p_sl: float
    p_timeout: float
    p_trend_breakdown: float
    p_survival: float
    rmst_days: float
    rmtl_tp_days: float
    rmtl_sl_days: float
    rmtl_timeout_days: float
    rmtl_trend_breakdown_days: float
    model_id: str
    group_key: str
    tie_policy: str
    extra: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "obs_id": self.obs_id,
            "symbol": self.symbol,
            "entry_date": self.entry_date,
            "horizon_days": self.horizon_days,
            "p_tp": round(self.p_tp, 8),
            "p_sl": round(self.p_sl, 8),
            "p_timeout": round(self.p_timeout, 8),
            "p_trend_breakdown": round(self.p_trend_breakdown, 8),
            "p_survival": round(self.p_survival, 8),
            "rmst_days": round(self.rmst_days, 8),
            "rmtl_tp_days": round(self.rmtl_tp_days, 8),
            "rmtl_sl_days": round(self.rmtl_sl_days, 8),
            "rmtl_timeout_days": round(self.rmtl_timeout_days, 8),
            "rmtl_trend_breakdown_days": round(self.rmtl_trend_breakdown_days, 8),
            "model_id": self.model_id,
            "group_key": self.group_key,
            "tie_policy": self.tie_policy,
            "research_only": True,
            "decision_authority": False,
        }


def assert_no_decision_output(payload: Any) -> None:
    """Fail-closed guard ensuring research outputs never emit BUY/SELL/HOLD/TRIM/EXIT decisions."""
    if isinstance(payload, dict):
        for k, v in payload.items():
            lk = str(k).strip().lower()
            if lk in FORBIDDEN_ACTION_FIELDS and isinstance(v, str) and v.strip().upper() in FORBIDDEN_ACTION_VALUES:
                raise PermissionError(f"SURVIVAL_MODULE_DECISION_OUTPUT_FORBIDDEN:{k}={v}")
            if isinstance(v, (dict, list, tuple)):
                assert_no_decision_output(v)
    elif isinstance(payload, (list, tuple)):
        for item in payload:
            assert_no_decision_output(item)
