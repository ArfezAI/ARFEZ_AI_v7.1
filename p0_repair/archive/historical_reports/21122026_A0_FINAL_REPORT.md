# ARFEZ AI v7.1 — A0 GOOGLE AI_3 NİHAİ RAPORU (MOD 2 — INVESTMENT_ANALYSIS · ÇAPRAZ DENETİM & KARAR MATRİSİ)

**Kimlik & Yetki Özeti:** `agent_id: A0` (`GOOGLE AI_3` — Koordinatör & Nihai Çapraz Denetçi) | `architecture: MULTI_AGENT_SPECIALIST_MODEL` | `dispatch: MANUAL_AGENT_DISPATCH` | `normative_authority: PROJECT_OWNER` | `analysis_id: MOD2-INVEST-20261220T211200Z` | `session_id: ARFEZ-V71-MOD2-21122026-0012` | `decision_time_utc: 2026-12-20T21:12:00Z` | `asof_date: 2026-12-20` *(son açık NYSE kapanışı: `2026-12-18 21:00:00Z`)* | `report_date_trt: 21122026` | `workflow_status: PARTIALLY_COMPLETED` | `final_action_verdict: NO_NEW_BUYS / WAIT_OWNER_REVIEW` | `model_independence_status: NOT_INDEPENDENTLY_VERIFIED — ODR-12`

**Kanonik Kaynaklar:** `ARFEZ_AI_v7.1.md` (`1,146,163 B` GitHub `main` / `1,144,610 B` yerel `b56e3056…`), `PROMPT_GOOGLE_AI_3.md` (`534` satır, `79,474 B`, SHA-256: `476de1e84fba68e7…`), `thresholds.yaml` (`530` satır, `034f8d6c…`).

---

## 7.1. Oturum, Merkezi Veri Paketi ve PIT / Mod Özeti
- **Oturum Uyumu:** Tüm `8/8` canlı GitHub `main` dosyası `analysis_id: MOD2-INVEST-20261220T211200Z`, `session_id: ARFEZ-V71-MOD2-21122026-0012`, `asof_date: 2026-12-20` ve `decision_time_utc: 2026-12-20T21:12:00Z` kimlikleriyle **`100%` eşleşmiştir** *(yalnızca `2112026_GOOGLE_AI_0.md` ilk dağıtım dosyasında açık `NOT_INDEPENDENTLY_VERIFIED` ibaresi eksiktir)*.
- **Pazar Günü / `24s` `STALE` Notu:** `2026-12-20T21:12:00Z` Pazar günü olduğundan son açık NYSE kapanışı (`2026-12-18T21:00:00Z`) **`48.2` saat** yaşlıdır (`pit_guard.py` varsayılan `24.0s` eşiği işlem takvimi olmadan `STALE` üretir).
- **Sağlayıcı Erişimi:** `SEC EDGAR` (`40/41` canlı), `Yahoo Finance v8` (`41/41` `A2` önbelleği — **`RESEARCH_ONLY / PARTIAL_PIT / LICENSE_BLOCKED_PROD`**, `A3/A4` yeniden çekiminde **`HTTP 429`**!), `arfez_repo` canlı Python testleri (`104/105`, `SellEngine`, `VarEsEngine`, `KillSwitchEngine`), web makro/teknik doğrulama (`SOURCE_VALUE_ONLY`).

## 7.2. Kaynak Envanteri, `12` Zorunlu Veri Alanı ve Kalite Durumu (`Bölüm 76.9` & `89.3`)
- **Tamamlanan/Doğrulanan Kaynaklar:** `SEC EDGAR` (`company_tickers`, `submissions`, `companyfacts` — `0 PIT_VIOLATION`), `A2` `2Y` `OHLCV` önbelleği (`41/41`), `Fed/ECB/BoJ` resmi Aralık 2026 politika kararları (`VERIFIED`).
- **Eksik / `DATA_UNAVAILABLE` Kaynaklar:** Lisanslı `OHLCV` (`SPLIT_ADJUSTED_CLOSE`), `L1 NBBO` (`bid/ask`), `252G` gerçek portföy NAV/FX/işlem serisi, `60G` ham getiri korelasyon matrisi (`HTTP 429`), `DCF/WACC/S_news`, `NH-NL/VIX3M`, eğitilmiş `ML 1D/5D/20D` modeli, `GOOGL` `avg_cost`/hisse sınıfı/adet/`position_type`.
- **Kalite Etiketi Uyuşmazlığı (`SPEC_CONFLICT`):** `quality_status` (`7` etiket) vs `EK-O.1.4 field_quality` (`6` etiket) ve `79B.4` vs `80A.4` (`DELAYED`).

## 7.3. Üç Katmanlı Kilit ve Statik vs Runtime Doğrulama Tablosu (`§2.1`)

