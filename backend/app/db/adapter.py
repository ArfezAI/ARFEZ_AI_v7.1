"""ARFEZ AI v7.1 — Database Adapter Layer (SQLite dev/test + PostgreSQL 15+ pooled).

PostgreSQL driver ('psycopg' v3 + 'psycopg_pool') is imported lazily so local
stdlib-only development/test environments continue working cleanly. When
PostgreSQL is selected, missing drivers or connection failures ALWAYS raise
DatabaseUnavailableError and never fall back to SQLite or ':memory:'.
"""
from __future__ import annotations

import hashlib
import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Protocol, Sequence, Tuple

from backend.app.db.config import (
    DatabaseRuntimeConfig,
    DatabaseUnavailableError,
    redact_database_url,
)

DEFAULT_MIGRATIONS_DIR = Path(__file__).resolve().parents[2] / "migrations"


class DBAdapter(Protocol):
    backend: str
    config: DatabaseRuntimeConfig

    def ping(self) -> bool: ...

    @contextmanager
    def transaction(self) -> Iterator[Any]: ...

    def apply_migrations(self, migrations_dir: Path = DEFAULT_MIGRATIONS_DIR) -> List[Dict[str, Any]]: ...

    def get_applied_migrations(self) -> List[str]: ...

    def close(self) -> None: ...


class SQLiteAdapter:
    """Thread-safe SQLite adapter for local development and unit tests only."""

    backend = "sqlite"

    def __init__(self, config: DatabaseRuntimeConfig) -> None:
        if config.backend != "sqlite":
            raise ValueError("SQLiteAdapter requires backend='sqlite'")
        if config.is_production_like:
            raise DatabaseUnavailableError(
                f"DEGRADED_HALT: SQLiteAdapter cannot run in ARFEZ_ENV={config.env}"
            )
        self.config = config
        self._lock = threading.RLock()
        db_target = config.sqlite_path or ":memory:"
        if db_target != ":memory:":
            parent = Path(db_target).expanduser().resolve().parent
            parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(db_target, check_same_thread=False)
        self._conn.execute("PRAGMA foreign_keys = ON")
        if db_target != ":memory:":
            self._conn.execute("PRAGMA journal_mode = WAL")
            self._conn.execute("PRAGMA synchronous = FULL")

    @property
    def conn(self) -> sqlite3.Connection:
        return self._conn

    @property
    def lock(self) -> threading.RLock:
        return self._lock

    def ping(self) -> bool:
        with self._lock:
            row = self._conn.execute("SELECT 1").fetchone()
            return bool(row and row[0] == 1)

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        with self._lock:
            try:
                yield self._conn
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def apply_migrations(self, migrations_dir: Path = DEFAULT_MIGRATIONS_DIR) -> List[Dict[str, Any]]:
        # SQLite dev schema is initialized by PortfolioStateStore + service tables.
        return []

    def get_applied_migrations(self) -> List[str]:
        return []

    def close(self) -> None:
        with self._lock:
            self._conn.close()


