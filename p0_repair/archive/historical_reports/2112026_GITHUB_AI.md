# ARFEZ AI v7.1 — `A-GITHUB` DIŞ VERİ KAYNAKLARI, 40 SEMBOL `252G` OHLCV, `PIT` VE LİSANS ARAŞTIRMA RAPORU

- **Hedef Rapor Dosyası:** `21122026_A_GITHUB.md` *(GitHub'a yazılmadı; yerel/panel içi kopya)*
- **Çalışma Kimlikleri:**
  - `analysis_id`: `MOD2-INVEST-20261220T211200Z`
  - `session_id`: `ARFEZ-V71-MOD2-21122026-0012`
  - `agent_id`: `A-GITHUB` *(Koşullu veri kaynakları & altyapı araştırması)*
  - `workflow_mode`: `MOD 2 — INVESTMENT_ANALYSIS`
  - `asof_date`: `2026-12-20` *(Son açık NYSE kapanışı: `2026-12-18` Cuma)*
  - `decision_time_utc`: `2026-12-20T21:12:00Z`
  - `retrieved_at_utc`: `2026-12-20T21:53:52Z`
- **Kaynak Dosya Erişim & SHA-256 Envanteri (`OFFICIAL_DOCS` / `LIVE_API_TEST`):**
  - `ARFEZ_AI_v7.1.md`: Yerel salt-okunur SHA-256 `b56e3056d91be2bf9e5c5dd9de6962ce29c0ca4bba8257ed3645aa3dc9c70e2d` (`VERIFIED`); GitHub `contents` boyutu `1.146.163 B`, blob `e9445c36`.
  - `PROMPT_GITHUB.md` (GitHub `main`, `810` satır, `53.026 B`): SHA-256 `0832fad075a017cc0089d1a40a3fe2b26d2e700ca6b42bd3543ba2bdf7b2cfcb` (`VERIFIED`, yerel `arfez_live/PROMPT_GITHUB.md` dosyasından farklı: `PROMPT_VERSION_MISMATCH`).
  - `PROMPT_GITHUB_2.md` (GitHub `main`, `489` satır, `53.587 B`): SHA-256 `0e228efbfb8f639d7aa5e4a165752f7cb185bec2673596ffc00c55000aade6f8` (`VERIFIED`, yalnızca rol sınırı doğrulaması için okundu).
  - `21122026_GOOGLE_AI_3.md` (GitHub `main`): Dizin listesinde `17.170 B` (blob `f6a20671`) göründü ancak doğrudan içerik GET isteği `HTTP 404` döndürdü (`NOT_VERIFIED`).
- **Kesin Rol & Güvenlik Uyum Beyanı:** `ARFEZ` kodları değiştirilmedi, `GITHUB_2` görev alanına girilmedi, API anahtarı satın alınmadı, kalıcı entegrasyon yapılmadı, `S_news`/`VaR/ES`/`ATR`/yatırım eşiği veya `AL/SAT` kararı üretilmedi. `model_independence_status = NOT_INDEPENDENTLY_VERIFIED`.

---

## 1. Görev ve Kapsam (`Bölüm 90` §1–§3)

- **Görev:** `A0` raporunda eksik (`DATA_UNAVAILABLE`) görülen **252 geçerli işlem günlük `OHLCV`**, **20 günlük dolar `ADV`**, **`NBBO/spread`**, **`corporate action`**, **tarihsel portföy değer serisi**, **SEC/haber API'leri**, **5 açık kaynak GitHub projesi**, **lisans/maliyet** ve **`PIT`** uygunluğunun salt-okunur doğrulanması.
- **İncelenen Şartname Bölümleri:** `76.7`, `76.9`, `79.1`, `88–91`, `EK-F` (`config/thresholds.yaml`), `EK-J.6/J.11`, `EK-M` (`ODR-12/16/18`); tarihsel çelişki notu: `36.4 [HISTORICAL_SUPERSEDED — aktif kural değil]`.
- **Korunan Kanonik Kurallar (`CANONICAL_RULE`):** `LIVE_EXECUTION_ALLOWED = false`, `AUTO_EXECUTE_DEFAULT = false`, `MIN_PRICE_USD = $5,00`, `MIN_ADV_USD = $20M`, `MIN_HISTORY_DAYS = 252`, `UNIVERSE_EXCLUDED = ["BIST", "TRY", "OTC", "warrant", "options"]`, `available_at <= decision_time` PIT filtresi, `null == LOCKED`.

---

## 2. 5 Üçüncü Taraf GitHub Projesi İncelemesi (`api.github.com` `LIVE_API_TEST` — `README` / `LICENSE` / Meta)

| Proje | GitHub Adresi | Son Güncelleme | Yıldız / Arşiv | Lisans | Kullandığı Sağlayıcılar | Veri / Kod? | API Key? | ARFEZ İçin Kritik Risk / Sınırlama | Kanıt / Statü |
|---|---|---|---|---|---|---|---|---|---|
| **TickerLake** | `github.com/AndrewFSee/TickerLake` | `2026-11-14` | `2★` / Hayır | **`NO_LICENSE`** (`LICENSE_UNCLEAR`) | `yfinance`, `SEC EDGAR`, `FRED`, `GDELT`, `Finnhub` | Kod + şema (Parquet/DuckDB) | `FRED` & `Finnhub` ücretsiz key; `SEC_USER_AGENT` zorunlu | Lisans yok; `yfinance` ticari kısıtlı; NBBO yok; survivorship-free iddia edilmiş ama çalışma zamanı doğrulanmadı | `LIVE_API_TEST` (meta/README) · `RUNTIME_UNVERIFIED` |
| **financial-ai-dataset** | `github.com/shubandaniil-beep/financial-ai-dataset` | `2026-06-16` | `1★` / Hayır | **`NOASSERTION`** (`LICENSE_UNCLEAR`) | `Yahoo Finance`, `FRED`, `SEC EDGAR XBRL` | Toplama betiği (`collect.py`) | Hayır | Ham veri depoda değil; `Yahoo` ToS riski; NBBO/spread yok; `PIT` revizyon takibi belirsiz | `LIVE_API_TEST` (meta/README) · `RUNTIME_UNVERIFIED` |
| **market-data** | `github.com/melder/market-data` | `2025-11-16` | `1★` / Hayır | **`MIT`** | `Polygon (Massive)`, `Alpha Vantage`, `yfinance`, `SEC`, `CBOE` | CLI toplama kodu | Premium kaynaklar için gerekli | 13 aydır güncellenmemiş; tekil CSV çıktısı; `Polygon` → `Massive` yeniden markalama uyumu kontrol edilmeli | `LIVE_API_TEST` (meta/README) · `RUNTIME_UNVERIFIED` |
| **deanfi-collectors** | `github.com/DeanFinancials/deanfi-collectors` | `2026-12-01` | `5★` / Hayır | **`MIT`** | `Yahoo Finance`, `FRED`, `Finnhub`, `Alpaca`, `SEC EDGAR` | GitHub Actions toplayıcı + `deanfi-data` JSON çıktısı | `FRED`/`Finnhub`/`Alpaca` gerekli | Üçüncü taraf barındırılan JSON (`deanfi-data`) `Yahoo` türevi yeniden dağıtım riski taşır; PIT/revizyon garantisi yok | `LIVE_API_TEST` (meta/README) · `RUNTIME_UNVERIFIED` |
| **eugene-data-labs** | `github.com/Matthew-Anyiam/eugene-data-labs` | `2026-04-06` | `1★` / Hayır | **`NOASSERTION`** (`LICENSE_UNCLEAR`) | SEC / fiyat / teknik / makro (MCP + REST) | Sunucu/altyapı kodu | Sağlayıcıya bağlı (`UNVERIFIED`) | `README` iddiaları bağımsız doğrulanmadı; lisans belirsiz; NBBO ve tarihsel arşiv derinliği `UNVERIFIED` | `LIVE_API_TEST` (meta/README) · `RUNTIME_UNVERIFIED` |

---

## 3. Kimlik, `252G` `OHLCV`, `20G ADV` ve `Corporate Action` Canlı Doğrulaması (`40/40` Sembol)

### Özet Bulgular (`40` Sembol)
- **Geçerli İşlem Günü `>= 252` (`252D_VERIFIED` — Yahoo v8 `2026-12-18` kesitiyle):** **`37 / 40`**
- **`< 252` Geçerli İşlem Günü (`INSUFFICIENT_HISTORY` — `3` Sembol):** `SUNB` (`204` bar, `2026-03-02..2026-12-18`), `DPC` (`124` bar, `2026-06-25..2026-12-18`), `ACCV` (`53` bar, `2026-10-06..2026-12-18`).
- **`20G` Dolar `ADV < $20M` Gözlemi (`3` Sembol):** `BCBP` (`$3,58M`), `YARW` (`$4,10M`), `ACCV` (`$17,05M`).
- **`MIN_PRICE_USD ($5,00)` Altı Gözlem (`2` Sembol):** `ACHR` (`$2,97` Yahoo `12-18` / `$2,98` A0), `TE` (`$0,74` Yahoo `12-18` / `$0,72` A0).
- **`SEC EDGAR company_tickers.json` (`LIVE_API_TEST`, `HTTP 200`, `10.331` kayıt):** `39 / 40` eşleşti; eksik tek sembol `EMXC` (ETF). `MU` (`CIK 0000723125`) `submissions` JSON'unda `2026-12-18` tarihli `S-3ASR` (`acceptanceDateTime = 2026-12-18T00:20:50.000Z`), `10-Q` (`2026-12-18T00:07:14.000Z`) ve `8-K` (`2026-12-17T21:02:00.000Z`) doğrulandı (`FULL_PIT`).
- **Stooq CSV Endpoint (`LIVE_API_TEST`):** `HTTP 200` fakat JavaScript tarayıcı doğrulama HTML'i döndü (`DATA_UNAVAILABLE`).

### Tam `40` Sembol Doğrulama Tablosu (`LIVE_API_TEST` — `retrieved_at = 2026-12-20T21:53:42Z`)

| # | Sembol | `exch` / `cur` | `PROMPT_GH` Ref (`UNKNOWN`) | `A0` `21.12` Fiyat | Yahoo `12-18` Kapanış | Geçerli Bar | Veri Aralığı | `20G ADV` (~$M) | Split / Div (2Y) | `252G` Statü (Yahoo `LIVE_API_TEST`) |
|---:|---|---|---:|---:|---:|---:|---|---:|---:|---|
| 01 | `MU` | `NMS / USD` | 767,30 | 804,22 | 806,37 | 501 | `2024-12-19..2026-12-18` | 30.871,76 | 0 / 8 | `252D_VERIFIED` |
| 02 | `CRM` | `NYQ / USD` | 159,99 | 158,40 | 157,66 | 501 | `2024-12-19..2026-12-18` | 1.813,10 | 0 / 9 | `252D_VERIFIED` |
| 03 | `COF` | `NYQ / USD` | 164,00 | 171,65 | 170,95 | 501 | `2024-12-19..2026-12-18` | 854,83 | 0 / 8 | `252D_VERIFIED` |
| 04 | `ETR` | `NYQ / USD` | 100,44 | 103,16 | 103,16 | 501 | `2024-12-19..2026-12-18` | 429,31 | 0 / 8 | `252D_VERIFIED` |
| 05 | `SUNB` | `NYQ / USD` | 76,67 | 80,90 | 81,97 | **204** | `2026-03-02..2026-12-18` | 297,68 | 0 / 3 | **`INSUFFICIENT_HISTORY`** |
| 06 | `CCJ` | `NYQ / USD` | 63,82 | 67,77 | 67,80 | 501 | `2024-12-19..2026-12-18` | 209,80 | 0 / 2 | `252D_VERIFIED` |
| 07 | `CRWV` | `NMS / USD` | 42,22 | 56,47 | 55,51 | 435 | `2025-03-28..2026-12-18` | 2.801,24 | 0 / 0 | `252D_VERIFIED` |
| 08 | `ITT` | `NYQ / USD` | 218,68 | 229,15 | 228,48 | 501 | `2024-12-19..2026-12-18` | 244,35 | 0 / 8 | `252D_VERIFIED` |
| 09 | `LNT` | `NMS / USD` | 69,97 | 69,33 | 69,33 | 501 | `2024-12-19..2026-12-18` | 188,41 | 0 / 8 | `252D_VERIFIED` |
| 10 | `CG` | `NMS / USD` | 35,24 | 37,27 | 37,27 | 501 | `2024-12-19..2026-12-18` | 159,44 | 0 / 8 | `252D_VERIFIED` |
| 11 | `BWA` | `NYQ / USD` | 46,95 | 49,22 | 49,22 | 501 | `2024-12-19..2026-12-18` | 143,49 | 0 / 8 | `252D_VERIFIED` |
| 12 | `TTMI` | `NMS / USD` | 60,44 | 75,70 | 75,48 | 501 | `2024-12-19..2026-12-18` | 226,09 | 0 / 0 | `252D_VERIFIED` |
| 13 | `BGC` | `NMS / USD` | 10,13 | 10,69 | 10,69 | 501 | `2024-12-19..2026-12-18` | 34,67 | 0 / 8 | `252D_VERIFIED` |
| 14 | `ALH` | `NYQ / USD` | 25,57 | 26,98 | 26,98 | 301 | `2025-10-09..2026-12-18` | 62,43 | 0 / 0 | `252D_VERIFIED` |
| 15 | `GLXY` | `NMS / USD` | 8,90 | 11,00 | 10,88 | 401 | `2025-05-16..2026-12-18` | 109,44 | 0 / 0 | `252D_VERIFIED` |
| 16 | `NATL` | `NYQ / USD` | 48,48 | 49,95 | 49,95 | 501 | `2024-12-19..2026-12-18` | 45,41 | 0 / 0 | `252D_VERIFIED` |
| 17 | `CENX` | `NMS / USD` | 25,99 | 26,87 | 26,87 | 501 | `2024-12-19..2026-12-18` | 48,32 | 0 / 0 | `252D_VERIFIED` |
| 18 | `ACCV` | `NMS / USD` | 11,24 | 14,14 | 14,14 | **53** | `2026-10-06..2026-12-18` | **17,05** | 0 / 0 | **`INSUFFICIENT_HISTORY`** |
| 19 | `SONO` | `NMS / USD` | 17,32 | 20,00 | 19,82 | 501 | `2024-12-19..2026-12-18` | 35,29 | 0 / 0 | `252D_VERIFIED` |
| 20 | `RUN` | `NMS / USD` | 6,99 | 8,16 | 8,13 | 501 | `2024-12-19..2026-12-18` | 63,76 | 0 / 0 | `252D_VERIFIED` |
| 21 | `YARW` | `NCM / USD` | 15,87 | 15,68 | 15,84 | 501 | `2024-12-19..2026-12-18` | **4,10** | **1 / 1** | `252D_VERIFIED` *(CA+ADV uyarısı)* |
| 22 | `INTC` | `NMS / USD` | 52,81 | 58,86 | 58,80 | 501 | `2024-12-19..2026-12-18` | 6.257,92 | 0 / 0 | `252D_VERIFIED` |
| 23 | `XEL` | `NMS / USD` | 77,69 | 78,04 | 77,96 | 501 | `2024-12-19..2026-12-18` | 697,85 | 0 / 8 | `252D_VERIFIED` |
| 24 | `MCHP` | `NMS / USD` | 57,46 | 64,84 | 64,51 | 501 | `2024-12-19..2026-12-18` | 1.109,47 | 0 / 8 | `252D_VERIFIED` |
| 25 | `AEE` | `NYQ / USD` | 105,31 | 106,72 | 106,72 | 501 | `2024-12-19..2026-12-18` | 273,84 | 0 / 8 | `252D_VERIFIED` |
| 26 | `CLS` | `NYQ / USD` | 208,00 | 245,42 | 243,80 | 501 | `2024-12-19..2026-12-18` | 622,21 | 0 / 0 | `252D_VERIFIED` |
| 27 | `EMXC` | `NGM / USD` | 79,46 | 83,54 | 83,54 | 501 | `2024-12-19..2026-12-18` | 271,84 | 0 / 4 | `252D_VERIFIED` *(ETF / SEC yok)* |
| 28 | `TPG` | `NMS / USD` | 42,59 | 45,95 | 45,95 | 501 | `2024-12-19..2026-12-18` | 119,85 | 0 / 8 | `252D_VERIFIED` |
| 29 | `CRBG` | `NYQ / USD` | 30,16 | 31,09 | 31,63 | 501 | `2024-12-19..2026-12-18` | 176,77 | 0 / 8 | `252D_VERIFIED` |
| 30 | `OGE` | `NYQ / USD` | 49,58 | 49,40 | 49,40 | 501 | `2024-12-19..2026-12-18` | 98,75 | 0 / 8 | `252D_VERIFIED` |
| 31 | `AA` | `NYQ / USD` | 34,15 | 36,34 | 36,12 | 501 | `2024-12-19..2026-12-18` | 166,42 | 0 / 8 | `252D_VERIFIED` |
| 32 | `VRNS` | `NMS / USD` | 49,58 | 49,71 | 49,87 | 501 | `2024-12-19..2026-12-18` | 233,67 | 0 / 0 | `252D_VERIFIED` |
| 33 | `DPC` | `NYQ / USD` | 34,66 | 36,11 | 36,11 | **124** | `2026-06-25..2026-12-18` | 48,52 | 0 / 0 | **`INSUFFICIENT_HISTORY`** |
| 34 | `SYNA` | `NMS / USD` | 109,65 | 118,15 | 117,80 | 501 | `2024-12-19..2026-12-18` | 185,74 | 0 / 0 | `252D_VERIFIED` |
| 35 | `ABCL` | `NMS / USD` | 10,62 | 11,78 | 11,70 | 501 | `2024-12-19..2026-12-18` | 27,23 | 0 / 0 | `252D_VERIFIED` |
| 36 | `ACHR` | `NYQ / USD` | 2,98 | 2,98 | 2,97 | 501 | `2024-12-19..2026-12-18` | 76,15 | 0 / 0 | `252D_VERIFIED` *(<$5 kapısı)* |
| 37 | `PAYO` | `NGM / USD` | 7,20 | 7,15 | 7,22 | 501 | `2024-12-19..2026-12-18` | 25,00 | 0 / 0 | `252D_VERIFIED` |
| 38 | `BXMT` | `NYQ / USD` | 10,18 | 10,73 | 10,73 | 501 | `2024-12-19..2026-12-18` | 39,04 | 0 / 8 | `252D_VERIFIED` |
| 39 | `TE` | `NYQ / USD` | 1,04 | 0,72 | 0,74 | 501 | `2024-12-19..2026-12-18` | 35,46 | 0 / 0 | `252D_VERIFIED` *(<$5 kapısı)* |
| 40 | `BCBP` | `NGM / USD` | 8,00 | 8,04 | 8,04 | 501 | `2024-12-19..2026-12-18` | **3,58** | 0 / 6 | `252D_VERIFIED` *(ADV uyarısı)* |

---

## 4. Sağlayıcı Karşılaştırması (`OFFICIAL_DOCS` / `WEB_SEARCH_GROUNDING`)

| Sağlayıcı | Veri Katmanı | Ücretsiz / Ücretli Paket | Tarihsel Derinlik & `NBBO` | `PIT` / Zaman Damgası | Ticari / Saklama Lisansı | Kanıt / Statü |
|---|---|---|---|---|---|---|
| **SEC EDGAR** (`data.sec.gov`) | `10-K/Q`, `8-K`, `S-3`, XBRL, Insider | `FREE` (`10 req/sn`) | Çok yıllı · `NBBO`: yok | **`FULL_PIT`** (`acceptanceDateTime` UTC) | Kamuya açık kamu verisi | `LIVE_API_TEST` (`VERIFIED`) |
| **Yahoo Finance / `yfinance`** | Günlük `OHLCV`, `div/splits` | `FREE` (resmî API yok) | 20+ yıl · `NBBO`: yok | `PARTIAL_PIT` | **Ticari / yeniden dağıtım yasak** | `LIVE_API_TEST` + `WEB_SEARCH_GROUNDING` |
| **Stooq** | EOD `OHLCV` | `FREE` (web) | Uzun tarihçe · `NBBO`: yok | `NOT_VERIFIED` | `NOT_PUBLICLY_DISCLOSED` | `LIVE_API_TEST` (**JS engelli**) |
| **Massive** *(Polygon.io)* | `OHLCV`, `CA`, **`NBBO`**, Trades | `$0` / `$29` / `$79` / **`$199/ay`** | 20+ yıl · **`NBBO`: VAR** (`$199/ay` Adv) | `PARTIAL_PIT` | Ticari yeniden dağıtım `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Tiingo** | `EOD OHLCV`, CA, Temel, IEX | Free / **`$30/ay`** / **`$50/ay`** | 30+ yıl EOD · Tam `NBBO`: yok | `PARTIAL_PIT` | İç ticari kullanım `$50/ay` ile açık | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Alpha Vantage** | `OHLCV`, göstergeler, opsiyon | Free (`25/g`) / **`$49,99–$249,99/ay`** | Çok yıllı · `NBBO`: yok | `PARTIAL_PIT` | Ticari `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **EODHD** | Global `OHLCV`, CA, Temel | Free (`20/g`) / **`$19,99–$59,99/ay`** | Global 70+ borsa · `NBBO`: yok | `PARTIAL_PIT` | Ticari `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **FMP** | `OHLCV`, `SEC` XBRL, oranlar | Free (`250/g`) / **`$19–$149/ay`** | Çok yıllı · `NBBO`: yok | `PARTIAL_PIT` | Alt paketler kişisel kullanım | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Finnhub** | Modüler fiyat/temel/haber | Free (`60/dk`) / **`$49,99–$199,99/ay`** | Modüle bağlı · `NBBO`: yok | `PARTIAL_PIT` | Alt paketler kişisel kullanım | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Databento** | Ham `L1/L2/L3`, `MBP-1`, Sentetik `NBBO` | Tarihsel `$/GB` (`$125` kredi) / Canlı `$199+/ay` | Derin tick · **`NBBO`: VAR** | **`FULL_PIT`** (nanosecond `ts_recv`) | `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Alpaca** | `IEX` / SIP `OHLCV` & Quote | Basic `$0` (`IEX`) / **`~$99/ay`** (SIP) | Çok yıllı · SIP quote (`$99/ay`+) | `PARTIAL_PIT` | Hesap/sözleşmeye bağlı | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **GDELT DOC API** | Küresel açık web haber | `FREE` | Kayan pencere / BigQuery | `PARTIAL_PIT` | Açık kaynak / link | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Benzinga News** | Kurumsal finansal haber | AWS Basic `FREE` / Add-on **`~$99/ay`** | Arşivli, ticker etiketli | `FULL_PIT` (`QUOTE_REQUIRED`) | `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **NewsAPI.org** | Genel haber | Dev `$0` / Business **`$449/ay`** / Adv **`$1.749/ay`** | `5Y` (`Business`) | `PARTIAL_PIT` | Dev ticari yasak | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |
| **Nasdaq Data Link** | Curated EOD / kurumsal | Açık set `FREE` / Premium `QUOTE_REQUIRED` | Sete bağlı | Sete bağlı | `QUOTE_REQUIRED` | `WEB_SEARCH_GROUNDING` · `API_ACCESS_UNVERIFIED` |

---

## 5. `3` Uygulanabilir Mimari Kombinasyon & `Bölüm 90` Açık Kararlar

1. **Seçenek A — Ücretsiz / Araştırma (`$0/ay`):** `SEC EDGAR` + `GDELT` + `Tiingo Free` *(NBBO yok)*.
2. **Seçenek B — Düşük Maliyetli / Sağlam EOD (`$30–$50/ay`):** `Tiingo Power/Commercial` + `SEC EDGAR` + opsiyonel `EODHD ($19,99/ay)` + `GDELT` *(NBBO yok)*.
3. **Seçenek C — Kurumsal / Tam `NBBO` (`$199+/ay` veya `$/GB`):** `Massive Advanced ($199/ay)` veya `Databento ($/GB)` + `SEC EDGAR` + `Benzinga (~$99/ay)`.

- **Açık Kararlar (`OWNER_DECISION_REQUIRED`):** Sağlayıcı bütçe seçimi (`A/B/C`), `SUNB`/`DPC`/`ACCV` (`<252G`) politikası, `SPREAD_PROXY_MODE` (`ODR-16`), GitHub `21122026_GOOGLE_AI_3.md` `HTTP 404` kontrolü.
- **Durum Etiketleri:** `VERIFIED` · `NOT_VERIFIED` · `API_ACCESS_UNVERIFIED` · `DATA_UNAVAILABLE` · `RUNTIME_UNVERIFIED` · `TEST_NOT_RUN` · `SPEC_CONFLICT` · `OWNER_DECISION_REQUIRED` · `CANONICAL_RULE`.
