from dataclasses import dataclass, field
from datetime import datetime
import hashlib
from math import floor, isfinite
from typing import Any, Dict, List, Optional, Sequence, Tuple
from arfez.core import _compat as _np

from arfez.core.pit_guard import filter_pit_records
from arfez.core.portfolio_state_store import PositionState, count_business_days_between


@dataclass
class SatDecision:
    symbol: str
    position_id: str
    action: str                  # HOLD | WATCH | TRIM_25 | TRIM_50 | TRIM_75 | EXIT
    sell_fraction: float
    sell_quantity: int
    exit_risk_score: float
    subscores: Dict[str, Optional[float]]
    active_weights: Dict[str, float]
    new_stop: float
    profit_floor: float
    chandelier_stop: float
    effective_m: float
    reason_codes: List[str]
    # REV-A zorunlu alanlar (Bölüm 80A.1 & EK-G.5)
    recommended_order_type: str = "MKT"
    asymmetric_tpsl_active: bool = False
    risk_pct_applied: float = 0.01
    single_trade_risk_pct_preserved: bool = True
    stop_buffer_applied: float = 0.0
    tp_front_run_offset: float = 0.0
    effective_rr_net: Optional[float] = None
    liquidity_confidence_level: str = "UNKNOWN"
    decision_hash: str = ""
    confidence_score: Optional[float] = None
    # 77A & AK-05 kanonik alanlar (EK-O.1.4: 31 kök alan [Seçenek A] veya 33 kök alan [Seçenek B — ODR-06])
    decision_id: str = ""
    timestamp_utc: Optional[datetime] = None
    market_regime: str = "NEUTRAL"
    r_gain: float = 0.0
    invalidation_conditions: str = ""
    next_evaluation_trigger: str = ""
    cooldown_state: Dict[str, Any] = field(default_factory=dict)
    capital_rotation_candidate: Dict[str, Any] = field(default_factory=dict)
    active_score_band: Optional[str] = None
    last_exit_risk_score: Optional[float] = None
    # Karar-dışı geçiş yardımcı alanları (apply_decision_state_transition / run_sat_step)
    next_status: Optional[str] = None
    intraday_breach_count: int = 0
    intraday_breach_timestamps: List[str] = field(default_factory=list)
    front_run_tp_triggered: bool = False
    new_highest_high: Optional[float] = None


def compute_chandelier_long(highs: Sequence[float], atr14: float, m_mult: float, lookback: int = 22) -> float:
    if len(highs) == 0 or atr14 <= 0:
        return 0.0
    return float(max(highs[-lookback:]) - m_mult * atr14)


def compute_profit_floor(entry_price: float, highest_high: float, r_unit: float, alpha: float) -> float:
    """R-bazlı tek kanonik Profit Floor (Bölüm 76.11.3 & 79A.2)."""
    if entry_price <= 0 or r_unit <= 0:
        return 0.0
    r_gain = (highest_high - entry_price) / r_unit
    if r_gain < 1.0:
        return 0.0
    if r_gain < 2.0:
        return float(entry_price * 1.02)
    return float(entry_price + alpha * max(0.0, highest_high - entry_price))


def compute_wick_penetration_60d(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
) -> Optional[float]:
    """Long için alt fitil penetrasyonu (min(Open, Close) - Low) / Close P75 oranı (PIT filtreli)."""
    pit = filter_pit_records(records, decision_time, ts_key=ts_key)
    if not pit:
        return None
    wicks: List[float] = []
    for r in pit[-60:]:
        o = r.get("open")
        c = r.get("close")
        l = r.get("low")
        if o is None or c is None or l is None or float(c) <= 0:
            continue
        wick = (min(float(o), float(c)) - float(l)) / float(c)
        wicks.append(max(0.0, wick))
    if not wicks:
        return None
    return float(_np.percentile(wicks, 75))


def compute_spread_avg(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
    spread_proxy_factor: float = 0.10,
    allow_range_proxy: bool = False,
    min_samples: int = 1,
) -> Optional[float]:
    """20 bar PIT spread hesabı: strict=True PIT filtresi uygular; eksik available_at veya yetersiz örneklemde fail-closed None döner ve NBBO/OHLC ayırır (P0-03 / P1-01 / Bölüm 89.6)."""
    if not records:
        return None
    try:
        pit = filter_pit_records(records, decision_time, ts_key=ts_key, strict=True)
    except ValueError:
        return None  # Eksik/bozuk available_at -> fail-closed (sessiz atlama yasak)
    if len(pit) < max(1, min_samples):
        return None
    window = pit[-20:]
    nbbo_vals = [max(0.0, float(r["spread_l1_pct"])) for r in window if r.get("spread_l1_pct") is not None]
    if len(nbbo_vals) == len(window) and len(nbbo_vals) >= max(1, min_samples):
        return float(_np.mean(nbbo_vals))
    if not allow_range_proxy or nbbo_vals:
        # Karışık aile (kısmi NBBO + kısmi OHLC) veya ODR-16 proxy kilidi açıkken tek ortalamada birleştirme yasak
        return None
    proxy_vals: List[float] = []
    for r in window:
        h, l, c = r.get("high"), r.get("low"), r.get("close")
        if h is not None and l is not None and c is not None and float(c) > 0:
            proxy_vals.append(max(0.0, ((float(h) - float(l)) / float(c)) * spread_proxy_factor))
    if len(proxy_vals) != len(window) or len(proxy_vals) < max(1, min_samples):
        return None
    return float(_np.mean(proxy_vals))


def compute_stop_buffer(
    atr14: float,
    wick_p60d_pct: Optional[float],
    spread_avg_pct: Optional[float],
    k_atr: float,
    k_wick: float,
    k_spread: float,
    data_mode: str,
    entry_price: float = 100.0,
    higher_low: Optional[float] = None,
) -> float:
    """Tüm bileşenleri USD/pay birimine çevirerek Stop_buffer hesaplar (BULGU-002)."""
    atr_buf = max(0.0, k_atr * atr14)
    if data_mode == "EOD_NO_INTRADAY" or (wick_p60d_pct is None and spread_avg_pct is None):
        return float(atr_buf)
    ref_low = float(higher_low) if higher_low is not None and higher_low > 0 else float(entry_price)
    wick_usd = max(0.0, (wick_p60d_pct or 0.0) * ref_low)
    spread_usd = max(0.0, (spread_avg_pct or 0.0) * entry_price)
    return float(max(atr_buf, k_wick * wick_usd, k_spread * spread_usd))


def compute_stop_struct_long(higher_low: float, stop_buffer_usd: float) -> float:
    return float(higher_low - stop_buffer_usd)


def compute_stop_struct_short(lower_high: float, stop_buffer_usd: float) -> float:
    return float(lower_high + stop_buffer_usd)


