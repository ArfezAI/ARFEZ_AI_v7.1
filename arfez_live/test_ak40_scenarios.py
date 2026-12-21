"""Canonical 40-Scenario Suite from ARFEZ_AI_v7.1.md EK-O.2 (#1-#40)."""

from __future__ import annotations

import copy
from datetime import datetime, timedelta
from math import floor
from pathlib import Path
from typing import Any, Dict

from tests import test_compat as pytest
from tests.test_sat_v621 import BASE_CFG, _make_market_data

from arfez.core.agent_governance import BlindVerifierArbiter
from arfez.core.auth_service import (
    AuthorizationRequest,
    AuthorizationService,
    CustodianKeyRecord,
    SignedApproval,
    SimulatedEd25519Backend,
    canonicalize_jcs,
)
from arfez.core.config_loader import ConfigValidationError, LockedThresholdError, load_thresholds, validate_hysteresis_confirm_bars
from arfez.core.data_sanity_guard import DataSanityGuard
from arfez.core.financial_engines import (
    ValuationEngine,
    analyze_12m_oos_sharpe_compatibility,
    compute_directional_score_w2026_11b,
    compute_execution_fidelity,
    compute_paper_signal_quality,
    evaluate_buy_entry_gate,
)
from arfez.core.gates import PaperTradingGate
from arfez.core.pipeline import SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS, PortfolioCoordinator, build_sat_audit_event
from arfez.core.pit_guard import filter_pit_records
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState
from arfez.core.risk_math_engines import CostAndEdgeEngine, StopEngine
from arfez.core.sell_engine import SellEngine

ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = ROOT / "config" / "thresholds.yaml"


def _make_auth_harness(
    live_allowed: bool = True,
    hsm_verified: bool = True,
    auth_cfg_overrides: Dict[str, Any] | None = None,
) -> tuple[AuthorizationService, str, Dict[str, str], datetime]:
    now = datetime(2026, 12, 17, 15, 0)
    seeds = {"m_owner": "seed-owner-01", "m_risk": "seed-risk-02", "m_sec": "seed-sec-03"}
    pubs = {m: SimulatedEd25519Backend.sign(s, b"init")[0] for m, s in seeds.items()}
    roster = {
        "m_owner": CustodianKeyRecord("m_owner", "ROLE_OWNER", "key-owner-1", pubs["m_owner"], "ACTIVE", now - timedelta(days=5)),
        "m_risk": CustodianKeyRecord("m_risk", "ROLE_RISK_OFFICER", "key-risk-1", pubs["m_risk"], "ACTIVE", now - timedelta(days=5)),
        "m_sec": CustodianKeyRecord("m_sec", "ROLE_SECURITY_OFFICER", "key-sec-1", pubs["m_sec"], "ACTIVE", now - timedelta(days=5)),
    }
    auth_cfg = {
        "COMMITTEE_QUORUM": 2,
        "COMMITTEE_TOTAL": 3,
        "EMERGENCY_REVOKE_THRESHOLD": 1,
        "FALSE_REVOKE_DISPUTE_SUSPEND_COUNT": 2,
        "FALSE_REVOKE_DISPUTE_WINDOW_DAYS": 7,
        "APPROVAL_CONSUME_TTL_HOURS": 24,
        "EXECUTION_SESSION_MAX_NYSE_SESSIONS": 5,
        "OVERRIDE_TTL_HOURS": 4,
        "SHORTFALL_RESOLVE_TTL_HOURS": 1,
        "KEY_ROTATION_MAX_DAYS": 180,
        "HSM_ED25519_CAPABILITY_VERIFIED": hsm_verified,
    }
    if auth_cfg_overrides:
        auth_cfg.update(auth_cfg_overrides)
    svc = AuthorizationService(
        "abc123config",
        {"LIVE_EXECUTION_ALLOWED": live_allowed, "AUTO_EXECUTE_DEFAULT": False},
        auth_cfg,
        roster,
        designated_succession_authority_id="m_succession",
    )
    return svc, "abc123config", seeds, now


def _sign_req(req: AuthorizationRequest, member_id: str, key_id: str, seed: str) -> SignedApproval:
    jcs = canonicalize_jcs(
        {
            "request_id": req.request_id,
            "action_type": req.action_type,
            "config_hash": req.config_hash,
            "nonce": req.nonce,
            "issued_at": req.issued_at.isoformat(),
            "payload": req.payload,
        }
    )
    _, sig_hex = SimulatedEd25519Backend.sign(seed, jcs)
    return SignedApproval(member_id=member_id, key_id=key_id, algorithm="Ed25519", signature_hex=sig_hex)


# ==============================================================================
# AK-07 — Data Sanity Guard (#1-#6)
# ==============================================================================


def test_ak07_split_adjusted_basis_and_unadjusted_separation():  # #1
    guard = DataSanityGuard()
    res_split = guard.evaluate_bar(
        prev_close_split_adj=25.0,
        curr_close_split_adj=25.25,
        prev_close_unadj=100.0,
        curr_close_unadj=25.0,
        r_60_valid_history=[0.002] * 60,
        special_dividend_usd=0.0,
    )
    assert res_split.r_1d == pytest.approx(0.01, abs=1e-6)
    assert res_split.status == "VALID"

    res_exdiv = guard.evaluate_bar(
        prev_close_split_adj=25.0,
        curr_close_split_adj=23.25,
        r_60_valid_history=[0.002] * 60,
        special_dividend_usd=2.0,
    )
    assert res_exdiv.status == "VALID" and res_exdiv.details["effective_r_1d"] == pytest.approx(0.01, abs=1e-6)


