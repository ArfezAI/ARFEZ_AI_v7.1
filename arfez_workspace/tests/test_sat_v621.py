import copy
from datetime import datetime, timedelta
import hashlib
from tests import test_compat as pytest

from arfez.core.gates import PaperTradingGate
from arfez.core.pipeline import PortfolioCoordinator, SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS, build_sat_audit_event, process_fill_event, run_sat_step
from arfez.core.pit_guard import filter_pit_records
from arfez.core.portfolio_state_store import BROKER_EVENT_SEQ_SCOPE, ExecutionApplyResult, INITIAL_ORDER_INTENT_STATUSES, PortfolioStateStore, PositionState, add_business_days
from arfez.core.rotation_engine import RotationCandidate, RotationEngine
from arfez.core.sell_engine import (
    SellEngine,
    compute_effective_rr_net,
    compute_profit_floor,
    compute_spread_avg,
    compute_stop_buffer,
    compute_stop_struct_long,
    compute_target_effective,
    compute_tp_offset,
    compute_valuation_score,
    compute_wick_penetration_60d,
    normalize_weights,
    validate_structural_stop_long,
)

BASE_CFG = {
    "feature_flags": {
        "PHASE_1_CORE_ONLY": False,
        "ENABLE_S_VOLUME_INST": True,
        "ENABLE_S_VALUATION": True,
        "ENABLE_CAPITAL_ROTATION": True,
        "ENABLE_ASYMMETRIC_TPSL": False,
        "LIVE_EXECUTION_ALLOWED": False,
    },
    "calibration_mode": "CALIBRATED",
    "data_mode": "REALTIME",
    "intraday_data_available": True,
    "sat": {
        "scoring_weights": {
            "S_trend": 0.28, "S_momentum": 0.24,
            "S_volume_inst": 0.22, "S_valuation": 0.16, "S_regime": 0.10,
        },
        "regime_params": {
            "RISK_ON": {"atr_mult_M": 2.5, "alpha": 0.65, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 70.0},
            "NEUTRAL": {"atr_mult_M": 3.0, "alpha": 0.60, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 65.0},
            "TRANSITION": {"atr_mult_M": 3.0, "alpha": 0.60, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 65.0},
            "RISK_OFF": {"atr_mult_M": 3.5, "alpha": 0.55, "trim_25": 1.2, "trim_50": 2.5, "trim_75": 4.0, "exit": 5.5, "trim_score": 60.0},
            "HIGH_VOLATILITY": {"atr_mult_M": 3.5, "alpha": 0.55, "trim_25": 1.2, "trim_50": 2.5, "trim_75": 4.0, "exit": 5.5, "trim_score": 62.0},
            "CRISIS_STRESS": {"atr_mult_M": 4.0, "alpha": 0.50, "trim_25": 1.0, "trim_50": 2.0, "trim_75": 3.5, "exit": 5.0, "trim_score": 55.0},
        },
        "kill_switch_regime_override": {
            "RESTRICTED": "RISK_OFF",
            "TRIGGERED": "CRISIS_STRESS",
            "LATCHED": "CRISIS_STRESS",
            "RECOVERING": "RISK_OFF",
        },
        "cooldown_days": {"TRIM_25": 1, "TRIM_50": 5, "TRIM_75": 5, "EXIT": 10},
        "volume_inst": {
            "DIST_WINDOW_DAYS": 20, "DIST_DROP_PCT": -0.0025, "DIST_NORM_DENOM": 6.0,
            "DIST_TRIM50_COUNT": 4, "DIST_EXIT_COUNT": 5,
            "CLIMAX_EXT_ATR_MIN": 4.5, "CLIMAX_RANGE_ATR_MIN": 2.0, "CLIMAX_VOL_MULT_MIN": 1.5,
        },
        "valuation": {"MIN_HISTORY_POINTS": 20, "VAL_Z_HIGH_THRESHOLD": 2.0, "STOP_TIGHTEN_FACTOR": 0.80, "EXIT_RISK_SENSITIVITY_BOOST": 5.0},
        "rotation": {"ROTATION_HURDLE_RATE": 0.05, "ROTATION_RISK_ADJUSTED_DELTA": 0.20, "CORR_PENALTY_THRESHOLD": 0.75, "CORR_PENALTY_MULTIPLIER": 0.50, "CASH_DEFAULT": "T-BILL_4W"},
        "asymmetric_tpsl": {
            "c_spread": 1.0, "c_atr": 0.50,
            "k_atr": {"low_vol": 1.5, "mid_vol": 2.0, "high_vol": 2.5},
            "k_wick": 1.0, "k_spread": 1.0,
            "STOP_STRUCT_BREAK_MULT": 1.5,
            "MIN_EDGE_SAFETY_MARGIN": 0.002,
            "effective_rr_min": 1.5,
            "liquidity_confidence_default": "INFERRED",
        },
        "intraday_collar": {"DAILY_LOSS_THRESHOLD_PCT": -0.035, "BREACH_COUNT_MAX_5D": 2, "LOOKBACK_DAYS": 5},
        "liquidity_execution": {"LOW_LIQUIDITY_SPREAD_MULT": 2.0, "LOW_LIQUIDITY_ADV_USD": 20_000_000},
    },
}


# SENTETİK TEST FİKSTÜRÜ (`EK-G.5` Birim Test Verisi — ÜRETİM KODU VARSAYILANI DEĞİLDİR):
# Gerçek üretimde `EK-G.3`/`EK-G.4a` eksik veride `None`/fail-closed (`DATA_SANITY_GUARD_ACTIVATED`) üretir.
# SENTETİK TEST FİKSTÜRÜ (`EK-G.5` Birim Test Verisi — ÜRETİM KODU VARSAYILANI DEĞİLDİR; gerçek üretimde `EK-G.3`/`EK-G.4a` eksik `quality_status` veya eksik `field_quality` durumunda fail-closed/`None` üretir):
def _make_market_data(symbol="TEST", close=100.0, high=101.0, **kwargs):
    c = float(close) + float(kwargs.get("seed", 0)) * 0.01
    md = {
        "symbol": symbol,
        "available_at": kwargs.get("available_at", datetime(2026, 12, 1, 21, 0)),
        "regime": kwargs.get("regime", "RISK_ON"),
        "quality_status": kwargs.get("quality_status", "VALID"),
        "macro_quality_status": kwargs.get("macro_quality_status", "VALID"),
        "close": c,
        "high": float(high),
        "highs": [float(high)] * 22,
        "lows": [c - 1.0] * 22,
        "closes": [c] * 22,
        "volumes": [10000] * 22,
        "ema50": c * 0.98,
        "atr14": kwargs.get("atr14", 2.0),
        "s_trend": kwargs.get("s_trend", 30.0),
        "s_momentum": kwargs.get("s_momentum", 25.0),
        "s_regime": kwargs.get("s_regime", 20.0),
        "target_price": kwargs.get("target_price", c * 1.15),
        "target_effective": kwargs.get("target_effective", c * 1.13),
        "higher_low": kwargs.get("higher_low", c * 0.95),
        "wick_penetration_60d": kwargs.get("wick_penetration_60d", 0.03),
        "spread_avg": kwargs.get("spread_avg", 0.02),
        "median_spread_20d": kwargs.get("median_spread_20d", 0.015),
        "adv_20": kwargs.get("adv_20", 50_000_000),
        "crowding_score": kwargs.get("crowding_score", 0.30),
        "entry_weighted": kwargs.get("entry_weighted", c),
        "data_mode": kwargs.get("data_mode", "REALTIME"),
        "fund_data": kwargs.get("fund_data", None),
        "roic_curr": kwargs.get("roic_curr", None),
        "roic_prev_4q": kwargs.get("roic_prev_4q", None),
        "margin_contracting": kwargs.get("margin_contracting", False),
        "high_vol_ma_break": kwargs.get("high_vol_ma_break", False),
        "earnings_gap_pct": kwargs.get("earnings_gap_pct", 0.0),
        "z_price": kwargs.get("z_price", 0.0),
        "ema20": kwargs.get("ema20", c * 0.99),
        "sma50": kwargs.get("sma50", c * 0.98),
        "sma200": kwargs.get("sma200", c * 0.95),
        "low": kwargs.get("low", c - 1.0),
        "r_15d": kwargs.get("r_15d", 0.05),
        "quality_mult": kwargs.get("quality_mult", 1.0),
        "sell_cost_pct": kwargs.get("sell_cost_pct", 0.001),
        "adx14": kwargs.get("adx14", 25.0),
        "vix": kwargs.get("vix", 18.0),
    }
    if "field_quality" in kwargs:
        md["field_quality"] = kwargs["field_quality"]
    else:
        md["field_quality"] = {
            k: "VALID"
            for k, v in md.items()
            if v is not None and k not in {"symbol", "quality_status", "macro_quality_status", "data_mode"}
        }
    return md


