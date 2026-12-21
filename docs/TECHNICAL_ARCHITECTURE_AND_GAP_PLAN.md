# ARFEZ AI v7.1 — Uygulama Öncesi Teknik Mimari ve Eksiklik Kapatma Planı

> **Durum:** `ARCHITECTURE_PLAN_ONLY` *(bu teslimat kod değişikliği içermez; `src/` ve `arfez_repo/` değiştirilmemiştir)*  
> **İncelenen `main` Commit:** `ba7d8a6e6e551987dfa557beb8f0dfe0648c67bf` (`21 Aralık 2026`)  
> **Tek Python Kaynak Kökü:** `arfez_repo/` (`arfez_live/` ve `arfez_workspace/` kaldırılmıştır)  
> **Bağlayıcı Şartname:** `ARFEZ_AI_v7.1.md` + `arfez_repo/config/thresholds.yaml`  
> **Değişmez Kurallar:** 8/8 güvenlik kilidi kapalı/sabit, `null == OWNER_APPROVAL_PENDING == LOCKED`, `ODR-01`–`ODR-18` ve onay bekleyen formüller/eşikler korunur; gerçek emir gönderimi kapsam dışıdır.

---

## 1. Mevcut Sistemin Kod Kanıtlı Durumu

### 1.1 Doğrulanan Çalışma Alanı ve Test Kanıtı (`arfez_repo/reports/VERIFICATION_EVIDENCE.json`)
- **Toplam Yerel Test:** **`104 / 105`** geçti (`unexpected_failed: 0`, `known_odr_variance: 1`, `156.98 ms`)
- **Çalışma Ortamı:** `CPython 3.11.2`, `SQLite 3.40.1`, **sıfır zorunlu harici paket** (opsiyonel: `numpy`, `pyyaml`, `pytest`).
- **Kapsam Sınırı (`LOCAL_PYTHON_3_11_SQLITE_MOCK_SIMULATION`):** Canlı broker, HSM Ed25519, gerçek PostgreSQL 15+ `SKIP LOCKED` ve canlı SEC EDGAR XBRL / L1 NBBO akışları doğrulanmış değildir.
- **Açık Kalibrasyon Farkı:** `test_asymmetric_tpsl_disabled_preserves_v621_outputs` (`ODR-03` — `crowding_score * 10.0`: `20.31` vs `19.52`, `PROJECT_OWNER` kararı bekliyor).

### 1.2 Mevcut `src/` Arayüzü Durumu (`0` Canlı API Bağlantısı)
- 5 ekran mevcuttur: Portföy, 40 Hisse İzleme, Ajan Görev Dağıtımı, Kilitler/Kanıtlar, A0 Raporu.
- Veriler statiktir; raporlar `localStorage`'dadır; canlı backend sorgusu yoktur.
- **Aşama 0'da Temizlenecek Eski Referanslar** *(bu plan aşamasında dokunulmadı)*:
  - `src/components/LocksEvidenceTab.tsx:110` → kaldırılmış `arfez_live/PROMPT_GOOGLE_AI_3.md`
  - `src/data/arfezSession.ts:159` → kaldırılmış `arfez_live/PROMPT_GOOGLE_AI_3.md`
  - `src/data/arfezSession.ts:59, 314, 324, 334, 344, 354, 364, 374` & `src/utils/dispatchBuilder.ts:169` → eski `2112026_*` rapor dosya adları

---

## 2. 13 Çekirdek Modül Yeniden Kullanım Matrisi (`arfez_repo/arfez/core/`)

