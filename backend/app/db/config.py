"""ARFEZ AI v7.1 — Fail-closed database runtime configuration.

Rules:
  - In production / shadow environments (ARFEZ_ENV in {production, prod, shadow}),
    PostgreSQL (ARFEZ_DATABASE_URL starting with postgresql:// or postgres://) is
    MANDATORY. ':memory:' and silent SQLite fallback are strictly forbidden.
  - Whenever ARFEZ_DATABASE_URL is configured with a PostgreSQL scheme, any
    connection or driver failure raises DatabaseUnavailableError (DEGRADED_HALT)
    instead of falling back to SQLite.
  - In development / test without ARFEZ_DATABASE_URL, SQLite remains supported
    for backward compatibility (file-backed via ARFEZ_SQLITE_DB_PATH or :memory:).
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urlsplit, urlunsplit

PRODUCTION_LIKE_ENVS = frozenset({"production", "prod", "shadow"})
POSTGRES_SCHEMES = frozenset({"postgresql", "postgres"})


class DatabaseConfigError(ValueError):
    """Raised when DB runtime settings violate safety/persistence policy."""


class DatabaseUnavailableError(RuntimeError):
    """Raised when required PostgreSQL persistence is unavailable (triggers DEGRADED_HALT)."""


def redact_database_url(url: Optional[str]) -> Optional[str]:
    """Masks user password before returning or logging any database URL."""
    if not url:
        return None
    try:
        parts = urlsplit(url)
        if not parts.scheme:
            return "<INVALID_URL>"
        netloc = parts.netloc
        if "@" in netloc:
            userinfo, hostinfo = netloc.rsplit("@", 1)
            user = userinfo.split(":", 1)[0]
            netloc = f"{user}:***@{hostinfo}"
        return urlunsplit((parts.scheme, netloc, parts.path, parts.query, parts.fragment))
    except Exception:
        return "<REDACTED_URL>"


@dataclass(frozen=True)
class DatabaseRuntimeConfig:
    env: str
    backend: str  # "postgres" | "sqlite"
    database_url: Optional[str]
    sqlite_path: Optional[str]
    pool_min_size: int = 1
    pool_max_size: int = 10
    connect_timeout_sec: int = 5

    @property
    def is_production_like(self) -> bool:
        return self.env in PRODUCTION_LIKE_ENVS

    @property
    def is_in_memory(self) -> bool:
        return self.backend == "sqlite" and (self.sqlite_path or ":memory:") == ":memory:"

    @property
    def redacted_target(self) -> str:
        if self.backend == "postgres":
            return redact_database_url(self.database_url) or "<MISSING_POSTGRES_URL>"
        return f"sqlite://{self.sqlite_path or ':memory:'}"

    @property
    def database_mode_label(self) -> str:
        if self.backend == "postgres":
            return "POSTGRESQL_15_PERSISTENT"
        if self.is_in_memory:
            return "LOCAL_SQLITE_IN_MEMORY_DEV_ONLY"
        return "LOCAL_SQLITE_FILE_PERSISTENT_DEV"


def resolve_database_config(
    *,
    env: Optional[str] = None,
    database_url: Optional[str] = None,
    sqlite_db_path: Optional[str] = None,
    pool_min_size: Optional[int] = None,
    pool_max_size: Optional[int] = None,
    connect_timeout_sec: Optional[int] = None,
) -> DatabaseRuntimeConfig:
    """Resolves database config deterministically with strict fail-closed guards."""
    resolved_env = (env if env is not None else os.environ.get("ARFEZ_ENV", "development")).strip().lower()
    raw_url = (database_url if database_url is not None else os.environ.get("ARFEZ_DATABASE_URL", "")).strip()
    raw_sqlite = (
        sqlite_db_path if sqlite_db_path is not None else os.environ.get("ARFEZ_SQLITE_DB_PATH", "")
    ).strip()

    min_pool = int(pool_min_size if pool_min_size is not None else os.environ.get("ARFEZ_DB_POOL_MIN", "1"))
    max_pool = int(pool_max_size if pool_max_size is not None else os.environ.get("ARFEZ_DB_POOL_MAX", "10"))
    timeout = int(
        connect_timeout_sec
        if connect_timeout_sec is not None
        else os.environ.get("ARFEZ_DB_CONNECT_TIMEOUT_SEC", "5")
    )
    if min_pool < 1 or max_pool < min_pool or timeout < 1:
        raise DatabaseConfigError("Invalid DB pool/timeout settings (require 1 <= min <= max, timeout >= 1)")

    is_prod_like = resolved_env in PRODUCTION_LIKE_ENVS

    if raw_url:
        scheme = urlsplit(raw_url).scheme.lower()
        if scheme in POSTGRES_SCHEMES:
            return DatabaseRuntimeConfig(
                env=resolved_env,
                backend="postgres",
                database_url=raw_url,
                sqlite_path=None,
                pool_min_size=min_pool,
                pool_max_size=max_pool,
                connect_timeout_sec=timeout,
            )
        if is_prod_like:
            raise DatabaseUnavailableError(
                f"DEGRADED_HALT: ARFEZ_ENV={resolved_env} requires PostgreSQL (postgresql:// or postgres://), "
                f"got unsupported scheme '{scheme or 'empty'}'. Silent SQLite/:memory: fallback is forbidden."
            )
        if scheme == "sqlite":
            path = raw_url[len("sqlite://"):]
            if path in ("", "/:memory:", ":memory:"):
                return DatabaseRuntimeConfig(
                    env=resolved_env,
                    backend="sqlite",
                    database_url=None,
                    sqlite_path=":memory:",
                    pool_min_size=1,
                    pool_max_size=1,
                    connect_timeout_sec=timeout,
                )
            return DatabaseRuntimeConfig(
                env=resolved_env,
                backend="sqlite",
                database_url=None,
                sqlite_path=path.lstrip("/") if path.startswith("///") else path,
                pool_min_size=1,
                pool_max_size=1,
                connect_timeout_sec=timeout,
            )
        raise DatabaseConfigError(
            f"Unsupported ARFEZ_DATABASE_URL scheme '{scheme}'. Expected postgresql://, postgres://, or sqlite://"
        )

    # No ARFEZ_DATABASE_URL provided
    if is_prod_like:
        raise DatabaseUnavailableError(
            f"DEGRADED_HALT: ARFEZ_ENV={resolved_env} requires ARFEZ_DATABASE_URL pointing to PostgreSQL 15+. "
            "SQLite and ':memory:' are strictly forbidden in production/shadow mode."
        )

    # Explicitly reject ':memory:' only if someone tried to configure prod-like path;
    # in dev/test, preserve backward compatibility.
    chosen_sqlite = raw_sqlite or ":memory:"
    return DatabaseRuntimeConfig(
        env=resolved_env,
        backend="sqlite",
        database_url=None,
        sqlite_path=chosen_sqlite,
        pool_min_size=1,
        pool_max_size=1,
        connect_timeout_sec=timeout,
    )