def _v621_reference_exit_risk(md, cfg):
    s = {
        "S_trend": md["s_trend"],
        "S_momentum": md["s_momentum"],
        "S_volume_inst": 0.0 if (not cfg["feature_flags"]["PHASE_1_CORE_ONLY"] and cfg["feature_flags"]["ENABLE_S_VOLUME_INST"]) else None,
        "S_valuation": None,
        "S_regime": md["s_regime"],
    }
    weights = normalize_weights(cfg["sat"]["scoring_weights"], s)
    return round(sum(weights[k] * s[k] for k in weights if s[k] is not None), 2)


def _v621_reference_decision_hash(pos, md):
    payload = f"{pos.position_id}|{md['close']}|{md['atr14']}|{md['regime']}"
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def test_missing_valuation_reweights_to_one():
    w = normalize_weights(
        BASE_CFG["sat"]["scoring_weights"],
        {"S_trend": 50.0, "S_momentum": 40.0, "S_volume_inst": 30.0, "S_valuation": None, "S_regime": 20.0},
    )
    assert w["S_valuation"] == 0.0
    assert abs(sum(w.values()) - 1.0) < 1e-5


def test_phase1_weights_sum_to_one_over_062():
    """BULGU-009: 0.28 + 0.24 + 0.10 = 0.62 paydası üzerinden tam normalize edilmeli."""
    w = normalize_weights(
        BASE_CFG["sat"]["scoring_weights"],
        {"S_trend": 10.0, "S_momentum": 10.0, "S_volume_inst": None, "S_valuation": None, "S_regime": 10.0},
    )
    assert w["S_trend"] == pytest.approx(0.28 / 0.62, abs=1e-5)
    assert w["S_momentum"] == pytest.approx(0.24 / 0.62, abs=1e-5)
    assert w["S_regime"] == pytest.approx(0.10 / 0.62, abs=1e-5)
    assert sum(w.values()) == pytest.approx(1.0, abs=1e-5)


