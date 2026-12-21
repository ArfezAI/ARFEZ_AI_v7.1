"""ARFEZ AI v7.1 — Continuous 24/7 Worker Runner CLI (EK-P).

Run in production/shadow (requires live PostgreSQL 15+ and migrations 0001-0003):
    python3 -m backend.app.ops.runner --poll-seconds 15
"""
from __future__ import annotations

import argparse
import signal
import sys
import time
from typing import Any, Dict

from backend.app.ops.scheduler import JobScheduler
from backend.app.ops.watchdog import run_watchdog_report
from backend.app.ops.worker import JobWorker
from backend.app.services import MANIFEST_PATH, PROMPTS_DIR, ArfezStage1Service


def build_default_handlers(service: ArfezStage1Service) -> Dict[str, Any]:
    return {
        "PROVIDER_HEALTH_CHECK": lambda _payload: service.get_data_providers_status(),
        "RECONCILIATION_AUDIT": lambda _payload: service.get_portfolio_reconciliation(),
        "WATCHDOG_INTEGRITY_CHECK": lambda _payload: run_watchdog_report(
            locks=service.get_locks_and_config().get("immutable_security_locks", {}),
            prompts_dir=PROMPTS_DIR,
            manifest_path=MANIFEST_PATH,
            adapter=service._require_portfolio().adapter,
        ),
        "UNIFIED_CYCLE_DRY_RUN": lambda payload: (
            service.run_unified_cycle(payload)
            if isinstance(payload, dict) and payload.get("snapshot")
            else {"status": "SKIPPED_NO_SNAPSHOT", "note": "Live feed snapshot required."}
        ),
        "CANONICAL_SNAPSHOT_REFRESH": lambda _payload: {
            "status": "SKIPPED_LIVE_PROVIDER_UNVERIFIED",
            "note": "Configure verified market data providers before enabling auto-refresh.",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="ARFEZ AI v7.1 24/7 Scheduler + Worker Loop")
    parser.add_argument("--poll-seconds", type=int, default=15)
    parser.add_argument("--once", action="store_true", help="Run a single schedule+work iteration and exit")
    args = parser.parse_args()

    service = ArfezStage1Service()
    if service.is_degraded_halt():
        print("DEGRADED_HALT: Database unavailable; worker refusing to start on :memory:", file=sys.stderr)
        return 2

    adapter = service._require_portfolio().adapter
    scheduler = JobScheduler(adapter)
    worker = JobWorker(adapter, build_default_handlers(service))

    running = True

    def _handle_signal(_signum: int, _frame: Any) -> None:
        nonlocal running
        running = False

    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    poll_sec = max(1, int(args.poll_seconds))
    while running:
        try:
            scheduler.enqueue_due_jobs()
            outcome = worker.run_once()
            worker.emit_heartbeat(
                "arfez-worker",
                status="OK",
                details={"last_outcome": outcome.get("status"), "database_backend": adapter.backend},
            )
        except Exception as exc:
            worker.emit_heartbeat(
                "arfez-worker",
                status="ERROR",
                details={"error": f"{type(exc).__name__}: {exc}"},
            )
        if args.once:
            break
        time.sleep(poll_sec)

    service.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