| Parametre / Kilit | Katman | Değer | Statik | Runtime / Test |
|---|---|---|---|---|
| `LIVE_EXECUTION_ALLOWED` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `AUTO_EXECUTE_DEFAULT` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `PHASE_1_CORE_ONLY` | 8 Değişmez Kilit | **`true`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_PYRAMIDING` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_ASYMMETRIC_TPSL` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `VERIFIED` *(ODR-03 `20.31 ≠ 19.52`)* |
| `ENABLE_CAPITAL_ROTATION` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_S_VOLUME_INST` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_S_VALUATION` | 8 Değişmez Kilit | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_CHANDELIER_EXIT` | 4 Faz-1 Bayrağı | **`true`** | `CANONICAL_RULE` | `VERIFIED_PYTHON` *(izole)* |
| `ENABLE_PROFIT_FLOOR` | 4 Faz-1 Bayrağı | **`true`** | `CANONICAL_RULE` | `VERIFIED_PYTHON` *(izole)* |
| `ENABLE_TRIM_COOLDOWN` | 4 Faz-1 Bayrağı | **`true`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `ENABLE_STRUCTURAL_STOP` *(pasif)* | 4 Faz-1 Bayrağı | `false` (`ENABLE_ASYMMETRIC_TPSL`) | `CANONICAL_RULE` | `TEST_NOT_RUN` |
| `KELLY_ENABLED` | Ayrı Risk Parametresi | **`false`** | `CANONICAL_RULE` | `TEST_NOT_RUN` |

- **Açık Karar Koruması:** `null == LOCKED` (`ODR-04`, `ODR-12`, `ODR-13`, `ODR-14`, `ODR-15`, `ODR-16`, `ODR-17`, `ODR-18` `PROJECT_OWNER` onayı olmadan açılmaz).

## 7.4. Mod ve Faz Özel Çıktı Bölümü — `B. ÇAPRAZ DENETİM & KARAR MATRİSİ`

### Dosya Envanteri ve Sürüm/Oturum Eşleşmesi (`8/8` Canlı GitHub `main` Raporu — SHA-256 Doğrulandı)

| `agent_id` | `runtime_provider/model` | Beklenen Dosya | Gelen GitHub `main` Dosyası & SHA-256 | Prompt Sürümü | Oturum Uyumu | `Bölüm 90` |
|---|---|---|---|---|---|---|
| `A0 (İlk Dağıtım)` | `Google AI Studio (ODR-12)` | `2112026_GOOGLE_AI_3.md` | `2112026_GOOGLE_AI_0.md` (17,170 B / 171 satır / `272a87b9587687b8…`) | `PROMPT_GOOGLE_AI_3.md (476de1e8)` | UYUMLU (ODR-12 etiketi eksik!) | HAYIR (Görev dağıtımı) |
| `A-GITHUB` | `Google AI Studio (ODR-12)` | `2112026_A_GITHUB.md` | `2112026_GITHUB_AI.md` (16,402 B / 127 satır / `998d6ffb409cc7d8…`) | `PROMPT_GITHUB.md (0832fad0)` | UYUMLU | EVET (Araştırma şablonu) |
| `GITHUB_2` | `Google AI Studio (ODR-12)` | `2112026_GITHUB_2.md` | `21122026_GITHUB_AI_2.md` (29,220 B / 241 satır / `cb9d3c7d0714e303…`) | `PROMPT_GITHUB_2.md (0e228efb)` | UYUMLU | EVET (13/13 Bölüm 90) |
| `A1 (GOOGLE AI_1)` | `Google AI Studio (ODR-12)` | `2112026_GOOGLE_AI_1.md` | `2112026_GOOGLE_AI_1.md` (37,958 B / 318 satır / `5e59d76d9bd12690…`) | `PROMPT_GOOGLE_AI_1.md (c5d8bc41)` | UYUMLU | EVET (17 alt başlık) |
| `A2 (GOOGLE AI_2)` | `Google AI Studio (ODR-12)` | `2112026_GOOGLE_2.md` | `2112026_GOOGLE_AI_2.md` (26,236 B / 233 satır / `657f26bbd55c2602…`) | `PROMPT_GOOGLE_AI_2.md (9889244d)` | UYUMLU | EVET (13/13 Bölüm 90) |
| `A3 (GOOGLE AI_4)` | `Google AI Studio (ODR-12)` | `2112026_GOOGLE_AI_4.md` | `2112026_GOOGLE_AI_3.md` (96,661 B / 1634 satır / `6f084a21347b910e…`) | `PROMPT_GOOGLE_AI_4.md (ec2e51ca)` | UYUMLU | EVET (13/13 Bölüm 90) |
| `A4 (GOOGLE AI_5)` | `Google AI Studio (ODR-12)` | `2112026_GOOGLE_AI_5.md` | `2112026_GOOGLE_AI_4.md` (35,586 B / 471 satır / `a092678f0d099852…`) | `PROMPT_GOOGLE_AI_5.md (2d848045)` | UYUMLU | EVET (13/13 + 10/10 Öz-Denetim) |
| `A5 (GEMINI)` | `Google AI Studio (ODR-12)` | `2112026_GEMINI.md` | `2112026_GOOGLE_AI_5.md` (30,193 B / 453 satır / `75f8f1875dc1592e…`) | `PORMPT_GEMINI.md (9f81ebb2)` | UYUMLU | EVET (13/13 + 10/10 Öz-Denetim) |

*(**KRİTİK ADLANDIRMA BULGUSU — `CF-01` / `SPEC_GAP`:** GitHub `main` üzerinde `8` dosyanın **`7`'sinde tarih öneki `2112026_` (bir `2` eksik!)** yazılmıştır; yalnızca `2112026_GITHUB_AI_2.md` `21122026_` biçimindedir. Ayrıca `2112026_GOOGLE_AI_3.md` aslında `A3` (`GOOGLE AI_4`), `_4` aslında `A4` (`GOOGLE AI_5`), `_5` aslında `A5` (`GEMINI`) raporudur. İçeriklerin tamamı yerel üretilen raporlarla **`7/7` SHA-256 birebir aynıdır!**)*

### Görev Tamamlama Matrisi (`8` Hata Kodlu)

| Ajan / Konu | İstenen Görev | Çıktıda Var mı? | Gerçek Hesap / Teknik Kanıt | Kaynak? | Hata Kodu | `source_verification_status` | `model_independence_status` |
|---|---|---|---|---|---|---|---|
| `A0` İlk (`_0`) | Dağıtım, `40` sembol, portföy | EVET | Manifest + ön-kapı | EVET | `MISSING_ODR12_LABEL` *(minor)* | `VERIFIED` | `NOT_PROVIDED` (`CF-02`) |
| `A-GITHUB` | Dış veri/lisans/PIT | EVET | Sağlayıcı matrisi | EVET | `DATA_UNAVAILABLE` *(Stooq)* | `VERIFIED` | `NOT_INDEPENDENTLY_VERIFIED` |
| `GITHUB_2` | Kod/şema/test uyumu | EVET | **`104/105` canlı pytest** | EVET | `SPEC_CONFLICT` (`ODR-03`) | `VERIFIED` | `NOT_INDEPENDENTLY_VERIFIED` |
| `A1` | SEC EDGAR & haberler | EVET | **`40/41` canlı EDGAR + XBRL** | EVET | `DATA_UNAVAILABLE` (`EMXC`) | `VERIFIED` | `NOT_INDEPENDENTLY_VERIFIED` |
| `A2` | Nicel & `VarEsEngine` | EVET | **`41/41` `252G` `VarEsEngine`** | EVET | `DATA_UNAVAILABLE` (`DCF/NAV`) | `VERIFIED` | `NOT_INDEPENDENTLY_VERIFIED` |
| `A3` | Teknik/Stop/Gap (`MU`) | EVET | **`MU -7.20%` gap + `sell_engine.py`** | EVET | `DATA_UNAVAILABLE` (`Yahoo 429`) | `PARTIAL` | `NOT_INDEPENDENTLY_VERIFIED` |
| `A4` | Risk/Cap/Kill Switch | EVET | **`KillSwitchEngine` `VERIFIED_PYTHON`** | EVET | `RECONCILIATION_REQUIRED` | `VERIFIED` | `NOT_INDEPENDENTLY_VERIFIED` |
| `A5` | Makro/Sektör/Sentez | EVET | `Fed/ECB/BoJ/PBOC` + `10Y/HY OAS` | EVET | `NO_LIVE_FINANCIAL_API` | `VERIFIED` *(web)* | `NOT_INDEPENDENTLY_VERIFIED` |

### Çelişki Kayıt Günlüğü (`9` Zorunlu Alan)

| `conflict_id` | `agent_a` | `agent_b` | `claim_a` | `claim_b` | `evidence_a` | `evidence_b` | `resolution_status` | `resolution_evidence` |
|---|---|---|---|---|---|---|---|---|
| **`CF-01`** | `A0` Beklenen Ad | GitHub `main` | `21122026_*` adlandırması | **`7/8` dosya `2112026_*`** & `AI_3/4/5` kayması | `PROMPT_GOOGLE_AI_3.md` | GitHub API root listesi | `OPEN — SPEC_GAP` | `PROJECT_OWNER` adlandırma eşitlemesi bekleniyor |
| **`CF-02`** | `A0` İlk (`_0`) | `A1–A5` | `ODR-12` etiketi eksik | `7/7` raporda `NOT_INDEPENDENTLY_VERIFIED` | `2112026_GOOGLE_AI_0.md` | SHA-256 taraması | `DOCUMENTED` | Bu final `A0`'da kapatıldı |
| **`CF-03`** | Kullanıcı Portföy | `A0/A4` Hesap | `ASELS` PnL `-₺897.23 (-6.12%)` | **`-₺916.50 (-6.25%)`** (**`₺19.27` fark**) | Portföy girdisi | `₺13,757.25 - ₺14,673.75` | **`BLOCKED — RECONCILIATION_REQUIRED`** | Kullanıcı aracı kurum ekstresi gerekli |
| **`CF-04`** | `arfez_repo` Kod | `Bölüm 80` / `ODR-17` | `KillSwitchEngine` `NORMAL→TRIGGERED/LATCHED` atlar | `WEEKLY_LOSS_* = null`; doğrudan sıçrama yok | `risk_math_engines.py` `VERIFIED_PYTHON` | `thresholds.yaml` & `Bölüm 80` | **`OPEN — OWNER_DECISION_REQUIRED`** | `ODR-17` (`KS-01..KS-07`) kararı bekleniyor |
| **`CF-05`** | `arfez_live/` | GitHub `main` | Yerel prompt kopyaları eski | **6/6 prompt** GitHub'da daha uzun/yeni | SHA-256 farkları | GitHub API | `OPEN — ODR-10` | Canlı prompt senkronizasyonu gerekli |
| **`CF-06`** | `ARFEZ_AI_v7.1.md` | `sell_engine.py` | `79.1 L5051` `(H-L)/C` | `L5002/5100` `0.10×` & `allow_range_proxy=False` | Şartname satırları | `VERIFIED_PYTHON` | `OPEN — ODR-16` | `SPREAD_PROXY_MODE: null` |
| **`CF-07`** | `data_sanity_guard` | Yahoo `adjclose` | `SPLIT_ADJUSTED_CLOSE` yalnız split | Yahoo temettüyü de düzeltir | `GITHUB_2` | `A2/A3` cache | `OPEN — ODR-13` | `S-02` kararı bekleniyor |
| **`CF-08`** | `pit_guard.py` | Pazar Kapanış | `stale_threshold_hours=24.0` | Cuma kapanışı Pazar **`48.2s`** yaşlı | `GITHUB_2` | `2026-12-18 21:00Z` | `OPEN — ODR-13` | `S-04` işlem günü takvimi gerekli |
| **`CF-09`** | `sell_engine.py` | `EK-O.1.4` | `quality_status` **`7` etiket** | `field_quality` **`6` etiket** (`UNKNOWN` yok) | `GITHUB_2` | `A3` | `OPEN — SPEC_CONFLICT` | Şartname birleştirmesi gerekli |
| **`CF-10`** | `compute_spread_avg` | Standart Şema | Kod **`spread_l1_pct`** bekler | `bid/ask` anahtarı `None` döner | `A3 VERIFIED_PYTHON` | `sell_engine.py:98-129` | `OPEN — SPEC_GAP` | Docstring/adaptör sözleşmesi gerekli |
| **`CF-11`** | `test_asymmetric…` | Beklenen v6.2.1 | `crowding_score*10`: **`20.31`** | Beklenen: **`19.52`** (`ODR-03`) | `GITHUB_2` `104/105` | `thresholds.yaml:307` | `OPEN — ODR-03` | Bilinen sapma kayıt altında |
| **`CF-12`** | `A1` (`XEL/CCJ/OGE/BXMT`) | XBRL | `XEL` rev tag `OperatingIncomeLoss` döndü | `26Q1` nakit/IFRS/2023 tag anomalisi | `2112026_GOOGLE_AI_1.md` | SEC `companyfacts` | `OPEN — WAIT("DATA_QUALITY")` | Ham `10-K/10-Q` manuel teyidi gerekli |

### Sınırlı Runtime & Test Kanıtı Denetimi (`GITHUB_2` + İzole `VERIFIED_PYTHON`)

| Modül / Test | `GITHUB_2` / Oturum Kanıtı | Mevcut mu? | Fiilî Çalıştırıldı mı? | Sonuç | Nihai Statü |
|---|---|---|---|---|---|
| `python3 -m tests.run_all_tests` | `EXIT: 0` (`104/105`, `ODR-03`=`1` bilinen sapma) | EVET | **EVET (`GITHUB_2`)** | `EK-G.5 46/47`, `SSOT/PIT/AK-08 5/5`, `AK-40 40/40`, `P7 13/13` | **`VERIFIED` *(bilinen `ODR-03` hariç)*** |
| `VarEsEngine(252)` | `41` sembol + statik ABD teşhis (`A2`) | EVET | **EVET (`A2`)** | `5` OK, `3` yetersiz, `33` aşım | **`VERIFIED_PYTHON`** *(gerçek portföy NAV yok!)* |
| `sell_engine.py` (Chandelier/PF/Spread) | İzole testler (`A3`) | EVET | **EVET (`A3`)** | `CE=101.00`, `PF=0/102/115`, `spread_l1_pct` & `mixed=None` | **`VERIFIED_PYTHON`** |
| `KillSwitchEngine.evaluate_cycle` | `3` senaryo (`A4`) | EVET | **EVET (`A4`)** | `CALENDAR_RESET=False` OK; `CF-04` çelişki yakalandı | **`VERIFIED_PYTHON` (`SPEC_CONFLICT`)** |
| Resmi `EK-G.6` (`P7-T01..T12`, `P7-T05b`) | Tam uçtan uca süit | Kısmi | **HAYIR** | — | **`TEST_NOT_RUN`** |

---

### `MOD 2` — Nihai Birleşik Yatırım Araştırma Raporu (`10` Zorunlu Bölüm)

#### 1. Genel piyasa ve makroekonomik görünüm (`A5` Özeti)
- **Eşzamanlı Gelişmiş Ülke Sıkılaşması (`Aralık 2026`):** `Fed` (`8–9.12`, **`+25 bp → %4.00–%4.25`**, `2027` medyanı `%4.6`), `ECB` (`17.12`, **`+25 bp → %2.75`**), `BoJ` (`17–18.12`, **`+25 bp → ~%1.50`, `31` yılın zirvesi!**). Yalnız **`PBOC`** (`1Y %3.0 / 5Y %3.5`) gevşek ayrışıyor.
- **Piyasa Koşulları (`2026-12-18`):** `US10Y ~%4.98`, `US2Y ~%4.81–%4.82` (`+17 bp`), **`HY OAS 371–391 bp`** (genişliyor), `Brent $88.29–$88.47/bbl`, `Altın ~$3,673–$3,675/oz`, `DXY 106.44`, `VIX 17.39`, **`S&P 500 7,301.33`** (`200-SMA ~7,377–7,381` altı), **`41`-sembol genişliği `%36.6` (`15/41 > SMA50`)**.
- **Sektör Liderliği (`2026` YTD):** Enerji **`+32–36%`** > IT **`+11–12%`** > Sanayi **`+8–10%`** > Utilities **`-0.2% – +2.5%`** > Finansallar **`-1% – +1.4%`**.

#### 2. Portföyün mevcut durumu (`A4` Özeti)
- **Toplam Equity:** **`$2,156.05`** (Haftalık `+$54.23 / +2.58%`). **USD Nakit:** **`$1,600.35` (`74.23%`)** | **TRY:** `₺0.43`.
- **`GOOGL` (`US/USD`):** **`$286.99` (`13.31%`)** → **`%10` Core cap (`$215.61`) `+$71.38` AŞIM!** `avg_cost`, adet, hisse sınıfı ve `position_type` **`NOT_PROVIDED`** → `SAT`/`Profit Floor` **`NOT_COMPUTABLE`**.
- **`ASELS` (`BIST/TRY`):** `39` adet, `₺13,757.25` (rezidü **`$268.71` / `12.46%`**, ima FX `51.1974`), **`UNIVERSE_EXCLUDED`**, **`₺19.27` PnL mutabakat çatışması (`CF-03`)**.
- **`VaR/ES` & `Kill Switch`:** Resmi `252G` portföy `VaR/ES` + alt kitaplar (`Core/Satellite/Active Trade`, `ODR-14`) + stres testleri **`null / NOT_COMPUTED`**. `Kill Switch`: **`BLOCKED_BY_RECONCILIATION`**.

#### 3. Günlük (`1D`) tahmin özeti
**`MODEL_NOT_IMPLEMENTED / INSUFFICIENT_CALIBRATION_DATA`** — Eğitilmiş ML runtime ve `P10/P50/P90` olasılık çıktısı yoktur; `d_h = 0.005` kanonik eşiktir. Kısa vade bağlamı: yıl sonu düşük likidite, `23.12` ECB faiz yürürlüğü, `MU` **`-7.20%` açılış boşluğu** sindirimi.

#### 4. Haftalık (`5D`) tahmin özeti
**`MODEL_NOT_IMPLEMENTED / INSUFFICIENT_CALIBRATION_DATA`** (`d_h = 0.015`). `5` iş günü içinde `BXMT` temettü kesintisi (`31.12` record), `TE` seyreltme baskısı ve `~%5` `US10Y` seviyesi belirleyicidir.

#### 5. Aylık (`20D`) tahmin özeti *(+ `3M` Ayrı Not)*
**`MODEL_NOT_IMPLEMENTED / INSUFFICIENT_CALIBRATION_DATA`** (`d_h = 0.030`). **`3M` (`NON_CANONICAL_HORIZON` — `A5` `SCENARIO_ASSUMPTIONS_ONLY`):** Baz: sıkı merkez bankaları & `US10Y %4.75–%5.25`; Ayı: `Brent >$100` & `HY OAS >500 bp`; Boğa: hızlı dezenflasyon & `US10Y <%4.40`.

#### 6. `40` hissenin birleşik analiz tablosu (`A1 + A2 + A3 + A5` — Eksik Veri Şeffaflığıyla)

| # / Sembol | Durum | `A1` Temel & SEC / Haber | `A2` Nicel (`12-18` / `252G VaR` / `Rp0.10x`) | `A3` Teknik (`SMA50/200` / Gap) | `A5` Makro / Sektör | Eksik Veri Notu |
|---|---|---|---|---|---|---|
| 01. `MU` | `PARTIAL` | Q1 FY27 rekor ($63.61B, +366%); S-3ASR; **-7.20% gap** | $806.37 · VaR 10.11%/17.02% (AŞIM) · Rp 70.9bp | C>S50>S200* (+1.8%/+0.5%) · **GAP -7.20%** | AI HBM rüzgarı / yüksek vol | 1LOT>$150.92, EMA20/NBBO/DCF |
| 02. `CRM` | `PARTIAL` | Q3 FY27 güçlü ($11.6B, cRPO $33.6B); S-3ASR | $157.66 · VaR 4.24%/7.25% (AŞIM) · Rp 39.3bp | C<S50<S200* (-24.1%/-19.8%) | Uzun vade faiz baskısı | 1LOT>$150.92, EMA20/NBBO/DCF |
| 03. `COF` | `PARTIAL` | SEC 40/40; yüksek faiz/tüketici kredisi hassas | $170.95 · VaR 2.77%/4.47% (AŞIM) · Rp 25.6bp | C<S50<S200* (-10.1%/-12.9%) | Düz eğim/kredi norm. | 1LOT>$150.92, EMA20/NBBO/DCF |
| 04. `ETR` | `PARTIAL` | SEC OK; regüle elektrik | $103.16 · VaR 1.99%/2.94% (OK) · Rp 20.8bp | C<S50<S200* (-3.7%/-5.2%) | Tahvil ikamesi (~%5 10Y) | EMA20/NBBO/DCF |
| 05. `SUNB` | `DATA_UNAVAILABLE` | Ashtead reorg 02.03.2026 (204 bar) | $81.97 · INVALID_CONTRACT · Rp 36.4bp | C>S50>S200* (+3.1%/+8.6%) | Sanayi/altyapı | <252bar(204), EMA20/NBBO/DCF |
| 06. `CCJ` | `PARTIAL` | IFRS-full XBRL tag uyarısı | $67.80 · VaR 5.79%/7.69% (AŞIM) · Rp 35.9bp | C<S50<S200* (-5.2%/-28.8%) | Nükleer + DXY baskısı | EMA20/NBBO/DCF |
| 07. `CRWV` | `PARTIAL` | $3.0B hisse/warrant + $4.3B DDTL; LT borç $24.86B, FCF -$7.25B | $55.51 · VaR 10.81%/21.91% (AŞIM) · Rp 91.5bp | MIXED (+4.5%/-33.8%) | HY OAS/yüksek borç riski | EMA20/NBBO/DCF |
| 08. `ITT` | `PARTIAL` | SEC OK; sanayi/havacılık | $228.48 · VaR 3.29%/6.59% (AŞIM) · Rp 29.1bp | C>S50>S200* (+8.5%/+12.6%) | Sanayi (+8-10% YTD) | 1LOT>$150.92, EMA20/NBBO/DCF |
| 09. `LNT` | `PARTIAL` | SEC OK; regüle elektrik | $69.33 · VaR 1.95%/2.58% (OK) · Rp 15.5bp | C<S50<S200* (-2.4%/-2.5%) | Tahvil ikamesi (~%5 10Y) | EMA20/NBBO/DCF |
| 10. `CG` | `PARTIAL` | SEC OK; alternatif varlık yöneticisi | $37.27 · VaR 4.04%/6.11% (AŞIM) · Rp 34.8bp | C<S50<S200* (-3.9%/-15.7%) | Yüksek faiz/PE çıkışı | EMA20/NBBO/DCF |
| 11. `BWA` | `PARTIAL` | SEC OK; otomotiv/sanayi | $49.22 · VaR 4.44%/5.66% (AŞIM) · Rp 31.7bp | C<S50<S200* (-5.6%/-17.9%) | Sanayi/oto döngüsel | EMA20/NBBO/DCF |
| 12. `TTMI` | `PARTIAL` | SEC OK; PCB/elektronik | $75.48 · VaR 10.18%/14.27% (AŞIM) · Rp 71.6bp | C<S50<S200* (-1.7%/-38.5%) | AI/savunma PCB | EMA20/NBBO/DCF |
| 13. `BGC` | `PARTIAL` | **10-K/A restatement** bayrağı | $10.69 · VaR 3.62%/5.81% (AŞIM) · Rp 33.8bp | C<S50<S200* (-5.4%/-4.4%) | Faiz/hacim duyarlı | EMA20/NBBO/DCF |
| 14. `ALH` | `PARTIAL` | S-3ASR raf (07.12.2026) | $26.98 · VaR 4.32%/6.17% (AŞIM) · Rp 30.4bp | C>S50>S200* (+13.3%/+12.9%) | Sanayi/altyapı | EMA20/NBBO/DCF |
| 15. `GLXY` | `PARTIAL` | SEC OK; kripto/dijital varlık yüksek vol | $10.88 · VaR 10.50%/17.52% (AŞIM) · Rp 94.9bp | C<S50<S200* (-21.2%/-50.8%) | Likidite/risk primi | EMA20/NBBO/DCF |
| 16. `NATL` | `PARTIAL` | SEC OK; hizmet/ATM | $49.95 · VaR 2.26%/5.25% (AŞIM) · Rp 13.4bp | C>S50>S200* (+4.4%/+9.0%) | Defansif nakit akışı | EMA20/NBBO/DCF |
| 17. `CENX` | `PARTIAL` | SEC OK; alüminyum emtia | $26.87 · VaR 7.08%/10.75% (AŞIM) · Rp 44.6bp | C<S50<S200* (-16.1%/-42.4%) | DXY 106.44 emtia baskısı | EMA20/NBBO/DCF |
| 18. `ACCV` | `DATA_UNAVAILABLE` | IPO 30.09.2026 (**53 bar**, ADV $17.05M) | $14.14 · INVALID_CONTRACT · Rp 114.7bp | Yetersiz (53 bar) | Kısa tarihli IPO | <252bar(53), ADV$17.1M, EMA20/NBBO/DCF |
| 19. `SONO` | `PARTIAL` | SEC OK; tüketici elektroniği | $19.82 · VaR 5.29%/6.93% (AŞIM) · Rp 44.8bp | C>S50>S200* (+11.5%/+26.4%) | Tüketici harcama baskısı | EMA20/NBBO/DCF |
| 20. `RUN` | `PARTIAL` | SEC OK; güneş/yüksek faiz duyarlı | $8.13 · VaR 7.13%/11.96% (AŞIM) · Rp 63.8bp | MIXED (+6.2%/-23.4%) | Yüksek faiz başa-baş baskısı | EMA20/NBBO/DCF |
| 21. `YARW` | `DATA_UNAVAILABLE` | VYNE birleşmesi + 424B5 (**ADV $4.10M**) | $15.84 · VaR 8.50%/15.63% (AŞIM) · Rp 133.0bp | C<S50<S200* (-7.2%/-44.5%) | Klinik/likidite riski | ADV$4.1M, EMA20/NBBO/DCF |
| 22. `INTC` | `PARTIAL` | SEC OK; yarıiletken dönüşüm riski | $58.80 · VaR 10.71%/13.43% (AŞIM) · Rp 58.0bp | C<S50<S200* (-14.0%/-33.6%) | IT (+11-12% YTD) + capex | EMA20/NBBO/DCF |
| 23. `XEL` | `PARTIAL` | XBRL rev tag uyarısı (WAIT DATA_QUALITY) | $77.96 · VaR 1.94%/2.94% (OK) · Rp 16.1bp | C<S50<S200* (-1.1%/-0.6%) | Tahvil ikamesi (~%5 10Y) | EMA20/NBBO/DCF |
| 24. `MCHP` | `PARTIAL` | SEC OK; döngüsel yarıiletken | $64.51 · VaR 5.67%/10.60% (AŞIM) · Rp 48.2bp | C<S50<S200* (-2.7%/-16.5%) | Yarıiletken döngüsü | EMA20/NBBO/DCF |
| 25. `AEE` | `PARTIAL` | SEC OK; regüle elektrik | $106.72 · VaR 1.87%/2.55% (OK) · Rp 17.3bp | C<S50<S200* (-3.0%/-2.2%) | Tahvil ikamesi (~%5 10Y) | EMA20/NBBO/DCF |
| 26. `CLS` | `PARTIAL` | SEC OK; AI donanım/EMS yüksek vol | $243.80 · VaR 8.46%/11.14% (AŞIM) · Rp 71.0bp | C<S50<S200* (-1.2%/-23.8%) | AI donanım/yüksek beta | 1LOT>$150.92, EMA20/NBBO/DCF |
| 27. `EMXC` | `PARTIAL` | ETF (EDGAR dışı); $1.2641 dağıtım (18.12) | $83.54 · VaR 3.52%/5.15% (AŞIM) · Rp 20.4bp | C<S50<S200* (-5.4%/-9.6%) | PBOC gevşek vs DXY 106.44 | EDGAR_YOK, EMA20/NBBO/DCF |
| 28. `TPG` | `PARTIAL` | SEC OK; alternatif varlık yöneticisi | $45.95 · VaR 3.80%/7.15% (AŞIM) · Rp 42.8bp | MIXED (-0.5%/+2.9%) | Yüksek faiz/PE | EMA20/NBBO/DCF |
| 29. `CRBG` | `PARTIAL` | **10-K/A restatement** bayrağı | $31.63 · VaR 3.63%/5.21% (AŞIM) · Rp 31.4bp | MIXED (-7.8%/+3.4%) | Faiz/sigorta | EMA20/NBBO/DCF |
| 30. `OGE` | `PARTIAL` | **8-K/A** + 26Q1 nakit XBRL uyarısı | $49.40 · VaR 1.71%/2.74% (OK) · Rp 15.0bp | MIXED (-1.1%/+2.8%) | Tahvil ikamesi (~%5 10Y) | EMA20/NBBO/DCF |
| 31. `AA` | `PARTIAL` | SEC OK; alüminyum/emtia | $36.12 · VaR 5.40%/8.24% (AŞIM) · Rp 34.9bp | C<S50<S200* (-5.2%/-31.0%) | DXY/emtia döngüsü | EMA20/NBBO/DCF |
| 32. `VRNS` | `PARTIAL` | Q4 stratejik işlem / proxy oylaması | $49.87 · VaR 5.95%/9.04% (AŞIM) · Rp 5.2bp | C>S50>S200* (+1.6%/+27.1%) | M&A spread (makrodan ayrık) | M&A_PIN, EMA20/NBBO/DCF |
| 33. `DPC` | `DATA_UNAVAILABLE` | IPO 25.06.2026 (**124 bar**) | $36.11 · INVALID_CONTRACT · Rp 66.3bp | Yetersiz (124 bar) | Kısa tarihli IPO | <252bar(124), EMA20/NBBO/DCF |
| 34. `SYNA` | `PARTIAL` | SEC OK; gömülü/IoT yarıiletken | $117.80 · VaR 5.76%/10.63% (AŞIM) · Rp 9.4bp | C>S50>S200* (+0.5%/+8.8%) | Döngüsel yarıiletken | EMA20/NBBO/DCF |
| 35. `ABCL` | `PARTIAL` | SEC OK; biyotek yüksek vol | $11.71 · VaR 9.57%/13.69% (AŞIM) · Rp 54.8bp | C>S50>S200* (+0.2%/+43.1%) | Faiz duyarlı biyotek | EMA20/NBBO/DCF |
| 36. `ACHR` | `DATA_UNAVAILABLE` | **%20 işten çıkarma + ~235M resale** (<$5) | $2.97 · VaR 7.57%/12.23% (AŞIM) · Rp 74.2bp | C<S50<S200* (-20.4%/-42.3%) | Sıkı finansal koşullar | <$5, EMA20/NBBO/DCF |
| 37. `PAYO` | `PARTIAL` | Bekleyen Nuvei birleşmesi (rehberlik askıda) | $7.22 · VaR 3.98%/7.22% (AŞIM) · Rp 4.0bp | C>S50>S200* (+0.7%/+12.7%) | M&A spread (makrodan ayrık) | M&A_PIN, EMA20/NBBO/DCF |
| 38. `BXMT` | `PARTIAL` | **Q4 temettü kesintisi $0.47→$0.30** + 2023 XBRL | $10.73 · VaR 2.33%/4.67% (AŞIM) · Rp 37.1bp | MIXED (+0.5%/-29.5%) | CRE kredi/temettü stresi | EMA20/NBBO/DCF |
| 39. `TE` | `DATA_UNAVAILABLE` | **$80.2M seyreltme + SEC Fort Worth soruşturması + 10-K/A** (<$5) | $0.73 · VaR 12.43%/21.69% (AŞIM) · Rp 142.1bp | C<S50<S200* (-61.3%/-85.5%) | Finansman/SEC stresi | <$5, EMA20/NBBO/DCF |
| 40. `BCBP` | `DATA_UNAVAILABLE` | **Temettü askıda** + Item 5.02 + (**ADV $3.58M**) | $8.04 · VaR 2.92%/4.72% (AŞIM) · Rp 29.9bp | C<S50<S200* (-7.6%/-13.6%) | Bölgesel banka kredi stresi | ADV$3.6M, EMA20/NBBO/DCF |

*(Kapsam: `40/40` sembol tarandı; **`0` sembol `ANALYZED` (tam ML + DCF + NBBO + EMA20)**, `34` sembol `PARTIAL`, `6` sembol `DATA_UNAVAILABLE` [`ACCV`, `DPC`, `SUNB` `<252` bar; `TE`, `ACHR` `<$5`; `BCBP`, `YARW` `<$20M` ADV — `ACCV` çift ihlal]. `GOOGL` ve `ASELS` Bölüm `2`'dedir.)*

#### 7. Öne çıkan şirketler ve gerekçeleri *(Yalnız Kanıt Özeti — `AL/SAT/HOLD` Emri DEĞİLDİR!)*
- **Temel Olarak Güçlü ama `A4` / `A3` Engelli:** **`MU`** (`Q1 FY27 $63.61B`, `+366%`, ancak **`-7.20%` açılış boşluğu + `$806.37` tek lot `> $215.61`**), **`CRM`** (`cRPO $33.6B`, ancak `C < SMA200` & `$157.66 > $150.92` `%7` cap), **`GOOGL`** (`$73.27B` FCF, ancak açık pozisyon **`%13.31 > %10`** ve `avg_cost` eksik).
- **Tekil `VaR` İçinde Kalan Tek Grup (`5` Regüle Elektrik):** `ETR`, `LNT`, `XEL`, `AEE`, `OGE` — ancak `A3`'te hiçbiri yükseliş trendinde (`C > SMA50 > SMA200`) değil ve `~%5` `US10Y` baskısı altında. *(Ayrıca `XEL` ve `OGE`'de XBRL tag uyarısı var.)*
- **Kritik Risk / Eleme Adayları (`A1–A4` Ortak Bulgu):** `TE` (`$0.735`, SEC soruşturması + `$80.2M` seyreltme), `ACHR` (`$2.97`, `%20` kesinti + `235M` resale), `CRWV` (`$24.86B` LT borç, `-$7.25B` FCF), `BCBP` (temettü askıda, `$3.58M` ADV), `YARW` (`$4.10M` ADV), `BXMT` (temettü kesintisi), `PAYO`/`VRNS` (M&A pinning `4.0–5.2 bp`), `ACCV`/`DPC`/`SUNB` (`<252` bar).

#### 8. Riskler, veri eksiklikleri ve uzmanlar arası çelişkiler
`CF-01..CF-12` çelişkilerinin tamamı yukarıda kayıtlıdır. Başlıca sistemik engeller: `Yahoo Finance v8 HTTP 429` + lisans yasağı, `L1 NBBO` yokluğu, `252G` portföy NAV & `60G` korelasyon yokluğu, `ML 1D/5D/20D` runtime yokluğu, `DCF/WACC/S_news` yokluğu ve `RECONCILIATION_REQUIRED`.

#### 9. Uzman raporlarının çapraz denetim sonucu
`A1–A5`, `A-GITHUB` ve `GITHUB_2` çıktılarının tamamı `Bölüm 88.3` rol sınırlarına, `Bölüm 89.5` kesit eşitliğine (`2026-12-20T21:12:00Z`) ve `Bölüm 90` formatına uyumludur. `A0`, `A4` risk vetolarına ve diğer uzman hesaplarına **hiçbir müdahalede bulunmamıştır** (`A5` de `7/7` `A4` vetosunu korumuştur).

#### 10. `PROJECT_OWNER` değerlendirmesine sunulacak nihai özet (`YATIRIM KARARI: YENİ ALIM YOK`)
- **Nihai Özet:** **Mevcut ARFEZ AI v7.1 kuralları, `8/8` güvenlik kilidi, `A4`'ün `BLOCKED_BY_RECONCILIATION` vetosu, eksik canlı/tarihsel veri kapıları ve şahin Aralık 2026 makro rejimi altında `40` izleme listesinden ŞU ANDA HİÇBİR YENİ ALIM YAPILAMAZ (`0` alım / `NO_NEW_BUYS` / `PARTIALLY_COMPLETED`).**
- **`$1,600.35` (`%74.23`) USD nakdin** `%4.00–%4.25` politika faizi ve yüksek belirsizlik altında korunması (`T-BILL_4W` ayrı nakit sınıfı değerlendirmesi `PROJECT_OWNER` yetkisindedir) hem teknik hem makro açıdan en güvenli tutumdur.

### `PROJECT_OWNER` Öncelikli Eylem & Karar Matrisi

| Öncelik | Konu / `ODR` | İlgili Ajanlar | Güvenli Varsayılan / Kilit | `PROJECT_OWNER` Kararı / Eylemi |
|---|---|---|---|---|
| **P0** | **`CF-03` Portföy Mutabakatı** | `A0 · A4` | `BLOCKED_BY_RECONCILIATION` | `GOOGL` `avg_cost`/adet/sınıf + `ASELS` **`₺19.27`** farkı aracı kurum ekstresiyle doğrulanmalı |
| **P0** | **`CF-04` / `ODR-17` Kill Switch** | `A4 · GITHUB_2` | `WEEKLY_LOSS_* = null` | `KillSwitchEngine` haftalık `-%10` ve doğrudan sıçrama davranışı netleştirilmeli (`KS-01..KS-07`) |
| **P1** | **`ODR-04` Tam vs Kesirli Lot (`T-01`)** | `A4 · A2` | `WHOLE_LOT` YAML'da yok | `$2,156.05` portföyde `MU/GOOGL/CLS/ITT/COF/CRM` `>$150.92` (`%7`) erişimi için karar |
| **P1** | **`ODR-13 / ODR-14 / ODR-16`** | `A2 · A3 · A4` | `null == LOCKED` | `ATR(14)` (`S-01`), `252G` alt kitap `VaR` (`V-07`), `0.10×` `RangeProxy` vs `L1 NBBO` (`SP-01..05`) |
| **P1** | **Lisanslı Veri & `CF-01` / `CF-05`** | `A-GITHUB · GITHUB_2` | `Yahoo RESEARCH_ONLY` | Üretim `OHLCV + L1 NBBO` sağlayıcı seçimi; `2112026_* → 21122026_*` adlandırma & `arfez_live/` eşitleme |
| **P2** | **`ODR-03` · `ODR-12` · `market_regime`** | `A0 · A5 · GITHUB_2` | `NOT_INDEPENDENTLY_VERIFIED` | `20.31 ≠ 19.52` sapması, çoklu sağlayıcı bağımsızlığı ve resmi `RISK_OFF`/`TRANSITION` rejim seçimi |

## 7.5. `Bölüm 90` Durum Etiketleri Özeti
Kullanılan tüm `9` etiket: `CANONICAL_RULE`, `SPEC_CONFLICT` (`CF-04/05/06/07/09/11`), `SPEC_GAP` (`CF-01/08/10`), `OWNER_DECISION_REQUIRED` (`ODR-03/04/10/12..18`), `DATA_UNAVAILABLE` (`L1 NBBO`, `252G NAV`, `60G corr`, `DCF/WACC/S_news`, `ML`), `RUNTIME_UNVERIFIED`, `TEST_NOT_RUN` (`EK-G.6`), `VERIFIED` (`8/8` GitHub SHA-256 + `104/105` + `A1/A2/A3/A4` izole kanıtlar), `NOT_VERIFIED` (`ODR-12`).
