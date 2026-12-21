"""SSOT thresholds.yaml parity, null==LOCKED, PIT strict TZ/ordering, 77A priority parity & AK-08 final reconciliation tests."""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from pathlib import Path

from tests import test_compat as pytest
from tests.test_sat_v621 import BASE_CFG, _make_market_data

from arfez.core.config_loader import (
    IMMUTABLE_SECURITY_LOCKS,
    ConfigValidationError,
    LockedThresholdError,
    compute_config_hash,
    load_thresholds,
    validate_hysteresis_confirm_bars,
    verify_immutable_security_locks,
)
from arfez.core.pipeline import process_fill_event
from arfez.core.pit_guard import filter_pit_records, validate_central_data_packet
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState
from arfez.core.rotation_engine import RotationEngine
from arfez.core.sell_engine import SellEngine


ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = ROOT / "config" / "thresholds.yaml"


def _sample_pos(pos_id: str = "pos-20261217-TEST-001", qty: int = 100) -> PositionState:
    return PositionState(
        position_id=pos_id,
        symbol="TEST",
        entry_price=80.0,
        entry_time=datetime(2026, 12, 1),
        initial_quantity=qty,
        current_quantity=qty,
        initial_stop=74.0,
        current_stop=74.0,
        highest_high_since_entry=102.0,
        status="HOLD",
        trim_level=0,
        realized_pnl=0.0,
        cost_basis_usd=80.0 * qty,
    )


def test_ssot_yaml_loads_and_matches_sell_engine_defaults():
    """P0-04: config/thresholds.yaml SSOT must match SellEngine weights, thresholds, and 8 security locks."""
    bundle = load_thresholds(YAML_PATH)
    assert len(bundle.config_hash) == 64

    for lock_name, (_, expected) in IMMUTABLE_SECURITY_LOCKS.items():
        assert bundle.security_locks[lock_name] is expected

    # YAML <-> BASE_CFG Python parity check
    yaml_weights = bundle.get("sat", "scoring_weights")
    for k in ("S_trend", "S_momentum", "S_volume_inst", "S_valuation", "S_regime"):
        assert float(yaml_weights[k]) == pytest.approx(float(BASE_CFG["sat"]["scoring_weights"][k]), abs=1e-9)

    yaml_ers = bundle.get("sat", "exit_risk_score")
    assert int(yaml_ers["HOLD_MAX_EXCLUSIVE"]) == 50
    assert int(yaml_ers["TRIM_25_THRESHOLD"]) == 65
    assert int(yaml_ers["TRIM_50_THRESHOLD"]) == 75
    assert int(yaml_ers["TRIM_75_THRESHOLD"]) == 85
    assert int(yaml_ers["EXIT_THRESHOLD"]) == 92

    # SellEngine loads thresholds.yaml directly cleanly without error
    eng = SellEngine(copy.deepcopy(bundle.raw))
    assert eng.flags["LIVE_EXECUTION_ALLOWED"] is False

    yaml_trim = bundle.get("sat", "trim_sizing")
    assert yaml_trim["ROUND_UP_REMAINING"] is False
    assert yaml_trim["CLEARING_RULE_BELOW_1_EXIT"] is True
    assert bundle.get("risk", "SLIPPAGE_BP") == pytest.approx(0.0005, abs=1e-9)
    assert bundle.get("risk", "MIN_EDGE_SAFETY_MARGIN") == pytest.approx(0.002, abs=1e-9)
    assert bundle.get("kill_switch", "WEEKLY_LOSS_STRUCTURAL") == pytest.approx(-0.10, abs=1e-9)
    assert bundle.get("kill_switch", "CALENDAR_RESET") is False


