# ARFEZ AI v7.1 — Tekrar Üretilebilir Doğrulama Raporu

- **Komut:** `python3 -m tests.run_all_tests`
- **Tarih (UTC):** `2026-12-23T12:18:36.691151+00:00`
- **Ortam:** Python `3.11.2` · SQLite `3.40.1` · `Linux-4.19.0-gvisor-x86_64-with-glibc2.36`
- **Kapsam:** `LOCAL_PYTHON_3_11_SQLITE_MOCK_SIMULATION`
- **Toplam Sonuç:** **`104/105` GEÇTİ** (`1` bilinen açık ODR kalibrasyon farkı · `0` beklenmeyen hata)

## Paket Bazlı Test Sonuçları

| Paket | Toplam | Geçen | Açık ODR Farkı | Hata | Süre (ms) |
|---|---:|---:|---:|---:|---:|
| EK-G.5 Prototype Suite (`tests.test_sat_v621`) | 47 | 46 | 1 | 0 | 50.91 |
  - *Açık ODR Farkı:* `test_asymmetric_tpsl_disabled_preserves_v621_outputs` — ODR-03 (V8-15 crowding_score*10.0 calibration: 20.31 vs 19.52 awaits PROJECT_OWNER)
| SSOT, PIT, 77A Parity & AK-08 Suite (`tests.test_thresholds_ssot_and_pit`) | 5 | 5 | 0 | 0 | 14.76 |
| AK-40 Integrated Suite (EK-O.2 #1-#40) (`tests.test_ak40_scenarios`) | 40 | 40 | 0 | 0 | 21.25 |
| Priority 7 Suite (EK-G.6 P7-T01..T12 + T05b) (`tests.test_priority7_suite`) | 13 | 13 | 0 | 0 | 13.49 |

## Kapsam Dışı (Erteli / Canlı Olmayan) Kontroller

- `Live broker order routing (LIVE_EXECUTION_ALLOWED=False)` (`EXTERNAL_DATA_REQUIRED` / `NOT_VERIFIED_ON_LIVE_PG_HSM`)
- `Hardware HSM Ed25519 custody ceremony (HSM_ED25519_CAPABILITY_VERIFIED=False)` (`EXTERNAL_DATA_REQUIRED` / `NOT_VERIFIED_ON_LIVE_PG_HSM`)
- `Real PostgreSQL 15+ SKIP LOCKED concurrency container` (`EXTERNAL_DATA_REQUIRED` / `NOT_VERIFIED_ON_LIVE_PG_HSM`)
- `Live SEC EDGAR XBRL & L1 NBBO market data feeds` (`EXTERNAL_DATA_REQUIRED` / `NOT_VERIFIED_ON_LIVE_PG_HSM`)
