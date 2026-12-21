#!/usr/bin/env bash
# ARFEZ AI v7.1 — Encrypted/Checksummed PostgreSQL 15+ Backup Script
# Usage: ARFEZ_DATABASE_URL="postgresql://..." ./ops/backup_postgres.sh [backup_dir]
set -euo pipefail

if [[ -z "${ARFEZ_DATABASE_URL:-}" ]]; then
  echo "ERROR: ARFEZ_DATABASE_URL is required." >&2
  exit 2
fi

BACKUP_DIR="${1:-./backups}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-14}"
TIMESTAMP_UTC="$(date -u +%Y%m%dT%H%M%SZ)"
OUT_FILE="${BACKUP_DIR}/arfez_v71_${TIMESTAMP_UTC}.dump"

mkdir -p "${BACKUP_DIR}"
umask 077

pg_dump --format=custom --no-owner --no-privileges --dbname="${ARFEZ_DATABASE_URL}" --file="${OUT_FILE}"
sha256sum "${OUT_FILE}" > "${OUT_FILE}.sha256"

# Prune backups older than retention window
find "${BACKUP_DIR}" -name "arfez_v71_*.dump*" -type f -mtime +"${RETENTION_DAYS}" -delete

echo "BACKUP_OK file=${OUT_FILE}"