def validate_structural_stop_long(
    entry: float,
    stop_atr_long: float,
    stop_struct_long: float,
    break_mult: float = 1.5,
) -> Tuple[bool, Optional[str]]:
    """Stop_struct kontrolü mutlaka mesafe (Entry - Stop) üzerinden yapılır (BULGU-003)."""
    if stop_struct_long >= entry:
        return False, "INVALID_STRUCTURAL_STOP_ABOVE_ENTRY"
    d_atr = max(1e-9, entry - stop_atr_long)
    d_struct = entry - stop_struct_long
    if d_struct > break_mult * d_atr:
        return False, "STOP_STRUCTURAL_BREAK"
    return True, None


def compute_tp_offset(
    spread_avg_pct: Optional[float],
    atr14: float,
    adx14: Optional[float],
    c_spread: float,
    c_atr: float,
    entry_price: float = 100.0,
) -> Optional[float]:
    if adx14 is None or not isfinite(float(adx14)):
        return None
    trend_norm = float(_np.clip((float(adx14) - 20.0) / 30.0, 0.0, 1.0))
    spread_usd = max(0.0, (spread_avg_pct or 0.0) * entry_price)
    atr_part = max(0.0, c_atr * atr14 * (1.0 - trend_norm))
    return float(max(c_spread * spread_usd, atr_part))


def compute_target_effective(target_raw: float, tp_offset_usd: float) -> float:
    return float(target_raw - tp_offset_usd)


def compute_effective_rr_net(
    target_effective: float,
    entry: float,
    tp_offset: float,
    stop_active: float,
    f_front: float = 1.0,
    c_round_trip: float = 0.0,
    target_raw: Optional[float] = None,
) -> float:
    """Ağırlıklı hedef ve maliyet sonrası net R/R hesabı (BULGU-004)."""
    raw_t = (target_effective + tp_offset) if target_raw is None else target_raw
    target_blended = f_front * target_effective + (1.0 - f_front) * raw_t
    denom = (entry - stop_active) + c_round_trip
    if denom <= 1e-9:
        return 0.0
    return float((target_blended - entry - c_round_trip) / denom)


def check_front_run_tp(
    pos: PositionState,
    high_t: float,
    target_effective: float,
    spread_avg_pct: float,
    median_spread_20d_pct: float,
    adv_20: float,
    spread_mult: float = 2.0,
    min_adv: float = 20_000_000.0,
) -> Tuple[Optional[str], float, Optional[str]]:
    if pos.front_run_tp_executed or high_t <= target_effective:
        return None, 0.0, None
    if spread_avg_pct > spread_mult * median_spread_20d_pct or adv_20 < min_adv:
        return "TRIM_50", 0.50, "FRONT_RUN_TP_TRIM_50_LOW_LIQ"
    return "TRIM_25", 0.25, "FRONT_RUN_TP_TRIM_25"


def check_intraday_collar(
    mtm_t: float,
    entry_weighted: float,
    breach_timestamps: List[str],
    now: datetime,
    threshold_pct: float = -0.035,
    max_breaches: int = 2,
    lookback_biz_days: int = 5,
    prior_count_fallback: int = 0,
    bar_id: Optional[str] = None,
) -> Tuple[bool, int, List[str], bool]:
    """5 iş günü kayan pencere ile gün/bar idempotent gün içi felaket kesicisi (V8-13)."""
    kept: List[str] = []
    seen_keys = set()
    for ts_str in breach_timestamps:
        raw_ts = ts_str.split("|", 1)[0]
        try:
            dt = datetime.fromisoformat(raw_ts)
        except ValueError:
            continue
        if count_business_days_between(dt, now) <= lookback_biz_days:
            kept.append(ts_str)
            seen_keys.add(ts_str.split("|", 1)[1] if "|" in ts_str else dt.date().isoformat())

    effective_prior = len(kept) if kept else prior_count_fallback
    if entry_weighted <= 0:
        return False, effective_prior, kept, False

    mtm_ret = (mtm_t - entry_weighted) / entry_weighted
    breached = mtm_ret <= threshold_pct
    cur_key = bar_id if bar_id else now.date().isoformat()
    if breached:
        if cur_key not in seen_keys:
            kept.append(f"{now.isoformat()}|{cur_key}" if bar_id else now.isoformat())
            count = max(len(kept), effective_prior + 1)
        else:
            count = max(len(kept), effective_prior)
    else:
        count = effective_prior
    return breached, count, kept, (count >= max_breaches)


_KNOWN_QUALITY_STATES = {"VALID", "DELAYED", "STALE", "MISSING", "CONFLICT", "INVALID", "UNKNOWN"}


def _normalize_quality_label(raw: Any) -> str:
    """Kalite etiketini kanonik duruma çevirir; None -> MISSING, tanımsız/tip dışı -> INVALID."""
    if raw is None:
        return "MISSING"
    if not isinstance(raw, str):
        return "INVALID"
    s = raw.strip()
    return s if s in _KNOWN_QUALITY_STATES else "INVALID"


def _resolve_quality_status(md: Dict, key: str, is_macro: bool = False) -> Tuple[bool, str]:
    """Ortak kalite hiyerarşisi kapısı (`GLOBAL > MACRO > FIELD`).

    - Global `quality_status` eksik (`MISSING`) veya `"VALID"` değilse (`INVALID`, `STALE`, `DELAYED`,
      `CONFLICT`, `UNKNOWN`), alan bazında `field_quality[key] == "VALID"` olsa dahi reddedilir.
    - `is_macro=True` iken `macro_quality_status` ZORUNLUDUR: eksik/None ise `MISSING`, `"VALID"` değilse
      kendi durumuyla reddedilir (global + alan kalitesi `VALID` olsa dahi kabul edilmez).
    - `field_quality` sözlüğü veya `field_quality[key]` eksikse otomatik `VALID` sayılmaz (`MISSING`).
    """
    if "quality_status" not in md or md.get("quality_status") is None:
        return False, "MISSING"
    global_q = _normalize_quality_label(md.get("quality_status"))
    if global_q != "VALID":
        return False, global_q

    if is_macro:
        if "macro_quality_status" not in md or md.get("macro_quality_status") is None:
            return False, "MISSING"
        macro_q = _normalize_quality_label(md.get("macro_quality_status"))
        if macro_q != "VALID":
            return False, macro_q

    if "field_quality" not in md or md.get("field_quality") is None:
        return False, "MISSING"
    fq_map = md.get("field_quality")
    if not isinstance(fq_map, dict):
        return False, "INVALID"
    if key not in fq_map or fq_map.get(key) is None:
        return False, "MISSING"
    field_q = _normalize_quality_label(fq_map.get(key))
    if field_q != "VALID":
        return False, field_q

    return True, "VALID"


def _verified_finite_float(md: Dict, key: str, is_macro: bool = False) -> Tuple[Optional[float], str]:
    """Sayısal alanı ortak kalite kapısı + sonluluk kontrolüyle okur; eksik/bozuksa sessiz fallback üretmez."""
    q_ok, q_st = _resolve_quality_status(md, key, is_macro=is_macro)
    if not q_ok:
        return None, q_st
    raw = md.get(key)
    if raw is None:
        return None, "MISSING"
    if isinstance(raw, bool):
        return None, "INVALID"
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return None, "INVALID"
    if not isfinite(val):
        return None, "INVALID"
    return val, "VALID"


