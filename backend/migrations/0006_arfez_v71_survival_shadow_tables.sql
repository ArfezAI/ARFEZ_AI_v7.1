-- ARFEZ AI v7.1 — Isolated Survival Prediction Engine Shadow Tables (Migration 0006)
-- STRICTLY ADDITIVE, RESEARCH-ONLY, ZERO WRITE/ALTER/DROP ON EXISTING TABLES.
-- Does NOT modify forecasts, positions, order_intents, fill_ledger, cash_ledger, decision_snapshots, or audit_trail.
-- STATUS: NOT_EXECUTED_ON_LIVE_PG (PostgreSQL 15+ unavailable in offline audit container).

BEGIN;

CREATE TABLE IF NOT EXISTS survival_eval_runs (
    run_id                  TEXT PRIMARY KEY,
    module_version          TEXT NOT NULL,
    data_mode               TEXT NOT NULL CHECK (data_mode IN ('SYNTHETIC_DEMO', 'LIMITED_DATA', 'PIT_HISTORICAL', 'SHADOW_LIVE')),
    tie_policy              TEXT NOT NULL CHECK (tie_policy IN ('CONSERVATIVE_SL_FIRST', 'OPTIMISTIC_TP_FIRST', 'EXCLUDE_AMBIGUOUS')),
    trend_rule_id           TEXT NOT NULL,
    trend_rule_approval     TEXT NOT NULL DEFAULT 'RESEARCH_HYPOTHESIS_UNFROZEN',
    horizons_json           JSONB NOT NULL,
    is_window               INTEGER NOT NULL CHECK (is_window > 0),
    oos_window              INTEGER NOT NULL CHECK (oos_window > 0),
    purge_bars              INTEGER NOT NULL CHECK (purge_bars >= 0),
    embargo_bars            INTEGER NOT NULL CHECK (embargo_bars >= 0),
    fold_count              INTEGER NOT NULL CHECK (fold_count >= 0),
    oos_obs_count           INTEGER NOT NULL CHECK (oos_obs_count >= 0),
    metrics_json            JSONB NOT NULL,
    novartis_v25_parity     TEXT NOT NULL DEFAULT 'NOT_VERIFIED',
    decision_authority      BOOLEAN NOT NULL DEFAULT FALSE CHECK (decision_authority = FALSE),
    live_execution_allowed  BOOLEAN NOT NULL DEFAULT FALSE CHECK (live_execution_allowed = FALSE),
    run_sha256              TEXT NOT NULL,
    created_at_utc          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS survival_forecasts_shadow (
    shadow_forecast_id      BIGSERIAL PRIMARY KEY,
    run_id                  TEXT NOT NULL REFERENCES survival_eval_runs(run_id) ON DELETE RESTRICT,
    fold_num                INTEGER NOT NULL CHECK (fold_num >= 1),
    obs_id                  TEXT NOT NULL,
    symbol                  TEXT NOT NULL,
    entry_date              DATE NOT NULL,
    horizon_days            INTEGER NOT NULL CHECK (horizon_days > 0),
    model_id                TEXT NOT NULL,
    group_key               TEXT NOT NULL,
    tie_policy              TEXT NOT NULL CHECK (tie_policy IN ('CONSERVATIVE_SL_FIRST', 'OPTIMISTIC_TP_FIRST', 'EXCLUDE_AMBIGUOUS')),
    p_tp                    NUMERIC(10, 8) NOT NULL CHECK (p_tp >= 0 AND p_tp <= 1),
    p_sl                    NUMERIC(10, 8) NOT NULL CHECK (p_sl >= 0 AND p_sl <= 1),
    p_timeout               NUMERIC(10, 8) NOT NULL CHECK (p_timeout >= 0 AND p_timeout <= 1),
    p_trend_breakdown       NUMERIC(10, 8) NOT NULL CHECK (p_trend_breakdown >= 0 AND p_trend_breakdown <= 1),
    p_survival              NUMERIC(10, 8) NOT NULL CHECK (p_survival >= 0 AND p_survival <= 1),
    rmst_days               NUMERIC(12, 6) NOT NULL CHECK (rmst_days >= 0),
    rmtl_tp_days            NUMERIC(12, 6) NOT NULL CHECK (rmtl_tp_days >= 0),
    rmtl_sl_days            NUMERIC(12, 6) NOT NULL CHECK (rmtl_sl_days >= 0),
    rmtl_timeout_days       NUMERIC(12, 6) NOT NULL CHECK (rmtl_timeout_days >= 0),
    rmtl_trend_brk_days     NUMERIC(12, 6) NOT NULL CHECK (rmtl_trend_brk_days >= 0),
    research_only           BOOLEAN NOT NULL DEFAULT TRUE CHECK (research_only = TRUE),
    decision_authority      BOOLEAN NOT NULL DEFAULT FALSE CHECK (decision_authority = FALSE),
    created_at_utc          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (run_id, fold_num, obs_id, horizon_days, model_id)
);

CREATE INDEX IF NOT EXISTS idx_surv_shadow_run_obs
    ON survival_forecasts_shadow (run_id, obs_id, horizon_days);
CREATE INDEX IF NOT EXISTS idx_surv_shadow_symbol_date
    ON survival_forecasts_shadow (symbol, entry_date);

CREATE TABLE IF NOT EXISTS survival_tie_sensitivity_runs (
    sensitivity_id          TEXT PRIMARY KEY,
    parent_bundle_id        TEXT NOT NULL,
    tie_policy              TEXT NOT NULL CHECK (tie_policy IN ('CONSERVATIVE_SL_FIRST', 'OPTIMISTIC_TP_FIRST', 'EXCLUDE_AMBIGUOUS')),
    ambiguous_tie_count     INTEGER NOT NULL CHECK (ambiguous_tie_count >= 0),
    excluded_count          INTEGER NOT NULL CHECK (excluded_count >= 0),
    run_id                  TEXT NOT NULL REFERENCES survival_eval_runs(run_id) ON DELETE RESTRICT,
    summary_json            JSONB NOT NULL,
    created_at_utc          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
