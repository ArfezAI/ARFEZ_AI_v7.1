"""ARFEZ AI v7.1 — SnapshotAssembler connecting providers, DataSanityGuard & CanonicalSnapshot."""
from __future__ import annotations

import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

_ARFEZ_ROOT = str(Path(__file__).resolve().parents[2] / "arfez_repo")
if _ARFEZ_ROOT not in sys.path:
    sys.path.insert(0, _ARFEZ_ROOT)

from arfez.core.data_sanity_guard import DataSanityGuard, SanityCheckResult
from backend.app.contracts import (
    CanonicalMarketRecord,
    CanonicalSnapshot,
    ContractValidationError,
    QualityStatus,
)
from backend.app.providers.base import ProviderResult


class SnapshotAssembler:
    """Assembles a single immutable CanonicalSnapshot with mandatory DataSanityGuard gating."""

    def __init__(self, guard_cfg: Optional[Dict[str, Any]] = None) -> None:
        self._guard = DataSanityGuard(cfg=guard_cfg)

    def evaluate_bar_sanity(self, bar_input: Dict[str, Any]) -> Dict[str, Any]:
        result: SanityCheckResult = self._guard.evaluate_bar(
            prev_close_split_adj=float(bar_input["prev_close_split_adj"]),
            curr_close_split_adj=float(bar_input["curr_close_split_adj"]),
            r_60_valid_history=[float(x) for x in bar_input.get("r_60_valid_history", [])],
            prev_close_unadj=bar_input.get("prev_close_unadj"),
            curr_close_unadj=bar_input.get("curr_close_unadj"),
            corporate_action_split_ratio=bar_input.get("corporate_action_split_ratio"),
            special_dividend_usd=float(bar_input.get("special_dividend_usd", 0.0)),
            consecutive_quarantine_days=int(bar_input.get("consecutive_quarantine_days", 0)),
            kill_switch_state=str(bar_input.get("kill_switch_state", "NORMAL")),
            live_execution_allowed=False,
        )
        return {
            "status": result.status,
            "action": result.action,
            "reason": result.reason,
            "r_1d": result.r_1d,
            "mu_med_60": result.mu_med_60,
            "mad_60": result.mad_60,
            "robust_sigma_60d": result.robust_sigma_60d,
            "z_mad60": result.z_mad60,
            "auto_order_sent": result.auto_order_sent,
            "details": result.details,
        }

    def assemble(
        self,
        asof_date: str,
        provider_results: Sequence[ProviderResult] = (),
        raw_records: Sequence[Dict[str, Any]] = (),
        sanity_checks_by_symbol: Optional[Dict[str, Dict[str, Any]]] = None,
        snapshot_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        snap_id = snapshot_id or str(uuid.uuid4())
        collected: List[CanonicalMarketRecord] = []
        provider_summary: List[Dict[str, Any]] = []
        sanity_report: Dict[str, Dict[str, Any]] = {}

        for res in provider_results:
            provider_summary.append(
                {
                    "provider_name": res.provider_name,
                    "symbol": res.symbol,
                    "status": res.status.value,
                    "http_status": res.http_status,
                    "attempts": res.attempts,
                    "record_count": len(res.records),
                    "error_detail": res.error_detail,
                }
            )
            collected.extend(res.records)

        for raw in raw_records:
            collected.append(CanonicalMarketRecord.from_dict(raw, snapshot_id=snap_id))

        gated_records: List[CanonicalMarketRecord] = []
        sanity_map = {k.upper(): v for k, v in (sanity_checks_by_symbol or {}).items()}
        quarantined_symbols: List[str] = []

        for rec in collected:
            # Align snapshot_id and apply DataSanityGuard if bar context was supplied
            final_quality = rec.quality_status
            if rec.symbol in sanity_map:
                if rec.symbol not in sanity_report:
                    sanity_report[rec.symbol] = self.evaluate_bar_sanity(sanity_map[rec.symbol])
                bar_status = sanity_report[rec.symbol]["status"]
                if bar_status in ("QUARANTINED", "RECONCILIATION_REQUIRED"):
                    final_quality = QualityStatus.QUARANTINED
                    if rec.symbol not in quarantined_symbols:
                        quarantined_symbols.append(rec.symbol)

            gated_records.append(
                CanonicalMarketRecord(
                    symbol=rec.symbol,
                    currency=rec.currency,
                    instrument_class=rec.instrument_class,
                    price_basis=rec.price_basis,
                    value=rec.value,
                    asof_date=rec.asof_date,
                    published_at=rec.published_at,
                    available_at=rec.available_at,
                    revision_no=rec.revision_no,
                    source=rec.source,
                    data_type=rec.data_type,
                    quality_status=final_quality,
                    snapshot_id=snap_id,
                )
            )

        if not gated_records:
            raise ContractValidationError("No records available to assemble CanonicalSnapshot (all providers returned empty/unavailable)")

        snapshot = CanonicalSnapshot(snapshot_id=snap_id, asof_date=asof_date, records=tuple(gated_records))
        return {
            "status": "ASSEMBLED_WITH_QUARANTINE" if quarantined_symbols else "ASSEMBLED",
            "quarantined_symbols": quarantined_symbols,
            "provider_summary": provider_summary,
            "sanity_report": sanity_report,
            "snapshot": snapshot.to_dict(),
        }