def _verified_bool_flag(md: Dict, key: str, is_macro: bool = False) -> Tuple[Optional[bool], str]:
    """Boolean piyasa faktörünü ortak kalite kapısıyla doğrular; eksik/geçersiz/kalitesiz veriyi asla False saymaz."""
    q_ok, q_st = _resolve_quality_status(md, key, is_macro=is_macro)
    if not q_ok:
        return None, q_st
    if key not in md or md[key] is None:
        return None, "MISSING"
    raw = md[key]
    if not isinstance(raw, bool):
        return None, "INVALID"
    return raw, ("VALID_TRUE" if raw else "VALID_FALSE")


def compute_trend_score(md: Dict) -> Tuple[Optional[float], List[str], Dict]:
    """Bölüm 78A.2 fail-closed deterministik S_Trend hesabı (P0-05: güncel değer asla prev yerine konmaz)."""
    reasons: List[str] = []
    if md.get("s_trend") is not None:
        s_pre, s_pre_st = _verified_finite_float(md, "s_trend")
        if s_pre is None:
            return None, [f"TREND_PRECOMPUTED_{s_pre_st}", "SAT_DATA_WARNING"], {
                "trend_coverage_ratio": 0.0,
                "missing_trend_factors": ["s_trend"],
            }
        return s_pre, reasons, {"trend_coverage_ratio": 1.0, "missing_trend_factors": []}

    c_val, c_st = _verified_finite_float(md, "close")
    ema20_val, ema20_st = _verified_finite_float(md, "ema20")
    sma50_val, sma50_st = _verified_finite_float(md, "sma50")
    sma200_val, sma200_st = _verified_finite_float(md, "sma200")
    missing_factors: List[str] = []
    if any(st != "VALID" for st in (c_st, ema20_st, sma50_st, sma200_st)):
        s_ma: Optional[float] = None
        missing_factors.append("S_Trend_MA")
    else:
        c, ema20, sma50, sma200 = float(c_val), float(ema20_val), float(sma50_val), float(sma200_val)
        if c < sma50 < sma200:
            s_ma = 100.0
        elif c < sma50:
            s_ma = 75.0
        elif ema20 < sma50 or c < ema20:
            s_ma = 50.0
        else:
            s_ma = 0.0

    adx, _adx_st = _verified_finite_float(md, "adx14")
    plus_di, _pdi_st = _verified_finite_float(md, "plus_di")
    minus_di, _mdi_st = _verified_finite_float(md, "minus_di")
    adx_prev, adx_prev_st = _verified_finite_float(md, "adx14_prev")
    plus_di_prev, pdi_prev_st = _verified_finite_float(md, "plus_di_prev")

    s_adx: Optional[float] = None
    if adx is None or plus_di is None or minus_di is None:
        s_adx = None
        missing_factors.append("S_Trend_ADX")
        reasons.extend(["TREND_ADX_CORE_MISSING_REWEIGHTED", "SAT_DATA_WARNING"])
    elif adx < 20.0 and minus_di > plus_di:
        # Önceki dönem verisine bağlı olmayan doğrudan zayıf trend + negatif yön koşulu
        s_adx = 100.0
        if adx_prev is None or plus_di_prev is None:
            reasons.append("TREND_ADX_PREV_MISSING_WEAK_TREND_APPLIED")
    elif adx_prev is None or plus_di_prev is None:
        # P0-05: Önceki dönem değerleri yokken güncel değer ikame edilmez; karşılaştırma çalıştırılmaz
        s_adx = None
        if adx_prev is None:
            missing_factors.append(f"adx14_prev:{adx_prev_st}")
            reasons.append("TREND_ADX14_PREV_MISSING_COMPARISON_SKIPPED")
        if plus_di_prev is None:
            missing_factors.append(f"plus_di_prev:{pdi_prev_st}")
            reasons.append("TREND_PLUS_DI_PREV_MISSING_COMPARISON_SKIPPED")
        reasons.append("SAT_DATA_WARNING")
    else:
        if minus_di > plus_di and plus_di < plus_di_prev:
            s_adx = 75.0
        elif adx >= 40.0 and adx < adx_prev:
            s_adx = 50.0
        else:
            s_adx = 0.0

    beta_rs, _brs_st = _verified_finite_float(md, "beta_rs")
    rs_curr, _rsc_st = _verified_finite_float(md, "rs_curr")
    rs_sma50, _rss_st = _verified_finite_float(md, "rs_sma50")
    if beta_rs is None or rs_curr is None or rs_sma50 is None:
        s_rs: Optional[float] = None
        missing_factors.append("S_Trend_RS")
    else:
        if beta_rs < -0.0005 and rs_curr < rs_sma50:
            s_rs = 100.0
        elif abs(beta_rs) <= 0.0005:
            s_rs = 50.0
        else:
            s_rs = 0.0

    parts = [(0.40, s_ma), (0.30, s_adx), (0.30, s_rs)]
    avail_w = sum(w for w, v in parts if v is not None)
    meta = {
        "trend_coverage_ratio": round(avail_w, 4),
        "missing_trend_factors": missing_factors,
    }
    if avail_w <= 0:
        reasons.append("TREND_ALL_SUBCOMPONENTS_MISSING")
        return None, reasons, meta
    if avail_w < 1.0:
        reasons.append(f"TREND_PARTIAL_COVERAGE_{round(avail_w * 100)}PCT")
    score = round(sum(w * v for w, v in parts if v is not None) / avail_w, 2)
    return score, reasons, meta


def compute_momentum_score(md: Dict) -> Optional[float]:
    """Bölüm 78A.3 fail-closed deterministik S_Momentum hesabı (P0-05: ortak kalite kapılı)."""
    if md.get("s_momentum") is not None:
        s_pre, _ = _verified_finite_float(md, "s_momentum")
        return s_pre

    rsi_div, _ = _verified_bool_flag(md, "rsi_neg_div_14")
    macd_div, _ = _verified_bool_flag(md, "macd_neg_div_14")
    obv_div, _ = _verified_bool_flag(md, "obv_neg_div_14")
    s_div: Optional[float] = None
    if rsi_div is not None and macd_div is not None and obv_div is not None:
        if rsi_div and macd_div and obv_div:
            s_div = 100.0
        elif rsi_div and macd_div:
            s_div = 75.0
        elif rsi_div:
            s_div = 50.0
        else:
            s_div = 0.0

    s_par: Optional[float] = None
    c_val, _ = _verified_finite_float(md, "close")
    h_val, _ = _verified_finite_float(md, "high")
    l_val, _ = _verified_finite_float(md, "low")
    ema50_val, _ = _verified_finite_float(md, "ema50")
    atr_val, _ = _verified_finite_float(md, "atr14")
    r15_val, _ = _verified_finite_float(md, "r_15d")
    if (
        c_val is not None and h_val is not None and l_val is not None
        and ema50_val is not None and atr_val is not None and r15_val is not None
        and atr_val > 0
    ):
        d_atr = (c_val - ema50_val) / atr_val
        rng_atr = (h_val - l_val) / atr_val
        if d_atr > 4.5 and r15_val > 0.25 and rng_atr > 2.0:
            s_par = 100.0
        elif d_atr > 4.0 and r15_val > 0.25:
            s_par = 75.0
        elif d_atr > 3.0:
            s_par = 50.0
        else:
            s_par = 0.0

    parts = [(0.50, s_div), (0.50, s_par)]
    avail_w = sum(w for w, v in parts if v is not None)
    if avail_w <= 0:
        return None
    return round(sum(w * v for w, v in parts if v is not None) / avail_w, 2)


