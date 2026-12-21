# ARFEZ AI v7.1 — Uzman Ajan Çapraz Denetim Raporu (`A1–A5`, `A-GITHUB`, `GITHUB_2`, `A0`)

- **Sağlayıcı Bağımsızlık Etiketi:** `NOT_INDEPENDENT_PROVIDER (Single-environment audit; cross-provider external sign-off deferred per ODR-12)`
- **SSOT Config Hash:** `5c3186656ac04111e67bcf8a20a8aa049af674a0989e0bfa275dcab42c2daab6`
- **Test Kanıtı:** `104/105` geçti (`0` beklenmeyen hata)

## 8/8 Güvenlik Kilidi Durumu

- `LIVE_EXECUTION_ALLOWED` = `False`
- `AUTO_EXECUTE_DEFAULT` = `False`
- `PHASE_1_CORE_ONLY` = `True`
- `ENABLE_PYRAMIDING` = `False`
- `ENABLE_ASYMMETRIC_TPSL` = `False`
- `ENABLE_CAPITAL_ROTATION` = `False`
- `ENABLE_S_VOLUME_INST` = `False`
- `ENABLE_S_VALUATION` = `False`

## Ajan Bazlı Çapraz Denetim Tablosu

| Ajan | Rol | Kapsam | Durum | Açık Kararlar | Bulgu Özeti |
|---|---|---|---|---|---|
| **A1** | Şirket ve Temel Veri Analizi | Bölüm 78.3–78.4, Negatif EPS/FCF, Banka/Sigorta/GYO adaptörleri, P0-06 | `VERIFIED_IN_SIMULATION` | ODR-07 | Sektör adaptörleri, tam EV->Equity köprüsü ve negatif EPS nakit pisti/seyrelme kontrolleri financial_engines.py üzerinde koşturuldu; canlı SEC XBRL bağlantısı EXTERNAL_DATA_REQUIRED. |
| **A2** | Nicel Analiz ve Matematik | VaR/ES (Bölüm 76.4), EDGE (77/79B.2), 12m OOS vs Lo t-stat (81.5.1), W-2026-11-B | `VERIFIED_IN_SIMULATION` | ODR-11, ODR-14, ODR-15 | Tarihsel Simülasyon VaR/ES ve parametrik dışlama doğrulandı; 252g %99 kuyruk uyarısı eklendi; Lo 12m t-stat üst sınırı (sqrt(2)=1.4142) analiz edildi. Nihai normatif seçim PROJECT_OWNER imzası bekliyor. |
| **A3** | Teknik Analiz | Stop_ATR (79.1), Profit Floor / Chandelier (79A), BidAskSpread vs RangeProxy (79B.1) | `VERIFIED_IN_SIMULATION` | ODR-13, ODR-16 | Stop monotonluğu (Stop_t >= Stop_{t-1}), gap-through dolum modeli, NBBO/RangeProxy ayrımı ve EOD UNKNOWN bozulması test edildi; smoothing yöntemi PROJECT_OWNER kararına kilitli. |
| **A4** | Portföy ve Risk Yönetimi | FillLedger/AK-08, TRIM 5g/Cooldown/Clearing, Kill Switch (Bölüm 80), PKI (AK-01) | `VERIFIED_IN_SIMULATION` | ODR-01, ODR-02, ODR-04, ODR-17 | FillLedger AK-08 BUSTED/CORRECTED + CLOSED yeniden açma, 5g TRIM_25 tavanı, Kill Switch CALENDAR_RESET=False ve simüle Ed25519/quorum akışları doğrulandı. Donanım HSM & canlı broker erteli. |
| **A5** | Makroekonomi ve Sektör Etkisi | W-2026-11-B kalan %43 makro/sektör faktörleri & rejim geçiş tutarlılığı | `VERIFIED_IN_SIMULATION` | ODR-12 | S_macro_regime (%13), S_cross_asset (%8) ve S_sector_rel (%9) dahil tüm alt faktörler deterministik W-2026-11-B skoruyla (+0.488776 -> 74.44) test edildi. |
| **A-GITHUB** | Veri Kaynakları ve Altyapı | Bölüm 89 Merkezi Veri Paketi, PIT UTC/sıralama ve DataSanityGuard | `VERIFIED_IN_SIMULATION` | ODR-08, ODR-16, ODR-18 | CentralDataPacket (Bölüm 89.3/89.5) ve DataSanityGuard merkezlenmiş MAD_60 doğrulandı; canlı ücretli piyasa beslemesi ve NBBO bağlantısı EXTERNAL_DATA_REQUIRED. |
| **GITHUB_2** | Kod, Depo ve Test Kanıtı | arfez/core/, config/thresholds.yaml, tests/ ve tekrar üretilebilir koşum | `VERIFIED_LOCAL_PYTHON` | ODR-09 | 15 arfez modülü, config/thresholds.yaml SSOT dosyası ve 7 test dosyası oluşturuldu; tekrar üretilebilir koşum reports/VERIFICATION_EVIDENCE.json dosyasına işlendi. Gerçek PostgreSQL SKIP LOCKED konteyneri bu ortamda mevcut değil. |
| **A0** | Koordinatör ve Nihai Tutarlılık Denetçisi | Bölüm 88-90, 8 güvenlik kilidi, ODR-01..18 ve çapraz tutarlılık | `CONSISTENCY_PASSED_WITH_OPEN_LOCKS` | ODR-01..ODR-18 | 8/8 güvenlik kilidi değişmeden korundu, tek-oturum içi ajan çıktıları NOT_INDEPENDENT_PROVIDER olarak etiketlendi ve tüm normatif eşikler PROJECT_OWNER onayına kilitli tutuldu. |