class PostgresAdapter:
    """Pooled PostgreSQL 15+ adapter using psycopg v3 + psycopg_pool."""

    backend = "postgres"

    def __init__(self, config: DatabaseRuntimeConfig) -> None:
        if config.backend != "postgres" or not config.database_url:
            raise DatabaseUnavailableError("DEGRADED_HALT: PostgresAdapter requires a PostgreSQL ARFEZ_DATABASE_URL")
        self.config = config
        self._lock = threading.RLock()
        self._pool = self._open_pool()

    def _open_pool(self) -> Any:
        try:
            import psycopg  # type: ignore[import-not-found]
            from psycopg_pool import ConnectionPool  # type: ignore[import-not-found]
        except ImportError as exc:
            raise DatabaseUnavailableError(
                "DEGRADED_HALT: PostgreSQL driver missing. Install 'psycopg[binary,pool]>=3.2.0' "
                "to enable PostgreSQL persistence. Silent SQLite/:memory: fallback is forbidden."
            ) from exc

        redacted = redact_database_url(self.config.database_url)
        try:
            pool = ConnectionPool(
                conninfo=self.config.database_url,
                min_size=self.config.pool_min_size,
                max_size=self.config.pool_max_size,
                timeout=float(self.config.connect_timeout_sec),
                kwargs={
                    "connect_timeout": self.config.connect_timeout_sec,
                    "autocommit": False,
                },
                open=True,
            )
            with pool.connection(timeout=float(self.config.connect_timeout_sec)) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    row = cur.fetchone()
                    if not row or row[0] != 1:
                        raise RuntimeError("Unexpected health probe response")
            return pool
        except psycopg.Error as exc:
            raise DatabaseUnavailableError(
                f"DEGRADED_HALT: Failed to connect to PostgreSQL ({redacted}): {type(exc).__name__}"
            ) from exc
        except Exception as exc:
            raise DatabaseUnavailableError(
                f"DEGRADED_HALT: PostgreSQL pool initialization failed ({redacted}): {type(exc).__name__}"
            ) from exc

    @property
    def lock(self) -> threading.RLock:
        return self._lock

    def ping(self) -> bool:
        try:
            with self._pool.connection(timeout=float(self.config.connect_timeout_sec)) as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT 1")
                    row = cur.fetchone()
                    return bool(row and row[0] == 1)
        except Exception:
            return False

    @contextmanager
    def transaction(self) -> Iterator[Any]:
        """Provides an atomic PostgreSQL transaction with automatic COMMIT/ROLLBACK."""
        with self._pool.connection(timeout=float(self.config.connect_timeout_sec)) as conn:
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def apply_migrations(self, migrations_dir: Path = DEFAULT_MIGRATIONS_DIR) -> List[Dict[str, Any]]:
        """Applies *.sql migrations in lexicographical order with checksum tracking."""
        if not migrations_dir.exists():
            raise FileNotFoundError(f"Migrations directory not found: {migrations_dir}")
        sql_files = sorted(migrations_dir.glob("*.sql"))
        results: List[Dict[str, Any]] = []

        # Ensure migration tracking table exists
        with self.transaction() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS schema_migrations (
                        migration_name  TEXT PRIMARY KEY,
                        checksum_sha256 TEXT NOT NULL,
                        applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                    """
                )

        for path in sql_files:
            raw = path.read_bytes()
            checksum = hashlib.sha256(raw).hexdigest()
            sql_text = raw.decode("utf-8")
            with self.transaction() as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        "SELECT checksum_sha256 FROM schema_migrations WHERE migration_name = %s",
                        (path.name,),
                    )
                    existing = cur.fetchone()
                    if existing is not None:
                        if existing[0] != checksum:
                            raise RuntimeError(
                                f"Migration checksum mismatch for {path.name}: "
                                f"recorded={existing[0]} current={checksum}"
                            )
                        results.append({"migration": path.name, "status": "ALREADY_APPLIED", "checksum_sha256": checksum})
                        continue
                    # Run migration SQL and schema_migrations record inside one atomic transaction.
                    cleaned_lines = [
                        line
                        for line in sql_text.splitlines()
                        if line.strip().upper() not in ("BEGIN;", "COMMIT;")
                    ]
                    cur.execute("\n".join(cleaned_lines))
                    cur.execute(
                        """
                        INSERT INTO schema_migrations (migration_name, checksum_sha256)
                        VALUES (%s, %s)
                        """,
                        (path.name, checksum),
                    )
                    results.append({"migration": path.name, "status": "APPLIED", "checksum_sha256": checksum})
        return results

    def get_applied_migrations(self) -> List[str]:
        try:
            with self._pool.connection(timeout=float(self.config.connect_timeout_sec)) as conn:
                with conn.cursor() as cur:
                    cur.execute(
                        """
                        SELECT EXISTS (
                            SELECT 1 FROM information_schema.tables
                            WHERE table_schema = 'public' AND table_name = 'schema_migrations'
                        )
                        """
                    )
                    exists_row = cur.fetchone()
                    if not exists_row or not exists_row[0]:
                        return []
                    cur.execute("SELECT migration_name FROM schema_migrations ORDER BY migration_name ASC")
                    return [str(r[0]) for r in cur.fetchall()]
        except Exception:
            return []

    def close(self) -> None:
        if getattr(self, "_pool", None) is not None:
            self._pool.close()


def create_adapter(config: DatabaseRuntimeConfig) -> DBAdapter:
    """Factory selecting PostgresAdapter or SQLiteAdapter with zero silent fallback."""
    if config.backend == "postgres":
        return PostgresAdapter(config)
    return SQLiteAdapter(config)


def sql_placeholders(backend: str, count: int) -> str:
    token = "%s" if backend == "postgres" else "?"
    return ", ".join([token] * count)


def adapt_params(backend: str, params: Sequence[Any]) -> Tuple[Any, ...]:
    return tuple(params)