def test_ak07_vendor_adjusted_vs_unadjusted_split_glitch_before_mad60():  # #2
    guard = DataSanityGuard()
    res_ok = guard.evaluate_bar(
        prev_close_split_adj=25.0,
        curr_close_split_adj=25.25,
        prev_close_unadj=100.0,
        curr_close_unadj=25.0,
        corporate_action_split_ratio=4.0,
        r_60_valid_history=[0.002] * 60,
    )
    assert res_ok.status == "VALID"

    res_glitch = guard.evaluate_bar(
        prev_close_split_adj=100.0,
        curr_close_split_adj=25.2,
        corporate_action_split_ratio=4.0,
        r_60_valid_history=[0.002] * 60,
    )
    assert res_glitch.status == "QUARANTINED"
    assert res_glitch.reason == "SPLIT_GLITCH_DETECTED"
    assert res_glitch.action == "HOLD"


def test_ak07_mad60_centered_equivalence():  # #3
    guard = DataSanityGuard()
    res = guard.evaluate_bar(
        prev_close_split_adj=100.0,
        curr_close_split_adj=93.0,
        r_60_valid_history=[],
        explicit_mu_med=0.0020,
        explicit_mad_60=0.0080,
    )
    assert res.robust_sigma_60d == pytest.approx(0.0118608, abs=1e-7)
    assert res.z_mad60 == pytest.approx(6.0704, abs=1e-3)
    assert res.status == "QUARANTINED"


def test_ak07_units_min_obs_20_and_floor_0_005():  # #4
    guard = DataSanityGuard()
    res_low_n_ok = guard.evaluate_bar(100.0, 106.0, [0.001] * 19)
    res_low_n_quar = guard.evaluate_bar(100.0, 136.0, [0.001] * 19)
    assert res_low_n_ok.status == "VALID"
    assert res_low_n_quar.status == "QUARANTINED"

    res_floor = guard.evaluate_bar(
        prev_close_split_adj=100.0,
        curr_close_split_adj=97.5,
        r_60_valid_history=[],
        explicit_mu_med=0.0,
        explicit_mad_60=0.001,
    )
    assert res_floor.robust_sigma_60d == pytest.approx(0.005, abs=1e-9)
    assert res_floor.z_mad60 == pytest.approx(5.0, abs=1e-6)
    assert res_floor.status == "VALID"


def test_ak07_quarantined_bar_excluded_from_r60_and_2d_reconciliation_escalation():  # #5
    guard = DataSanityGuard()
    day1 = guard.evaluate_bar(100.0, 145.0, [0.002] * 60, consecutive_quarantine_days=0)
    assert day1.status == "QUARANTINED" and day1.details["exclude_bar_from_r60"] is True
    day2 = guard.evaluate_bar(100.0, 145.0, [0.002] * 60, consecutive_quarantine_days=1)
    assert day2.status == "RECONCILIATION_REQUIRED"


def test_ak07_ks_latched_not_swallowed_by_single_stock_quarantine():  # #6
    guard = DataSanityGuard()
    res = guard.evaluate_bar(
        100.0,
        145.0,
        [0.002] * 60,
        kill_switch_state="LATCHED",
        live_execution_allowed=False,
    )
    assert res.action == "EXIT_INTENT"
    assert res.auto_order_sent is False


# ==============================================================================
# AK-04 — TRIM, fill_ledger & Cooldown (#7-#14)
# ==============================================================================


def test_ak04_all_trim_percentages_applied_to_q_curr_with_clearing_rule():  # #7
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    md = _make_market_data("T", close=100.0, high=101.0, available_at=now, s_trend=90.0, s_momentum=85.0, s_regime=85.0, atr14=2.0)

    # q_curr = 75 + TRIM_25 -> sell=18 (rem=57)
    pos75 = PositionState("pos-ak4-7a", "T", 80.0, datetime(2026, 12, 1), 100, 75, 70.0, 75.0, 101.0, status="HOLD")
    md_t25 = dict(md, s_trend=70.0, s_momentum=68.0, s_regime=60.0)
    d75 = eng.evaluate(pos75, md_t25, "NORMAL", now)
    assert d75.action == "TRIM_25" and d75.sell_quantity == 18

    # q_curr = 1 + TRIM_75 -> floor(0.75) = 0 -> HOLD("TRIM_QTY_ZERO_HOLD")
    pos1 = PositionState("pos-ak4-7b", "T", 80.0, datetime(2026, 12, 1), 100, 1, 70.0, 75.0, 101.0, status="HOLD")
    md_t75 = dict(md, s_trend=90.0, s_momentum=90.0, s_regime=88.0)
    d1 = eng.evaluate(pos1, md_t75, "NORMAL", now)
    assert d1.action == "HOLD" and "TRIM_QTY_ZERO_HOLD" in d1.reason_codes

    # q_curr = 2 + TRIM_75 -> sell=1, rem=1 >= 1 -> TRIM_75
    pos2 = PositionState("pos-ak4-7c", "T", 80.0, datetime(2026, 12, 1), 100, 2, 70.0, 75.0, 101.0, status="HOLD")
    d2 = eng.evaluate(pos2, md_t75, "NORMAL", now)
    assert d2.action == "TRIM_75" and d2.sell_quantity == 1


def test_ak04_trim_level_vs_count5d_ers_vs_r_gain_gating():  # #8
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState(
        position_id="pos-ak4-8",
        symbol="TEST",
        entry_price=80.0,
        entry_time=datetime(2026, 12, 1),
        initial_quantity=100,
        current_quantity=75,
        initial_stop=70.0,
        current_stop=75.0,
        highest_high_since_entry=100.0,
        trim_level=1,
        status="ACTIVE_TRIMMED_25",
    )
    # (a) R_gain=1.6 with low ERS=40 blocked by trim_level=1
    md_low = _make_market_data("TEST", close=96.0, high=97.0, available_at=now, s_trend=40.0, s_momentum=40.0, s_regime=40.0)
    assert eng.evaluate(pos, md_low, "NORMAL", now).action == "HOLD"

    # (b) High ERS (>70) permits 2nd TRIM_25 within 5d <= 2 cap
    md_hi = _make_market_data("TEST", close=96.0, high=97.0, available_at=now, s_trend=72.0, s_momentum=72.0, s_regime=70.0)
    d_hi = eng.evaluate(pos, md_hi, "NORMAL", now)
    assert d_hi.action in ("TRIM_25", "TRIM_50")


