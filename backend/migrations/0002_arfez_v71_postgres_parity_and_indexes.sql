-- ARFEZ AI v7.1 — Production PostgreSQL 15+ Migration 0002
-- Forward-only additive parity & index migration (does NOT alter 0001).
-- Adds:
--   1. schema_migrations tracking table
--   2. 8 columns present in canonical arfez.core.portfolio_state_store.PositionState
--      that were missing from 0001_arfez_v71_postgres_schema.sql
--   3. Operational indexes for 5-table reconciliation, audit chain, paper gate & agent archive

BEGIN;

CREATE TABLE IF NOT EXISTS schema_migrations (
    migration_name      TEXT PRIMARY KEY,
    checksum_sha256     TEXT NOT NULL,
    applied_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Align positions table columns with canonical PositionState (36 fields)
ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_action_date DATE;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_collar_breach_nyse_date DATE;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS source TEXT NOT NULL DEFAULT 'PORTFOLIO_STATE_STORE';
ALTER TABLE positions ADD COLUMN IF NOT EXISTS asof_date DATE;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS available_at TIMESTAMPTZ;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_exit_risk_score NUMERIC(12, 6);
ALTER TABLE positions ADD COLUMN IF NOT EXISTS active_score_band TEXT;
ALTER TABLE positions ADD COLUMN IF NOT EXISTS last_trim_trigger_score NUMERIC(12, 6);

-- Operational & concurrency indexes
CREATE INDEX IF NOT EXISTS idx_fill_ledger_position_date
    ON fill_ledger (position_id, eval_nyse_date);
CREATE INDEX IF NOT EXISTS idx_fill_ledger_intent_created
    ON fill_ledger (order_intent_id, created_at);
CREATE INDEX IF NOT EXISTS idx_audit_trail_position_id
    ON audit_trail (position_id, audit_id);
CREATE INDEX IF NOT EXISTS idx_forecasts_symbol_created
    ON forecasts (symbol, created_at);
CREATE INDEX IF NOT EXISTS idx_cash_ledger_entry_type_created
    ON cash_ledger (entry_type, created_at);
CREATE INDEX IF NOT EXISTS idx_paper_gate_cohort_created
    ON paper_gate_signals (cohort_label, created_at);
CREATE INDEX IF NOT EXISTS idx_agent_reports_agent_created
    ON agent_reports (agent_id, created_at);
CREATE INDEX IF NOT EXISTS idx_agent_reports_workflow_created
    ON agent_reports (workflow_mode, created_at);

COMMIT;
