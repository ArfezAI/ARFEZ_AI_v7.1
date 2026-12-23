-- ARFEZ AI v7.1 — Persistent Centralized Ops Halt Gate, Hash-Chained Audit Log & ABORTED_BY_HALT Status (Migration 0005, Round 4.2)
-- Strictly additive migration. Does NOT modify 0001-0004 or grant any broker/execution authority.

BEGIN;

CREATE TABLE IF NOT EXISTS ops_halt_state (
    gate_id                 TEXT PRIMARY KEY,
    halted                  BOOLEAN NOT NULL DEFAULT FALSE,
    status                  TEXT NOT NULL CHECK (status IN ('RUNNING', 'DEGRADED_HALT')),
    reason                  TEXT NOT NULL,
    source                  TEXT NOT NULL,
    details_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    halted_at_utc           TIMESTAMPTZ,
    cleared_by              TEXT,
    cleared_at_utc          TIMESTAMPTZ,
    updated_at_utc          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

INSERT INTO ops_halt_state (gate_id, halted, status, reason, source)
VALUES ('GLOBAL', FALSE, 'RUNNING', 'MIGRATION_0005_INIT', 'MIGRATION')
ON CONFLICT (gate_id) DO NOTHING;

CREATE TABLE IF NOT EXISTS ops_halt_audit (
    event_seq               BIGSERIAL,
    event_id                TEXT PRIMARY KEY,
    gate_id                 TEXT NOT NULL,
    event_type              TEXT NOT NULL CHECK (event_type IN ('HALT_TRIGGERED', 'HALT_CLEARED')),
    actor                   TEXT NOT NULL,
    approval_ticket_id      TEXT,
    reason                  TEXT NOT NULL,
    details_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    prev_hash               TEXT NOT NULL,
    record_hash             TEXT NOT NULL,
    created_at_utc          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_ops_halt_audit_gate_seq
    ON ops_halt_audit (gate_id, event_seq ASC);

-- Allow ABORTED_BY_HALT state on job_runs for in-flight jobs interrupted by global DEGRADED_HALT
ALTER TABLE job_runs DROP CONSTRAINT IF EXISTS job_runs_status_check;
ALTER TABLE job_runs ADD CONSTRAINT job_runs_status_check
    CHECK (status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'DEAD_LETTER', 'ABORTED_BY_HALT'));

COMMIT;