def compute_regime_score(md: Dict) -> Tuple[Optional[float], List[str], Dict]:
    """Bölüm 78A.6 fail-closed S_Regime hesabı (P0-05: GLOBAL > MACRO > FIELD ortak kalite kapısı)."""
    reasons: List[str] = []
    if md.get("s_regime") is not None:
        s_pre, s_pre_st = _verified_finite_float(md, "s_regime", is_macro=True)
        if s_pre is None:
            return None, [f"REGIME_PRECOMPUTED_{s_pre_st}_BLOCKED", "SAT_DATA_WARNING"], {
                "regime_coverage_ratio": 0.0,
                "missing_regime_factors": ["s_regime"],
                "regime_factor_statuses": {"s_regime": s_pre_st},
            }
        return float(_np.clip(s_pre, 0.0, 100.0)), reasons, {
            "regime_coverage_ratio": 1.0,
            "missing_regime_factors": [],
            "regime_factor_statuses": {"precomputed": "VALID"},
        }

    global_q = _normalize_quality_label(md.get("quality_status")) if "quality_status" in md else "MISSING"
    if global_q != "VALID":
        return None, [f"REGIME_GLOBAL_DATA_{global_q}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime", "vix", "sp500_below_sma50", "nh_nl_negative", "dxy_spike_2sigma"],
            "regime_factor_statuses": {"quality_status": global_q},
        }

    macro_q = (
        _normalize_quality_label(md.get("macro_quality_status"))
        if "macro_quality_status" in md and md.get("macro_quality_status") is not None
        else "MISSING"
    )
    if macro_q != "VALID":
        return None, [f"REGIME_MACRO_DATA_{macro_q}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime", "vix", "sp500_below_sma50", "nh_nl_negative", "dxy_spike_2sigma"],
            "regime_factor_statuses": {"macro_quality_status": macro_q},
        }

    base_map = {
        "RISK_ON": 10.0,
        "NEUTRAL": 30.0,
        "HIGH_VOLATILITY": 50.0,
        "TRANSITION": 70.0,
        "RISK_OFF": 90.0,
        "CRISIS_STRESS": 100.0,
    }
    regime_q_ok, regime_q_st = _resolve_quality_status(md, "regime", is_macro=True)
    regime_raw = md.get("regime")
    if not regime_q_ok or regime_raw not in base_map:
        st_out = regime_q_st if not regime_q_ok else ("MISSING" if regime_raw is None else "INVALID")
        return None, ["REGIME_MISSING_OR_INVALID", f"REGIME_STATUS_{st_out}", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime"],
            "regime_factor_statuses": {"regime": st_out},
        }

    score = base_map[regime_raw]
    factor_statuses: Dict[str, str] = {}
    missing_factors: List[str] = []
    valid_mods = 0

    vix_val, vix_st = _verified_finite_float(md, "vix", is_macro=True)
    if vix_val is not None and vix_val <= 0:
        vix_val = None
        vix_st = "INVALID"
    if vix_st in {"CONFLICT", "INVALID"}:
        return None, [f"REGIME_VIX_{vix_st}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["vix"],
            "regime_factor_statuses": {"vix": vix_st},
        }
    if vix_val is not None:
        valid_mods += 1
        factor_statuses["vix"] = "VALID"
        if vix_val > 25.0:
            score += 10.0
    else:
        factor_statuses["vix"] = vix_st
        missing_factors.append("vix")
        reasons.append(f"REGIME_FACTOR_{vix_st}_VIX")

    bool_modifiers = [
        ("sp500_below_sma50", 5.0),
        ("nh_nl_negative", 5.0),
        ("dxy_spike_2sigma", 10.0),
    ]
    for key, bonus in bool_modifiers:
        val, st = _verified_bool_flag(md, key, is_macro=True)
        if st in {"CONFLICT", "INVALID"}:
            return None, [f"REGIME_{key.upper()}_{st}_BLOCKED", "SAT_DATA_WARNING"], {
                "regime_coverage_ratio": round(valid_mods / 4.0, 4),
                "missing_regime_factors": missing_factors + [key],
                "regime_factor_statuses": {**factor_statuses, key: st},
            }
        factor_statuses[key] = st
        if val is not None:
            valid_mods += 1
            if val is True:
                score += bonus
        else:
            missing_factors.append(key)
            reasons.append(f"REGIME_FACTOR_{st}_{key.upper()}")

    coverage = round(valid_mods / 4.0, 4)
    if missing_factors:
        reasons.append(f"REGIME_PARTIAL_MODIFIERS_COVERAGE_{valid_mods}OF4")
        reasons.append("SAT_DATA_WARNING")
    meta = {
        "regime_coverage_ratio": coverage,
        "missing_regime_factors": missing_factors,
        "regime_factor_statuses": factor_statuses,
    }
    return float(_np.clip(score, 0.0, 100.0)), reasons, meta


