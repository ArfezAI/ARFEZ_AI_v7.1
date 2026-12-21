# ARFEZ AI v7.1 — Uygulama Geliştirme Deposu

> **Tek Bağlayıcı Şartname (SSOT):** [`ARFEZ_AI_v7.1.md`](./ARFEZ_AI_v7.1.md) *(7/24 çalışma eki: `EK-P`)*  
> **SSOT Eşikler & Kilitler:** [`arfez_repo/config/thresholds.yaml`](./arfez_repo/config/thresholds.yaml)  
> **Mimari Plan:** [`docs/TECHNICAL_ARCHITECTURE_AND_GAP_PLAN.md`](./docs/TECHNICAL_ARCHITECTURE_AND_GAP_PLAN.md)  
> **7/24 İşletim Mimarisi:** [`docs/ALWAYS_ON_24_7_ARCHITECTURE.md`](./docs/ALWAYS_ON_24_7_ARCHITECTURE.md)  
> **Aşama 8 Kabul Listesi:** [`docs/STAGE8_ACCEPTANCE_CHECKLIST.md`](./docs/STAGE8_ACCEPTANCE_CHECKLIST.md)  
> **Çalışma Modu:** `MANUAL_AGENT_DISPATCH` · `auto_orchestration: DISABLED` · **Nihai Yetki:** `PROJECT_OWNER`

---

## Temiz Klasör Haritası (Tek Kaynak İlkesi)

```text
ARFEZ_AI_v7.1/
├── README.md                    # Bu başlangıç rehberi
├── ARFEZ_AI_v7.1.md             # TEK bağlayıcı ana şartname (EK-N.1 güncel)
├── src/                         # Aktif web uygulaması (React + TypeScript + Vite + Tailwind)
│   ├── api/arfezApi.ts          #   Tipli /api/* istemcisi (çevrimdışı dürüst uyarı)
│   └── components/              #   5 ekran (Portföy, 40 Hisse, Görev Dağıtımı, Kilitler, Rapor)
├── backend/                     # Modüler Python API katmanı (arfez_repo çekirdeğini sarmalar)
│   ├── app/                     #   contracts, data_assembler, buy_scanner, cycle_service,
│   │                            #   portfolio_service, evaluation_service, agent_archive_service,
│   │                            #   security.py (Bearer/RBAC/CORS/rate-limit), db/, ops/,
│   │                            #   providers/, services.py, http_server.py, main.py (FastAPI)
│   ├── migrations/              #   0001 (şema), 0002 (parity/indeks), 0003 (7/24 jobs & ops)
│   ├── Dockerfile               #   Üretim/gölge non-root konteyner imajı
│   └── tests/                   #   Aşama 1–6 + Görev 1 + K-1..K-6 (50 OK, 1 canlı PG skipped)
├── docker-compose.yml           # postgres:15 + migrate + api + worker (restart: unless-stopped)
├── ops/                         # windows_start_arfez.ps1, backup_postgres.sh
├── public/downloads/            # İndirilebilir paketler (P0 ZIP, arfez_repo ZIP, manifest, rapor)
├── arfez_repo/                  # TEK kanonik Python motoru (salt okunur çekirdek)
│   ├── arfez/core/              #   13 çekirdek modül (sell, risk, pit, gates, pipeline, vb.)
│   ├── config/thresholds.yaml   #   EK-F SSOT eşikleri ve 8 güvenlik kilidi
│   ├── tests/                   #   Doğrulama ve senaryo test paketi (104/105; 1 bilinen ODR-03)
│   └── reports/                 #   VERIFICATION_EVIDENCE.json ve kanıt raporları
├── prompts/                     # TEK güncel ajan prompt seti (v7.1-SYNC-2026-12-21-P0)
│   ├── PROMPT_MANIFEST.json     #   8/8 SHA-256 doğrulama manifesti
│   └── PROMPT_A0..A5.md, PROMPT_GITHUB.md, PROMPT_GITHUB_2.md
└── docs/                        # Dokümantasyon, kabul listesi ve tarihsel arşiv
    ├── TECHNICAL_ARCHITECTURE_AND_GAP_PLAN.md
    ├── ALWAYS_ON_24_7_ARCHITECTURE.md
    ├── STAGE8_ACCEPTANCE_CHECKLIST.md
    ├── APP_BUILD_ROADMAP.md
    ├── 20261221_P0_REPAIR_FINAL_REPORT.md
    ├── ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md
    ├── ARFEZ_AI_v7.0.md         # Tarihsel v7.0 (salt okunur)
    └── archive/                 # 9 tarihsel ajan raporu ve eski taslaklar
```