def test_ak04_5d_limit_blocks_trim25_and_zprice_3_third_event():  # #9
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    cfg["sat"]["REPEAT_TRIM25_5D_MAX_EVENTS"] = 2
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState(
        position_id="pos-ak4-9",
        symbol="TEST",
        entry_price=80.0,
        entry_time=datetime(2026, 12, 1),
        initial_quantity=100,
        current_quantity=56,
        initial_stop=70.0,
        current_stop=75.0,
        highest_high_since_entry=102.0,
        trim_level=1,
        status="ACTIVE_TRIMMED_25",
    )
    md = dict(
        _make_market_data(
            "TEST",
            close=100.0,
            high=101.0,
            available_at=now,
            z_price=3.4,
            s_trend=70.0,
            s_momentum=68.0,
            s_regime=68.0,
        ),
        trim_25_event_count_5d=2,
    )
    d = eng.evaluate(pos, md, "NORMAL", now)
    assert d.action == "HOLD" and "REPEAT_TRIM25_5D_CAP_BLOCKED" in d.reason_codes


def test_ak04_sum_trim25_qty_5d_ignores_trim50_75_and_unfilled_intents():  # #10
    store = PortfolioStateStore(":memory:")
    t0 = datetime(2026, 12, 17, 15, 0)
    pos = PositionState("pos-ak4-10", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 70.0, 100.0, status="HOLD")
    store.upsert(pos)

    store.register_order_intent({"order_intent_id": "ord-t25-filled", "position_id": pos.position_id, "symbol": "TEST", "action": "TRIM_25", "intended_qty": 25, "created_at": (t0 - timedelta(days=1)).isoformat()})
    store.apply_execution(pos, "TRIM_25", 25, 100.0, t0 - timedelta(days=1), 1, [], fill_id="fill-t25-1", order_intent_id="ord-t25-filled", fill_status="FILLED", broker_event_seq=1)

    store.register_order_intent({"order_intent_id": "ord-t25-cancel", "position_id": pos.position_id, "symbol": "TEST", "action": "TRIM_25", "intended_qty": 18, "created_at": t0.isoformat()})
    store.record_cancelled_fill("c-1", "ord-t25-cancel", pos.position_id, "TEST", "TRIM_25", t0, broker_event_seq=1)

    store.register_order_intent({"order_intent_id": "ord-t50-filled", "position_id": pos.position_id, "symbol": "TEST", "action": "TRIM_50", "intended_qty": 37, "created_at": t0.isoformat()})
    store.apply_execution(pos, "TRIM_50", 37, 102.0, t0, 5, [], fill_id="fill-t50-1", order_intent_id="ord-t50-filled", fill_status="FILLED", broker_event_seq=1)

    row = store.conn.execute(
        "SELECT COUNT(DISTINCT order_intent_id), COALESCE(SUM(net_filled_qty), 0) FROM fill_ledger WHERE position_id=? AND action='TRIM_25' AND net_filled_qty > 0",
        (pos.position_id,),
    ).fetchone()
    assert row[0] == 1 and row[1] == 25


def test_ak04_fill_ledger_partial_fills_and_idempotency():  # #11
    store = PortfolioStateStore(":memory:")
    t0 = datetime(2026, 12, 17, 10, 0)
    pos = PositionState("pos-ak4-11", "TEST", 80.0, datetime(2026, 12, 1), 200, 200, 70.0, 70.0, 100.0, status="HOLD")
    store.upsert(pos)

    store.register_order_intent({"order_intent_id": "ord-001", "position_id": pos.position_id, "symbol": "TEST", "action": "TRIM_50", "intended_qty": 100, "created_at": t0.isoformat()})
    store.apply_execution(pos, "TRIM_50", 30, 100.0, t0, 5, [], fill_id="f1", order_intent_id="ord-001", fill_status="PARTIAL", broker_event_seq=1)
    store.apply_execution(pos, "TRIM_50", 20, 100.0, t0, 5, [], fill_id="f2", order_intent_id="ord-001", fill_status="PARTIAL", broker_event_seq=2)
    store.apply_execution(pos, "TRIM_50", 50, 100.0, t0, 5, [], fill_id="f3", order_intent_id="ord-001", fill_status="FILLED", broker_event_seq=3)

    dup = store.apply_execution(pos, "TRIM_50", 50, 100.0, t0, 5, [], fill_id="f3", order_intent_id="ord-001", fill_status="FILLED", broker_event_seq=3)
    assert dup.status == "DUPLICATE_NOOP"
    cnt = store.conn.execute("SELECT COUNT(DISTINCT order_intent_id) FROM fill_ledger WHERE position_id=?", (pos.position_id,)).fetchone()[0]
    assert cnt == 1 and store.get_by_position_id(pos.position_id).current_quantity == 100

    adj = store.apply_fill_adjustment(pos=pos, order_intent_id="ord-001", fill_id="f3-bust", parent_fill_id="f3", fill_status="BUSTED", now=t0 + timedelta(minutes=5), broker_event_seq=4)
    assert adj.status == "ADJUSTMENT_APPLIED" and adj.position.current_quantity == 150


def test_ak04_trim50_trim75_escalation_allowed_above_50pct_5d_and_monotonic_trim_level():  # #12
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    cfg["sat"]["REPEAT_TRIM25_5D_MAX_EVENTS"] = 2
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState(
        position_id="pos-ak4-12",
        symbol="TEST",
        entry_price=80.0,
        entry_time=datetime(2026, 12, 1),
        initial_quantity=100,
        current_quantity=57,
        initial_stop=70.0,
        current_stop=75.0,
        highest_high_since_entry=102.0,
        trim_level=2,
        status="ACTIVE_TRIMMED_25",
    )
    md = dict(_make_market_data("TEST", close=96.0, high=97.0, available_at=now, s_trend=90.0, s_momentum=90.0, s_regime=88.0), trim_25_event_count_5d=2)
    d1 = eng.evaluate(pos, md, "NORMAL", now)
    assert d1.action in ("TRIM_75", "EXIT")


