"""ARFEZ AI v7.1 — Isolated Survival Prediction Engine (Stage 3 CPU Research Prototype).

Zero decision authority. Zero write access to core ARFEZ tables.
Novartis V25 / Exp24 / Rank Movement = 0.00000 parity: NOT_VERIFIED.
"""
from backend.app.survival_prediction_engine.contracts import (
    ALLOWED_SHADOW_TABLES,
    COMPETING_EVENTS,
    DECISION_AUTHORITY,
    DEFAULT_HORIZONS,
    EVENT_NAMES,
    FORBIDDEN_WRITE_TABLES,
    LIVE_EXECUTION_ALLOWED,
    MODULE_VERSION,
    NOVARTIS_V25_PARITY_STATUS,
    RESEARCH_ONLY,
    HorizonForecast,
    SurvivalEvent,
    SurvivalObservation,
    TiePolicy,
    TrendBreakdownConfig,
    TrendBreakdownRule,
    assert_no_decision_output,
)
from backend.app.survival_prediction_engine.estimators import (
    CompetingRisksGroupedCox,
    StepCurveResult,
    compute_jackknife_pseudo_observations,
    fit_aalen_johansen,
    fit_censoring_km,
    fit_kaplan_meier,
    predict_aalen_johansen_multi_horizon,
)
from backend.app.survival_prediction_engine.event_labeling import (
    label_forward_path,
    run_trend_breakdown_sensitivity,
)
from backend.app.survival_prediction_engine.metrics import (
    cif_calibration_summary,
    compute_rank_movement,
    date_clustered_brier_delta_ci,
    harrell_c_index,
    integrated_brier_score,
    ipcw_brier_score,
    ipcw_rmst_time_error,
    ipcw_time_dependent_auc,
    uno_ipcw_c_index,
)
from backend.app.survival_prediction_engine.shadow_store import SurvivalShadowStore
from backend.app.survival_prediction_engine.walk_forward_runner import (
    SurvivalWalkForwardRunner,
    run_tie_ambiguity_sensitivity,
)

__all__ = [
    "MODULE_VERSION",
    "DEFAULT_HORIZONS",
    "NOVARTIS_V25_PARITY_STATUS",
    "RESEARCH_ONLY",
    "DECISION_AUTHORITY",
    "LIVE_EXECUTION_ALLOWED",
    "FORBIDDEN_WRITE_TABLES",
    "ALLOWED_SHADOW_TABLES",
    "COMPETING_EVENTS",
    "EVENT_NAMES",
    "SurvivalEvent",
    "TiePolicy",
    "TrendBreakdownRule",
    "TrendBreakdownConfig",
    "SurvivalObservation",
    "HorizonForecast",
    "assert_no_decision_output",
    "label_forward_path",
    "run_trend_breakdown_sensitivity",
    "StepCurveResult",
    "fit_kaplan_meier",
    "fit_censoring_km",
    "fit_aalen_johansen",
    "compute_jackknife_pseudo_observations",
    "CompetingRisksGroupedCox",
    "predict_aalen_johansen_multi_horizon",
    "harrell_c_index",
    "uno_ipcw_c_index",
    "ipcw_time_dependent_auc",
    "ipcw_brier_score",
    "integrated_brier_score",
    "cif_calibration_summary",
    "ipcw_rmst_time_error",
    "date_clustered_brier_delta_ci",
    "compute_rank_movement",
    "SurvivalShadowStore",
    "SurvivalWalkForwardRunner",
    "run_tie_ambiguity_sensitivity",
]
