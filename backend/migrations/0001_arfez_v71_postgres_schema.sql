-- ARFEZ AI v7.1 — Production PostgreSQL 15+ Schema (Migration 0001)
-- Tek Python Çekirdek Kökü: arfez_repo/ (8/8 güvenlik kilidi korunur)
-- Tasarım İlkesi: 5 ayrı değişmez mutabakat kaydı:
--   forecasts -> decision_snapshots -> order_intents -> fill_ledger -> positions / cash_ledger
-- Altın Kural: fill_ledger içinde doğrulanmış bir dolum satırı olmadan positions ve cash_ledger ASLA değişmez.
-- Eşzamanlılık: Worker süreçleri order_intents/job kuyruklarında SELECT ... FOR UPDATE SKIP LOCKED kullanır.

BEGIN;

CREATE TABLE IF NOT EXISTS canonical_snapshots (
    snapshot_id         TEXT PRIMARY KEY,
    asof_date           DATE NOT NULL,
    data_snapshot_sha256 TEXT NOT NULL,
    record_count        INTEGER NOT NULL CHECK (record_count > 0),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS canonical_market_records (
    record_id           BIGSERIAL PRIMARY KEY,
    snapshot_id         TEXT NOT NULL REFERENCES canonical_snapshots(snapshot_id) ON DELETE RESTRICT,
    symbol              TEXT NOT NULL,
    currency            CHAR(3) NOT NULL,
    instrument_class    TEXT,
    price_basis         TEXT NOT NULL CHECK (price_basis IN ('LAST_CLOSE', 'BID', 'ASK', 'MID', 'ADJUSTED_CLOSE')),
    value               NUMERIC(20, 6) NOT NULL CHECK (value > 0),
    asof_date           DATE NOT NULL,
    published_at        TIMESTAMPTZ NOT NULL,
    available_at        TIMESTAMPTZ NOT NULL,
    revision_no         INTEGER NOT NULL CHECK (revision_no >= 1),
    source              TEXT NOT NULL,
    data_type           TEXT NOT NULL CHECK (data_type IN ('DIRECT', 'DERIVED', 'PROXY', 'SYNTHETIC')),
    quality_status      TEXT NOT NULL CHECK (quality_status IN ('VERIFIED', 'PARTIALLY_VERIFIED', 'QUARANTINED', 'DATA_UNAVAILABLE')),
    payload_sha256      TEXT NOT NULL,
    CHECK (available_at >= published_at),
    UNIQUE (snapshot_id, symbol, price_basis, revision_no)
);

CREATE INDEX IF NOT EXISTS idx_cmr_symbol_asof ON canonical_market_records (symbol, asof_date, available_at);

-- 1. Tahmin Defteri (append-only)
CREATE TABLE IF NOT EXISTS forecasts (
    forecast_id         TEXT PRIMARY KEY,
    snapshot_id         TEXT NOT NULL REFERENCES canonical_snapshots(snapshot_id) ON DELETE RESTRICT,
    symbol              TEXT NOT NULL,
    horizon_days        INTEGER NOT NULL CHECK (horizon_days > 0),
    dir_prob            NUMERIC(6, 4),
    ret_prob            NUMERIC(6, 4),
    class_probability_json JSONB NOT NULL,
    arfez_score         NUMERIC(6, 2),
    model_version       TEXT NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. Karar Yeniden Üretilebilirlik Defteri (append-only)
CREATE TABLE IF NOT EXISTS decision_snapshots (
    decision_id             TEXT PRIMARY KEY,
    snapshot_id             TEXT NOT NULL REFERENCES canonical_snapshots(snapshot_id) ON DELETE RESTRICT,
    data_snapshot_sha256    TEXT NOT NULL,
    config_hash             TEXT NOT NULL,
    engine_version          TEXT NOT NULL,
    prompt_manifest_version TEXT NOT NULL,
    model_version           TEXT NOT NULL,
    active_locks_json       JSONB NOT NULL,
    gate_results_json       JSONB NOT NULL,
    decision                TEXT NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_dec_snapshot ON decision_snapshots (snapshot_id, created_at);

-- 3. Pozisyon Durumu (yalnızca fill_ledger doğrulaması ile güncellenir)
CREATE TABLE IF NOT EXISTS positions (
    position_id             TEXT PRIMARY KEY,
    symbol                  TEXT NOT NULL,
    entry_price             NUMERIC(20, 6) NOT NULL CHECK (entry_price > 0),
    entry_time              TIMESTAMPTZ NOT NULL,
    initial_quantity        INTEGER NOT NULL CHECK (initial_quantity > 0),
    current_quantity        INTEGER NOT NULL CHECK (current_quantity >= 0),
    initial_stop            NUMERIC(20, 6) NOT NULL,
    current_stop            NUMERIC(20, 6) NOT NULL,
    highest_high_since_entry NUMERIC(20, 6) NOT NULL,
    profit_floor            NUMERIC(20, 6) NOT NULL DEFAULT 0,
    trim_level              INTEGER NOT NULL DEFAULT 0,
    status                  TEXT NOT NULL,
    cooldown_until          TIMESTAMPTZ,
    realized_pnl            NUMERIC(20, 6) NOT NULL DEFAULT 0,
    exit_reasons_log        JSONB NOT NULL DEFAULT '[]'::jsonb,
    front_run_tp_executed   BOOLEAN NOT NULL DEFAULT FALSE,
    liquidity_confidence_level TEXT NOT NULL DEFAULT 'UNKNOWN',
    stop_buffer_applied     NUMERIC(20, 6) NOT NULL DEFAULT 0,
    tp_front_run_offset     NUMERIC(20, 6) NOT NULL DEFAULT 0,
    effective_rr_net        NUMERIC(20, 6),
    recommended_order_type  TEXT NOT NULL DEFAULT 'MKT',
    intraday_breach_count   INTEGER NOT NULL DEFAULT 0,
    asymmetric_tpsl_active  BOOLEAN NOT NULL DEFAULT FALSE,
    intraday_breach_timestamps JSONB NOT NULL DEFAULT '[]'::jsonb,
    avg_entry_cost          NUMERIC(20, 6) NOT NULL DEFAULT 0,
    cost_basis_usd          NUMERIC(20, 6) NOT NULL DEFAULT 0,
    schema_version          TEXT NOT NULL DEFAULT '7.1',
    quality_status          TEXT NOT NULL DEFAULT 'VALID',
    updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_positions_symbol_status ON positions (symbol, status);

-- 4. Emir Niyeti Defteri (karar ile dolum arasındaki sınır)
CREATE TABLE IF NOT EXISTS order_intents (
    order_intent_id         TEXT PRIMARY KEY,
    decision_id             TEXT REFERENCES decision_snapshots(decision_id) ON DELETE RESTRICT,
    position_id             TEXT NOT NULL REFERENCES positions(position_id) ON DELETE RESTRICT,
    symbol                  TEXT NOT NULL,
    action                  TEXT NOT NULL CHECK (action IN ('TRIM_25', 'TRIM_50', 'TRIM_75', 'EXIT')),
    intended_qty            INTEGER NOT NULL CHECK (intended_qty > 0),
    filled_qty              INTEGER NOT NULL DEFAULT 0 CHECK (filled_qty >= 0 AND filled_qty <= intended_qty),
    limit_or_ref_price      NUMERIC(20, 6),
    recommended_order_type  TEXT NOT NULL DEFAULT 'MKT',
    front_run_tp_triggered  BOOLEAN NOT NULL DEFAULT FALSE,
    status                  TEXT NOT NULL DEFAULT 'PENDING_FILL_CONFIRMATION',
    broker_seq_scope        TEXT NOT NULL DEFAULT 'ORDER_INTENT',
    last_broker_event_seq   BIGINT NOT NULL DEFAULT 0,
    last_broker_event_ts    TIMESTAMPTZ,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_intents_status_created ON order_intents (status, created_at);

-- 5. Gerçekleşen Dolum Defteri (idempotent & append-only; CORRECTED/BUSTED parent_fill_id ile eklenir)
CREATE TABLE IF NOT EXISTS fill_ledger (
    fill_id                 TEXT PRIMARY KEY,
    order_intent_id         TEXT NOT NULL REFERENCES order_intents(order_intent_id) ON DELETE RESTRICT,
    position_id             TEXT NOT NULL REFERENCES positions(position_id) ON DELETE RESTRICT,
    action                  TEXT NOT NULL,
    fill_status             TEXT NOT NULL CHECK (fill_status IN ('PARTIAL', 'FILLED', 'CANCELLED', 'BUSTED', 'CORRECTED')),
    gross_filled_qty        INTEGER NOT NULL,
    net_filled_qty          INTEGER NOT NULL,
    fill_price              NUMERIC(20, 6) NOT NULL CHECK (fill_price >= 0),
    commission              NUMERIC(20, 6) NOT NULL DEFAULT 0,
    cash_delta              NUMERIC(20, 6) NOT NULL DEFAULT 0,
    pnl_delta               NUMERIC(20, 6) NOT NULL DEFAULT 0,
    parent_fill_id          TEXT REFERENCES fill_ledger(fill_id) ON DELETE RESTRICT,
    broker_event_seq        BIGINT NOT NULL CHECK (broker_event_seq >= 1),
    broker_event_ts         TIMESTAMPTZ,
    eval_nyse_date          DATE NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (order_intent_id, broker_event_seq)
);

-- 6. Nakit Hareket Defteri (append-only; fill_ledger olmadan güncellenmez)
CREATE TABLE IF NOT EXISTS cash_ledger (
    cash_entry_id           TEXT PRIMARY KEY,
    fill_id                 TEXT UNIQUE REFERENCES fill_ledger(fill_id) ON DELETE RESTRICT,
    entry_type              TEXT NOT NULL CHECK (entry_type IN ('INITIAL_DEPOSIT', 'FILL_SETTLEMENT', 'FILL_ADJUSTMENT', 'DIVIDEND', 'FEE')),
    currency                CHAR(3) NOT NULL DEFAULT 'USD',
    cash_delta              NUMERIC(20, 6) NOT NULL,
    note                    TEXT,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 7. SHA-256 Hash-Zincirli Denetim İzi (append-only)
CREATE TABLE IF NOT EXISTS audit_trail (
    audit_id                BIGSERIAL PRIMARY KEY,
    decision_id             TEXT UNIQUE NOT NULL,
    symbol                  TEXT NOT NULL,
    position_id             TEXT NOT NULL,
    prev_hash               TEXT NOT NULL,
    record_hash             TEXT NOT NULL,
    payload_json            JSONB NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 8. Auth Nonce, Paper Gate & Manuel Ajan Raporları
CREATE TABLE IF NOT EXISTS auth_nonces (
    nonce                   TEXT PRIMARY KEY,
    subject_id              TEXT NOT NULL,
    expires_at              TIMESTAMPTZ NOT NULL,
    consumed_at             TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS paper_gate_signals (
    signal_id               TEXT PRIMARY KEY,
    decision_id             TEXT REFERENCES decision_snapshots(decision_id) ON DELETE RESTRICT,
    q_signal                NUMERIC(8, 6),
    ef_status               TEXT NOT NULL,
    ef_score                NUMERIC(8, 6),
    cohort_label            TEXT NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_reports (
    report_id               TEXT PRIMARY KEY,
    agent_id                TEXT NOT NULL,
    workflow_mode           TEXT NOT NULL CHECK (workflow_mode IN ('MOD_1_SPEC_REVIEW', 'MOD_2_INVESTMENT_ANALYSIS')),
    report_filename         TEXT NOT NULL,
    prompt_manifest_version TEXT NOT NULL,
    prompt_sha256           TEXT NOT NULL,
    content_sha256          TEXT NOT NULL,
    content_markdown        TEXT NOT NULL,
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

COMMIT;
