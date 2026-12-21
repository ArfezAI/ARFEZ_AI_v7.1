"""ARFEZ AI v7.1 — Database configuration and adapter exports.

NOTE: PortfolioRepository / PostgresPortfolioRepository live in
backend.app.db.repository and are imported on demand to keep CLI tools
(e.g. backend.app.db.migrate) free of arfez_repo sys.path coupling.
"""
from backend.app.db.config import (
    DatabaseConfigError,
    DatabaseRuntimeConfig,
    DatabaseUnavailableError,
    PRODUCTION_LIKE_ENVS,
    redact_database_url,
    resolve_database_config,
)
from backend.app.db.adapter import DBAdapter, PostgresAdapter, SQLiteAdapter

__all__ = [
    "DatabaseConfigError",
    "DatabaseRuntimeConfig",
    "DatabaseUnavailableError",
    "PRODUCTION_LIKE_ENVS",
    "redact_database_url",
    "resolve_database_config",
    "DBAdapter",
    "PostgresAdapter",
    "SQLiteAdapter",
]
