# ARFEZ AI v7.1 — Uygulama Geliştirme Yol Haritası (`Faz 1`)

Bu belge, dağınık dokümantasyon ve kopya klasörler temizlendikten sonra **uygulama yazımına doğrudan başlamak için** tek sayfalık teknik haritadır.

> **Kural:** Yeni kod yazarken aynı işlevi yapan ikinci bir motor oluşturulmaz. Önce `arfez_repo/arfez/core/` içindeki mevcut 13 çekirdek modül kullanılır veya sarılır (`ARFEZ_AI_v7.1.md`, `Bölüm 82` & `P.1`).

---

## 1. Çekirdek Python Modülleri → API → Ekran Eşlemesi

| Çekirdek Modül (`arfez_repo/arfez/core/`) | Sorumluluk | Önerilen API Katmanı | Hedef Arayüz Ekranı |
|---|---|---|---|
| `config_loader.py` + `config/thresholds.yaml` | SSOT eşikler & 8 değişmez kilit doğrulaması | `GET /api/config/locks` | Sistem & Kilitler |
| `auth_service.py` | Yetkilendirme ve `nonce`/oturum doğrulaması | `POST /api/auth/*` | Giriş / Oturum |
| `agent_governance.py` | `MANUAL_AGENT_DISPATCH`, `ODR-12`, ajan sınırları | `GET /api/governance/agents` | A0 Görev Dağıtımı |
| `pit_guard.py` | `asof_date` / `published_at` / `available_at` / `revision_no` PIT kontrolü | `POST /api/data/pit-check` | Veri Kalite & PIT |
| `data_sanity_guard.py` | OHLCV / ADV / spread / eksik veri temizlik kapısı | `POST /api/data/sanity` | İzleme Listesi (40 sembol) |
| `financial_engines.py` | Finansal / temel metrik hesapları | `POST /api/analysis/fundamental` | Şirket Analizi |
| `risk_math_engines.py` | VaR, volatilite, korelasyon, stres metrikleri | `POST /api/risk/metrics` | Portföy Risk Paneli |
| `sell_engine.py` | Stop, Profit Floor, Chandelier Exit, SAT kuralları | `POST /api/signals/sell-eval` | Pozisyon & Stop İzleme |
| `rotation_engine.py` | Sermaye rotasyonu *(KİLİTLİ: `ENABLE_CAPITAL_ROTATION=false`)* | `GET /api/rotation/status` | Salt-okunur Kilit Durumu |
| `gates.py` | Fail-closed giriş/veri kalite kapıları | `POST /api/gates/evaluate` | Ön-Kapı Denetimi |
| `portfolio_state_store.py` | Portföy durumu & işlem defteri kalıcılık katmanı | `GET/POST /api/portfolio/*` | Portföy Özeti |
| `pipeline.py` | Uçtan uca değerlendirme hattı | `POST /api/pipeline/run-cycle` | Oturum Çalıştırma (Simülasyon) |
| `_compat.py` | Uyumluluk yardımcıları | *(dahili)* | — |

---

## 2. Önerilen Uygulama Yazma Sırası (Sprint Planı)

1. **Sprint 1 — Çekirdek Servis Katmanı (Read-Only):**
   - `config_loader.py` + `gates.py` + `agent_governance.py` üzerine salt-okunur API sarmalayıcısı kur.
   - `arfez_repo/tests/run_all_tests.py` çıkış kodu ve bilinen `ODR-03` (`19.52` vs `20.31`) testini kayıt altına al (proje sahibi onayı olmadan eşik değiştirme!).
   - Tüm 8 güvenlik kilidinin UI ve API'de `read-only` olarak zorlandığını doğrula.

2. **Sprint 2 — Portföy & PIT Veri Katmanı:**
   - `portfolio_state_store.py` için gerçek veritabanı adaptörü (SQL/PostgreSQL veya proje sahibinin seçeceği kalıcı katman — `INSERT OR REPLACE` yerine append-only audit izi!).
   - `pit_guard.py` + `data_sanity_guard.py` doğrulama uçlarını İzleme Listesi ekranına bağla.

3. **Sprint 3 — Analiz, Risk ve SAT İzleme Ekranları:**
   - `sell_engine.py` ve `risk_math_engines.py` çıktılarını canlı **simülasyon / kağıt işlem (`paper`)** ekranlarında göster.
   - `LIVE_EXECUTION_ALLOWED=false` olduğu sürece hiçbir broker emir uç noktası aktif edilmez.

4. **Sprint 4 — A0–A5 Rapor Arşivi ve Manuel İş Akışı:**
   - `prompts/PROMPT_MANIFEST.json` dosyasını kaynak alarak `MOD 1` (seçici) ve `MOD 2` (`A0 → A1 → A2 → A3 → A4 → A5 → A0 FINAL`) manuel görev zarflarını doğrudan uygulamadan üret.
   - Rapor çıktıları `YYYYMMDD_AGENT_ID_REPORT.md` (ve A0 için `DISPATCH` / `FINAL`) formatıyla arşivlenir.

---

## 3. Bilinen Açık Kararlar (Kod Yazarken Tahminle Doldurma!)
- `ODR-03`: `19.52` vs `20.31` test eşik farkı (`OWNER_DECISION_REQUIRED`).
- `ODR-16`: `RangeProxy` katsayı doğrulaması (`79.1 L5051`).
- `ODR-17`: `KillSwitchEngine.evaluate_cycle` ↔ `Bölüm 80` durum geçişi.
- `ASELS ₺19.27` PnL mutabakatı ve `GOOGL` eksik `avg_cost`/hisse sınıfı.
- `pit_guard` hafta sonu (Pazar) 24 saat bayatlık kuralı.
- `compute_spread_avg` anahtar uyumu (`spread_l1_pct` vs `bid/ask`).

**Kural:** Bu maddelerden herhangi biri `PROJECT_OWNER` kararı olmadan "sessizce" düzeltilmez.