---

## Hızlı Başlangıç

### 1. Python Backend (`/api/*`)
```bash
# Ek paket gerektirmeden yerel geliştirme sunucusu (port 8000):
python3 -m backend.app.http_server

# FastAPI + uvicorn kurulu üretim/staging ortamında:
# uvicorn backend.app.main:app --host 0.0.0.0 --port 8000

# 7/24 PostgreSQL 15 + API + Worker (Docker Compose; .env gereklidir):
# cp .env.example .env  # POSTGRES_PASSWORD, ARFEZ_API_TOKEN, ARFEZ_ADMIN_TOKEN doldurun
# docker compose up -d --build
```

### 2. Web Arayüzü (React + Vite)
```bash
npm install
npm run dev      # http://localhost:3000 (/api -> 127.0.0.1:8000 proxy)
npm run lint     # tsc --noEmit
npm run build    # dist/ üretim derlemesi
```

### 3. Test ve Doğrulama Komutları
```bash
# Backend test paketleri (50 geçti, 1 canlı PG testi skipped/NOT_VERIFIED)
python3 -m unittest backend/tests/test_stage1_backend.py backend/tests/test_stage2_providers.py backend/tests/test_stage3_cycle.py backend/tests/test_stage4_portfolio_risk.py backend/tests/test_stage5_evaluation_paper.py backend/tests/test_stage6_agent_archive.py backend/tests/test_task1_postgres_persistence.py backend/tests/test_closure_k1_k6.py -v

# Kanonik Python çekirdek testleri (104/105 OK · 1 bilinen ODR-03 farkı)
(cd arfez_repo && python3 -m tests.run_all_tests)
```

---

## Mevcut Sınırlar ve Dürüst Kapsam

- **Doğrulanan kapsam:** Yerel Python 3.11 + SQLite simülasyonu, `backend/` testleri (`50 OK / 1 skipped`), `arfez_repo/` testleri (`104/105`), `prompts/` SHA-256 manifesti (`8/8`), `ARFEZ_ENV=shadow` fail-closed `DEGRADED_HALT` / `503 AUTH_NOT_CONFIGURED` korumaları ve React/TypeScript derlemesi (`npm run lint` + `npm run build`).
- **Kodlanan ancak dış ortam bekleyenler:** PostgreSQL 15+ adaptörü (`psycopg` v3 havuzu, `0001`–`0003` migration, `save_canonical_snapshot`, `CORRECTED`/`BUSTED` fill düzeltmesi), `security.py` (Bearer/RBAC/CORS allowlist/rate-limit), `ops/` (`JobScheduler`, `JobWorker`, `Watchdog`, `runner.py`) ve `docker-compose.yml` bu konteynerde canlı PostgreSQL/Docker olmadığından uçtan uca canlı olarak `NOT_VERIFIED` durumundadır.
- **Kısmi/eksik kalanlar:** `OverviewTab` ve `WatchlistTab` ana rakam/fiyat tablolarında hâlâ referans oturum verisi (`PORTFOLIO_SNAPSHOT` / `WATCHLIST_40`) gösterir (sahte canlı fiyat üretilmemesi için). Dış veri sağlayıcı kimlik bilgileri (SEC EDGAR, OHLCV, Haber, Makro, Analist, lisanslı L1 NBBO), donanımsal HSM Ed25519, uzun süreli Paper Trading gölge çalışması ve uzak GitHub depo senkronizasyonu kullanıcı ortamında tamamlanmalıdır.

---

## Değişmez Güvenlik ve Faz Kilitleri (8/8)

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
- `ODR-01`–`ODR-18` ve yatırım formülleri/eşikleri yalnızca `PROJECT_OWNER` onayıyla değişir.
- Canlı emir gönderimi ve otomatik ajan orkestrasyonu kapalıdır.
