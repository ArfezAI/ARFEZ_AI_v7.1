"""Priority 7 13-Scenario Test Suite (P7-T01..P7-T12 + P7-T05b) from ARFEZ_AI_v7.1.md EK-G.6."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from math import floor
from pathlib import Path

from tests import test_compat as pytest

from arfez.core.config_loader import LockedThresholdError, load_thresholds
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState
from arfez.core.risk_math_engines import CostAndEdgeEngine, KillSwitchEngine, KillSwitchState, StopEngine, VarEsEngine
from arfez.core.sell_engine import compute_spread_avg


ROOT = Path(__file__).resolve().parent.parent
YAML_PATH = ROOT / "config" / "thresholds.yaml"


def test_p7_t01_stop_atr_classic_modes_and_structural_break():
    eng = StopEngine()
    r_low = eng.evaluate_entry_stop(entry_price=100.0, atr_14=1.5, higher_low=97.5, asymmetric_active=False)
    assert r_low.status == "OK" and r_low.k_atr_used == 1.5 and r_low.stop_atr == pytest.approx(97.75, abs=1e-6)
    assert r_low.stop_active == pytest.approx(97.75, abs=1e-6)

    r_mid = eng.evaluate_entry_stop(entry_price=100.0, atr_14=3.0, higher_low=94.5, asymmetric_active=False)
    assert r_mid.k_atr_used == 2.0 and r_mid.stop_atr == pytest.approx(94.0, abs=1e-6)

    r_brk = eng.evaluate_entry_stop(entry_price=100.0, atr_14=2.0, higher_low=90.0, asymmetric_active=False)
    assert r_brk.status == "WAIT" and r_brk.reason_code == "STOP_STRUCTURAL_BREAK"


def test_p7_t02_invalid_atr_or_higher_low_fail_closed_and_monotonicity():
    eng = StopEngine()
    for bad_atr in (0.0, -1.0, float("nan"), None):
        r = eng.evaluate_entry_stop(100.0, bad_atr, 95.0)
        assert r.status == "WAIT" and r.reason_code == "DATA_QUALITY"
    r_hl = eng.evaluate_entry_stop(100.0, 2.0, None)
    assert r_hl.status == "WAIT" and r_hl.reason_code == "DATA_QUALITY"
    assert eng.enforce_monotonic_ratchet(96.0, 91.0, None, -5.0, float("nan")) == 96.0


def test_p7_t03_historical_var_252d_breach_and_es95_es99_mandatory():
    eng = VarEsEngine(window_days=252, var_95_limit=0.025, var_99_limit=0.040)
    losses = [0.005] * 230 + [0.026] * 15 + [0.045] * 7
    rep = eng.evaluate(losses, loss_sign_convention="POSITIVE_LOSS")
    assert rep.status == "OK" and rep.var_breach is True
    assert rep.es_95 >= rep.var_95 and rep.es_99 >= rep.var_99

    rep_locked = eng.evaluate(losses, loss_sign_convention=None)
    assert rep_locked.status == "INVALID_CONTRACT" and rep_locked.reason_code == "ODR_14_V04_SIGN_CONVENTION_REQUIRED"


def test_p7_t04_parametric_var_excluded_from_trigger_and_99_small_sample_warning():
    eng = VarEsEngine(window_days=252, var_95_limit=0.025, var_99_limit=0.040)
    losses = [0.004] * 240 + [0.020] * 10 + [0.035] * 2
    rep = eng.evaluate(losses, loss_sign_convention="POSITIVE_LOSS", parametric_var_95_report_only=0.050)
    assert rep.var_breach is False
    assert rep.parametric_var_included_in_trigger is False
    assert rep.small_sample_99_warning is not None and "252" in rep.small_sample_99_warning


def test_p7_t05_phase1_integer_lot_trim_calculation():
    def phase1_trim(q_curr: int, ratio: float) -> tuple[str, int, int]:
        q_sell = floor(q_curr * ratio)
        if q_sell <= 0:
            return "HOLD", 0, q_curr
        q_rem = q_curr - q_sell
        if 0 < q_rem < 1:
            return "EXIT", q_curr, 0
        return "TRIM_OK", q_sell, q_rem

    assert phase1_trim(75, 0.25) == ("TRIM_OK", 18, 57)
    assert phase1_trim(1, 0.75) == ("HOLD", 0, 1)
    assert phase1_trim(2, 0.75) == ("TRIM_OK", 1, 1)


def test_p7_t05b_fractional_lot_clearing_rule_locked_by_default_and_fixture_verified():
    bundle = load_thresholds(YAML_PATH)
    assert bundle.is_locked("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "TRIM_FRACTIONAL_LOTS_ENABLED")
    with pytest.raises(LockedThresholdError):
        bundle.require("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "TRIM_FRACTIONAL_LOTS_ENABLED")

    def eval_branch_b(q_curr: str, ratio: str, lot_step: str, min_order_qty: str = "1") -> dict:
        qc, r, step = Decimal(q_curr), Decimal(ratio), Decimal(lot_step)
        q_sell = ((qc * r) // step) * step
        q_rem = qc - q_sell
        if Decimal("0") < q_rem < max(Decimal("1"), Decimal(min_order_qty)):
            return {"action": "EXIT", "q_sell": qc, "q_remaining": Decimal("0")}
        return {"action": "TRIM", "q_sell": q_sell, "q_remaining": q_rem}

    s_a = eval_branch_b("1.4", "0.50", "0.1")
    assert s_a["action"] == "EXIT" and s_a["q_sell"] == Decimal("1.4") and s_a["q_remaining"] == Decimal("0")
    s_b = eval_branch_b("2.4", "0.75", "0.1")
    assert s_b["action"] == "EXIT" and s_b["q_sell"] == Decimal("2.4") and s_b["q_remaining"] == Decimal("0")


def test_p7_t06_partial_fill_single_event_and_zprice_5d_cap():
    store = PortfolioStateStore(":memory:")
    t0 = datetime(2026, 12, 17, 10, 0)
    pos = PositionState("pos-p7-6", "TEST", 80.0, datetime(2026, 12, 1), 200, 200, 70.0, 70.0, 100.0, status="HOLD")
    store.upsert(pos)
    store.register_order_intent({"order_intent_id": "ord-p7-6", "position_id": pos.position_id, "symbol": "TEST", "action": "TRIM_25", "intended_qty": 100, "created_at": t0})
    store.apply_execution(pos, "TRIM_25", 30, 100.0, t0, 1, [], fill_id="f1", order_intent_id="ord-p7-6", fill_status="PARTIAL", broker_event_seq=1)
    store.apply_execution(pos, "TRIM_25", 20, 100.0, t0, 1, [], fill_id="f2", order_intent_id="ord-p7-6", fill_status="PARTIAL", broker_event_seq=2)
    store.apply_execution(pos, "TRIM_25", 50, 100.0, t0, 1, [], fill_id="f3", order_intent_id="ord-p7-6", fill_status="FILLED", broker_event_seq=3)

    row = store.conn.execute("SELECT COUNT(DISTINCT order_intent_id), COALESCE(SUM(net_filled_qty), 0) FROM fill_ledger WHERE position_id=?", (pos.position_id,)).fetchone()
    assert row[0] == 1 and row[1] == 100


def test_p7_t07_edge_classic_mode_locked_vs_deterministic_policies():
    bundle = load_thresholds(YAML_PATH)
    assert bundle.is_locked("sat", "v7_draft_proposals_pending_owner_approval", "priority_7_pending_owner_approval", "EDGE_CLASSIC_THRESHOLD_POLICY")

    eng = CostAndEdgeEngine(min_edge_safety_margin=0.002)
    c_rt = 0.20
    locked = eng.evaluate_edge_gate(100.0, 100.30, 95.0, c_rt, asymmetric_active=False, classic_threshold_policy=None)
    assert locked.decision == "WAIT" and locked.reason_code == "ODR_15_EDGE_CLASSIC_POLICY_LOCKED"

    zero_ok = eng.evaluate_edge_gate(100.0, 100.30, 95.0, c_rt, asymmetric_active=False, classic_threshold_policy="ZERO_NET")
    zero_fail = eng.evaluate_edge_gate(100.0, 100.10, 95.0, c_rt, asymmetric_active=False, classic_threshold_policy="ZERO_NET")
    assert zero_ok.decision == "PASS" and zero_fail.decision == "WAIT"

    m002_fail = eng.evaluate_edge_gate(100.0, 100.30, 95.0, c_rt, asymmetric_active=False, classic_threshold_policy="MIN_EDGE_002")
    assert m002_fail.decision == "WAIT" and m002_fail.reason_code == "EDGE_INSUFFICIENT"


def test_p7_t08_edge_asymmetric_mode_priority():
    eng = CostAndEdgeEngine(min_edge_safety_margin=0.002, effective_rr_min=1.5)
    r1 = eng.evaluate_edge_gate(100.0, 101.0, 95.0, c_round_trip_usd=0.20, asymmetric_active=True, tp_offset_usd=0.65)
    assert r1.decision == "WAIT" and r1.reason_code == "ASYMMETRIC_EDGE_INSUFFICIENT"
    r2 = eng.evaluate_edge_gate(100.0, 105.0, 94.0, c_round_trip_usd=0.20, asymmetric_active=True, tp_offset_usd=0.50)
    assert r2.decision == "WAIT" and r2.reason_code == "EFFECTIVE_RR_INSUFFICIENT"


def test_p7_t09_nbbo_spread_vs_range_proxy_segregation_and_10x_linearity():
    t0 = datetime(2026, 12, 17, 15, 0)
    hist_nbbo = [{"spread_l1_pct": 0.0012, "high": 102.0, "low": 98.0, "close": 100.0, "available_at": t0 - timedelta(days=i)} for i in range(20, 0, -1)]
    hist_proxy_only = [{"high": 102.0, "low": 98.0, "close": 100.0, "available_at": t0 - timedelta(days=i)} for i in range(20, 0, -1)]

    assert compute_spread_avg(hist_nbbo, t0, allow_range_proxy=False) == pytest.approx(0.0012, abs=1e-6)
    assert compute_spread_avg(hist_proxy_only, t0, allow_range_proxy=False) is None
    assert compute_spread_avg(hist_proxy_only, t0, allow_range_proxy=True) == pytest.approx(0.0040, abs=1e-6)

    cost_eng = CostAndEdgeEngine(slippage_bp=0.0005)
    sp1, cn1, _ = cost_eng.compute_unit_costs(20.0, 0.001, commission_usd_per_share=0.0)
    sp10, cn10, _ = cost_eng.compute_unit_costs(200.0, 0.001, commission_usd_per_share=0.0)
    assert sp10 == pytest.approx(sp1 * 10.0, abs=1e-9)
    assert cn10 == pytest.approx(cn1 * 10.0, abs=1e-9)


def test_p7_t10_eod_graceful_degradation_unknown_confidence():
    stop_eng = StopEngine()
    res = stop_eng.evaluate_entry_stop(100.0, 2.0, 98.5, asymmetric_active=True, data_mode="EOD", has_intraday_data=False)
    assert res.status == "OK" and res.liquidity_confidence_level == "UNKNOWN" and res.asymmetric_tpsl_partial is True
    assert res.stop_buffer_usd == pytest.approx(4.0, abs=1e-6)


def test_p7_t11_weekly_loss_structural_and_priority_hierarchy():
    ks = KillSwitchEngine()
    t0 = datetime(2026, 12, 16, 14, 0)
    st1 = ks.evaluate_cycle(KillSwitchState(), t0, -0.01, -0.05, -0.10, "2026-W51")
    assert st1.status == "TRIGGERED"
    st2 = ks.evaluate_cycle(KillSwitchState(), t0, -0.06, -0.10, -0.10, "2026-W51")
    assert st2.status == "LATCHED"


def test_p7_t12_calendar_week_change_does_not_auto_reset_kill_switch():
    ks = KillSwitchEngine()
    t0 = datetime(2026, 12, 18, 15, 30)
    st = ks.evaluate_cycle(KillSwitchState(), t0, -0.06, -0.15, -0.11, "2026-W51")
    assert st.status == "LATCHED"
    t_mon = datetime(2026, 12, 21, 9, 30)
    st_mon = ks.evaluate_cycle(st, t_mon, 0.0, -0.01, 0.0, "2026-W52", is_trading_day_open_after_latch=True, portfolio_reconciled=False, authorized_reset_approved=False)
    assert st_mon.status == "LATCHED" and st_mon.measurement_week_id == "2026-W52"