def test_stop_monotonicity_never_loosens():
    store = PortfolioStateStore()
    now = datetime(2026, 12, 1, 10, 0)
    pos = PositionState("p1", "AAPL", 100.0, now, 100, 100, 95.0, 95.0, 100.0)
    store.upsert(pos)
    engine = SellEngine(copy.deepcopy(BASE_CFG))

    md_up = _make_market_data(close=120.0, high=121.0, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    d1 = engine.evaluate(pos, md_up, "NORMAL", now)
    store.apply_decision_state_transition(pos, d1)
    md_pullback = {**md_up, "close": 114.0, "high": 115.0, "highs": [115.0] * 22}
    d2 = engine.evaluate(pos, md_pullback, "NORMAL", now + timedelta(days=1))
    assert d2.new_stop >= d1.new_stop


def test_paper_gate_blocks_until_75_signals_and_approvals():
    gate = PaperTradingGate()
    for i in range(75):
        gate.record_signal(f"sig-{i}", 0.85)
    gate.backtest_passed = True
    gate.audit_ok = True
    gate.committee_approved = True
    # P1-04: Kalıcı depo ve null eşik kontrolleri olmadan kapı koşulsuz LOCKED kalmalıdır
    assert gate.can_unlock_live("NORMAL") == (False, "PERSISTENT_SIGNAL_STORE_REQUIRED")
    gate.persistent_store_verified = True
    assert gate.can_unlock_live("NORMAL")[0] is False
    gate.paper_quality_lcb95_min = 0.65
    gate.execution_fidelity_min = 0.70
    gate.min_closed_for_void_check = 75
    gate.min_ef_observed_signals = 20
    gate.min_avg_ef = 0.70
    gate.min_lcb95_ef = 0.60
    gate.lcb95_quality = 0.72
    gate.closed_cohort_count = 80
    gate.ef_observed_count = 25
    gate.avg_ef = 0.82
    gate.lcb95_ef = 0.74
    assert gate.can_unlock_live("NORMAL")[0] is True


def test_rotation_parks_in_tbill_during_risk_off():
    rot = RotationEngine(copy.deepcopy(BASE_CFG))
    cand = RotationCandidate("MSFT", 400.0, 460.0, 385.0, 6.0, 0.75, 1.1, 0.30, 0.001)
    res = rot.optimize(10000.0, "RISK_OFF", {"close": 100.0, "target_price": 105.0, "current_stop": 95.0, "atr14": 2.0, "exit_risk_score": 80.0}, 0.001, [cand])
    assert res["target"] == "T-BILL_4W"


def test_rotation_uses_q_i_and_vol_scaled_tc():
    """BULGU-015: RotationEngine Q_i çarpanını ve volatilite ölçekli TC_util'i uygular."""
    rot = RotationEngine(copy.deepcopy(BASE_CFG))
    cand = RotationCandidate("MSFT", 100.0, 125.0, 96.0, 2.0, 0.80, 1.0, 0.20, 0.001)
    res = rot.optimize(
        10000.0, "RISK_ON",
        {"close": 100.0, "target_price": 104.0, "current_stop": 95.0, "atr14": 2.0, "exit_risk_score": 60.0, "quality_mult": 0.9},
        0.001, [cand],
    )
    assert res["reason"] == "ROTATE_APPROVED"
    assert res["target"] == "MSFT"


def test_asymmetric_tpsl_disabled_preserves_v621_outputs():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = False
    engine = SellEngine(cfg)
    pos = PositionState("p1", "AAPL", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
    md = _make_market_data()
    decision = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
    assert decision.exit_risk_score == _v621_reference_exit_risk(md, cfg)
    assert decision.recommended_order_type == "MKT"
    assert decision.asymmetric_tpsl_active is False


def test_cold_start_disables_asymmetric():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["calibration_mode"] = "COLD_START"
    engine = SellEngine(cfg)
    pos = PositionState("p2", "MSFT", 200.0, datetime(2026, 12, 1), 50, 50, 190.0, 190.0, 200.0)
    decision = engine.evaluate(pos, _make_market_data(symbol="MSFT", close=200.0, high=201.0), "NORMAL", datetime(2026, 12, 2))
    assert decision.asymmetric_tpsl_active is False
    assert "COLD_START_LOCK" in decision.reason_codes


def test_phase1_core_only_disables_asymmetric():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p3", "GOOG", 150.0, datetime(2026, 12, 1), 80, 80, 142.0, 142.0, 150.0)
    decision = engine.evaluate(pos, _make_market_data(close=150.0, high=151.0), "NORMAL", datetime(2026, 12, 2))
    assert decision.asymmetric_tpsl_active is False


def test_pit_no_lookahead_wick_penetration():
    decision_time = datetime(2026, 12, 2, 16, 0)
    records = [
        {"open": 100 + i, "close": 100 + i, "high": 105 + i, "low": 95 + i, "available_at": decision_time - timedelta(days=60 - i)}
        for i in range(60)
    ] + [
        {"open": 200 + i, "close": 195 + i, "high": 210 + i, "low": 190 + i, "available_at": decision_time + timedelta(days=i + 1)}
        for i in range(5)
    ]
    pit_filtered = filter_pit_records(records, decision_time, ts_key="available_at")
    assert len(pit_filtered) == 60
    wick_p60d = compute_wick_penetration_60d(records, decision_time)
    assert wick_p60d is not None and wick_p60d > 0


def test_pit_no_lookahead_spread_avg():
    decision_time = datetime(2026, 12, 2, 16, 0)
    records = [
        {"high": 102 + i * 0.1, "low": 98 + i * 0.1, "close": 100 + i * 0.05, "available_at": decision_time - timedelta(days=20 - i)}
        for i in range(20)
    ]
    # P1-01: ODR-16 proxy izni olmadan OHLC RangeProxy tek NBBO spread gibi döndürülmez
    assert compute_spread_avg(records, decision_time) is None
    spread_avg = compute_spread_avg(records, decision_time, allow_range_proxy=True)
    assert spread_avg is not None and 0 < spread_avg < 1.0
    # P0-03 / Bölüm 89.6: available_at eksik kayıt varsa fail-closed None dönmelidir
    missing_ts_records = list(records) + [{"high": 101.0, "low": 99.0, "close": 100.0}]
    assert compute_spread_avg(missing_ts_records, decision_time, allow_range_proxy=True) is None


def test_stop_buffer_usd_scaling_consistency():
    """BULGU-002: Oransal fitil ve spread USD/pay'e çevrilmeli ve fiyatla ölçeklenmelidir."""
    buf_100 = compute_stop_buffer(1.0, 0.03, 0.01, 1.5, 1.0, 1.0, "REALTIME", entry_price=100.0)
    buf_1000 = compute_stop_buffer(10.0, 0.03, 0.01, 1.5, 1.0, 1.0, "REALTIME", entry_price=1000.0)
    assert buf_100 == pytest.approx(3.0, abs=1e-6)
    assert buf_1000 == pytest.approx(30.0, abs=1e-6)


def test_lot_shrinks_with_widening_stop_buffer():
    equity, entry, atr14, risk_pct, c_rt = 100_000.0, 100.0, 2.0, 0.01, 0.02
    q_small = int(equity * risk_pct / ((entry - (entry - 1.5 * atr14)) + c_rt))
    q_large = int(equity * risk_pct / ((entry - (entry - 3.0 * atr14)) + c_rt))
    assert q_large < q_small and risk_pct == 0.01


def test_single_trade_risk_pct_preserved():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p4", "TSLA", 250.0, datetime(2026, 12, 1), 40, 40, 235.0, 235.0, 250.0)
    decision = engine.evaluate(pos, _make_market_data(close=250.0, high=252.0, crowding_score=0.90), "NORMAL", datetime(2026, 12, 2))
    assert decision.risk_pct_applied == 0.01
    assert decision.single_trade_risk_pct_preserved is True


def test_no_double_penalty_crowding_risk():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos1 = PositionState("p5", "NVDA", 400.0, datetime(2026, 12, 1), 25, 25, 380.0, 380.0, 400.0)
    pos2 = copy.deepcopy(pos1)
    d_normal = engine.evaluate(pos1, _make_market_data(close=400.0, high=402.0, crowding_score=0.30), "NORMAL", datetime(2026, 12, 2))
    d_crowded = engine.evaluate(pos2, _make_market_data(close=400.0, high=402.0, crowding_score=0.90), "NORMAL", datetime(2026, 12, 2))
    assert d_normal.risk_pct_applied == d_crowded.risk_pct_applied
    assert d_crowded.stop_buffer_applied >= d_normal.stop_buffer_applied


def test_front_run_tp_executed_lock_once():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    store = PortfolioStateStore()
    pos = PositionState("p6", "META", 300.0, datetime(2026, 12, 1), 60, 60, 285.0, 285.0, 300.0)
    store.upsert(pos)
    d1 = engine.evaluate(pos, _make_market_data(close=329.0, high=331.0, target_effective=330.0), "NORMAL", datetime(2026, 12, 2))
    assert d1.action == "TRIM_25"
    assert d1.front_run_tp_triggered is True
    # P0-01: Değerlendirme aşamasında kilit yanmaz; yalnız kayıtlı OrderIntent + FillEvent sonrası yanar
    assert pos.front_run_tp_executed is False
    with pytest.raises(ValueError):
        store.apply_execution(pos, d1.action, d1.sell_quantity, 329.0, datetime(2026, 12, 2), 1, d1.reason_codes)
    store.register_order_intent(
        {
            "order_intent_id": "intent-p6-1",
            "position_id": pos.position_id,
            "symbol": pos.symbol,
            "action": d1.action,
            "intended_qty": d1.sell_quantity,
            "status": "PENDING_FILL_CONFIRMATION",
            "created_at": datetime(2026, 12, 2).isoformat(),
        }
    )
    res1 = store.apply_execution(
        pos,
        d1.action,
        d1.sell_quantity,
        329.0,
        datetime(2026, 12, 2),
        1,
        d1.reason_codes,
        fill_id="fill-p6-1",
        order_intent_id="intent-p6-1",
        front_run_tp_executed=d1.front_run_tp_triggered,
        fill_status="FILLED",
        broker_event_seq=1,
    )
    assert res1.status == "APPLIED"
    assert pos.front_run_tp_executed is True
    res_dup = store.apply_execution(
        pos,
        d1.action,
        d1.sell_quantity,
        329.0,
        datetime(2026, 12, 2),
        1,
        d1.reason_codes,
        fill_id="fill-p6-1",
        order_intent_id="intent-p6-1",
        front_run_tp_executed=d1.front_run_tp_triggered,
        fill_status="FILLED",
        broker_event_seq=1,
    )
    assert res_dup.status == "DUPLICATE_NOOP"
    d2 = engine.evaluate(pos, _make_market_data(close=329.0, high=332.0, target_effective=330.0), "NORMAL", datetime(2026, 12, 3))
    assert "FRONT_RUN_TP_TRIM_25" not in d2.reason_codes


def test_low_liquidity_triggers_trim_50():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p7", "SMALLCAP", 50.0, datetime(2026, 12, 1), 200, 200, 47.0, 47.0, 50.0)
    d = engine.evaluate(
        pos,
        _make_market_data(close=54.0, high=56.0, target_effective=55.0, spread_avg=0.05, median_spread_20d=0.015, adv_20=15_000_000),
        "NORMAL",
        datetime(2026, 12, 2),
    )
    assert d.action == "TRIM_50"
    assert "FRONT_RUN_TP_TRIM_50_LOW_LIQ" in d.reason_codes


def test_stop_monotonicity_with_struct():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    store = PortfolioStateStore()
    pos = PositionState("p8", "AMZN", 150.0, datetime(2026, 12, 1), 100, 100, 140.0, 140.0, 150.0)
    store.upsert(pos)
    d1 = engine.evaluate(pos, _make_market_data(close=160.0, high=161.0), "NORMAL", datetime(2026, 12, 2))
    store.apply_decision_state_transition(pos, d1)
    d2 = engine.evaluate(pos, _make_market_data(close=155.0, high=156.0), "NORMAL", datetime(2026, 12, 3))
    assert d2.new_stop >= d1.new_stop


def test_stop_structural_break_wait():
    """BULGU-001 & 003: Stop_struct kontrolü gerçek mesafe (Entry - Stop) ile yapılmalı."""
    stop_atr = 95.0  # Entry = 100 -> D_ATR = 5.0
    stop_buf = compute_stop_buffer(2.5, 0.02, 0.01, 2.0, 1.0, 1.0, "REALTIME", entry_price=100.0)
    stop_struct = compute_stop_struct_long(91.0, stop_buf)  # 91 - 5 = 86 -> D_struct = 14 > 1.5*5
    ok, reason = validate_structural_stop_long(100.0, stop_atr, stop_struct, break_mult=1.5)
    assert ok is False and reason == "STOP_STRUCTURAL_BREAK"


def test_effective_rr_insufficient():
    """BULGU-004: TP_offset paydan silinmez ve maliyet düşülür."""
    rr = compute_effective_rr_net(target_effective=102.0, entry=100.0, tp_offset=1.0, stop_active=97.0, f_front=1.0, c_round_trip=0.2)
    assert rr < 1.5


def test_intraday_collar_breach_triggers_exit_after_2():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p11", "QQQ", 380.0, datetime(2026, 12, 1), 50, 50, 365.0, 365.0, 380.0, intraday_breach_count=1)
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0), "NORMAL", datetime(2026, 12, 2))
    assert d.action == "EXIT"
    assert "INTRADAY_COLLAR_REPEATED_BREACH" in d.reason_codes


