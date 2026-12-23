"""ARFEZ AI v7.1 — P0/P1 PIT-safe validation, walk-forward, cost, benchmark & statistics layer.

Strictly sits OUTSIDE read-only arfez_repo/ and NEVER executes live orders or
mutates positions/cash_ledger/order_intents.
"""
from backend.app.validation.benchmarks import (
    evaluate_equal_weight_benchmark,
    evaluate_spy_benchmark,
    compare_strategy_to_benchmarks,
)
from backend.app.validation.cost_simulator import (
    CostSimulator,
    SimulatedFill,
)
from backend.app.validation.pit_contract_checks import (
    PITViolationError,
    select_latest_pit_revision,
    validate_pit_bar_invariants,
)
from backend.app.validation.pit_dataset import (
    PitDataset,
    PitDatasetBuilder,
    compute_dataset_canonical_sha256,
    compute_dataset_date_range,
    load_trusted_survivorship_providers,
    sign_survivorship_attestation,
    verify_survivorship_evidence,
)
from backend.app.validation.pit_enforcer import (
    run_canary_leakage_probe,
    verify_slice_pit,
)
from backend.app.validation.statistics import (
    compute_autocorrelations,
    compute_cscv_pbo,
    compute_deflated_sharpe_ratio,
    compute_fdr_bh,
    compute_moving_block_bootstrap,
    compute_newey_west_hac,
    evaluate_statistical_suite,
)
from backend.app.validation.strategy_protocol import (
    FoldStrategy,
    LookaheadError,
)
from backend.app.validation.walk_forward import (
    ALLOWED_PREDICT_FEATURE_FIELDS,
    ALLOWED_TARGET_FIELDS,
    FORBIDDEN_TARGET_AND_FUTURE_FIELDS,
    PurgedEmbargoSplitter,
    WalkForwardRunner,
    compute_lookahead_audit,
)

__all__ = [
    "PITViolationError",
    "LookaheadError",
    "validate_pit_bar_invariants",
    "select_latest_pit_revision",
    "PitDataset",
    "PitDatasetBuilder",
    "compute_dataset_canonical_sha256",
    "compute_dataset_date_range",
    "load_trusted_survivorship_providers",
    "sign_survivorship_attestation",
    "verify_survivorship_evidence",
    "verify_slice_pit",
    "run_canary_leakage_probe",
    "FoldStrategy",
    "ALLOWED_PREDICT_FEATURE_FIELDS",
    "ALLOWED_TARGET_FIELDS",
    "FORBIDDEN_TARGET_AND_FUTURE_FIELDS",
    "PurgedEmbargoSplitter",
    "WalkForwardRunner",
    "compute_lookahead_audit",
    "CostSimulator",
    "SimulatedFill",
    "evaluate_spy_benchmark",
    "evaluate_equal_weight_benchmark",
    "compare_strategy_to_benchmarks",
    "compute_autocorrelations",
    "compute_newey_west_hac",
    "compute_moving_block_bootstrap",
    "compute_fdr_bh",
    "compute_deflated_sharpe_ratio",
    "compute_cscv_pbo",
    "evaluate_statistical_suite",
]
