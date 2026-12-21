# ARFEZ AI v7.1

**Kanonik Şartname (Single Source of Truth):** `ARFEZ_AI_v7.1.md`  
**SSOT Eşikler Dosyası:** `config/thresholds.yaml` (`EK-F` ile birebir özdeş)

> Bu depo araştırma ve doğrulama amaçlıdır. Canlı emir gönderimi veya gerçek sermaye ile otomatik işlem etkin değildir.

## Değişmez Güvenlik ve Faz Kilitleri (8/8)

- `LIVE_EXECUTION_ALLOWED = false`
- `AUTO_EXECUTE_DEFAULT = false`
- `PHASE_1_CORE_ONLY = true`
- `ENABLE_PYRAMIDING = false`
- `ENABLE_ASYMMETRIC_TPSL = false`
- `ENABLE_CAPITAL_ROTATION = false`
- `ENABLE_S_VOLUME_INST = false`
- `ENABLE_S_VALUATION = false`

`null == OWNER_APPROVAL_PENDING == LOCKED` ilkesi korunmaktadır.

## Dizin Yapısı

```text
ARFEZ_AI/
├── ARFEZ_AI_v7.1.md           # Kanonik şartname (değiştirilmez)
├── DIS_AJANLARIN_ONERILERI    # Depoda korunan 1 baytlık mevcut dosya
├── pyproject.toml             # PEP 621 Python 3.11+ paket tanımı
├── requirements.txt           # Zorunlu harici bağımlılık yok (opsiyoneller belgeli)
├── arfez/
│   ├── __init__.py
│   └── core/                  # 13 çekirdek modül
├── config/
│   └── thresholds.yaml        # EK-F ile birebir eşleşen SSOT yapılandırması
├── tests/                     # 5 test/doğrulama modülü + test_compat + run_all_tests
├── prompts/                   # 8 ajan prompt dosyası (PORMPT_GEMINI.md -> PROMPT_GEMINI.md)
├── reports/                   # Doğrulama ve çapraz denetim raporları
└── frontend/                  # Salt statik şartname inceleme arayüzü (React/TS/Vite)
```

## Bölüm 82.2 Mimari Eşleştirme Notu

Şartname `Bölüm 82.2`'de listelenen `pit_store.py`, `data_pipeline.py`, `risk_engine.py`, `audit_trail.py`, `scoring_engine.py`, `backtest_engine.py`, `forecast_engine.py`, `execution_adapter.py`, `schemas/`, `api/`, `evaluation/` ayrı dosyalar olarak depoda bulunmamaktadır; bazı çekirdek mantıklar mevcut `arfez/core/` modüllerinde (`pit_guard.py`, `data_sanity_guard.py`, `risk_math_engines.py`, `financial_engines.py`, `pipeline.py`, `auth_service.py`, `agent_governance.py`) yer almaktadır.

## Kurulum ve Test

```bash
python3 -m venv .venv
python3 -m pip install --upgrade pip
python3 -m pip install -e .
python3 -m tests.run_all_tests
```

Opsiyonel bağımlılıklarla (`pytest`, `PyYAML`, `numpy`):

```bash
python3 -m pip install -e ".[dev]"
pytest
```

*Not:* Mevcut testler `unittest.TestCase` yerine fonksiyon tabanlı (`def test_*()`) yazıldığı için `python3 -m unittest discover -s tests -v` varsayılan olarak 0 test keşfeder; tekrar üretilebilir koşum aracı `python3 -m tests.run_all_tests` komutudur.

## Bilinen Açık Karar (`OWNER_DECISION_REQUIRED`)

- **`ODR-03` (`V8-15`):** `tests/test_sat_v621.py::test_asymmetric_tpsl_disabled_preserves_v621_outputs` testinde `arfez/core/sell_engine.py:670` satırındaki `crowding_score * 10.0` katkısı nedeniyle `ACTUAL = 20.31`, `EXPECTED_REF = 19.52` (`DIFF = +0.79`) sapması mevcuttur. Bu fark `PROJECT_OWNER` onayı olmadan değiştirilmemiştir.

## Frontend

```bash
cd frontend
npm install
npm run build
```

Frontend herhangi bir backend API endpointi çağırmaz; tarayıcı `localStorage` kullanan salt statik şartname/ODR inceleme arayüzüdür.
