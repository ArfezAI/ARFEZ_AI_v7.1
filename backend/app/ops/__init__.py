"""ARFEZ AI v7.1 — 24/7 Always-On Operations Package (EK-P).

Modules:
  - scheduler: NYSE/NASDAQ calendar-aware idempotent job generator (never chains A0-A5)
  - worker: Claim/execute loop (PG SKIP LOCKED + SQLite dev) with retry/backoff & DEAD_LETTER
  - watchdog: Heartbeat, 8/8 security lock & prompt manifest SHA-256 integrity checks
"""
