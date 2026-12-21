# ARFEZ AI v7.1 — Aşama 8 Uçtan Uca Kabul Kontrol Listesi ve Proje Sahibi Onay Paketi

> **Durum:** `LOCAL_VERIFIED / SHADOW_RUN_PENDING` *(canlı broker emri ve dış veri/PostgreSQL gölge çalışması henüz yapılmadı)*  
> **Doğrulama Tarihi (UTC):** `2026-12-21`  
> **Tek Kanonik Python Kökü:** `arfez_repo/` *(değiştirilmeden korundu)*  
> **Bağlayıcı Şartname:** `ARFEZ_AI_v7.1.md` + `arfez_repo/config/thresholds.yaml`  
> **Çalışma Modu:** `MANUAL_AGENT_DISPATCH` · `auto_orchestration: DISABLED` · **Nihai Yetki:** `PROJECT_OWNER`

---

## 1. Aşama 0 → 8 Tamamlanma Matrisi

| Aşama | Kapsam | Durum | Kanıt / Not |
|---:|---|---|---|
| **0** | Eski referans temizliği (`arfez_live/`, `arfez_workspace/`, `2112026_*`, `PROMPT_GOOGLE_AI_3.md`) | `LOCAL_VERIFIED` | `src/` içinde 0 eski referans kaldı |
| **1** | Backend iskeleti & Tek Veri Sözlüğü (`CanonicalSnapshot`, `DecisionSnapshot`, kilit/PIT doğrulama) | `LOCAL_VERIFIED` | `backend/tests/test_stage1_backend.py` |
| **2** | 6 veri sağlayıcı adaptörü (SEC EDGAR, OHLCV, News, Macro, Analyst, L1 NBBO) + `SnapshotAssembler` + `DataSanityGuard` | `PARTIAL_FAIL_CLOSED` | OHLCV & SEC adaptörleri mevcut ancak canlı doğrulama bekliyor; Haber/Makro/Analist ve lisanslı L1 NBBO canlı eşlemeleri eksik |
| **3** | AL tarama servisi (`BuyScannerService`) + birleşik AL/SAT döngüsü (`UnifiedCycleService`) | `LOCAL_VERIFIED` | `ODR-15`/`ODR-16` kilitlerine saygılı; aynı `CanonicalSnapshot` paylaşılır (40 hisse canlı veriyle uçtan uca henüz bağlı değil) |
| **4** | Portföy defteri (`PortfolioLedgerService`), Altın Kural, `VarEsEngine`, `KillSwitchEngine`, PostgreSQL 15+ DDL | `LOCAL_SQLITE_MEM / PG_PENDING` | `backend/app/portfolio_service.py:65` varsayılanı `:memory:` (`ARFEZ_SQLITE_DB_PATH` verilmezse restart'ta veri kaybolur); `0001_arfez_v71_postgres_schema.sql` hazır, canlı PG adaptörü yok |
| **5** | Tahmin değerlendirme, walk-forward kontrolü & kalıcı `PaperTradingGate` | `LOCAL_VERIFIED` | `EF` dürüstlük kuralı, `ODR-02`/`ODR-11` kilitleri korunur |
| **6** | Manuel A0–A5 görev dağıtım zarfı, `PROMPT_MANIFEST.json` SHA-256 doğrulama & DB rapor arşivi | `LOCAL_VERIFIED` | `8/8` prompt dosyası SHA-256 birebir doğrulandı |
| **7** | 5 React ekranının `/api/*` uçlarına bağlanması + Vite `/api` proxy | `PARTIAL_API_CONNECTED` | Görev dağıtımı, arşiv ve kilitlerde API bağlı; `OverviewTab` ve `WatchlistTab` bağlantı/defter/sağlayıcı özetini API'den alır ancak ana portföy rakamları (`PORTFOLIO_SNAPSHOT`) ve 40 hisse fiyat tablosu (`WATCHLIST_40`) hâlâ statiktir |
| **8** | Uçtan uca kabul kontrol listesi, `EK-P` 7/24 çalışma mimarisi ve `PROJECT_OWNER` onay paketi | `LOCAL_VERIFIED / SHADOW_RUN_PENDING` | Bu belge + `ARFEZ_AI_v7.1.md (EK-P)` + `docs/ALWAYS_ON_24_7_ARCHITECTURE.md` + güncel `README.md` |

---

## 2. Doğrulanan Test ve Bütünlük Kanıtları (`2026-12-21`)

| Kontrol | Sonuç | Kapsam / Not |
|---|---|---|
| `arfez_repo`: `python3 -m tests.run_all_tests` | **104 / 105** (`0` beklenmeyen hata, `1` bilinen `ODR-03` farkı, `183.22 ms`) | `EK-G.5`: 46/47 · `SSOT/PIT`: 5/5 · `AK-40`: 40/40 · `Priority 7`: 13/13 (`arfez_repo/reports/VERIFICATION_EVIDENCE.json`) |
| `backend`: `python3 -m unittest backend/tests/test_stage[1-6]_*.py -v` | **32 / 32 OK** (`2.747 s`) | CPython 3.11.2 stdlib + SQLite (HTTP sunucu uçtan uca dahil) |
| `python3 -m py_compile backend/app/*.py backend/app/providers/*.py` | **BAŞARILI** (`exit 0`) | `main.py` (FastAPI) ve tüm modüller sözdizimi temiz |
| `prompts/PROMPT_MANIFEST.json` SHA-256 doğrulama | **8 / 8 OK** | `A0`, `A_GITHUB`, `GITHUB_2`, `A1`, `A2`, `A3`, `A4`, `A5` |
| Frontend `npm run lint` (`tsc --noEmit`) | **BAŞARILI** (`exit 0`) | 0 TypeScript hatası |
| Frontend `npm run build` (`vite build`) | **BAŞARILI** | Üretim derlemesi temiz |
| Eski referans taraması (`src/`) | **0 eşleşme** | `arfez_live/`, `arfez_workspace/`, `2112026_`, `PROMPT_GOOGLE_AI_3` yok |

> **Not (`docs/arfez_baseline_sha256.json`):** Depo yeniden düzenlemesinden (eski düz dizin yapısı → `prompts/` & `docs/archive/`) önceki anlık görüntüyü temsil eder; bu nedenle `43` eski dosya yolu yeni konumlarda değildir. Aktif kaynak doğrulaması `prompts/PROMPT_MANIFEST.json` (`8/8`) ve `arfez_repo/reports/VERIFICATION_EVIDENCE.json` (`104/105`) üzerinden yürütülmelidir.

---

## 3. API Uç Nokta Envanteri (`backend/app/main.py` & `backend/app/http_server.py`)

Toplam **29** ortak uç nokta (`http_server.py` ek olarak `POST /api/gates/paper-status` destekler):

- **Sistem & Yönetişim:** `GET /api/health`, `GET /api/config/locks`, `GET /api/governance/agents`, `GET /api/governance/manifest`, `GET /api/gates/paper-status`, `GET /api/rotation/status`
- **Veri & PIT:** `GET /api/data/providers`, `POST /api/data/canonical/validate`, `POST /api/data/pit-check`, `POST /api/data/sanity`, `POST /api/data/assemble`
- **AL / SAT Döngüsü:** `POST /api/scanner/buy`, `POST /api/pipeline/run-cycle`
- **Portföy & Risk Defteri:** `GET /api/portfolio`, `GET /api/portfolio/reconciliation`, `POST /api/portfolio/positions`, `POST /api/portfolio/forecasts`, `POST /api/portfolio/order-intents`, `POST /api/portfolio/fills`, `POST /api/risk/var-es`, `POST /api/risk/kill-switch`
- **Değerlendirme & Paper Gate:** `POST /api/evaluation/forecasts`, `POST /api/evaluation/walk-forward`, `POST /api/paper/signals`, `GET /api/paper/gate`
- **Manuel Ajan Dağıtım & Arşiv:** `POST /api/agents/dispatch`, `POST /api/agents/reports`, `GET /api/agents/reports`, `GET /api/agents/reports/{report_id}`

---

## 4. Değişmez Güvenlik Kilitleri (8/8)

```text
LIVE_EXECUTION_ALLOWED=false
AUTO_EXECUTE_DEFAULT=false
PHASE_1_CORE_ONLY=true
ENABLE_PYRAMIDING=false
ENABLE_ASYMMETRIC_TPSL=false
ENABLE_CAPITAL_ROTATION=false
ENABLE_S_VOLUME_INST=false
ENABLE_S_VALUATION=false
```

- `null == OWNER_APPROVAL_PENDING == LOCKED`
- **Altın Kural:** `fill_ledger` satırı olmadan `positions` ve `cash_ledger` asla değişmez.
- `KillSwitchEngine` haftalık takvim sıfırlamasıyla (`CALENDAR_RESET=False`) otomatik açılmaz.

---

## 5. Bu Ortamda Doğrulanmamış / Dış Gölge Çalışma Önkoşulları

Aşağıdaki maddeler **bu konteynerde mevcut olmadığından doğrulanmış sayılmaz** ve üretime / uzun süreli gölge çalışmaya geçiş öncesi tamamlanmalıdır:

1. **PostgreSQL 15+ Gerçek Adaptörü ve Kalıcılık:** `0001_arfez_v71_postgres_schema.sql` dosyasının gerçek PostgreSQL 15+ örneğinde çalıştırılması, `:memory:` SQLite varsayılanının üretim/gölge modda yasaklanması, `SELECT ... FOR UPDATE / SKIP LOCKED` ve otomatik yedekleme / felaket kurtarma testleri.
2. **Üretim Python Çalışma Zamanı:** `fastapi`, `uvicorn`, `pydantic`, `pyyaml` paketlerinin kurulması ve `uvicorn backend.app.main:app` arkasında kimlik doğrulama / HTTPS / rate-limit katmanının devreye alınması.
3. **Canlı Veri Sağlayıcı Kimlik Bilgileri:** SEC EDGAR (`User-Agent` + CIK eşlemesi), OHLCV, haber, makro/ekonomik takvim, analist ve lisanslı L1 NBBO/spread akışlarının bağlanması ve PIT `available_at <= decision_time_utc` doğrulaması.
4. **HSM Ed25519 Yetkilendirme:** `HSM_ED25519_CAPABILITY_VERIFIED=False` (mevcut durum simülasyon backend'idir).
5. **7/24 Çalışma Servisi (`EK-P`):** Sürekli ayakta kalan `Scheduler`, `Worker`, `Watchdog`, otomatik yeniden başlatma, alarm ve ev sunucusu (UPS + otomatik başlatma) / VPS kurulumu henüz kodlanmamıştır (`docs/ALWAYS_ON_24_7_ARCHITECTURE.md`).
6. **Uzun Süreli Paper Trading Gölge Çalışması:** Gerçek piyasa verisiyle `PaperTradingGate` sinyal biriktirme ve gerçekleşen dolumlarla `EF` ölçümü (sahte `EF=1.0` yasaktır).
7. **GitHub Uzak Depo Gönderimi:** Bu ortamda GitHub yazma belirteci yoktur; değişikliklerin `PROJECT_OWNER` tarafından manuel incelenip `main` / ilgili dala gönderilmesi gerekir.

### Sonraki Uygulama Sırası (`EK-P.6`)
1. PostgreSQL 15+ gerçek adaptörü ve kalıcı kayıt sistemi.
2. Veri sağlayıcıların gerçek bağlantılarının tamamlanması.
3. AL/SAT taramasının 40 hisse evreniyle uçtan uca çalışması.
4. React arayüzünün statik verilerden tamamen kurtarılması.
5. 7/24 `Scheduler`, `Worker`, `Watchdog` ve otomatik yeniden başlatma.
6. Güvenlik, yedekleme, alarm ve erişim kontrolü.
7. Uzun süreli canlı veriyle Paper/Shadow gölge çalışma.

---

## 6. `PROJECT_OWNER` Kararı Bekleyen Açık Maddeler

| Konu | Mevcut Durum | Gerekli Karar |
|---|---|---|
| **`ODR-03`** (`crowding_score * 10.0`) | `20.31` vs `19.52` açık kalibrasyon farkı (`EK-G.5` 46/47) | Kanonik hedef değerin onaylanması |
| **`ODR-02`, `ODR-04`, `ODR-11`, `ODR-14`, `ODR-15`, `ODR-16`, `ODR-17`** | `null == LOCKED` | Her biri için ayrı yazılı `PROJECT_OWNER` kararı |
| **`GOOGL` Pozisyon Mutabakatı** | Ortalama maliyet & hisse sınıfı (`A/C`) eksik; `16.11` etiketi belirsiz | Broker ekstresinden doğrulama |
| **`ASELS` Mutabakat Farkı** | Hesaplanan vs raporlanan K/Z farkı (`₺19,27`); BIST/TRY `UNIVERSE_EXCLUDED` | Kayıt netleştirmesi |
| **`ACHR` ($2.98) & `TE` ($0.72)** | `MIN_PRICE_USD ($5.00)` kapısı altı | Evren dışı bırakma onayı |
| **Canlı Emir / Faz-2 Özellikleri** | `8/8` kilit kapalı | Gölge çalışma tamamlanmadan açılmaması |

---

## 7. Gölge Çalışma İçin Hızlı Başlangıç (Lokal)

```bash
# Terminal 1 — Python Backend (sıfır harici paketle lokal geliştirme)
python3 -m backend.app.http_server

# veya FastAPI kurulu ortamda:
# uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# Terminal 2 — React Web Arayüzü (Vite /api proxy -> 127.0.0.1:8000)
npm install
npm run dev
```

Onay Alanı (`PROJECT_OWNER`):  
- [ ] Aşama 0–8 yerel kod ve belge teslimatı incelendi  
- [ ] `ODR-03` ve ilgili `ODR` kararları kayda geçirildi  
- [ ] Dış PostgreSQL / veri sağlayıcı / gölge çalışma ortamı hazırlandı  
- [ ] GitHub uzak depo senkronizasyonu manuel tamamlandı  