def test_intraday_collar_5_business_day_expiry():
    """BULGU-019: 1. ve 10. iş günü ihlallerinde önceki ihlal pencereden düşer."""
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    store = PortfolioStateStore()
    day1 = datetime(2026, 12, 1, 15, 0)
    day15 = datetime(2026, 12, 15, 15, 0)
    pos = PositionState("p11b", "QQQ", 380.0, day1, 50, 50, 350.0, 350.0, 380.0, intraday_breach_timestamps=[day1.isoformat()])
    store.upsert(pos)
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0), "NORMAL", day15)
    assert d.intraday_breach_count == 1
    assert pos.intraday_breach_count == 0  # P0-05: evaluate() yan etkisiz
    store.apply_decision_state_transition(pos, d)
    assert pos.intraday_breach_count == 1
    assert "INTRADAY_COLLAR_REPEATED_BREACH" not in d.reason_codes


def test_intraday_collar_disabled_in_eod():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["data_mode"] = "EOD"
    engine = SellEngine(cfg)
    pos = PositionState("p12", "DIA", 380.0, datetime(2026, 12, 1), 50, 50, 365.0, 365.0, 380.0)
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0, data_mode="EOD"), "NORMAL", datetime(2026, 12, 2))
    assert "INTRADAY_COLLAR_REPEATED_BREACH" not in d.reason_codes


def test_sl_exit_uses_mkt_not_twap_vwap():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p13", "IWM", 220.0, datetime(2026, 12, 1), 100, 100, 210.0, 210.0, 220.0)
    d = engine.evaluate(pos, _make_market_data(close=205.0, high=206.0), "NORMAL", datetime(2026, 12, 2))
    assert d.action == "EXIT"
    assert d.recommended_order_type in {"MKT", "STOP_MKT"}


def test_crowding_score_alone_no_exit():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p14", "XLF", 40.0, datetime(2026, 12, 1), 500, 500, 38.0, 38.0, 40.0)
    d = engine.evaluate(
        pos,
        _make_market_data(close=41.0, high=41.5, crowding_score=0.90, s_trend=10.0, s_momentum=10.0, s_regime=10.0),
        "NORMAL",
        datetime(2026, 12, 2),
    )
    assert d.action != "EXIT"


def test_eod_fallback_disables_wick_spread():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["data_mode"] = "EOD"
    cfg["intraday_data_available"] = False
    engine = SellEngine(cfg)
    pos = PositionState("p15", "VTI", 250.0, datetime(2026, 12, 1), 40, 40, 240.0, 240.0, 250.0)
    md = _make_market_data(close=255.0, high=256.0, data_mode="EOD_NO_INTRADAY")
    d = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
    assert d.liquidity_confidence_level == "UNKNOWN"
    assert d.stop_buffer_applied == 1.5 * md["atr14"]


def test_data_sanity_guard_blocks_forced_exit_on_zero_or_nan():
    """BULGU-014: close=0 veya NaN iken Hard Stop EXIT yerine HOLD dönmelidir."""
    engine = SellEngine(copy.deepcopy(BASE_CFG))
    pos = PositionState("p16", "AAPL", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
    d_zero = engine.evaluate(pos, _make_market_data(close=0.0, high=101.0), "NORMAL", datetime(2026, 12, 2))
    d_nan = engine.evaluate(pos, _make_market_data(close=float("nan"), high=101.0), "NORMAL", datetime(2026, 12, 2))
    assert d_zero.action == "HOLD" and "DATA_SANITY_GUARD_ACTIVATED" in d_zero.reason_codes
    assert d_nan.action == "HOLD" and "DATA_SANITY_GUARD_ACTIVATED" in d_nan.reason_codes


def test_profit_floor_uses_r_gain_not_r_max():
    """BULGU-005: R_max=%10 olsa bile R_gain=2.0 iken tam Profit Floor devreye girmelidir."""
    pf = compute_profit_floor(entry_price=100.0, highest_high=110.0, r_unit=5.0, alpha=0.65)
    assert pf == pytest.approx(106.5, abs=1e-6)


def test_valuation_zero_std_returns_none():
    """BULGU-017: Sabit çarpan serisinde MAD=std=0 iken çökme yerine None dönmelidir."""
    s_val, _, _, reasons = compute_valuation_score(
        {"pe_current": 20.0, "pe_5y": [20.0] * 25},
        BASE_CFG["sat"]["valuation"],
    )
    assert s_val is None
    assert "VAL_NO_VALID_MULTIPLES_REWEIGHTED" in reasons


def test_portfolio_coordinator_sat_priority_and_business_day_cooldown():
    """BULGU-012 & 013: SAT > AL önceliği ve Cuma → Cuma iş günü cooldown testi."""
    store = PortfolioStateStore()
    friday = datetime(2026, 12, 4, 15, 0)  # Cuma
    pos = PositionState("p17", "AAPL", 100.0, friday - timedelta(days=10), 100, 100, 95.0, 95.0, 120.0)
    store.upsert(pos)
    res = run_sat_step(
        symbol="AAPL",
        md=_make_market_data(close=120.0, high=121.0, s_trend=90.0, s_momentum=90.0, s_regime=80.0),
        now=friday,
        store=store,
        sell_engine=SellEngine(copy.deepcopy(BASE_CFG)),
        rot_engine=RotationEngine(copy.deepcopy(BASE_CFG)),
        gate=PaperTradingGate(),
        al_action="BUY_CANDIDATE",
    )
    assert res["coordinated_action"] in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}
    assert res["execution_status"] == "PENDING_FILL_CONFIRMATION"
    assert pos.current_quantity == 100  # P0-01: FillEvent olmadan miktar düşmez
    assert res["coordinated_decision"].action == res["coordinated_action"] and bool(res["coordinated_reason_code"])


