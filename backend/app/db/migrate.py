"""CLI runner for PostgreSQL 15+ migrations.

Usage:
    ARFEZ_ENV=shadow ARFEZ_DATABASE_URL="postgresql://user:pass@host:5432/arfez" \
        python3 -m backend.app.db.migrate
"""
from __future__ import annotations

import json
import sys

from backend.app.db.adapter import DEFAULT_MIGRATIONS_DIR, PostgresAdapter
from backend.app.db.config import DatabaseUnavailableError, resolve_database_config


def main() -> int:
    try:
        cfg = resolve_database_config()
        if cfg.backend != "postgres":
            print(
                json.dumps(
                    {
                        "status": "SKIPPED_NOT_POSTGRES",
                        "database_mode": cfg.database_mode_label,
                        "detail": "Set ARFEZ_DATABASE_URL=postgresql://... to execute PostgreSQL migrations.",
                    },
                    indent=2,
                )
            )
            return 1
        adapter = PostgresAdapter(cfg)
        try:
            applied = adapter.apply_migrations(DEFAULT_MIGRATIONS_DIR)
            print(json.dumps({"status": "OK", "target": cfg.redacted_target, "migrations": applied}, indent=2))
            return 0
        finally:
            adapter.close()
    except DatabaseUnavailableError as exc:
        print(json.dumps({"status": "DEGRADED_HALT", "error": str(exc)}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
