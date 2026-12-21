-- ARFEZ AI v7.1 — 24/7 Always-On Ops, Job Queue & Watchdog Schema (Migration 0003)
-- Aligned with EK-P (24/7 Always-On Architecture) and Task 1 PostgreSQL persistence.
-- Governance rule: A0-A5 agent chaining is NEVER scheduled automatically here.

BEGIN;

CREATE TABLE IF NOT EXISTS scheduled_jobs (
    job_name                TEXT PRIMARY KEY,
    job_type                TEXT NOT NULL CHECK (job_type IN (
                                'PROVIDER_HEALTH_CHECK',
                                'CANONICAL_SNAPSHOT_REFRESH',
                                'UNIFIED_CYCLE_DRY_RUN',
                                'RECONCILIATION_AUDIT',
                                'WATCHDOG_INTEGRITY_CHECK'
                            )),
    cron_label              TEXT NOT NULL,
    market_hours_only       BOOLEAN NOT NULL DEFAULT FALSE,
    enabled                 BOOLEAN NOT NULL DEFAULT TRUE,
    max_attempts            INTEGER NOT NULL DEFAULT 3 CHECK (max_attempts >= 1 AND max_attempts <= 10),
    payload_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS job_runs (
    job_run_id              TEXT PRIMARY KEY,
    job_key                 TEXT NOT NULL UNIQUE,
    job_name                TEXT NOT NULL REFERENCES scheduled_jobs(job_name) ON DELETE RESTRICT,
    job_type                TEXT NOT NULL,
    status                  TEXT NOT NULL CHECK (status IN ('PENDING', 'RUNNING', 'SUCCEEDED', 'FAILED', 'DEAD_LETTER')),
    attempts                INTEGER NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    max_attempts            INTEGER NOT NULL DEFAULT 3 CHECK (max_attempts >= 1),
    scheduled_for_utc       TIMESTAMPTZ NOT NULL,
    available_at_utc        TIMESTAMPTZ NOT NULL,
    started_at_utc          TIMESTAMPTZ,
    finished_at_utc         TIMESTAMPTZ,
    worker_id               TEXT,
    payload_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    result_json             JSONB,
    last_error              TEXT,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_job_runs_claimable
    ON job_runs (status, available_at_utc, scheduled_for_utc)
    WHERE status = 'PENDING';

CREATE INDEX IF NOT EXISTS idx_job_runs_job_name_created
    ON job_runs (job_name, created_at DESC);

CREATE TABLE IF NOT EXISTS service_heartbeats (
    service_name            TEXT PRIMARY KEY,
    instance_id             TEXT NOT NULL,
    status                  TEXT NOT NULL CHECK (status IN ('OK', 'DEGRADED_HALT', 'ERROR')),
    details_json            JSONB NOT NULL DEFAULT '{}'::jsonb,
    last_heartbeat_utc      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS kill_switch_state (
    state_id                TEXT PRIMARY KEY,
    status                  TEXT NOT NULL CHECK (status IN ('NORMAL', 'WARNING', 'THROTTLE', 'RECOVERING', 'HARD_STOP', 'HALT', 'LATCHED')),
    latched_at              TIMESTAMPTZ,
    clean_consecutive_cycles INTEGER NOT NULL DEFAULT 0 CHECK (clean_consecutive_cycles >= 0),
    recovering_clean_days   INTEGER NOT NULL DEFAULT 0 CHECK (recovering_clean_days >= 0),
    measurement_week_id     TEXT,
    calendar_reset          BOOLEAN NOT NULL DEFAULT FALSE CHECK (calendar_reset = FALSE),
    last_reason             TEXT NOT NULL,
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Seed safe default kill switch row (never auto-resets by calendar week).
INSERT INTO kill_switch_state (state_id, status, last_reason)
VALUES ('GLOBAL', 'NORMAL', 'MIGRATION_0003_INIT')
ON CONFLICT (state_id) DO NOTHING;

-- Seed non-mutating operational scheduled jobs (zero broker orders, zero A0-A5 auto-chaining).
INSERT INTO scheduled_jobs (job_name, job_type, cron_label, market_hours_only, enabled, max_attempts)
VALUES
    ('provider_health_15m', 'PROVIDER_HEALTH_CHECK', '*/15 * * * *', FALSE, TRUE, 3),
    ('reconciliation_audit_1h', 'RECONCILIATION_AUDIT', '0 * * * *', FALSE, TRUE, 3),
    ('watchdog_integrity_5m', 'WATCHDOG_INTEGRITY_CHECK', '*/5 * * * *', FALSE, TRUE, 2),
    ('unified_cycle_eod_dryrun', 'UNIFIED_CYCLE_DRY_RUN', '15 16 * * 1-5 America/New_York', TRUE, TRUE, 3)
ON CONFLICT (job_name) DO NOTHING;

COMMIT;
