# ARFEZ AI v7.1 — 7/24 Sürekli Çalışma ve İşletim Mimarisi Tasarımı

> **Bağlayıcı Şartname Karşılığı:** [`ARFEZ_AI_v7.1.md` — `EK-P`](../ARFEZ_AI_v7.1.md)  
> **Durum:** `ARCHITECTURE_SPECIFICATION` *(kodlanmış çalışan 7/24 daemon/scheduler henüz mevcut değildir)*  
> **Değişmez Kural:** Yatırım formülleri, `EK-F` eşikleri, `ODR-01`–`ODR-18` ve 8/8 güvenlik kilidi korunur.

---

## 1. İki Farklı Kavramın Net Ayrımı

| Kavram | Anlamı | Ne Değildir? |
|---|---|---|
| **7/24 Açık Servis (`Always-On`)** | API, PostgreSQL, Scheduler, Worker, Risk Watchdog ve Monitoring sürekli ayakta kalır; kesinti/restart sonrası otomatik başlar | Kesintisiz alım-satım yapmak değildir |
| **7/24 Planlı İş Yürütme** | Görevler borsa takvimine (NYSE/NASDAQ seans saatleri + tatiller) ve bakım penceresine göre otomatik yürütülür | Kapalı piyasada yapay fiyat veya `A0–A5` otomatik ajan zinciri değildir |

---

## 2. Hedef Bileşen ve İş Akışı Mimarisi

```text
[Bilgisayar / Telefon — React Web Arayüzü]
                 │ HTTPS + Auth/RBAC
      [API Sunucusu — FastAPI + uvicorn]
                 │
   ┌─────────────┴───────────────────────────────────────────┐
   │              7/24 ARFEZ Çalışma Servisi                 │
   │  1. Scheduler    : Takvim bazlı idempotent iş üretir    │
   │  2. Worker       : SKIP LOCKED ile kuyruktan iş alır    │
   │  3. Risk Watchdog: Kilit, heartbeat & KillSwitch denetimi│
   │  4. Monitoring   : Metrik, log, alarm & günlük rapor    │
   └─────────────┬───────────────────────────────────────────┘
                 │
     [PostgreSQL 15+ Kalıcı Veritabanı]
     - canonical_snapshots / canonical_market_records
     - forecasts / decision_snapshots / order_intents / fill_ledger
     - positions / cash_ledger / audit_trail (append-only SHA-256)
     - paper_gate_signals / agent_reports / auth_nonces
     - scheduled_jobs & job_runs (eklenecek 7/24 kuyruk tabloları)
```

---

## 3. Mevcut Kod ↔ 7/24 Hedef Fark Özeti (`2026-12-21`)

| Katman | Mevcut Durum | 7/24 İçin Gerekli İş |
|---|---|---|
| **Veritabanı** | `PortfolioLedgerService` varsayılanı `:memory:` SQLite (`backend/app/portfolio_service.py:65`); `0001_arfez_v71_postgres_schema.sql` hazır | Canlı PostgreSQL 15+ adaptörü; `:memory:` varsayılanının üretim/gölge modda yasaklanması |
| **Veri Sağlayıcılar** | 6 adaptör sınıfı mevcut (fail-closed); OHLCV/SEC canlı doğrulama ve Haber/Makro/Analist/NBBO canlı eşlemeleri bekliyor | Lisanslı bağlantılar, retry/rate-limit, `available_at` PIT doğrulaması |
| **AL / SAT Tarama** | `BuyScannerService` + `UnifiedCycleService` birim/entegrasyon testli | 40 hisse evreniyle gerçek veri üzerinden uçtan uca zamanlanmış çalıştırma |
| **React Arayüzü** | Görev dağıtımı, arşiv ve kilitlerde API bağlı; `OverviewTab` ve `WatchlistTab` ana rakamlarda hâlâ statik oturum verisi gösteriyor | Statik `PORTFOLIO_SNAPSHOT` ve `WATCHLIST_40` bağımlılığının tamamen kaldırılması |
| **7/24 Daemon** | Henüz yok (`http_server.py` / `main.py` yalnızca API sunucusudur) | `Scheduler`, `Worker`, `Watchdog`, `job_runs` tablosu ve otomatik restart |
| **İzleme & Güvenlik** | Yerel test ve audit zinciri mevcut; merkezi alarm/yedek/RBAC yok | Auth/RBAC, şifreli secret yönetimi, `pg_dump` yedekleme ve kesinti alarmları |