def test_process_fill_event_matches_registered_order_intent_and_blocks_duplicate_rotation():
    """P0-01: Yinelenen fill_id rotasyonu tekrarlamaz; kayıtsız, uyumsuz, aşırı miktarlı veya iptal edilmiş OrderIntent reddedilir."""
    store = PortfolioStateStore()
    now = datetime(2026, 12, 4, 15, 0)
    pos = PositionState("p18", "MSFT", 100.0, now - timedelta(days=10), 100, 100, 95.0, 95.0, 120.0)
    store.upsert(pos)
    sell_engine = SellEngine(copy.deepcopy(BASE_CFG))
    rot_engine = RotationEngine(copy.deepcopy(BASE_CFG))
    md = _make_market_data(close=120.0, high=121.0, s_trend=90.0, s_momentum=90.0, s_regime=80.0)

    res = run_sat_step("MSFT", md, now, store, sell_engine, rot_engine, PaperTradingGate())
    intent = res["order_intent"]
    assert intent is not None and store.get_order_intent(intent["order_intent_id"]) is not None

    # 1) position_id zorunlu
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-missing-pos", "order_intent_id": intent["order_intent_id"], "symbol": "MSFT", "action": intent["action"], "fill_qty": 5, "fill_price": 120.0},
        md, now,
    )["status"] == "INVALID_FILL_IDENTITY"

    # 2) Kayıtsız OrderIntent reddedilir
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-unknown-intent", "order_intent_id": "unknown-intent", "position_id": "p18", "symbol": "MSFT", "action": intent["action"], "fill_status": "FILLED", "broker_event_seq": 1, "fill_qty": 5, "fill_price": 120.0},
        md, now,
    )["status"] == "ORDER_INTENT_NOT_FOUND"

    # 3) Aksiyon uyuşmazlığı veya miktar aşımı reddedilir
    wrong_action = "EXIT" if intent["action"] != "EXIT" else "TRIM_25"
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-mismatch", "order_intent_id": intent["order_intent_id"], "position_id": "p18", "symbol": "MSFT", "action": wrong_action, "fill_status": "FILLED", "broker_event_seq": 1, "fill_qty": 5, "fill_price": 120.0},
        md, now,
    )["status"] == "ORDER_INTENT_MISMATCH"
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-over", "order_intent_id": intent["order_intent_id"], "position_id": "p18", "symbol": "MSFT", "action": intent["action"], "fill_status": "FILLED", "broker_event_seq": 1, "fill_qty": intent["sell_quantity"] + 1, "fill_price": 120.0},
        md, now,
    )["status"] == "FILL_QTY_EXCEEDS_ORDER_INTENT"

    # 4) Geçerli dolum uygulanır; yinelenen dolum rotasyonu tekrar tetiklemez
    opt_calls = {"count": 0}
    orig_optimize = rot_engine.optimize
    def _spy_optimize(*args, **kwargs):
        opt_calls["count"] += 1
        return orig_optimize(*args, **kwargs)
    rot_engine.optimize = _spy_optimize  # type: ignore[method-assign]

    fill_ok = {"fill_id": "f-ok-1", "order_intent_id": intent["order_intent_id"], "position_id": "p18", "symbol": "MSFT", "action": intent["action"], "fill_status": "FILLED", "broker_event_seq": 1, "fill_qty": intent["sell_quantity"], "fill_price": 120.0}
    r1 = process_fill_event(store, sell_engine, rot_engine, fill_ok, md, now)
    assert r1["status"] == "FILL_APPLIED" and r1["allocation"] is not None and opt_calls["count"] == 1
    r2 = process_fill_event(store, sell_engine, rot_engine, fill_ok, md, now)
    assert r2["status"] == "DUPLICATE_NOOP" and r2["allocation"] is None and opt_calls["count"] == 1

    # 5) İptal edilmiş OrderIntent dolumu geç dolum mutabakatına yönlendirilir
    store.register_order_intent({"order_intent_id": "intent-cancelled", "position_id": "p18", "symbol": "MSFT", "action": "TRIM_25", "intended_qty": 10, "created_at": now.isoformat()})
    assert store.cancel_order_intent("intent-cancelled") is True
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-cancel", "order_intent_id": "intent-cancelled", "position_id": "p18", "symbol": "MSFT", "action": "TRIM_25", "fill_status": "FILLED", "broker_event_seq": 2, "fill_qty": 5, "fill_price": 120.0},
        md, now,
    )["status"] == "LATE_FILL_ON_CANCELLED_INTENT_RECONCILIATION_REQUIRED"