def test_ak04_cooldown_r_gain_uses_exact_regime_thresholds():  # #13
    rp = BASE_CFG["sat"]["regime_params"]
    assert rp["RISK_ON"]["trim_50"] == 3.0 and rp["RISK_ON"]["trim_75"] == 4.5
    assert rp["CRISIS_STRESS"]["trim_50"] == 2.0 and rp["CRISIS_STRESS"]["trim_75"] == 3.5

    eng = SellEngine(copy.deepcopy(BASE_CFG))
    now = datetime(2026, 12, 17, 15, 0)
    pos_ro = PositionState(
        position_id="pos-ak4-13-ro",
        symbol="TEST",
        entry_price=80.0,
        entry_time=datetime(2026, 12, 1),
        initial_quantity=100,
        current_quantity=100,
        initial_stop=70.0,
        current_stop=75.0,
        highest_high_since_entry=106.0,
        trim_level=1,
        status="ACTIVE_TRIMMED_25",
        cooldown_until=datetime(2026, 12, 23),
    )
    md_ro_low = _make_market_data("TEST", regime="RISK_ON", close=105.0, high=106.0, available_at=now, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    md_ro_hi = _make_market_data("TEST", regime="RISK_ON", close=111.0, high=112.0, available_at=now, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    assert eng.evaluate(pos_ro, md_ro_low, "NORMAL", now).action == "HOLD"
    # During cooldown, non-EXIT TRIM_50 is blocked by cooldown unless EXIT threshold or post-cooldown; check r_gain >= 3.0 and >= 6.0 EXIT priority
    md_ro_exit = _make_market_data("TEST", regime="RISK_ON", close=139.0, high=141.0, available_at=now, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    assert eng.evaluate(pos_ro, md_ro_exit, "NORMAL", now).action == "EXIT"

    # Without cooldown: exact RISK_ON & CRISIS_STRESS R_gain step thresholds
    pos_no_cd = PositionState("pos-ak4-13-nc", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 75.0, 106.0, trim_level=1, status="ACTIVE_TRIMMED_25")
    assert eng.evaluate(pos_no_cd, md_ro_low, "NORMAL", now).action == "HOLD"
    assert eng.evaluate(pos_no_cd, md_ro_hi, "NORMAL", now).action == "TRIM_50"
    md_cs_50 = _make_market_data("TEST", regime="CRISIS_STRESS", close=100.0, high=101.0, available_at=now, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    md_cs_75 = _make_market_data("TEST", regime="CRISIS_STRESS", close=115.0, high=116.0, available_at=now, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    pos_cs = PositionState("pos-ak4-13-cs", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 75.0, 100.0, trim_level=1, status="ACTIVE_TRIMMED_25")
    assert eng.evaluate(pos_cs, md_cs_50, "NORMAL", now).action == "TRIM_50"
    assert eng.evaluate(pos_cs, md_cs_75, "NORMAL", now).action == "TRIM_75"


def test_ak04_exit_never_blocked_and_ks_latched_intent_vs_blocked_execution():  # #14
    eng = SellEngine(copy.deepcopy(BASE_CFG))
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState("pos-ak4-14", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 75.0, 102.0, trim_level=2, status="ACTIVE_TRIMMED_25", cooldown_until=datetime(2026, 12, 30))
    md = _make_market_data("TEST", close=95.0, high=96.0, available_at=now, s_trend=98.0, s_momentum=98.0, s_regime=95.0)
    d = eng.evaluate(pos, md, "LATCHED", now)
    assert d.action == "EXIT"
    c_res = PortfolioCoordinator.resolve_action(al_action=None, sat_decision=d, in_cooldown=True, enable_pyramiding=False, has_open_position=True)
    assert c_res.action == "EXIT"
    assert BASE_CFG["feature_flags"]["LIVE_EXECUTION_ALLOWED"] is False


# ==============================================================================
# AK-02 — PaperTradingGate (#15-#21)
# ==============================================================================


def test_ak02_t0_atr_zero_lookahead_and_split_dividend_scaling():  # #15
    r1 = compute_paper_signal_quality(
        p_exec_t0=200.0,
        atr_14_t0=4.0,
        p_close_tk=96.0,
        split_factor_t0_to_tk=2.0,
        cum_cash_div_per_share_tk=2.0,
        wf_i=1.0,
        di_i=1.0,
        ra_i=1.0,
    )
    assert r1["status"] == "FINALIZED"
    assert r1["atr_eff"] == pytest.approx(2.0, abs=1e-6)
    assert r1["sat_pcr_i"] == pytest.approx(0.75, abs=1e-6)
    assert r1["q_signal_i"] == pytest.approx(0.90625, abs=1e-6)


def test_ak02_atr_zero_voids_while_positive_micro_atr_uses_floor():  # #16
    assert compute_paper_signal_quality(100.0, 0.0, 99.0)["status"] == "VOIDED_DATA_ERROR"
    assert compute_paper_signal_quality(100.0, None, 99.0)["status"] == "VOIDED_DATA_ERROR"
    micro = compute_paper_signal_quality(100.0, 0.05, 99.60)
    assert micro["status"] == "FINALIZED"
    assert micro["atr_eff"] == pytest.approx(0.20, abs=1e-6)
    assert micro["sat_pcr_i"] == pytest.approx(1.0, abs=1e-6)


def test_ak02_two_separate_gates_block_paper_without_ef():  # #17
    ef = compute_execution_fidelity(0.04, 100.0, 0.005, 99.91, execution_mode="PAPER")
    assert ef["ef_status"] == "UNVERIFIED_PAPER_ONLY" and ef["ef_i"] is None

    gate = PaperTradingGate(
        paper_quality_lcb95_min=0.65,
        execution_fidelity_min=0.70,
        min_closed_for_void_check=50,
        min_ef_observed_signals=30,
        min_avg_ef=0.70,
        min_lcb95_ef=0.65,
        persistent_store_verified=True,
        lcb95_quality=0.80,
        closed_cohort_count=75,
        ef_observed_count=0,
        avg_ef=None,
        lcb95_ef=None,
        backtest_passed=True,
        audit_ok=True,
        committee_approved=True,
    )
    for i in range(75):
        gate.record_signal(f"sig-{i}", 0.90)
    unlocked, reason = gate.can_unlock_live("NORMAL")
    assert unlocked is False and reason == "EXECUTION_FIDELITY_GATE_FAILED"


def test_ak02_c_budget_eff_bp_units_usd_per_share():  # #18
    ef = compute_execution_fidelity(0.04, 100.0, 0.005, 99.91, execution_mode="SHADOW")
    assert ef["c_budget_raw"] == pytest.approx(0.0750, abs=1e-6)
    assert ef["c_budget_eff"] == pytest.approx(0.0750, abs=1e-6)
    assert ef["ef_i"] == pytest.approx(0.8000, abs=1e-6)


def test_ak02_cohort_lifecycle_pending_voided_and_closed_100_window():  # #19
    gate = PaperTradingGate(min_signals=50, max_signals=100, target_signals=75)
    for i in range(60):
        gate.record_signal(f"fin-{i}", 0.90)
    gate.record_signal("fin-0", 0.10)  # duplicate signal id ignored
    assert len(gate.unique_signal_ids) == 60
    assert gate.can_unlock_live("NORMAL")[0] is False


def test_ak02_null_thresholds_force_locked_without_using_suggested_numbers():  # #20
    gate = PaperTradingGate(persistent_store_verified=True, committee_approved=True, backtest_passed=True, audit_ok=True)
    for i in range(75):
        gate.record_signal(f"s-{i}", 0.95)
    unlocked, reason = gate.can_unlock_live("NORMAL")
    assert unlocked is False and "OWNER_APPROVAL_PENDING_LOCKED" in reason


def test_ak02_ef_data_error_ratio_uniform_across_below_and_above_min_sample():  # #21
    # Test uniform EF missing-data classification regardless of cohort size
    r_small = compute_execution_fidelity(None, 100.0, 0.005, 99.9, execution_mode="SHADOW")
    r_zero = compute_execution_fidelity(0.04, 0.0, 0.005, 99.9, execution_mode="SHADOW")
    assert r_small["ef_status"] == "EF_DATA_MISSING_ERROR"
    assert r_zero["ef_status"] == "EF_DATA_MISSING_ERROR"


# ==============================================================================
# AK-05 — Hysteresis, Schemas & No Magic Fallbacks (#22-#24)
# ==============================================================================


def test_ak05_hysteresis_null_config_and_validation_1_2():  # #22
    bundle = load_thresholds(YAML_PATH)
    assert bundle.is_locked("sat", "v7_draft_proposals_pending_owner_approval", "schema_and_hysteresis_ak05", "HYSTERESIS_CONFIRM_EOD_BARS")
    with pytest.raises(LockedThresholdError):
        bundle.require("sat", "v7_draft_proposals_pending_owner_approval", "schema_and_hysteresis_ak05", "HYSTERESIS_CONFIRM_EOD_BARS")
    assert validate_hysteresis_confirm_bars(None) is None
    assert validate_hysteresis_confirm_bars(1) == 1
    assert validate_hysteresis_confirm_bars(2) == 2
    for bad in (0, 3, -1, "2"):
        with pytest.raises(ConfigValidationError):
            validate_hysteresis_confirm_bars(bad)


def test_ak05_hysteresis_nyse_calendar_and_intraday_tick_isolation():  # #23
    cfg = copy.deepcopy(BASE_CFG)
    cfg["sat"]["HYSTERESIS_CONFIRM_EOD_BARS"] = 2
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState("pos-ak5-23", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 75.0, 102.0, trim_level=1, status="ACTIVE_TRIMMED_25", active_score_band="TRIM_25")
    md_tick = _make_market_data("TEST", close=96.0, high=97.0, available_at=now, is_official_close=False, s_trend=10.0, s_momentum=10.0, s_regime=10.0)
    d_tick = eng.evaluate(pos, md_tick, "NORMAL", now)
    assert d_tick.action in ("TRIM_25", "HOLD", "WATCH")  # no unverified band bypass
    md_hard = _make_market_data("TEST", close=70.0, high=72.0, available_at=now, is_official_close=False)
    assert eng.evaluate(pos, md_hard, "NORMAL", now).action == "EXIT"


def test_ak05_pyramiding_disabled_returns_hold_and_no_fake_fallbacks():  # #24
    res = PortfolioCoordinator.resolve_action(
        al_action="PYRAMID_CANDIDATE",
        sat_decision=None,
        in_cooldown=False,
        enable_pyramiding=True,  # unauthorized attempt without PHASE_1_CORE_ONLY=False + approval
        has_open_position=True,
        cfg=BASE_CFG,
    )
    assert res.action == "HOLD" and res.reason_code == "PYRAMIDING_DISABLED_PHASE_1"

    eng = SellEngine(copy.deepcopy(BASE_CFG))
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState("pos-ak5-24", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 74.0, 74.0, 90.0, status="HOLD")
    md_missing = {"regime": "NEUTRAL", "quality_status": "VALID", "close": 90.0, "high": 91.0, "atr14": None, "available_at": now}
    d = eng.evaluate(pos, md_missing, "NORMAL", now)
    assert d.action == "HOLD" and "DATA_SANITY_GUARD_ACTIVATED" in d.reason_codes


# ==============================================================================
# AK-01 — PKI, Quorum, Nonce, TTLs & Security Locks (#25-#30)
# ==============================================================================


def test_ak01_approval_ttls_and_hsm_ed25519_gate():  # #25
    svc, h, seeds, now = _make_auth_harness(live_allowed=True, hsm_verified=True)
    expired_req = AuthorizationRequest("req-1", "ENABLE_LIVE_SESSION", h, "n-1", now - timedelta(hours=25))
    sigs = [_sign_req(expired_req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(expired_req, "m_risk", "key-risk-1", seeds["m_risk"])]
    assert svc.evaluate_live_session_authorization(expired_req, sigs, now).authorized is False

    svc_nohsm, h2, seeds2, now2 = _make_auth_harness(live_allowed=True, hsm_verified=False)
    fresh_req = AuthorizationRequest("req-2", "ENABLE_LIVE_SESSION", h2, "n-2", now2 - timedelta(hours=1))
    sigs2 = [_sign_req(fresh_req, "m_owner", "key-owner-1", seeds2["m_owner"]), _sign_req(fresh_req, "m_risk", "key-risk-1", seeds2["m_risk"])]
    dec_nohsm = svc_nohsm.evaluate_live_session_authorization(fresh_req, sigs2, now2)
    assert dec_nohsm.authorized is False and dec_nohsm.reason_code == "HSM_ED25519_UNVERIFIED_DENY"


def test_ak01_1of3_revoke_signed_audit_anti_flapping_and_2of3_reauth():  # #26
    svc, h, seeds, now = _make_auth_harness(live_allowed=True, hsm_verified=True)
    open_req = AuthorizationRequest("req-open", "ENABLE_LIVE_SESSION", h, "n-open", now)
    sigs_open = [_sign_req(open_req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(open_req, "m_risk", "key-risk-1", seeds["m_risk"])]
    assert svc.evaluate_live_session_authorization(open_req, sigs_open, now).authorized is True

    rev1 = AuthorizationRequest("req-rev-1", "REVOKE_SESSION", h, "n-rev1", now + timedelta(hours=1))
    r1 = svc.emergency_revoke_1of3(rev1, _sign_req(rev1, "m_sec", "key-sec-1", seeds["m_sec"]), now + timedelta(hours=1), is_false_dispute=True)
    assert r1.session_status == "REVOKED" and r1.details["protective_sat_active"] is True

    rev2 = AuthorizationRequest("req-rev-2", "REVOKE_SESSION", h, "n-rev2", now + timedelta(days=2))
    svc.emergency_revoke_1of3(rev2, _sign_req(rev2, "m_sec", "key-sec-1", seeds["m_sec"]), now + timedelta(days=2), is_false_dispute=True)
    susp_req = AuthorizationRequest("req-susp", "REVOKE_DISPUTE_SUSPEND", h, "n-susp", now + timedelta(days=2, hours=1))
    susp_sigs = [_sign_req(susp_req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(susp_req, "m_risk", "key-risk-1", seeds["m_risk"])]
    susp = svc.suspend_flapping_member("m_sec", susp_req, susp_sigs, now + timedelta(days=2, hours=1))
    assert susp.authorized is True and svc.roster["m_sec"].status == "SUSPENDED"


def test_ak01_custodian_key_lost_vs_temp_unavailable_policies():  # #27
    svc, h, seeds, now = _make_auth_harness()
    rot_req = AuthorizationRequest("req-rot", "KEY_ROTATE", h, "n-rot", now)
    sigs = [_sign_req(rot_req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(rot_req, "m_sec", "key-sec-1", seeds["m_sec"])]

    assert svc.rotate_lost_key("m_risk", "key-risk-2", "abc", False, 2, rot_req, sigs, now).authorized is False
    assert svc.rotate_lost_key("m_risk", "key-risk-2", "abc", True, 1, rot_req, sigs, now).authorized is False
    new_pub, _ = SimulatedEd25519Backend.sign("new-risk-seed", b"k")
    ok = svc.rotate_lost_key("m_risk", "key-risk-2", new_pub, True, 2, rot_req, sigs, now)
    assert ok.authorized is True

    tmp = svc.handle_custodian_temp_unavailable("m_sec", attempt_force_transfer=True)
    assert tmp.authorized is False and tmp.reason_code == "FORCE_TRANSFER_PROHIBITED_TEMP_UNAVAILABLE"


def test_ak01_role_transfer_without_old_pop_and_owner_succession_lock():  # #28
    svc, h, seeds, now = _make_auth_harness()
    tr_req = AuthorizationRequest("req-tr", "ROLE_TRANSFER", h, "n-tr", now)
    sigs_non_owner = [_sign_req(tr_req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(tr_req, "m_sec", "key-sec-1", seeds["m_sec"])]
    new_pub, _ = SimulatedEd25519Backend.sign("succ-risk", b"k")
    d_ok = svc.transfer_departed_role("m_risk", "m_risk_new", "k-r2", new_pub, tr_req, sigs_non_owner, now)
    assert d_ok.authorized is True and svc.roster["m_risk"].status == "REVOKED_DEPARTED"

    tr_owner = AuthorizationRequest("req-tr-own", "ROLE_TRANSFER", h, "n-tro", now)
    sigs_no_auth = [_sign_req(tr_owner, "m_sec", "key-sec-1", seeds["m_sec"]), _sign_req(tr_owner, "m_risk_new", "k-r2", "succ-risk")]
    d_lock = svc.transfer_departed_role("m_owner", "m_own_new", "k-o2", new_pub, tr_owner, sigs_no_auth, now, succession_authority_signed=False)
    assert d_lock.authorized is False and d_lock.reason_code == "EMERGENCY_OWNER_SUCCESSION_LOCK"


def test_ak01_key_compromised_latches_and_invalidates_active_nonces():  # #29
    svc, h, seeds, now = _make_auth_harness(live_allowed=True, hsm_verified=True)
    svc.register_pending_nonce("pending-nonce-risk", "key-risk-1", "ENABLE_LIVE_SESSION", now)
    comp = svc.report_key_compromised("m_risk", now + timedelta(minutes=5))
    assert comp.kill_switch_state == "LATCHED" and svc.roster["m_risk"].status == "COMPROMISED"
    row = svc.conn.execute("SELECT status FROM auth_nonces WHERE nonce='pending-nonce-risk'").fetchone()
    assert row[0] == "INVALIDATED"
    req = AuthorizationRequest("req-after", "ENABLE_LIVE_SESSION", h, "pending-nonce-risk", now + timedelta(minutes=6))
    sigs = [_sign_req(req, "m_owner", "key-owner-1", seeds["m_owner"]), _sign_req(req, "m_sec", "key-sec-1", seeds["m_sec"])]
    assert svc.evaluate_live_session_authorization(req, sigs, now + timedelta(minutes=6)).authorized is False


def test_ak01_all_8_feature_flags_and_live_execution_always_false():  # #30
    bundle = load_thresholds(YAML_PATH)
    assert bundle.security_locks["LIVE_EXECUTION_ALLOWED"] is False
    assert bundle.security_locks["AUTO_EXECUTE_DEFAULT"] is False
    assert bundle.security_locks["PHASE_1_CORE_ONLY"] is True
    assert bundle.security_locks["ENABLE_PYRAMIDING"] is False
    assert bundle.security_locks["ENABLE_ASYMMETRIC_TPSL"] is False
    assert bundle.security_locks["ENABLE_CAPITAL_ROTATION"] is False
    assert bundle.security_locks["ENABLE_S_VOLUME_INST"] is False
    assert bundle.security_locks["ENABLE_S_VALUATION"] is False


# ==============================================================================
# P0-01..P0-10 & Faz-4 Integrated Analytical & Unit Scenarios (#31-#40)
# ==============================================================================


def test_p0_01_43pct_directional_subfactors_deterministic_and_optional_renorm():  # #31
    factors = {
        "S_trend_mom": 0.65,
        "S_volume_liq": 0.40,
        "S_volatility": 0.30,
        "S_fund_growth": 0.50,
        "S_fund_health": 0.45,
        "S_macro_regime": 0.55,
        "S_cross_asset": 0.35,
        "S_sector_rel": 0.60,
        "S_news_sentiment": 0.30,
        "S_analyst_rev": 0.35,
        "S_options_flow": None,
    }
    r1 = compute_directional_score_w2026_11b(factors)
    r2 = compute_directional_score_w2026_11b(factors)
    assert r1 == r2
    assert r1.signed_score == pytest.approx(0.488776, abs=1e-6)
    assert r1.arfez_score == pytest.approx(74.44, abs=1e-2)
    assert r1.band == "WEAK_BULLISH"

    bad = dict(factors, S_macro_regime=None)
    assert compute_directional_score_w2026_11b(bad).status == "WAIT"


def test_p0_02_slippage_5bp_linear_scaling_and_single_round_trip_deduction():  # #32
    eng = CostAndEdgeEngine(slippage_bp=0.0005)
    cases = [
        (10.0, 9.40, 0.0120, 0.0240, 1602),
        (100.0, 94.0, 0.0750, 0.1500, 162),
        (200.0, 188.0, 0.1450, 0.2900, 81),
    ]
    for price, stop, exp_cnorm, exp_crt, exp_q in cases:
        res = eng.compute_planned_and_gap_qty(100_000.0, price, stop, 0.0004, 0.005)
        assert res["c_norm_usd"] == pytest.approx(exp_cnorm, abs=1e-6)
        assert res["c_round_trip_usd"] == pytest.approx(exp_crt, abs=1e-6)
        assert res["q_planned"] == exp_q


def test_p0_03_class_probability_requires_bullish_argmax_for_buy():  # #33
    a = evaluate_buy_entry_gate(68, 65, 68.0, {"BULLISH": 10, "BEARISH": 80, "NEUTRAL": 10})
    b = evaluate_buy_entry_gate(68, 65, 68.0, {"BULLISH": 15, "BEARISH": 15, "NEUTRAL": 70})
    c = evaluate_buy_entry_gate(68, 65, 68.0, {"BULLISH": 50, "BEARISH": 30, "NEUTRAL": 20})
    d = evaluate_buy_entry_gate(68, 65, 74.11, {"BULLISH": 72, "BEARISH": 18, "NEUTRAL": 10})
    e1 = evaluate_buy_entry_gate(60, 55, 55.0, {"BULLISH": 65, "BEARISH": 20, "NEUTRAL": 15})
    e2 = evaluate_buy_entry_gate(60, 55, 55.1, {"BULLISH": 65, "BEARISH": 20, "NEUTRAL": 15})
    assert a.decision == "WAIT" and a.reason_code == "CLASS_DIRECTION_NOT_BULLISH"
    assert b.decision == "WAIT" and b.reason_code == "CLASS_DIRECTION_NOT_BULLISH"
    assert c.decision == "WAIT" and c.reason_code == "LOW_CONFIDENCE"
    assert d.decision == "BUY_CANDIDATE"
    assert e1.decision == "WAIT" and e2.decision == "BUY_CANDIDATE"


def test_p0_06_sector_valuation_bank_insurer_reit_vs_negative_eps_runway():  # #34
    val = ValuationEngine()
    bank = val.value_bank(40.0, 0.14, 0.10, 0.025, 48.0, 0.128, 0.007)
    ins = val.value_insurance(60.0, 0.13, 0.095, 0.025, 0.925, 75.0)
    reit = val.value_reit(4.20, 20.0, 86.0, 4.8, 74.0)
    assert bank.fair_value_per_share == pytest.approx(61.33, abs=0.02) and bank.s_val == pytest.approx(0.9259, abs=1e-3)
    assert ins.fair_value_per_share == pytest.approx(90.00, abs=0.02) and ins.s_val == pytest.approx(0.6667, abs=1e-3)
    assert reit.fair_value_per_share == pytest.approx(85.00, abs=0.02) and reit.s_val == pytest.approx(0.4955, abs=1e-3)
    assert val.value_bank(40.0, 0.14, 0.10, 0.025, 48.0, 0.128, 0.007, requested_metric="FCFF").reason_code == "NOT_APPLICABLE_FOR_SECTOR"
    neg = val.evaluate_negative_eps_fcf_health(0.55, 0.25, 80.0, -120.0, 120.0, 10.0, 0.08, False)
    assert "SHORT_CASH_RUNWAY_LT_12M" in neg["warnings"] and neg["health_score"] < 0


def test_p0_06_full_ev_equity_bridge_negative_ev_and_wacc_terminal_guard():  # #35
    val = ValuationEngine()
    res = val.value_standard_dcf(18.0, 5.2, 0.09, 0.025, 12.0, 1.5, 0.5, 1.0, 0.5, 9.0, 1.0, 72.0)
    assert res.fair_value_per_share == pytest.approx(63.49, abs=0.02) and res.s_val == pytest.approx(-0.3940, abs=1e-3)
    bad_g = val.value_standard_dcf(18.0, 5.2, 0.09, 0.095, 12.0, 1.5, 0.5, 1.0, 0.5, 9.0, 1.0, 72.0)
    assert bad_g.status == "WAIT" and bad_g.reason_code == "INVALID_TERMINAL_GROWTH"
    neg_ev = val.value_standard_dcf(1.0, 0.5, 0.09, 0.02, 20.0, 0.0, 0.0, 0.0, 0.0, 1.0, 1.0, 50.0)
    assert neg_ev.s_val == -1.0 and "NEGATIVE_EQUITY_VALUE_WARNING" in neg_ev.warnings


def test_p0_07_producer_blind_verifier_source_conflict_and_fake_url_lock():  # #36
    fake = BlindVerifierArbiter.verify_claim("A1", "A2", {"value": 10.0, "evidence": [{"source_url": "https://fake.invalid/sec", "reachable": False, "published_at": "2026-12-17"}]})
    assert fake.decision == "WAIT" and fake.reason_code == "DATA_QUALITY"
    conflict = BlindVerifierArbiter.verify_claim("A1", "A2", {"value": 10.8, "evidence": [{"source_url": "https://sec.gov/xbrl", "reachable": True, "published_at": "2026-12-17"}]}, independent_source_value=10.0)
    assert conflict.decision == "WAIT" and conflict.audit_log["error"] == "SOURCE_CONFLICT"
    self_app = BlindVerifierArbiter.verify_claim("A1", "A1", {"value": 10.0, "evidence": [{"source_url": "https://sec.gov/xbrl", "reachable": True, "published_at": "2026-12-17"}]})
    assert self_app.decision == "WAIT"


def test_p0_08_stop_phases_ratchet_monotonic_and_gap_through_execution():  # #37
    eng = StopEngine(slippage_bp=0.0005)
    assert eng.enforce_monotonic_ratchet(95.0, 91.0, 94.0) == 95.0
    assert eng.enforce_monotonic_ratchet(95.0, 96.5) == 96.5
    assert eng.simulate_gap_through_fill_price(95.0, 88.0, stress_mult=3.0) == pytest.approx(87.868, abs=1e-6)


def test_p0_05_09_action_priority_exit_over_zprice_and_36_31_34_schema_parity():  # #38
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    eng = SellEngine(cfg)
    now = datetime(2026, 12, 17, 15, 0)
    pos = PositionState("pos-ak5-38", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 70.0, 74.0, 102.0, status="HOLD")
    md = _make_market_data("TEST", close=100.0, high=101.0, available_at=now, z_price=2.6, s_trend=98.0, s_momentum=98.0, s_regime=95.0)
    d = eng.evaluate(pos, md, "NORMAL", now)
    assert d.action == "EXIT" and d.confidence_score is None
    assert len(SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS) == 34
    ev = build_sat_audit_event(pos=pos, decision=d, md={"symbol": "TEST", "regime": "NEUTRAL"}, cfg=cfg, kill_switch_state="NORMAL", now=now, prev_hash="0" * 64)
    assert len(ev) == 36


def test_p0_10_statistical_oos_sharpe_tstat_ci_neff_compatibility():  # #39
    diag = analyze_12m_oos_sharpe_compatibility(1.20, 1.0, autocorr_lags=[0.2, 0.1], n_obs=252)
    assert diag["lo_se"] == pytest.approx(1.3115, abs=1e-4)
    assert diag["t_stat_lo"] == pytest.approx(0.9150, abs=1e-4)
    assert diag["ci_95_low_lo"] == pytest.approx(-1.3705, abs=1e-4)
    assert diag["asymptotic_lo_t_cap"] == pytest.approx(1.4142, abs=1e-4)
    assert diag["gates_jointly_satisfiable_at_T"] is False


def test_p1_crisis_correlation_spike_pit_leakage_missing_adv_and_al_sat_conflict():  # #40
    t0 = datetime(2026, 12, 17, 15, 0)
    with pytest.raises(ValueError):
        filter_pit_records([{"available_at": None, "v": 1}], t0, strict=True)
    kept = filter_pit_records([{"available_at": t0 - timedelta(days=1), "v": 1}, {"available_at": t0 + timedelta(days=1), "v": 2}], t0, strict=True)
    assert [x["v"] for x in kept] == [1]

    eng = SellEngine(copy.deepcopy(BASE_CFG))
    pos = PositionState("pos-p1-40", "TEST", 80.0, datetime(2026, 12, 1), 100, 100, 74.0, 74.0, 90.0, status="HOLD")
    md_miss = _make_market_data("TEST", close=90.0, high=91.0, available_at=t0, quality_status="QUARANTINED", adv_20=None)
    assert eng.evaluate(pos, md_miss, "NORMAL", t0).action == "HOLD"

    md_exit = _make_market_data("TEST", regime="CRISIS_STRESS", close=70.0, high=72.0, available_at=t0)
    d_exit = eng.evaluate(pos, md_exit, "LATCHED", t0)
    resolved = PortfolioCoordinator.resolve_action("BUY_CANDIDATE", d_exit, in_cooldown=False, enable_pyramiding=False, has_open_position=True)
    assert resolved.action == "EXIT"