def test_ssot_null_thresholds_enforced_locked_and_hysteresis_validation():
    """P0-04 / ODR-01..18: every null threshold raises LockedThresholdError; no silent numeric fallback."""
    bundle = load_thresholds(YAML_PATH)
    null_paths = [
        ("sat", "v7_draft_proposals_pending_owner_approval", "authorization_service_ak01", "APPROVAL_CONSUME_TTL_HOURS"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "paper_trading_gate_ak02", "PAPER_QUALITY_LCB95_MIN"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "crowding_ak03", "crowding_contribution_multiplier"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "trim_safety_ak04", "REPEAT_TRIM25_5D_MAX_EVENTS"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "schema_and_hysteresis_ak05", "HYSTERESIS_CONFIRM_EOD_BARS"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "STOP_ATR_SMOOTHING_METHOD"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "TRIM_FRACTIONAL_LOTS_ENABLED"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "VAR_LOSS_SIGN_CONVENTION"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "EDGE_CLASSIC_THRESHOLD_POLICY"),
        ("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "WEEKLY_LOSS_WINDOW_MODE"),
    ]
    for path in null_paths:
        assert bundle.is_locked(*path) is True
        with pytest.raises(LockedThresholdError):
            bundle.require(*path)

    tampered = copy.deepcopy(bundle.raw)
    tampered["feature_flags"]["LIVE_EXECUTION_ALLOWED"] = True
    with pytest.raises(ConfigValidationError):
        verify_immutable_security_locks(tampered)
    assert compute_config_hash(tampered) != bundle.config_hash

    assert validate_hysteresis_confirm_bars(None) is None
    assert validate_hysteresis_confirm_bars(1) == 1
    assert validate_hysteresis_confirm_bars(2) == 2
    for bad in (0, 3, -1, "2", True):
        with pytest.raises(ConfigValidationError):
            validate_hysteresis_confirm_bars(bad)


def test_pit_timezone_ordering_and_central_data_packet_contract():
    """P0-03 / Bölüm 89.3-89.5 / ODR-18: strict TZ, causal ordering, monotonic sequence & central packet contract."""
    dec_utc = datetime(2026, 12, 17, 16, 0, tzinfo=timezone.utc)
    records = [
        {"available_at": "2026-12-17T14:00:00Z", "published_at": "2026-12-17T13:30:00Z", "v": 1},
        {"available_at": "2026-12-17T18:30:00+03:00", "published_at": "2026-12-17T15:00:00Z", "v": 2},
        {"available_at": "2026-12-17T17:00:00Z", "published_at": "2026-12-17T16:30:00Z", "v": 3},
    ]
    valid = filter_pit_records(records, dec_utc, strict=True, require_timezone=True, enforce_chronological=True)
    assert [r["v"] for r in valid] == [1, 2]

    with pytest.raises(ValueError):
        filter_pit_records([{"available_at": "2026-12-17T14:00:00", "v": 1}], dec_utc, strict=True, require_timezone=True)

    with pytest.raises(ValueError):
        filter_pit_records(
            [
                {"available_at": "2026-12-17T15:00:00Z", "v": 1},
                {"available_at": "2026-12-17T14:00:00Z", "v": 2},
            ],
            dec_utc,
            strict=True,
            require_timezone=True,
            enforce_chronological=True,
        )

    valid_packet = {
        "decision_time": "2026-12-17T16:00:00Z",
        "asof_date": "2026-12-17",
        "records": [
            {
                "symbol": "AAPL",
                "data_type": "OHLCV_EOD",
                "source": "NASDAQ_PITCH",
                "source_url": "https://data.example.com/aapl",
                "published_at": "2026-12-17T15:30:00Z",
                "available_at": "2026-12-17T15:35:00Z",
                "asof_date": "2026-12-17",
                "retrieved_at": "2026-12-17T15:40:00Z",
                "currency": "USD",
                "unit": "USD/share",
                "quality_status": "VALID",
            }
        ],
    }
    res_ok = validate_central_data_packet(valid_packet)
    assert res_ok.valid is True and res_ok.status == "VALID"

    stale_packet = {
        "decision_time": "2026-12-19T16:00:00Z",
        "asof_date": "2026-12-17",
        "records": valid_packet["records"],
    }
    res_stale = validate_central_data_packet(stale_packet, stale_threshold_hours=24.0)
    assert res_stale.valid is False and any("STALE_DATA" in e for e in res_stale.errors)


def test_p0_05_sell_engine_vs_section_77a_priority_parity():
    """P0-05: Strict decision priority hierarchy matching Section 77A."""
    eng = SellEngine(copy.deepcopy(BASE_CFG))
    pos = _sample_pos()
    now = datetime(2026, 12, 17, 15, 0)
    md = _make_market_data("TEST", close=100.0, high=101.0, available_at=now)

    # 1. Kill Switch LATCHED beats everything
    d_ks = eng.evaluate(pos, md, "LATCHED", now)
    assert d_ks.action == "EXIT" and "KILL_SWITCH_LATCHED_FORCED_EXIT" in d_ks.reason_codes

    # 2. PIT available_at missing forces HOLD (DATA_QUALITY) even if price crashed below stop
    md_bad_pit = dict(md, available_at=None, close=50.0)
    d_pit = eng.evaluate(pos, md_bad_pit, "NORMAL", now)
    assert d_pit.action == "HOLD" and "PIT_AVAILABLE_AT_MISSING" in d_pit.reason_codes

    # 3. Hard Stop overrides high score/z_price
    md_stop = dict(md, close=70.0, high=72.0)
    d_stop = eng.evaluate(pos, md_stop, "NORMAL", now)
    assert d_stop.action == "EXIT" and "HARD_STOP_BREACHED" in d_stop.reason_codes


def test_ak08_step1_final_fill_ledger_cash_pnl_and_cancel_reconciliation():
    """Step 1 FillLedger & AK-08 final check: partial fills, cancel, duplicate NO-OP, CORRECTED+BUSTED cash/PnL match."""
    store = PortfolioStateStore(":memory:")
    sell_eng = SellEngine(copy.deepcopy(BASE_CFG))
    rot = RotationEngine(copy.deepcopy(BASE_CFG))
    pos = _sample_pos("pos-20261217-AK08FIN-001", qty=100)  # entry $80
    store.upsert(pos)

    t0 = datetime(2026, 12, 17, 10, 0)
    md = _make_market_data("TEST", close=100.0, high=101.0, available_at=t0)
    intent_id = "ord-trim50-fin-001"
    store.register_order_intent(
        {
            "order_intent_id": intent_id,
            "position_id": pos.position_id,
            "symbol": "TEST",
            "action": "TRIM_50",
            "intended_qty": 50,
            "created_at": t0.isoformat(),
        }
    )

    # Partial fill 1: 20 @ $100, comm $2 -> net cash $1998, cost $1600 -> PnL $398
    r1 = process_fill_event(
        store,
        sell_eng,
        rot,
        {
            "fill_id": "fill-fin-1",
            "order_intent_id": intent_id,
            "position_id": pos.position_id,
            "symbol": "TEST",
            "action": "TRIM_50",
            "fill_qty": 20,
            "fill_price": 100.0,
            "commission": 2.0,
            "fill_status": "PARTIAL",
            "broker_event_seq": 1,
            "timestamp": "2026-12-17T10:01:00",
        },
        md,
        t0,
        candidates=[],
    )
    assert r1["status"] == "FILL_APPLIED"
    assert r1["position"].current_quantity == 80
    assert r1["position"].realized_pnl == pytest.approx(398.0, abs=1e-6)
    assert store.get_position_ledger_summary(pos.position_id)["total_cash_delta"] == pytest.approx(1998.0, abs=1e-6)

    # Duplicate fill_id must NO-OP without triggering second allocation
    r_dup = process_fill_event(
        store,
        sell_eng,
        rot,
        {
            "fill_id": "fill-fin-1",
            "order_intent_id": intent_id,
            "position_id": pos.position_id,
            "symbol": "TEST",
            "action": "TRIM_50",
            "fill_qty": 20,
            "fill_price": 100.0,
            "commission": 2.0,
            "fill_status": "PARTIAL",
            "broker_event_seq": 1,
            "timestamp": "2026-12-17T10:01:00",
        },
        md,
        t0,
        candidates=[],
    )
    assert r_dup["status"] == "DUPLICATE_NOOP" and r_dup["allocation"] is None

    # Partial cancel of remaining 30 shares
    c_rem = store.record_cancelled_fill(
        fill_id="cancel-fin-1",
        order_intent_id=intent_id,
        position_id=pos.position_id,
        symbol="TEST",
        action="TRIM_50",
        now=datetime(2026, 12, 17, 10, 5),
        broker_event_seq=2,
    )
    assert c_rem["status"] == "ORDER_INTENT_CANCELLED_REMAINDER" and c_rem["cancelled_remaining_qty"] == 30

    # CORRECTED fill-fin-1 -> 25 @ $104, comm $3 -> net cash $2597, cost $2000 -> PnL $597
    r_corr = process_fill_event(
        store,
        sell_eng,
        rot,
        {
            "fill_id": "fill-fin-1-corr",
            "parent_fill_id": "fill-fin-1",
            "order_intent_id": intent_id,
            "position_id": pos.position_id,
            "symbol": "TEST",
            "action": "TRIM_50",
            "fill_qty": 25,
            "fill_price": 104.0,
            "commission": 3.0,
            "fill_status": "CORRECTED",
            "broker_event_seq": 3,
            "timestamp": "2026-12-17T10:10:00",
        },
        md,
        t0,
        candidates=[],
    )
    assert r_corr["status"] == "FILL_ADJUSTMENT_APPLIED"
    assert r_corr["position"].current_quantity == 75
    assert r_corr["position"].realized_pnl == pytest.approx(597.0, abs=1e-6)

    # BUSTED fill-fin-1-corr -> net qty returns to 100, realized_pnl to 0.0, cash_delta net == 0.0
    r_bust = process_fill_event(
        store,
        sell_eng,
        rot,
        {
            "fill_id": "fill-fin-1-bust",
            "parent_fill_id": "fill-fin-1-corr",
            "order_intent_id": intent_id,
            "position_id": pos.position_id,
            "symbol": "TEST",
            "action": "TRIM_50",
            "fill_qty": 0,
            "fill_price": 0.0,
            "commission": 0.0,
            "fill_status": "BUSTED",
            "broker_event_seq": 4,
            "timestamp": "2026-12-17T10:15:00",
        },
        md,
        t0,
        candidates=[],
    )
    assert r_bust["status"] == "FILL_ADJUSTMENT_APPLIED"
    assert r_bust["position"].current_quantity == 100
    assert r_bust["position"].realized_pnl == pytest.approx(0.0, abs=1e-6)
    summary = store.get_position_ledger_summary(pos.position_id)
    assert summary["net_sold_qty"] == 0
    assert summary["total_cash_delta"] == pytest.approx(0.0, abs=1e-6)
    assert summary["total_pnl_delta"] == pytest.approx(0.0, abs=1e-6)