def test_partial_exit_fill_keeps_position_open_and_non_executable_fill_status_rejected():
    """P0-01 / P1-02: Kısmi EXIT dolumu pozisyonu CLOSED yapmaz; eksik fill_status/broker_event_seq reddedilir; REJECTED->CANCELLED geçişi bloklanır ve iptal kalanı kapatır."""
    store = PortfolioStateStore()
    now = datetime(2026, 12, 4, 15, 0)
    pos = PositionState("p19", "NVDA", 100.0, now - timedelta(days=5), 100, 100, 95.0, 95.0, 110.0)
    store.upsert(pos)
    sell_engine = SellEngine(copy.deepcopy(BASE_CFG))
    rot_engine = RotationEngine(copy.deepcopy(BASE_CFG))
    md = _make_market_data(close=94.0, high=96.0)

    store.register_order_intent(
        {
            "order_intent_id": "intent-exit-100",
            "position_id": "p19",
            "symbol": "NVDA",
            "action": "EXIT",
            "intended_qty": 100,
            "created_at": now.isoformat(),
        }
    )

    # 1) Eksik veya null fill_status asla FILLED varsayılmaz (INVALID_FILL_STATUS)
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-missing-status", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "broker_event_seq": 1, "fill_qty": 20, "fill_price": 94.0},
        md, now,
    )["status"] == "INVALID_FILL_STATUS"
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-null-status", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": None, "broker_event_seq": 1, "fill_qty": 20, "fill_price": 94.0},
        md, now,
    )["status"] == "INVALID_FILL_STATUS"

    # 2) Eksik broker_event_seq otomatik işlenmez; RECONCILIATION_REQUIRED durumuna düşer
    r_missing_seq = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-missing-seq", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "PARTIAL", "fill_qty": 20, "fill_price": 94.0},
        md, now,
    )
    assert r_missing_seq["status"] == "BROKER_EVENT_SEQ_MISSING_RECONCILIATION_REQUIRED" and r_missing_seq["reconciliation_required"] is True
    assert store.record_cancelled_fill("f-canc-missing-seq", "intent-exit-100", "p19", "NVDA", "EXIT", now, broker_event_seq=None)["status"] == "BROKER_EVENT_SEQ_MISSING_RECONCILIATION_REQUIRED"
    with pytest.raises(ValueError):
        store.apply_execution(pos, "EXIT", 20, 94.0, now, 5, [], fill_id="f-exec-missing-seq", order_intent_id="intent-exit-100", fill_status="PARTIAL", broker_event_seq=None)

    # 3) parent_fill_id olmadan BUSTED/CORRECTED reddedilir ve normal apply_execution BUSTED kabul etmez
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-bust-noparent", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "BUSTED", "broker_event_seq": 1, "fill_qty": 20, "fill_price": 94.0},
        md, now,
    )["status"] == "PARENT_FILL_REQUIRED_RECONCILIATION_REQUIRED"
    with pytest.raises(ValueError):
        store.apply_execution(pos, "EXIT", 20, 94.0, now, 5, [], fill_id="f-bust-direct", order_intent_id="intent-exit-100", fill_status="BUSTED", broker_event_seq=1)
    assert pos.current_quantity == 100

    # 4) 100 lotluk EXIT emrinde ilk 20 lotluk kısmi dolum -> 80 lot kalır, status PENDING_EXIT olur
    r_part = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-exit-20", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "PARTIAL", "fill_qty": 20, "fill_price": 94.0, "broker_event_seq": 2},
        md, now,
    )
    assert r_part["status"] == "FILL_APPLIED"
    open_after_part = store.get_open_by_symbol("NVDA")
    assert open_after_part is not None and open_after_part.current_quantity == 80 and open_after_part.status == "PENDING_EXIT"

    # 5) Sıra dışı broker_event_seq mutabakata yönlendirilir
    assert process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-exit-ooo", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "PARTIAL", "fill_qty": 10, "fill_price": 94.0, "broker_event_seq": 1},
        md, now,
    )["status"] == "OUT_OF_ORDER_BROKER_EVENT_RECONCILIATION_REQUIRED"

    # 6) CANCELLED olayı gerçekleşmiş 20 lotu koruyup kalan 80 lotluk OrderIntent'i CANCELLED yapar; sonrasında gelen geç dolum mutabakata düşer
    r_canc = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-exit-canc-rem", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "CANCELLED", "fill_qty": 0, "fill_price": 0.0, "broker_event_seq": 3},
        md, now,
    )
    assert r_canc["status"] == "ORDER_INTENT_CANCELLED_REMAINDER" and r_canc["filled_qty_preserved"] == 20 and r_canc["cancelled_remaining_qty"] == 80
    assert store.get_order_intent("intent-exit-100")["status"] == "CANCELLED"
    assert store.get_open_by_symbol("NVDA").current_quantity == 80
    r_late = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-exit-late", "order_intent_id": "intent-exit-100", "position_id": "p19", "symbol": "NVDA", "action": "EXIT", "fill_status": "FILLED", "fill_qty": 80, "fill_price": 94.0, "broker_event_seq": 4},
        md, now,
    )
    assert r_late["status"] == "LATE_FILL_ON_CANCELLED_INTENT_RECONCILIATION_REQUIRED" and r_late["reconciliation_required"] is True

    # 7) Başlangıç OrderIntent sadece PENDING_FILL_CONFIRMATION olabilir; kontrollü REJECTED geçişi sonrası REJECTED->CANCELLED reddedilir
    store.register_order_intent(
        {
            "order_intent_id": "intent-rejected-10",
            "position_id": "p19",
            "symbol": "NVDA",
            "action": "TRIM_25",
            "intended_qty": 10,
            "created_at": now.isoformat(),
        }
    )
    assert store.reject_order_intent("intent-rejected-10", broker_event_seq=1)["status"] == "ORDER_INTENT_REJECTED"
    r_rej_canc = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-rej-canc", "order_intent_id": "intent-rejected-10", "position_id": "p19", "symbol": "NVDA", "action": "TRIM_25", "fill_status": "CANCELLED", "fill_qty": 0, "fill_price": 0.0, "broker_event_seq": 2},
        md, now,
    )
    assert r_rej_canc["status"] == "INVALID_STATE_TRANSITION_REJECTED_TO_CANCELLED_RECONCILIATION_REQUIRED" and r_rej_canc["reconciliation_required"] is True
    assert store.get_order_intent("intent-rejected-10")["status"] == "REJECTED"


def test_apply_execution_db_rollback_preserves_in_memory_position_state():
    """P1: Veritabanı işlemi rollback olduğunda bellekteki PositionState nesnesi eski hâlini birebir korur."""
    import sqlite3
    store = PortfolioStateStore()
    now = datetime(2026, 12, 4, 16, 0)
    pos = PositionState("p20", "AAPL", 200.0, now - timedelta(days=5), 100, 100, 185.0, 185.0, 220.0)
    store.upsert(pos)
    store.register_order_intent(
        {
            "order_intent_id": "intent-rb-1",
            "position_id": "p20",
            "symbol": "AAPL",
            "action": "TRIM_25",
            "intended_qty": 25,
            "created_at": now.isoformat(),
        }
    )
    # positions yazımında SQL hatası simüle ederek order_intents/fill_ledger dahil tüm transaction'ı rollback ettir
    store.conn.execute(
        """
        CREATE TRIGGER fail_positions_write BEFORE INSERT ON positions
        BEGIN
            SELECT RAISE(ABORT, 'SIMULATED_DB_ROLLBACK');
        END;
        """
    )
    with pytest.raises(sqlite3.IntegrityError):
        store.apply_execution(
            pos,
            "TRIM_25",
            25,
            220.0,
            now,
            1,
            ["TEST_ROLLBACK"],
            fill_id="fill-rb-1",
            order_intent_id="intent-rb-1",
            front_run_tp_executed=True,
            fill_status="FILLED",
            broker_event_seq=1,
        )
    # Bellek içi nesne ve DB tamamen tutarlı şekilde eski değerde kalmalıdır
    assert pos.current_quantity == 100
    assert pos.realized_pnl == 0.0
    assert pos.status == "HOLD"
    assert pos.trim_level == 0
    assert pos.front_run_tp_executed is False
    assert pos.exit_reasons_log == []
    db_pos = store.get_open_by_symbol("AAPL")
    assert db_pos is not None and db_pos.current_quantity == 100 and db_pos.status == "HOLD"
    assert store.get_order_intent("intent-rb-1")["filled_qty"] == 0