---

## 4. İş Kuyruğu ve Güvenilirlik Kuralları

1. **İdempotent İş Anahtarı:** Her planlı iş `job_key = (job_type, market_date, window_id)` ile tekil kaydedilir. Servis yeniden başlarsa aynı pencere ikinci kez işlenmez.
2. **Atomik Kilitleme:** Birden fazla worker çalışsa bile PostgreSQL `SELECT ... FOR UPDATE SKIP LOCKED` ile aynı işi iki worker birden almaz.
3. **Fail-Closed Davranış:**
   - `config_hash` veya 8 güvenlik kilidinden herhangi biri uyuşmazsa `Worker` **tüm tarama görevlerini durdurur** ve kritik alarm üretir.
   - `PostgreSQL` erişilemezse **hiçbir işlem bellek-içi (`:memory:`) yedek moda düşmez**; servis `DEGRADED / HALT` durumuna geçer.
   - `LATCHED` durumundaki Kill Switch yalnızca yetkili `PROJECT_OWNER` prosedürüyle sıfırlanır; yeniden başlatma veya yeni hafta kilidi açmaz.
4. **Sınırlı Yeniden Deneme & Dead-Letter:** Geçici ağ/429 hataları üstel bekleme (`exponential backoff`) ile en fazla belirlenen sayıda denenir; başarısız işler `DEAD_LETTER` durumuna alınıp alarm gönderilir (veri uydurma/sessiz atlama yoktur).

---

## 5. Ev Bilgisayarı → VPS İşletim Kontrol Listesi

### Ev Bilgisayarı (Başlangıç Aşaması)
- [ ] Uyku modu, ekran kapanma sonrası askıya alma ve otomatik agresif yeniden başlatma kapalı
- [ ] Elektrik kesintisine karşı **UPS** (en az kontrollü kapatma süresi sağlayacak kapasite)
- [ ] Bilgisayar açıldığında servislerin otomatik başlaması (Docker Desktop/WSL2 `restart: unless-stopped` veya işletim sistemi servis yöneticisi)
- [ ] İnternet kopması ve yeniden bağlanma sonrası `Watchdog` sağlık kurtarma testi
- [ ] Yerel ağ dışından erişim gerekiyorsa doğrudan port açmak yerine **VPN** (örn. Tailscale/WireGuard) + HTTPS
- [ ] Günlük otomatik `pg_dump` yedeği ve ayrı disk/buluta şifreli kopya (aylık geri yükleme tatbikatı)

### İleride VPS'e Geçiş
- [ ] Aynı Docker Compose / konteyner imajı + ortam değişkenleri (`.env` dışarıdan secret olarak)
- [ ] Ters vekil (`Caddy`/`Nginx`) ile TLS sertifikası, rate-limit ve güçlü kimlik doğrulama
- [ ] Merkezi log saklama ve kesinti/heartbeat alarmı (e-posta / Telegram / webhook)

---

## 6. Öncelikli 7 Adımlı Uygulama Sırası

1. **PostgreSQL 15+ gerçek adaptörü ve kalıcı kayıt sistemi** (`:memory:` varsayılanının kaldırılması, migration, `audit_chain` kalıcılığı).
2. **Veri sağlayıcıların gerçek bağlantılarının tamamlanması** (OHLCV, SEC, Haber, Makro, Analist, lisanslı L1 NBBO).
3. **AL/SAT taramasının 40 hisse evreniyle uçtan uca çalışması.**
4. **Arayüzün statik verilerden tamamen kurtarılması** (`OverviewTab` ve `WatchlistTab` dahil).
5. **7/24 `Scheduler`, `Worker`, `Watchdog` ve otomatik yeniden başlatma.**
6. **Güvenlik, yedekleme, alarm ve erişim kontrolü.**
7. **Uzun süreli canlı veriyle Paper/Shadow gölge çalışma.**

---

## 7. Yasak Sınırlar (Değişmez)

- `LIVE_EXECUTION_ALLOWED=false`, `AUTO_EXECUTE_DEFAULT=false`
- `MANUAL_AGENT_DISPATCH` ve `auto_orchestration: DISABLED`
- `A0–A5` uzman rapor zinciri kullanıcı tetiklemesi olmadan otomatik çalıştırılmaz
- `EF=1.0`, eksik NBBO spread veya uydurma canlı fiyat kesinlikle üretilmez