| Modül (Satır) | Mevcut Ana Sınıf / Fonksiyonlar | Karar | Uygulama Öncesi Yapılacak İş | Bilinen Risk / Açık Not |
|---|---|---|---|---|
| `_compat.py` (`104`) | `clip`, `mean`, `median`, `percentile`, `std`, `count_distribution_days`, `mad_centered_scale` | **AYNEN KULLAN** | Değişiklik yok | — |
| `config_loader.py` (`230`) | `ThresholdsBundle`, `load_thresholds`, `verify_immutable_security_locks`, `compute_config_hash` | **AYNEN KULLAN** | API açılışında kilit doğrulaması & `config_hash` üretimi | — |
| `gates.py` (`77`) | `PaperTradingGate(record_signal, can_unlock_live)` | **SARMALA** | `paper_gate_signals` kalıcı PostgreSQL deposuna bağla | Canlı açma kilidi `PROJECT_OWNER` onayına bağlı |
| `agent_governance.py` (`186`) | `BlindVerifierArbiter`, `run_specialist_cross_audit` | **SARMALA** | `prompts/PROMPT_MANIFEST.json` SHA-256 doğrulama katmanı (P1) | Mevcut mantık P0'da değiştirilmez |
| `pit_guard.py` (`235`) | `parse_pit_timestamp`, `filter_pit_records`, `extract_pit_series`, `validate_central_data_packet` | **SARMALA & DOĞRULA** | Tek Veri Sözlüğü adaptörüne bağla | Hafta sonu (Pazar) 24h bayatlık kuralı açık (`ODR`) |
| `data_sanity_guard.py` (`213`) | `DataSanityGuard(evaluate_bar, _finalize_quarantine)` | **SARMALA** | Veri sağlayıcı çıktısını zorunlu bu kapıdan geçir | — |
| `auth_service.py` (`489`, SQLite=3) | `AuthorizationService`, `Ed25519Backend`, `SimulatedEd25519Backend`, `canonicalize_jcs` | **ÜRETİM ADAPTÖRÜ EKLE** | `auth_nonces` tablosunu PostgreSQL'e taşı; REST auth middleware sar | Gerçek HSM ertelendi (`HSM_ED25519_CAPABILITY_VERIFIED=False`) |
| `financial_engines.py` (`514`) | `ValuationEngine`, `compute_directional_score_w2026_11b`, `evaluate_buy_entry_gate`, `compute_paper_signal_quality`, `compute_execution_fidelity` | **SARMALA & ZİNCİRLE** | 40–60 hisse **AL tarama orkestratörü** ekle (P0-5) | `ENABLE_S_VALUATION=false` kilidi korunur |
| `risk_math_engines.py` (`562`) | `StopEngine`, `CostAndEdgeEngine`, `VarEsEngine`, `KillSwitchEngine` | **SARMALA** | Aynı `CanonicalSnapshot` fiyat nesnesiyle besle | `KillSwitchEngine.evaluate_cycle` vs `Bölüm 80`/`ODR-17` açık |
| `sell_engine.py` (`1211`) | `SellEngine`, `compute_chandelier_long`, `compute_profit_floor`, `compute_spread_avg`, `check_intraday_collar` vb. | **AYNEN KULLAN + ADAPTÖR** | Veri adaptöründen gelen spread alanını eşle | `compute_spread_avg` anahtar uyumu (`spread_l1_pct` vs `bid/ask`), `ODR-03`, `ODR-16` (`RangeProxy`) |
| `pipeline.py` (`601`) | `PortfolioCoordinator`, `build_sat_audit_event`, `run_sat_step`, `process_fill_event` | **GENİŞLET (AL+SAT)** | Mevcut SAT akışını koru; yanına AL karar hattını bağlayan servis orkestratörü ekle | — |
| `portfolio_state_store.py` (`1156`, SQLite=6) | `PositionState`, `ExecutionApplyResult`, `PortfolioStateStore` (`positions`, `order_intents`, `fill_ledger`, `audit_trail`) | **ÜRETİM ADAPTÖRÜ EKLE** | Repository arayüzü çıkar; SQLite (dev/test) + **PostgreSQL 15+** (prod, `SELECT ... FOR UPDATE / SKIP LOCKED`) | `INSERT OR REPLACE` yerine append-only audit izi; `ASELS ₺19.27` & `GOOGL avg_cost/class` mutabakatı açık |
| `rotation_engine.py` (`100`) | `RotationCandidate`, `RotationEngine(optimize)` | **KİLİTLİ TUT** | Yalnızca salt-okunur kilit durumu döndür | `ENABLE_CAPITAL_ROTATION=false` |

---

## 3. Hedef Mimari (Modüler Monolit — Mikroservis Karmaşası Yok)