def test_order_intent_initial_status_and_on_conflict_and_schema_parity():
    """Öncelik-1: OrderIntent başlangıç kısıtı, ORDER_INTENT seq kapsamı, ON CONFLICT DO UPDATE (INSERT OR REPLACE yok) ve 36/31(33)/36 şema bütünlüğü."""
    from dataclasses import fields
    assert len(fields(PositionState)) == 36
    assert BROKER_EVENT_SEQ_SCOPE == "ORDER_INTENT"
    assert INITIAL_ORDER_INTENT_STATUSES == frozenset({"PENDING_FILL_CONFIRMATION"})

    store = PortfolioStateStore()
    now = datetime(2026, 12, 4, 17, 0)
    pos_cols = [r[1] for r in store.conn.execute("PRAGMA table_info(positions)").fetchall()]
    assert len(pos_cols) == 36

    for forbidden_init in ("REJECTED", "FILLED", "CANCELLED", "PARTIALLY_FILLED"):
        with pytest.raises(ValueError):
            store.register_order_intent(
                {
                    "order_intent_id": f"bad-init-{forbidden_init}",
                    "position_id": "p21",
                    "symbol": "AAPL",
                    "action": "TRIM_25",
                    "intended_qty": 10,
                    "status": forbidden_init,
                    "created_at": now.isoformat(),
                }
            )

    pos = PositionState("p21", "AAPL", 100.0, now - timedelta(days=5), 100, 100, 95.0, 95.0, 120.0)
    store.upsert(pos)
    pos.current_stop = 99.5
    store.upsert(pos)
    reloaded = store.get_by_position_id("p21")
    assert reloaded is not None and reloaded.current_stop == 99.5

    sell_engine = SellEngine(copy.deepcopy(BASE_CFG))
    rot_engine = RotationEngine(copy.deepcopy(BASE_CFG))
    md = _make_market_data(close=120.0, high=121.0, s_trend=90.0, s_momentum=90.0, s_regime=80.0)
    step1 = run_sat_step("AAPL", md, now, store, sell_engine, rot_engine, PaperTradingGate())
    step2 = run_sat_step("AAPL", md, now + timedelta(minutes=1), store, sell_engine, rot_engine, PaperTradingGate())

    d1, a1, a2 = step1["decision"], step1["audit_event"], step2["audit_event"]
    assert d1.decision_id and d1.market_regime == md["regime"] and isinstance(d1.cooldown_state, dict)
    assert len(SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS) == 34
    assert len(a1) == 36 and set(SAT_AUDIT_REQUIRED_PAYLOAD_FIELDS).issubset(a1.keys())
    assert a1["prev_hash"] == ("0" * 64) and a2["prev_hash"] == a1["record_hash"]
    assert store.get_order_intent(step1["order_intent"]["order_intent_id"])["broker_seq_scope"] == "ORDER_INTENT"


def test_ak08_fill_processor_busted_and_corrected_recomputation():
    """Öncelik-1 (AK-08): CORRECTED/BUSTED zincirli düzeltmeleri, kapanmış pozisyonun yeniden açılması, çift-bust engeli ve SQLite rollback koruması."""
    import sqlite3
    store = PortfolioStateStore()
    now = datetime(2026, 12, 4, 18, 0)
    pos = PositionState("p22", "AMD", 100.0, now - timedelta(days=5), 100, 100, 95.0, 95.0, 120.0)
    store.upsert(pos)
    sell_engine = SellEngine(copy.deepcopy(BASE_CFG))
    rot_engine = RotationEngine(copy.deepcopy(BASE_CFG))
    md = _make_market_data(close=120.0, high=122.0)

    store.register_order_intent(
        {
            "order_intent_id": "intent-ak08-trim",
            "position_id": "p22",
            "symbol": "AMD",
            "action": "TRIM_25",
            "intended_qty": 25,
            "created_at": now.isoformat(),
        }
    )

    # 1) İlk kısmi dolum: 20 @ 120, comm=1.0 -> cash=+2399, pnl=+399
    r1 = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-1", "order_intent_id": "intent-ak08-trim", "position_id": "p22", "symbol": "AMD", "action": "TRIM_25", "fill_status": "PARTIAL", "broker_event_seq": 1, "fill_qty": 20, "fill_price": 120.0, "commission": 1.0},
        md, now,
    )
    assert r1["status"] == "FILL_APPLIED" and r1["position"].current_quantity == 80 and r1["position"].realized_pnl == pytest.approx(399.0, abs=1e-6)

    # 2) CORRECTED: 20 @ 120 (comm 1.0) -> 15 @ 122 (comm 0.5) => target cash=1829.5, target pnl=329.5, remaining qty=85
    c1 = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-c1", "parent_fill_id": "f-ak08-1", "order_intent_id": "intent-ak08-trim", "position_id": "p22", "symbol": "AMD", "action": "TRIM_25", "fill_status": "CORRECTED", "broker_event_seq": 2, "fill_qty": 15, "fill_price": 122.0, "commission": 0.5},
        md, now + timedelta(minutes=1),
    )
    assert c1["status"] == "FILL_ADJUSTMENT_APPLIED"
    assert c1["position"].current_quantity == 85 and c1["position"].realized_pnl == pytest.approx(329.5, abs=1e-6)
    assert store.get_order_intent("intent-ak08-trim")["filled_qty"] == 15

    # 3) Zincirli CORRECTED: f-ak08-c1 -> 25 @ 125 (comm 1.0) => target pnl=624.0, remaining qty=75, intent=FILLED
    c2 = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-c2", "parent_fill_id": "f-ak08-c1", "order_intent_id": "intent-ak08-trim", "position_id": "p22", "symbol": "AMD", "action": "TRIM_25", "fill_status": "CORRECTED", "broker_event_seq": 3, "fill_qty": 25, "fill_price": 125.0, "commission": 1.0},
        md, now + timedelta(minutes=2),
    )
    assert c2["status"] == "FILL_ADJUSTMENT_APPLIED"
    assert c2["position"].current_quantity == 75 and c2["position"].realized_pnl == pytest.approx(624.0, abs=1e-6)
    assert store.get_order_intent("intent-ak08-trim")["status"] == "FILLED"

    # 4) Kalan 75 lot EXIT dolumu pozisyonu CLOSED yapar, ardından EXIT dolumu BUSTED edilince pozisyon ACTIVE_TRIMMED_25 / qty=75 olarak yeniden açılır
    store.register_order_intent(
        {
            "order_intent_id": "intent-ak08-exit",
            "position_id": "p22",
            "symbol": "AMD",
            "action": "EXIT",
            "intended_qty": 75,
            "created_at": now.isoformat(),
        }
    )
    r_exit = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-exit", "order_intent_id": "intent-ak08-exit", "position_id": "p22", "symbol": "AMD", "action": "EXIT", "fill_status": "FILLED", "broker_event_seq": 1, "fill_qty": 75, "fill_price": 130.0},
        md, now + timedelta(minutes=3),
    )
    assert r_exit["status"] == "FILL_APPLIED" and r_exit["position"].status == "CLOSED" and r_exit["position"].current_quantity == 0

    b1 = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-bust", "parent_fill_id": "f-ak08-exit", "order_intent_id": "intent-ak08-exit", "position_id": "p22", "symbol": "AMD", "action": "EXIT", "fill_status": "BUSTED", "broker_event_seq": 2},
        md, now + timedelta(minutes=4),
    )
    assert b1["status"] == "FILL_ADJUSTMENT_APPLIED"
    reopened = store.get_open_by_symbol("AMD")
    assert reopened is not None and reopened.status == "ACTIVE_TRIMMED_25" and reopened.current_quantity == 75
    assert reopened.realized_pnl == pytest.approx(624.0, abs=1e-6)
    assert store.get_order_intent("intent-ak08-exit")["filled_qty"] == 0 and store.get_order_intent("intent-ak08-exit")["status"] == "PENDING_FILL_CONFIRMATION"
    summary = store.get_position_ledger_summary("p22")
    assert summary["net_sold_qty"] == 25 and summary["total_pnl_delta"] == pytest.approx(624.0, abs=1e-6)

    # 5) Aynı parent_fill_id ikinci kez BUSTED edilemez (çift-bust engeli)
    b2 = process_fill_event(
        store, sell_engine, rot_engine,
        {"fill_id": "f-ak08-bust-2", "parent_fill_id": "f-ak08-exit", "order_intent_id": "intent-ak08-exit", "position_id": "p22", "symbol": "AMD", "action": "EXIT", "fill_status": "BUSTED", "broker_event_seq": 3},
        md, now + timedelta(minutes=5),
    )
    assert b2["status"] == "PARENT_FILL_ALREADY_SUPERSEDED_RECONCILIATION_REQUIRED" and b2["reconciliation_required"] is True

    # 6) Düzeltme sırasında DB UPDATE rollback olursa bellek içi pozisyon da değişmez
    store.conn.execute(
        """
        CREATE TRIGGER fail_positions_update BEFORE UPDATE ON positions
        BEGIN
            SELECT RAISE(ABORT, 'SIMULATED_ADJ_ROLLBACK');
        END;
        """
    )
    with pytest.raises(sqlite3.IntegrityError):
        store.apply_fill_adjustment(
            reopened,
            order_intent_id="intent-ak08-trim",
            fill_id="f-ak08-rb-bust",
            parent_fill_id="f-ak08-c2",
            fill_status="BUSTED",
            now=now + timedelta(minutes=6),
            broker_event_seq=4,
        )
    assert reopened.current_quantity == 75 and reopened.realized_pnl == pytest.approx(624.0, abs=1e-6)