def compute_volume_inst_score(
    closes: Sequence[float],
    highs: Sequence[float],
    lows: Sequence[float],
    volumes: Sequence[float],
    ema50: Optional[float],
    atr14: Optional[float],
    v_cfg: Dict,
    crowding_score: Optional[float] = None,
) -> Tuple[Optional[float], List[str]]:
    """Bölüm 78A.4 fail-closed S_Volume/Inst (P0-05: yetersiz veride 0.0 değil None -> reweight)."""
    reasons: List[str] = []
    w_days = int(v_cfg["DIST_WINDOW_DAYS"])
    if (
        len(closes) < max(w_days + 1, 20)
        or len(highs) < 1
        or len(lows) < 1
        or len(volumes) < max(w_days + 1, 20)
        or ema50 is None
        or atr14 is None
        or float(atr14) <= 0
        or not isfinite(float(ema50))
        or not isfinite(float(atr14))
    ):
        return None, ["VOL_INSUFFICIENT_HISTORY_REWEIGHTED"]

    dist_days = _np.count_distribution_days(closes[-(w_days + 1):], volumes[-(w_days + 1):], float(v_cfg["DIST_DROP_PCT"]))

    s_dist = float(_np.clip((dist_days / float(v_cfg["DIST_NORM_DENOM"])) * 100.0, 0.0, 100.0))
    if dist_days >= int(v_cfg["DIST_EXIT_COUNT"]):
        reasons.append(f"DIST_DAYS_CRITICAL_{dist_days}")
    elif dist_days >= int(v_cfg["DIST_TRIM50_COUNT"]):
        reasons.append(f"DIST_DAYS_HIGH_{dist_days}")

    c_last, h_last, l_last, v_last = float(closes[-1]), float(highs[-1]), float(lows[-1]), float(volumes[-1])
    vol_sma20 = float(_np.mean(volumes[-20:]))

    ext_atr = (c_last - ema50) / atr14
    rng_atr = (h_last - l_last) / atr14
    vol_ratio = v_last / max(vol_sma20, 1e-9)

    if (
        ext_atr >= float(v_cfg["CLIMAX_EXT_ATR_MIN"])
        and rng_atr >= float(v_cfg["CLIMAX_RANGE_ATR_MIN"])
        and vol_ratio >= float(v_cfg["CLIMAX_VOL_MULT_MIN"])
    ):
        s_climax = 100.0
        reasons.append("CLIMAX_TOP_DETECTED")
    elif ext_atr >= 2.5:
        s_climax = float(_np.clip(((ext_atr - 2.5) / 2.0) * 60.0, 0.0, 60.0))
    else:
        s_climax = 0.0

    score = 0.55 * s_dist + 0.45 * s_climax
    if crowding_score is not None:
        # OWNER_DECISION_REQUIRED (AK-03 / V8-15): 10.0 katsayısı EK-F'te kanonik değildir; v6.2.1 uyum testinde (asym=False) 20.31 != 19.52 sapması üretir
        # Crowding_Score yalnızca alt skora sınırlı katkı verir; tek başına EXIT üretemez
        score = min(100.0, score + float(_np.clip(crowding_score, 0.0, 1.0)) * 10.0)
    return round(float(_np.clip(score, 0.0, 100.0)), 2), reasons


def compute_valuation_score(
    fund_data: Optional[Dict],
    val_cfg: Dict,
) -> Tuple[Optional[float], float, bool, List[str]]:
    if not fund_data:
        return None, 1.0, False, ["VAL_DATA_MISSING_REWEIGHTED"]

    min_pts = int(val_cfg["MIN_HISTORY_POINTS"])
    z_list: List[float] = []
    reasons: List[str] = []

    for curr_k, hist_k in [("pe_current", "pe_5y"), ("ev_ebitda_current", "ev_ebitda_5y")]:
        curr = fund_data.get(curr_k)
        hist = fund_data.get(hist_k)
        if curr is not None and float(curr) > 0 and hist is not None:
            valid_hist = [float(x) for x in hist if x is not None and float(x) > 0]
            if len(valid_hist) >= min_pts:
                med = _np.median(valid_hist)
                scale = _np.mad_centered_scale(valid_hist)
                if scale > 1e-9:
                    z_list.append((float(curr) - med) / scale)

    if not z_list:
        evs_curr = fund_data.get("ev_sales_current")
        evs_hist = fund_data.get("ev_sales_5y")
        if evs_curr is not None and float(evs_curr) > 0 and evs_hist is not None:
            valid_hist = [float(x) for x in evs_hist if x is not None and float(x) > 0]
            if len(valid_hist) >= min_pts:
                med = _np.median(valid_hist)
                scale = _np.mad_centered_scale(valid_hist)
                if scale > 1e-9:
                    z_list.append((float(evs_curr) - med) / scale)
                    reasons.append("VAL_EV_SALES_FALLBACK")

    if not z_list:
        return None, 1.0, False, ["VAL_NO_VALID_MULTIPLES_REWEIGHTED"]

    val_z = float(_np.mean(z_list))
    s_val_z = float(_np.clip((val_z / 3.0) * 100.0, 0.0, 100.0))

    growth_loss = False
    q_growth = fund_data.get("quarterly_growth_rates")
    if q_growth is not None and len(q_growth) >= 3:
        g2, g1, g0 = float(q_growth[-3]), float(q_growth[-2]), float(q_growth[-1])
        if g0 < g1 < g2:
            growth_loss = True
            reasons.append("GROWTH_DECELERATION_2Q")

    eps_rev = fund_data.get("eps_revision_30d")
    if eps_rev is not None and float(eps_rev) < 0:
        growth_loss = True
        reasons.append("EPS_REVISION_NEGATIVE")

    s_val = float(_np.clip(0.65 * s_val_z + (35.0 if growth_loss else 0.0), 0.0, 100.0))
    overvalued_decel = (val_z > float(val_cfg["VAL_Z_HIGH_THRESHOLD"])) and growth_loss
    tighten = float(val_cfg["STOP_TIGHTEN_FACTOR"]) if overvalued_decel else 1.0
    if overvalued_decel:
        reasons.append("VAL_OVERVALUED_DECEL_STOP_TIGHTENED")

    return round(s_val, 2), tighten, overvalued_decel, reasons


def normalize_weights(base_weights: Dict[str, float], active_scores: Dict[str, Optional[float]]) -> Dict[str, float]:
    """Eksik veya devre dışı alt motorların ağırlığını aktif motorlara orantılı dağıtır (toplam = 1.0)."""
    avail = {k: float(base_weights[k]) for k, v in active_scores.items() if v is not None and k in base_weights}
    total = sum(avail.values())
    if total <= 0:
        return {k: 0.0 for k in base_weights}
    return {k: round(avail[k] / total, 6) if k in avail else 0.0 for k in base_weights}


