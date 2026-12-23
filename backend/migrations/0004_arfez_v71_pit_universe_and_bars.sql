-- ARFEZ AI v7.1 — P0-3 Survivorship-Free Universe, Corporate Actions & PIT OHLCV Bars (Migration 0004)
-- Strictly additive forward-only migration (does NOT modify 0001..0003).
-- Enforces PIT causal ordering: published_at <= available_at <= retrieved_at and revision_no >= 1.

BEGIN;

CREATE TABLE IF NOT EXISTS security_master (
    security_id         TEXT PRIMARY KEY,
    symbol              TEXT NOT NULL,
    cik                 TEXT,
    exchange            TEXT NOT NULL,
    sector_gics         TEXT,
    currency            CHAR(3) NOT NULL CHECK (char_length(currency) = 3),
    listing_date        DATE NOT NULL,
    delisting_date      DATE,
    delisting_reason    TEXT NOT NULL DEFAULT 'ACTIVE'
        CHECK (delisting_reason IN ('ACTIVE', 'MERGER_CASH', 'MERGER_STOCK', 'BANKRUPTCY', 'DELISTED_OTHER')),
    final_settlement_px NUMERIC(20, 6) CHECK (final_settlement_px IS NULL OR final_settlement_px >= 0),
    created_at          TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (delisting_date IS NULL OR delisting_date >= listing_date)
);

CREATE INDEX IF NOT EXISTS idx_security_master_symbol ON security_master (symbol, listing_date);

CREATE TABLE IF NOT EXISTS universe_membership_pit (
    membership_id       BIGSERIAL PRIMARY KEY,
    index_code          TEXT NOT NULL,
    security_id         TEXT NOT NULL REFERENCES security_master(security_id) ON DELETE RESTRICT,
    effective_from      DATE NOT NULL,
    effective_to        DATE,
    published_at        TIMESTAMPTZ NOT NULL,
    available_at        TIMESTAMPTZ NOT NULL,
    retrieved_at        TIMESTAMPTZ NOT NULL,
    source              TEXT NOT NULL,
    revision_no         INTEGER NOT NULL CHECK (revision_no >= 1),
    CHECK (effective_to IS NULL OR effective_to >= effective_from),
    CHECK (available_at >= published_at),
    CHECK (retrieved_at >= available_at),
    UNIQUE (index_code, security_id, effective_from, revision_no, source)
);

CREATE INDEX IF NOT EXISTS idx_universe_pit_lookup
    ON universe_membership_pit (index_code, effective_from, effective_to, available_at);

CREATE TABLE IF NOT EXISTS corporate_actions_pit (
    action_id           BIGSERIAL PRIMARY KEY,
    security_id         TEXT NOT NULL REFERENCES security_master(security_id) ON DELETE RESTRICT,
    symbol              TEXT NOT NULL,
    action_type         TEXT NOT NULL
        CHECK (action_type IN ('SPLIT', 'DIVIDEND', 'MERGER_CASH', 'MERGER_STOCK', 'BANKRUPTCY', 'DELIST')),
    ex_date             DATE NOT NULL,
    payable_date        DATE,
    ratio_or_amount     NUMERIC(20, 8) NOT NULL CHECK (ratio_or_amount >= 0),
    currency            CHAR(3) NOT NULL CHECK (char_length(currency) = 3),
    published_at        TIMESTAMPTZ NOT NULL,
    available_at        TIMESTAMPTZ NOT NULL,
    retrieved_at        TIMESTAMPTZ NOT NULL,
    source              TEXT NOT NULL,
    revision_no         INTEGER NOT NULL CHECK (revision_no >= 1),
    CHECK (available_at >= published_at),
    CHECK (retrieved_at >= available_at),
    UNIQUE (security_id, action_type, ex_date, revision_no, source)
);

CREATE INDEX IF NOT EXISTS idx_corp_actions_pit_lookup
    ON corporate_actions_pit (security_id, ex_date, available_at);

CREATE TABLE IF NOT EXISTS ohlcv_bars_pit (
    bar_id              BIGSERIAL PRIMARY KEY,
    security_id         TEXT NOT NULL REFERENCES security_master(security_id) ON DELETE RESTRICT,
    symbol              TEXT NOT NULL,
    bar_date            DATE NOT NULL,
    open                NUMERIC(20, 6) NOT NULL CHECK (open > 0),
    high                NUMERIC(20, 6) NOT NULL CHECK (high > 0),
    low                 NUMERIC(20, 6) NOT NULL CHECK (low > 0),
    close               NUMERIC(20, 6) NOT NULL CHECK (close > 0),
    adj_close           NUMERIC(20, 6) CHECK (adj_close IS NULL OR adj_close > 0),
    volume              NUMERIC(24, 4) NOT NULL CHECK (volume >= 0),
    adv_usd_20d         NUMERIC(24, 4) CHECK (adv_usd_20d IS NULL OR adv_usd_20d >= 0),
    currency            CHAR(3) NOT NULL CHECK (char_length(currency) = 3),
    asof_date           DATE NOT NULL,
    published_at        TIMESTAMPTZ NOT NULL,
    available_at        TIMESTAMPTZ NOT NULL,
    retrieved_at        TIMESTAMPTZ NOT NULL,
    source              TEXT NOT NULL,
    revision_no         INTEGER NOT NULL CHECK (revision_no >= 1),
    quality_status      TEXT NOT NULL
        CHECK (quality_status IN ('VERIFIED', 'PARTIALLY_VERIFIED', 'QUARANTINED', 'DATA_UNAVAILABLE')),
    payload_sha256      TEXT NOT NULL,
    CHECK (high >= low),
    CHECK (available_at >= published_at),
    CHECK (retrieved_at >= available_at),
    CHECK (asof_date <= bar_date OR asof_date = bar_date),
    UNIQUE (security_id, bar_date, revision_no, source)
);

CREATE INDEX IF NOT EXISTS idx_ohlcv_pit_lookup
    ON ohlcv_bars_pit (security_id, bar_date, available_at, revision_no);
CREATE INDEX IF NOT EXISTS idx_ohlcv_symbol_date
    ON ohlcv_bars_pit (symbol, bar_date);

COMMIT;