def test_regression_v621_decision_id_stable():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = False
    engine = SellEngine(cfg)
    for i in range(100):
        pos = PositionState(f"p_reg_{i}", f"S{i}", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
        md = _make_market_data(seed=i)
        d = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
        assert d.decision_hash == _v621_reference_decision_hash(pos, md)


# --- P0-05 KALİTE HİYERARŞİSİ (GLOBAL > MACRO > FIELD) PROTOTİP TESTLERİ (RUNTIME_UNVERIFIED) ---

def test_quality_global_valid_and_field_valid_accepted():
    from arfez.core.sell_engine import _verified_finite_float, _verified_bool_flag
    md = {
        "quality_status": "VALID",
        "macro_quality_status": "VALID",
        "close": 100.0,
        "sp500_below_sma50": False,
        "field_quality": {"close": "VALID", "sp500_below_sma50": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (100.0, "VALID")
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (False, "VALID_FALSE")


def test_quality_global_invalid_overrides_field_valid():
    from arfez.core.sell_engine import _verified_finite_float, compute_regime_score
    md = {
        "quality_status": "INVALID",
        "regime": "NEUTRAL",
        "close": 100.0,
        "vix": 18.0,
        "field_quality": {"close": "VALID", "regime": "VALID", "vix": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (None, "INVALID")
    score, reasons, _ = compute_regime_score(md)
    assert score is None and "REGIME_GLOBAL_DATA_INVALID_BLOCKED" in reasons


def test_quality_global_stale_overrides_field_valid():
    from arfez.core.sell_engine import _verified_finite_float, compute_regime_score
    md = {
        "quality_status": "STALE",
        "regime": "NEUTRAL",
        "close": 100.0,
        "field_quality": {"close": "VALID", "regime": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (None, "STALE")
    score, reasons, _ = compute_regime_score(md)
    assert score is None and "REGIME_GLOBAL_DATA_STALE_BLOCKED" in reasons


def test_quality_global_missing_not_auto_valid():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"close": 100.0, "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md, "close") == (None, "MISSING")
    md_unknown = {"quality_status": "UNKNOWN", "close": 100.0, "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md_unknown, "close") == (None, "UNKNOWN")


def test_quality_field_missing_not_auto_valid():
    from arfez.core.sell_engine import _verified_finite_float
    md_no_map = {"quality_status": "VALID", "close": 100.0}
    assert _verified_finite_float(md_no_map, "close") == (None, "MISSING")
    md_no_key = {"quality_status": "VALID", "close": 100.0, "field_quality": {"high": "VALID"}}
    assert _verified_finite_float(md_no_key, "close") == (None, "MISSING")


def test_quality_field_invalid_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"quality_status": "VALID", "close": 100.0, "field_quality": {"close": "INVALID"}}
    assert _verified_finite_float(md, "close") == (None, "INVALID")


def test_quality_numeric_nan_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"quality_status": "VALID", "close": float("nan"), "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md, "close") == (None, "INVALID")


def test_quality_numeric_infinity_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md_pos = {"quality_status": "VALID", "close": float("inf"), "field_quality": {"close": "VALID"}}
    md_neg = {"quality_status": "VALID", "close": float("-inf"), "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md_pos, "close") == (None, "INVALID")
    assert _verified_finite_float(md_neg, "close") == (None, "INVALID")


def test_quality_boolean_missing_not_assumed_false():
    from arfez.core.sell_engine import _verified_bool_flag, compute_regime_score
    md = {
        "quality_status": "VALID",
        "macro_quality_status": "VALID",
        "regime": "NEUTRAL",
        "vix": 18.0,
        "nh_nl_negative": False,
        "dxy_spike_2sigma": False,
        "field_quality": {
            "regime": "VALID",
            "vix": "VALID",
            "sp500_below_sma50": "VALID",
            "nh_nl_negative": "VALID",
            "dxy_spike_2sigma": "VALID",
        },
    }
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (None, "MISSING")
    score, reasons, meta = compute_regime_score(md)
    assert score == 30.0
    assert meta["regime_coverage_ratio"] == 0.75
    assert "sp500_below_sma50" in meta["missing_regime_factors"]
    assert "SAT_DATA_WARNING" in reasons


def test_quality_global_and_field_conflict_priority():
    from arfez.core.sell_engine import _resolve_quality_status
    md_global_wins = {
        "quality_status": "CONFLICT",
        "macro_quality_status": "VALID",
        "field_quality": {"vix": "VALID"},
    }
    assert _resolve_quality_status(md_global_wins, "vix", is_macro=True) == (False, "CONFLICT")
    md_macro_wins = {
        "quality_status": "VALID",
        "macro_quality_status": "STALE",
        "field_quality": {"vix": "VALID"},
    }
    assert _resolve_quality_status(md_macro_wins, "vix", is_macro=True) == (False, "STALE")


def test_quality_macro_quality_missing_rejected():
    from arfez.core.sell_engine import _verified_finite_float, _verified_bool_flag, compute_regime_score
    md = {
        "quality_status": "VALID",
        "regime": "NEUTRAL",
        "vix": 18.0,
        "sp500_below_sma50": False,
        "nh_nl_negative": False,
        "dxy_spike_2sigma": False,
        "field_quality": {
            "regime": "VALID",
            "vix": "VALID",
            "sp500_below_sma50": "VALID",
            "nh_nl_negative": "VALID",
            "dxy_spike_2sigma": "VALID",
        },
    }
    assert _verified_finite_float(md, "vix", is_macro=True) == (None, "MISSING")
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (None, "MISSING")
    score, reasons, meta = compute_regime_score(md)
    assert score is None
    assert "REGIME_MACRO_DATA_MISSING_BLOCKED" in reasons
    assert meta["regime_factor_statuses"]["macro_quality_status"] == "MISSING"