class SellEngine:
    def __init__(self, cfg: Dict):
        self.cfg = cfg
        self.flags = cfg["feature_flags"]
        self.sat = cfg["sat"]

    def evaluate(
        self,
        pos: PositionState,
        md: Dict,
        kill_switch_state: str,
        now: datetime,
    ) -> SatDecision:
        reasons: List[str] = []
        cal_mode = self.cfg.get("calibration_mode", "CALIBRATED")
        risk_pct = 0.005 if cal_mode == "COLD_START" else 0.01

        # 0. Data Sanity Guard + PIT + Hiyerarşik Kalite Kontrolü (Bölüm 76.9, 80A.4 & 77A Adım 3 — V8-14)
        global_q = _normalize_quality_label(md.get("quality_status")) if "quality_status" in md else "MISSING"
        close_t, close_st = _verified_finite_float(md, "close")
        high_t, high_st = _verified_finite_float(md, "high")
        atr14, atr_st = _verified_finite_float(md, "atr14")
        regime_raw = md.get("regime")
        avail_raw = md.get("available_at")
        pit_missing = avail_raw is None
        pit_future = False
        if not pit_missing:
            try:
                avail_dt = datetime.fromisoformat(avail_raw) if isinstance(avail_raw, str) else avail_raw
                pit_future = avail_dt > now
            except (TypeError, ValueError):
                pit_future = True
        unknown_regime = regime_raw not in self.sat["regime_params"]
        if (
            global_q != "VALID"
            or close_t is None
            or high_t is None
            or atr14 is None
            or pit_missing
            or pit_future
            or unknown_regime
            or close_t <= 0
            or atr14 <= 0
        ):
            guard_reasons = ["DATA_SANITY_GUARD_ACTIVATED", "SAT_DATA_WARNING"]
            if pit_missing:
                guard_reasons.append("PIT_AVAILABLE_AT_MISSING")
            if pit_future:
                guard_reasons.append("PIT_VIOLATION_FUTURE_DATA")
            if global_q != "VALID":
                guard_reasons.append(f"GLOBAL_QUALITY_{global_q}")
            else:
                for fld, st in (("CLOSE", close_st), ("HIGH", high_st), ("ATR14", atr_st)):
                    if st != "VALID":
                        guard_reasons.append(f"FIELD_{fld}_{st}")
            if unknown_regime:
                guard_reasons.append("UNKNOWN_REGIME_DATA_MISSING")
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="HOLD",
                sell_fraction=0.0,
                sell_quantity=0,
                exit_risk_score=0.0,
                subscores={},
                active_weights={},
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=guard_reasons,
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level="UNKNOWN",
            )
        regime = md["regime"]
        base_hash = hashlib.sha256(f"{pos.position_id}|{close_t}|{atr14}|{regime}".encode()).hexdigest()[:16]

        # 1. Kill Switch LATCHED her şeyden üstündür
        if kill_switch_state == "LATCHED":
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="EXIT",
                sell_fraction=1.0,
                sell_quantity=pos.current_quantity,
                exit_risk_score=100.0,
                subscores={},
                active_weights={},
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=["KILL_SWITCH_LATCHED_FORCED_EXIT"],
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level=pos.liquidity_confidence_level,
                decision_hash=base_hash,
            )

        # 1.5 Zorunlu Kesiciler: Temel Tez Çöküşü & Earnings Gap (BULGU-011)
        if not md.get("is_core_position", False) and md.get("earnings_gap_pct") is not None:
            gap_pct = float(md["earnings_gap_pct"])
            if gap_pct <= -0.10:
                return SatDecision(
                    symbol=pos.symbol, position_id=pos.position_id, action="EXIT",
                    sell_fraction=1.0, sell_quantity=pos.current_quantity, exit_risk_score=100.0,
                    subscores={}, active_weights={}, new_stop=pos.current_stop,
                    profit_floor=pos.profit_floor, chandelier_stop=pos.current_stop, effective_m=0.0,
                    reason_codes=["EARNINGS_GAP_REDUCE_10_EXIT"], recommended_order_type="MKT",
                    risk_pct_applied=risk_pct, decision_hash=base_hash,
                )

        if md.get("roic_curr") is not None and md.get("roic_prev_4q") is not None:
            roic_drop = float(md["roic_curr"]) < float(md["roic_prev_4q"])
            margin_drop = bool(md.get("margin_contracting", False))
            ma_break = bool(md.get("high_vol_ma_break", False))
            if roic_drop and margin_drop and ma_break:
                return SatDecision(
                    symbol=pos.symbol, position_id=pos.position_id, action="EXIT",
                    sell_fraction=1.0, sell_quantity=pos.current_quantity, exit_risk_score=100.0,
                    subscores={}, active_weights={}, new_stop=pos.current_stop,
                    profit_floor=pos.profit_floor, chandelier_stop=pos.current_stop, effective_m=0.0,
                    reason_codes=["FUNDAMENTAL_THESIS_COLLAPSE"], recommended_order_type="MKT",
                    risk_pct_applied=risk_pct, decision_hash=base_hash,
                )

        # Üçlü Asimetrik TP/SL Kilit Kontrolü (Bölüm 76.11.0 & 75.5)
        core_only = bool(self.flags.get("PHASE_1_CORE_ONLY", True))
        flag_asym = bool(self.flags.get("ENABLE_ASYMMETRIC_TPSL", False))
        if flag_asym and cal_mode == "COLD_START":
            reasons.append("COLD_START_LOCK")
        asym_active = flag_asym and (cal_mode == "CALIBRATED") and (not core_only)

        ks_override = self.sat.get("kill_switch_regime_override", {})
        eff_regime = ks_override.get(kill_switch_state, regime)
        if eff_regime != regime:
            reasons.append(f"KS_REGIME_OVERRIDE_{eff_regime}")
        reg_cfg = self.sat["regime_params"][eff_regime]
        base_m = float(reg_cfg["atr_mult_M"])
        alpha = float(reg_cfg["alpha"])

        # 2. Alt motor skorları & dinamik ağırlıklandırma
        s_vol: Optional[float] = None
        if not core_only and self.flags.get("ENABLE_S_VOLUME_INST", False):
            s_vol, vol_r = compute_volume_inst_score(
                md["closes"], md["highs"], md["lows"], md["volumes"],
                float(md["ema50"]), atr14, self.sat["volume_inst"],
                crowding_score=md.get("crowding_score"),
            )
            reasons.extend(vol_r)

        s_val: Optional[float] = None
        tighten_mult = 1.0
        overvalued_decel = False
        if not core_only and self.flags.get("ENABLE_S_VALUATION", False):
            s_val, tighten_mult, overvalued_decel, val_r = compute_valuation_score(
                md.get("fund_data"), self.sat["valuation"]
            )
            reasons.extend(val_r)

        s_trend, trend_r, _trend_meta = compute_trend_score(md)
        s_regime, regime_r, _regime_meta = compute_regime_score(md)
        reasons.extend(trend_r)
        reasons.extend(regime_r)
        if not core_only and self.flags.get("ENABLE_S_VALUATION", False) and s_val is None:
            if "SAT_DATA_WARNING" not in reasons:
                reasons.append("SAT_DATA_WARNING")

        subscores: Dict[str, Optional[float]] = {
            "S_trend": s_trend,
            "S_momentum": compute_momentum_score(md),
            "S_volume_inst": s_vol,
            "S_valuation": s_val,
            "S_regime": s_regime,
        }
        weights = normalize_weights(self.sat["scoring_weights"], subscores)
        if sum(weights.values()) <= 0:
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="HOLD",
                sell_fraction=0.0,
                sell_quantity=0,
                exit_risk_score=0.0,
                subscores=subscores,
                active_weights=weights,
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=["SUBSCORES_DATA_MISSING_FAIL_CLOSED", "SAT_DATA_WARNING"],
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level=pos.liquidity_confidence_level,
                decision_hash=base_hash,
            )

        raw_exit_risk = sum(
            weights[k] * float(subscores[k]) for k in weights if subscores[k] is not None
        )
        if overvalued_decel:
            raw_exit_risk = min(100.0, raw_exit_risk + float(self.sat["valuation"]["EXIT_RISK_SENSITIVITY_BOOST"]))
        exit_risk = round(float(_np.clip(raw_exit_risk, 0.0, 100.0)), 2)

        # 3. Stop, Profit Floor ve (aktifse) Asimetrik Tampon Güncellemesi (P0-05: pos.* mutasyonu yok)
        eff_m = round(base_m * tighten_mult, 4)
        new_hh = max(pos.highest_high_since_entry, high_t, close_t)
        r_unit = max(pos.entry_price - pos.initial_stop, base_m * atr14)
        r_gain = (new_hh - pos.entry_price) / max(r_unit, 1e-6)

        chand_stop = compute_chandelier_long(md["highs"], atr14, eff_m, lookback=22)
        pf_stop = compute_profit_floor(pos.entry_price, new_hh, r_unit, alpha)

        stop_buffer_applied = 0.0
        tp_offset_applied = 0.0
        eff_rr_net: Optional[float] = None
        liq_conf = "UNKNOWN"
        stop_struct_val = 0.0
        collar_force_exit = False

        if asym_active:
            asym_cfg = self.sat["asymmetric_tpsl"]
            data_mode = md.get("data_mode", self.cfg.get("data_mode", "REALTIME"))
            intraday_ok = bool(self.cfg.get("intraday_data_available", True)) and data_mode != "EOD_NO_INTRADAY"
            atr_pct = (atr14 / close_t) * 100.0
            k_atr_map = asym_cfg["k_atr"]
            k_atr = float(k_atr_map["low_vol"] if atr_pct < 2.0 else (k_atr_map["mid_vol"] if atr_pct <= 5.0 else k_atr_map["high_vol"]))

            wick_pct = md.get("wick_penetration_60d") if intraday_ok else None
            spread_pct = md.get("spread_avg") if intraday_ok else None
            if (data_mode == "EOD" and wick_pct is None and spread_pct is None) or not intraday_ok or (wick_pct is None and spread_pct is None):
                liq_conf = str(asym_cfg.get("liquidity_confidence_eod_no_intraday", "UNKNOWN"))
                reasons.append("EOD_PARTIAL_ASYMMETRIC_FALLBACK")
            else:
                liq_conf = str(asym_cfg["liquidity_confidence_default"])

            stop_buffer_applied = round(
                compute_stop_buffer(
                    atr14=atr14,
                    wick_p60d_pct=wick_pct,
                    spread_avg_pct=spread_pct,
                    k_atr=k_atr,
                    k_wick=float(asym_cfg["k_wick"]),
                    k_spread=float(asym_cfg["k_spread"]),
                    data_mode=data_mode if intraday_ok else "EOD_NO_INTRADAY",
                    entry_price=pos.entry_price,
                    higher_low=md.get("higher_low"),
                ),
                4,
            )
            if md.get("higher_low") is not None:
                stop_struct_val = compute_stop_struct_long(float(md["higher_low"]), stop_buffer_applied)
                # Giriş stopunun kırılmasını önleyen monoton ratchet: kapanış altı güvenlik epsilonu (EXACT_EPS_PRICE_TIE)
                stop_struct_val = min(stop_struct_val, round(close_t - 1e-4, 4))

            tp_off_raw = compute_tp_offset(
                spread_avg_pct=spread_pct,
                atr14=atr14,
                adx14=float(md["adx14"]) if md.get("adx14") is not None else None,
                c_spread=float(asym_cfg["c_spread"]),
                c_atr=float(asym_cfg["c_atr"]),
                entry_price=pos.entry_price,
            )
            if tp_off_raw is None:
                tp_offset_applied = 0.0
                reasons.append("ADX14_MISSING_SKIP_FRONT_RUN_TP")
            else:
                tp_offset_applied = round(tp_off_raw, 4)

            if data_mode != "EOD" and data_mode != "EOD_NO_INTRADAY" and intraday_ok:
                col_cfg = self.sat["intraday_collar"]
                _, b_count, b_ts, collar_force_exit = check_intraday_collar(
                    mtm_t=close_t,
                    entry_weighted=float(md.get("entry_weighted", pos.entry_price)),
                    breach_timestamps=pos.intraday_breach_timestamps,
                    now=now,
                    threshold_pct=float(col_cfg["DAILY_LOSS_THRESHOLD_PCT"]),
                    max_breaches=int(col_cfg["BREACH_COUNT_MAX_5D"]),
                    lookback_biz_days=int(col_cfg["LOOKBACK_DAYS"]),
                    prior_count_fallback=pos.intraday_breach_count,
                    bar_id=md.get("bar_id"),
                )
                if collar_force_exit:
                    reasons.append("INTRADAY_COLLAR_REPEATED_BREACH")

        new_profit_floor = round(max(pos.profit_floor, pf_stop), 4)
        new_stop = round(max(pos.current_stop, chand_stop, pf_stop, stop_struct_val), 4)

        # 4. Hard Stop ve Aksiyon Seçimi
        hard_stop_hit = close_t <= new_stop
        in_cooldown = pos.cooldown_until is not None and now < pos.cooldown_until

        action = "HOLD"
        fraction = 0.0
        order_type = "MKT"

        if hard_stop_hit:
            action, fraction, order_type = "EXIT", 1.0, "MKT"
            reasons.append("HARD_STOP_BREACHED")
        elif collar_force_exit:
            action, fraction, order_type = "EXIT", 1.0, "MKT"
        elif any(r.startswith("DIST_DAYS_CRITICAL") for r in reasons):
            action, fraction, order_type = "EXIT", 1.0, "MKT"
        elif not md.get("is_core_position", False) and md.get("earnings_gap_pct") is not None and float(md["earnings_gap_pct"]) <= -0.05:
            action, fraction, order_type = "TRIM_50", 0.50, "LIMIT"
            reasons.append("EARNINGS_GAP_ALARM_5")
        else:
            # Front-Run TP & Forward R/R Telemetri (Bölüm 79B.1 — Sahte 1.15 / 0.015 / 50M varsayılanları kaldırıldı)
            fr_action, fr_frac, fr_reason = (None, 0.0, None)
            if asym_active:
                raw_t = md.get("target_price")
                target_eff = md.get("target_effective")
                if "ADX14_MISSING_SKIP_FRONT_RUN_TP" in reasons:
                    pass
                elif target_eff is None and raw_t is None:
                    reasons.append("TARGET_PRICE_MISSING_SKIP_FRONT_RUN_TP")
                else:
                    t_eff_val = float(target_eff) if target_eff is not None else compute_target_effective(float(raw_t), tp_offset_applied)
                    eff_rr_net = round(compute_effective_rr_net(t_eff_val, pos.entry_price, tp_offset_applied, new_stop), 4)
                    if md.get("median_spread_20d") is None or md.get("adv_20") is None:
                        reasons.append("LIQUIDITY_DATA_MISSING_CONSERVATIVE_FRONT_RUN_SKIP")
                    else:
                        liq_cfg = self.sat["liquidity_execution"]
                        fr_action, fr_frac, fr_reason = check_front_run_tp(
                            pos=pos,
                            high_t=high_t,
                            target_effective=t_eff_val,
                            spread_avg_pct=float(md.get("spread_avg") or 0.0),
                            median_spread_20d_pct=float(md["median_spread_20d"]),
                            adv_20=float(md["adv_20"]),
                            spread_mult=float(liq_cfg["LOW_LIQUIDITY_SPREAD_MULT"]),
                            min_adv=float(liq_cfg["LOW_LIQUIDITY_ADV_USD"]),
                        )

            # Öncelik Hiyerarşisi (P0-05 Düzeltmesi): EXIT (>92 / R_gain>=exit) cooldown ve TRIM sinyallerini ezer
            fr_triggered = False
            if exit_risk >= 92.0 or r_gain >= float(reg_cfg["exit"]):
                action, fraction, order_type = "EXIT", 1.0, "MKT"
                reasons.append("EXIT_THRESHOLD_REACHED")
            elif in_cooldown:
                action, fraction = "HOLD", 0.0
                reasons.append("COOLDOWN_ACTIVE_HOLD")
            elif exit_risk >= 85.0 or (pos.trim_level <= 2 and r_gain >= float(reg_cfg["trim_75"])):
                action, fraction, order_type = "TRIM_75", 0.75, "LIMIT"
                reasons.append("TRIM_75_TRIGGERED")
            elif exit_risk >= 75.0 or (pos.trim_level <= 1 and r_gain >= float(reg_cfg["trim_50"])) or any(r.startswith("DIST_DAYS_HIGH") for r in reasons):
                action, fraction, order_type = "TRIM_50", 0.50, "LIMIT"
                if exit_risk >= 75.0 or (pos.trim_level <= 1 and r_gain >= float(reg_cfg["trim_50"])):
                    reasons.append("TRIM_50_TRIGGERED")
            elif fr_action is not None:
                action, fraction, order_type = fr_action, fr_frac, "LIMIT"
                if fr_reason:
                    reasons.append(fr_reason)
                fr_triggered = True
            elif "CLIMAX_TOP_DETECTED" in reasons or float(md.get("z_price", 0.0)) > 2.5:
                action, fraction, order_type = "TRIM_25", 0.25, "LIMIT"
                if float(md.get("z_price", 0.0)) > 2.5:
                    reasons.append("PARABOLIC_Z_PRICE_TRIM_25")
            elif exit_risk >= float(reg_cfg["trim_score"]) or (pos.trim_level == 0 and r_gain >= float(reg_cfg["trim_25"])):
                action, fraction, order_type = "TRIM_25", 0.25, "LIMIT"
                reasons.append("TRIM_25_TRIGGERED")
            elif exit_risk >= 50.0:
                action, fraction = "WATCH", 0.0
                reasons.append("WATCH_ZONE")
                eff_m = round(eff_m * 0.80, 4)
                chand_stop = max(chand_stop, compute_chandelier_long(md["highs"], atr14, eff_m, lookback=22))
                new_stop = round(max(new_stop, chand_stop), 4)
                next_status_val = "WATCH" if pos.status == "HOLD" else None

            max_t25_5d = self.sat.get("REPEAT_TRIM25_5D_MAX_EVENTS")
            t25_cnt_5d = md.get("trim_25_event_count_5d")
            if action == "TRIM_25" and max_t25_5d is not None and t25_cnt_5d is not None:
                if int(t25_cnt_5d) >= int(max_t25_5d):
                    action, fraction, order_type = "HOLD", 0.0, "MKT"
                    reasons.append("REPEAT_TRIM25_5D_CAP_BLOCKED")

        # 5. Lot Hesabı ve Clearing Rule
        q_curr = pos.current_quantity
        if fraction >= 1.0:
            sell_qty = q_curr
            order_type = "MKT"
        elif fraction > 0.0:
            sell_qty = int(floor(q_curr * fraction))
            if (q_curr - sell_qty) < 1:
                action, fraction, sell_qty, order_type = "EXIT", 1.0, q_curr, "MKT"
                reasons.append("CLEARING_RULE_UPGRADED_EXIT")
            elif sell_qty == 0:
                action, fraction = "HOLD", 0.0
                reasons.append("TRIM_QTY_ZERO_HOLD")
        else:
            sell_qty = 0

        fr_exec_candidate = bool(action in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"} and sell_qty > 0 and locals().get("fr_triggered"))
        if asym_active:
            d_hash = hashlib.sha256(
                f"{pos.position_id}|{close_t}|{atr14}|{regime}|{stop_buffer_applied}|{tp_offset_applied}|{action}".encode()
            ).hexdigest()[:16]
        else:
            d_hash = base_hash

        # REJECTED (P0-05 / AK-05): 100.0 - (exit_risk * 0.5) ters/kalibrasyonsuz formülü kaldırıldı
        confidence_score = None
        active_band_val = (
            "EXIT" if exit_risk >= 92.0
            else "TRIM_75" if exit_risk >= 85.0
            else "TRIM_50" if exit_risk >= 75.0
            else "TRIM_25" if exit_risk >= float(reg_cfg["trim_score"])
            else "WATCH" if exit_risk >= 50.0
            else "HOLD"
        )

        return SatDecision(
            symbol=pos.symbol,
            position_id=pos.position_id,
            action=action,
            sell_fraction=fraction,
            sell_quantity=sell_qty,
            exit_risk_score=exit_risk,
            subscores=subscores,
            active_weights=weights,
            new_stop=new_stop,
            profit_floor=new_profit_floor,
            chandelier_stop=round(chand_stop, 4),
            effective_m=eff_m,
            reason_codes=reasons,
            recommended_order_type=order_type,
            asymmetric_tpsl_active=asym_active,
            risk_pct_applied=risk_pct,
            single_trade_risk_pct_preserved=True,
            stop_buffer_applied=stop_buffer_applied,
            tp_front_run_offset=tp_offset_applied,
            effective_rr_net=eff_rr_net,
            liquidity_confidence_level=liq_conf,
            decision_hash=d_hash,
            confidence_score=confidence_score,
            decision_id=f"sat-{now.strftime('%Y%m%d%H%M%S')}-{pos.symbol}-{d_hash[:8]}",
            timestamp_utc=now,
            market_regime=regime,
            r_gain=round(r_gain, 4),
            invalidation_conditions=f"Hold/invalidate trigger if close recovers above {round(max(new_stop, close_t) * 1.03, 2)} with quality_status=VALID",
            next_evaluation_trigger=f"Next EOD close OR intraday check vs active stop at {new_stop}",
            cooldown_state={
                "in_cooldown": in_cooldown,
                "cooldown_until": pos.cooldown_until.isoformat() if pos.cooldown_until else None,
                "active_score_band": active_band_val,
                "last_exit_risk_score": exit_risk,
            },
            capital_rotation_candidate={
                "active": bool(action in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"} and sell_qty > 0),
                "suggested_destination": "T-BILL_4W",
            },
            active_score_band=active_band_val,
            last_exit_risk_score=exit_risk,
            next_status=locals().get("next_status_val"),
            intraday_breach_count=locals().get("b_count", pos.intraday_breach_count),
            intraday_breach_timestamps=locals().get("b_ts", list(pos.intraday_breach_timestamps)),
            front_run_tp_triggered=fr_exec_candidate,
            new_highest_high=new_hh,
        )