```mermaid
flowchart TB
    UI[React + TypeScript + Vite<br/>src/ — Portföy · 40 Hisse · Risk · Ajanlar · Raporlar]
    API[Modüler Python Backend — FastAPI<br/>Auth · RBAC · REST/OpenAPI · Zod/Pydantic Doğrulama]
    subgraph CORE[ARFEZ Uygulama Servisleri & Mevcut Çekirdek]
        GOV[agent_governance · config_loader · auth_service · gates]
        DATA[Veri Adaptörleri + Tek Veri Sözlüğü<br/>CanonicalSnapshot · pit_guard · data_sanity_guard]
        DEC[AL Tarama Servisi + financial_engines<br/>sell_engine · pipeline · rotation_engine(KİLİTLİ)]
        RISK[risk_math_engines<br/>Stop · Cost/Edge · VaR/ES · KillSwitch]
        STORE[Repository Arayüzü<br/>portfolio_state_store + Tahmin/Mutabakat]
    end
    DB[(PostgreSQL 15+<br/>SQLite yalnızca lokal dev/test)]
    EXT[Dış Veri Kaynakları<br/>SEC EDGAR · OHLCV · Haber · Takvim · Analist · NBBO]

    UI -->|HTTPS JSON| API
    API --> GOV
    API --> DATA
    API --> DEC
    API --> RISK
    API --> STORE
    EXT -->|PIT + Sanity + Quarantine| DATA
    DATA --> DEC
    DATA --> RISK
    DEC --> STORE
    RISK --> STORE
    STORE --> DB
```

**Neden Modüler Python Backend (FastAPI) + PostgreSQL + React?**
- `arfez_repo/arfez/core/` **tamamen saf Python 3.11** olduğundan aynı süreçte doğrudan çağrılır; gereksiz dil çevirisi veya mikroservis ağ gecikmesi/senkronizasyon hatası oluşmaz.
- Tek süreç, tek transaction sınırı, tek **`CanonicalSnapshot`** nesnesi → yeniden üretilebilirlik ve işlem mutabakatı çok daha güvenilirdir.

---

## 4. Zorunlu 3 Mimari İlke

### 4.1 Tek Veri Sözlüğü (`CanonicalSnapshot`)
Her motor (**teknik, temel, makro, haber, AL, SAT, risk**) aynı `snapshot_id` içinden okur. Aynı sembol ve `asof_date` için teknik motorun gördüğü fiyat ile risk/SAT motorunun gördüğü fiyat **mimari olarak farklı olamaz**.

```text
CanonicalMarketRecord:
  snapshot_id       : str (UUID)
  symbol            : str (ISO/MIC normalize — örn. XNAS:GOOGL, XIST:ASELS)
  currency          : str (ISO-4217: USD, TRY, EUR)
  instrument_class  : str | null (GOOGL A/C ayrımı zorunlu)
  price_basis       : enum (LAST_CLOSE | BID | ASK | MID | ADJUSTED_CLOSE)
  value             : Decimal / float
  asof_date         : date (UTC)
  published_at      : datetime (UTC, ISO-8601)
  available_at      : datetime (UTC, >= published_at; PIT filtresi buna göre!)
  revision_no       : int (>= 1)
  source            : str (SEC_EDGAR | YAHOO | ... )
  data_type         : enum (DIRECT | DERIVED | PROXY | SYNTHETIC)
  quality_status    : enum (VERIFIED | PARTIALLY_VERIFIED | QUARANTINED | DATA_UNAVAILABLE)
  payload_sha256    : str
```

### 4.2 Karar Yeniden Üretilebilirliği (`DecisionSnapshot`)
Her AL/SAT değerlendirmesi aşağıdaki değişmez üstveriyle saklanır; ileride aynı girdi verildiğinde birebir aynı karar üretilmelidir:
- `decision_id`, `snapshot_id`, `data_snapshot_sha256`
- `config_hash` (`config_loader.compute_config_hash`)
- `engine_version` (Git commit SHA)
- `prompt_manifest_version` & `model_version` (ajan girdisi varsa)
- `active_locks_json` (8/8 güvenlik kilidinin o anki durumu)
- `gate_results_json` (hangi kapıdan geçti/kaldı, neden `NO_BUY` / `HOLD` / `EXIT`)

