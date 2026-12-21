# ARFEZ AI v7.1 — Windows 24/7 Startup Helper (Docker Compose)
# Usage: .\ops\windows_start_arfez.ps1 [-EnvFile .env]

param(
    [string]$EnvFile = ".env"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path $EnvFile)) {
    throw "Missing environment file: $EnvFile. Copy .env.example to .env and configure POSTGRES_PASSWORD, ARFEZ_API_TOKEN, ARFEZ_ADMIN_TOKEN."
}

Write-Host "[ARFEZ v7.1] Starting PostgreSQL 15, migrations, API, and worker..." -ForegroundColor Cyan
docker compose --env-file $EnvFile up -d --build

Write-Host "[ARFEZ v7.1] Checking service status..." -ForegroundColor Cyan
docker compose ps

Write-Host "[ARFEZ v7.1] Probing API health endpoint..." -ForegroundColor Cyan
try {
    $health = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/health" -TimeoutSec 10
    $health | ConvertTo-Json -Depth 4
} catch {
    Write-Warning "Health probe failed. Check logs via: docker compose logs -f arfez-api arfez-worker"
    exit 1
}