### 4.3 İşlem Mutabakatı (5 Ayrı Değişmez Kayıt)
`Tahmin (forecasts)` → `Karar (decision_snapshots)` → `Emir Niyeti (order_intents)` → `Gerçekleşen Dolum (fill_ledger)` → `Portföy Pozisyonu & Bakiye (positions / cash_ledger)`.
- **Altın Kural:** `fill_ledger` içinde doğrulanmış bir dolum satırı oluşmadan `positions` ve nakit bakiyesi **ASLA değişmez**.
- Tüm defter tabloları **append-only** çalışır; düzeltme yeni ters/düzeltme kaydıyla yapılır (`INSERT OR REPLACE` yasaktır).

---

## 5. Eksiklik Kapatma Matrisi (`P0` ve `P1`)

### 5.1 P0 — Uygulama İçin Zorunlu Eksikler

| # | Eksik | Tasarlanacak Çözüm | Yeniden Kullanılan Modül | Kabul Ölçütü |
|---|---|---|---|---|
| **P0-1** | Python Backend / API katmanı yok | `backend/app/` altında FastAPI modüler servis (`config`, `auth`, `governance`, `data`, `analysis`, `risk`, `portfolio`, `signals`, `agents`) + OpenAPI şeması | 13/13 çekirdek modül | Tüm `/api/*` uçları Pydantic şemalı, kilit doğrulamalı ve entegrasyon testli |
| **P0-2** | Gerçek veri bağlantıları yok | Ortak `DataProvider` arayüzü altında adaptörler: `sec_edgar`, `ohlcv`, `news_events`, `macro_calendar`, `analyst_estimates`, `nbbo_quote` (yoksa `DATA_UNAVAILABLE` — sahte veri yok!) | `pit_guard`, `data_sanity_guard` | Her adaptörde PIT + karantina + rate-limit (`429`) fail-closed testi |
| **P0-3** | Merkezi veri sözleşmesi yok | `CanonicalMarketRecord` + `CanonicalSnapshot` şeması (Pydantic + SQL) | `pit_guard.validate_central_data_packet` | Tek `snapshot_id` üzerinden teknik/risk/SAT fiyat eşitliği testi |
| **P0-4** | Üretim veritabanı (PostgreSQL) yok | Alembic migration'lı PostgreSQL 15+ şeması (`positions`, `order_intents`, `fill_ledger`, `audit_trail` + `canonical_snapshots`, `market_bars`, `fundamental_pit`, `news_events`, `forecasts`, `decision_snapshots`, `cash_ledger`, `auth_nonces`, `paper_gate_signals`, `agent_reports`) + `Repository` katmanı | `portfolio_state_store`, `auth_service`, `gates` | Gerçek PostgreSQL container'ında `SKIP LOCKED` eşzamanlılık + migration geri alma testi |
| **P0-5** | Uçtan uca AL servis zinciri yok | `BuyScannerService`: 40–60 hisse evren → `CanonicalSnapshot` → `pit_guard` → `data_sanity_guard` → `compute_directional_score_w2026_11b` → `evaluate_buy_entry_gate` → `CostAndEdgeEngine` → `StopEngine` → `VarEsEngine` → `KillSwitchEngine` → `decision_snapshots` | `financial_engines`, `risk_math_engines`, `pipeline` | 40+ sembol mock + gerçek kesit ile deterministik AL/NO_BUY raporu ve tam izlenebilirlik |
| **P0-6** | Tahmin & performans ölçümü yok | `ForecastService` + `WalkForwardRunner`: `forecasts` ↔ gerçekleşen fiyat/dolum eşleştirme, Brier/hit-rate/slippage/OOS metrikleri, `PaperTradingGate` bağlantısı | `financial_engines.compute_paper_signal_quality`, `gates` | Gerçekleşen sonuç eşleştirmeli en az 1 uçtan uca walk-forward/paper test döngüsü |

### 5.2 P1 — Üretim Kalitesi İçin Gerekenler
- Piyasa saatleri (NYSE / BIST) & otomatik veri yenileme takvimi.
- Sağlayıcı hata yönetimi: exponential backoff, circuit breaker, kalıcı cache.
- Merkezi yapılandırılmış loglama (JSON), alarm ve hata izleme.
- API RBAC, şifreleme, secret/key yönetimi (`.env` / Vault).
- Otomatik PostgreSQL yedekleme ve felaket kurtarma (RPO/RTO tatbikatı).
- Frontend–backend uçtan uca entegrasyon testleri.
- Prompt (`prompts/PROMPT_MANIFEST.json`) ve model sürümü otomatik SHA-256 doğrulaması.
- Gerçek PostgreSQL eşzamanlılık / deadlock / idempotency yük testleri.

---

## 6. Uygulama Sırası ve Tamamlanma Kapıları (`Aşama 0 → 8`)

| Aşama | Kapsam | Zorunlu Çıktı / Tamamlanma Ölçütü (`Exit Gate`) |
|---|---|---|
| **0** | Mevcut kod & şartname uyarlaması | `LocksEvidenceTab.tsx` & `arfezSession.ts` stale `arfez_live/` / `2112026_` temizliği; açık ODR listesi dondurulmuş |
| **1** | Backend iskeleti & Tek Veri Sözlüğü | FastAPI + OpenAPI + `CanonicalSnapshot` + `config_loader` kilit uçları (`pytest` yeşil) |
| **2** | Veri toplama adaptörleri & PIT kapısı | SEC/OHLCV/Haber/Takvim/NBBO adaptörleri; `available_at >= published_at` ve `429` fail-closed testleri yeşil |
| **3** | AL / SAT karar servisleri | `BuyScannerService` + mevcut `SellEngine` aynı `CanonicalSnapshot` üzerinden deterministik çalışıyor |
| **4** | Risk & PostgreSQL portföy defteri | Alembic şema + 5 ayrı mutabakat tablosu (`dolumsuz pozisyon değişmez` testi yeşil) |
| **5** | Backtest & Paper Trading | `forecasts` ↔ gerçekleşen eşleme + `PaperTradingGate` ölçümü + yeniden üretilebilirlik testi |
| **6** | A0–A5 manuel ajan görev sistemi | `prompts/PROMPT_MANIFEST.json` SHA doğrulamalı `MOD 1` / `MOD 2` görev & rapor arşivi (`localStorage` yerine DB) |
| **7** | React arayüz bağlantısı | 5 ekranın tamamı canlı `/api/*` uçlarına bağlı; sıfır statik portföy/fiyat verisi |
| **8** | Gölge çalışma & kabul | Canlı veriyle uzun süreli paper/shadow gözlem, kilit ve mutabakat onayı (`PROJECT_OWNER`) |

---

## 7. Açık Kararlar (Kod Yazarken Tahminle Kapatılmayacak)
`ODR-03` (`20.31` vs `19.52`), `ODR-16` (`RangeProxy` `79.1 L5051`), `ODR-17` (`KillSwitchEngine.evaluate_cycle` vs `Bölüm 80`), `pit_guard` Pazar 24h bayatlık kuralı, `compute_spread_avg` anahtar uyumu (`spread_l1_pct` vs `bid/ask`), `ASELS ₺19.27` PnL mutabakatı, `GOOGL` eksik `avg_cost`/hisse sınıfı ve `HSM_ED25519` donanım töreni **`PROJECT_OWNER` kararı olmadan değiştirilmez**.

---

## 8. Özet Uygulama Başlatma Statüsü
```text
DELIVERABLE=TECHNICAL_ARCHITECTURE_AND_GAP_PLAN (NO_CODE_MODIFIED)
BASE_MAIN_COMMIT=ba7d8a6e6e551987dfa557beb8f0dfe0648c67bf
CANONICAL_PYTHON_ROOT=arfez_repo/ (13 modules, 104/105 local tests)
RECOMMENDED_STACK=FastAPI (Python 3.11) + PostgreSQL 15+ + React/TS
IMMUTABLE_LOCKS=8/8_PRESERVED
LIVE_EXECUTION_ALLOWED=false
AUTO_EXECUTE_DEFAULT=false
NEXT_GATE=OWNER_APPROVAL_TO_START_STAGE_0_AND_STAGE_1
```
