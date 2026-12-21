# ARFEZ AI v7.1 — P0 DÜZELTME SONRASI DENETİM, ENVANTER VE PROMPT YENİDEN YAPILANDIRMA RAPORU

> **Sürüm:** `v7.1-SYNC-2026-12-21-P0`
> **Canlı GitHub `main` Baz Commit'i:** `9ab31a47a6d0` (`2026-12-21T07:03:40Z` — **`11` dosya**)
> **Hedef Onarım Dalı:** `p0-repair-2026-12-21` (**`24` dosya**, yerel paket olarak hazırlandı)
> **GitHub Yazma Durumu:** **`BLOCKED` / `GITHUB_WRITE_UNVERIFIED`** — Bu ortamda GitHub yazma yetkisi/token bulunmadığından onarım dalı henüz GitHub'a push **edilmemiştir**.
> **Çalışma Modu:** `MANUAL_AGENT_DISPATCH` · `auto_orchestration: DISABLED` · **Nihai Otorite:** `PROJECT_OWNER`

> **Eski İfade Düzeltme Notu (P0-03):** Önceki sürümde yer alan **`19` dosyalık envanter** ve *"9 tarihsel rapor zaten korunuyor"* ifadeleri artık **geçersizdir** (tarihsel kayıt olarak kapatıldı). `9ab31a47a6d0` itibarıyla canlı `main` dalında **`11` dosya** kalmış, 9 tarihsel rapor (`cba8822e...`) ve `ARFEZ_AI_v7.0.md` (`302a469f...`) silinmişti.

## 1. Gerçek Canlı `main` (`11` Dosya) vs P0 Onarım Dalı Hedefi (`24` Dosya)
| Kategori | Canlı `main` (`9ab31a47a6d0`) | P0 Onarım Hedefi (`24`) | Dosyalar |
|---|---:|---:|---|
| Bağlayıcı & Tarihsel Şartnameler | `1` | `3` | `ARFEZ_AI_v7.1.md`, `ARFEZ_AI_v7.0.md`, `ARFEZ_AI_v7.0_ARCHIVE_NOTE.md` |
| Aktif Ajan Promptları | `8` | `8` | `PROMPT_A0.md`–`PROMPT_A5.md`, `PROMPT_GITHUB.md`, `PROMPT_GITHUB_2.md` |
| Yönetişim / Denetim / Onarım / Arşiv README | `2` | `4` | `PROMPT_MANIFEST.json`, `ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md`, `20261221_P0_REPAIR_FINAL_REPORT.md`, `archive/historical_reports/README.md` |
| Tarihsel Raporlar Arşivi (`archive/historical_reports/`) | `0` | `9` | `cba8822e…` commit'inden byte-for-byte geri yüklenen 9 tarihsel rapor |
| **TOPLAM** | **`11`** | **`24`** | **`3 + 8 + 4 + 9 = 24`** |

## 2. Geri Yükleme ve `GITHUB_2` Kod Erişim Durumu
- **P0-01:** 9 tarihsel rapor `archive/historical_reports/` altına `cba8822e97b2767acd1f1f383c1dd4ac28b3cd57` commit'inden birebir geri yüklendi (`9/9` Git blob SHA-1 eşleşti).
- **P0-02:** `ARFEZ_AI_v7.0.md` `302a469f59b9aee86e951b4cac0b0ac8eb5e71dd` commit'inden (`971,731` B, Git blob `c35f106f2deb05b1498ce7d619b1e1e5d04ad4de`) birebir geri yüklendi.
- **P0-05 (`GITHUB_2` — Yöntem B):** `arfez_repo/` tek kanonik kod köküdür ve **zorunlu ZIP eki** olarak sağlanır; ZIP yoksa `MISSING_INPUT` ile durulur; şartname her zaman GitHub `main`'deki güncel `ARFEZ_AI_v7.1.md`'dir.

## 3. Güncel Ajan Çalışma Modeli (`MOD 1` / `MOD 2` · `MANUAL_AGENT_DISPATCH`)
- **`MOD 1 — SPEC_REVIEW`:** `A0` ihtiyaca göre seçici olarak `A2`, `A3`, `A4`, `A_GITHUB`, `GITHUB_2` ajanlarını görevlendirir (tüm ajanlar zorunlu değildir).
- **`MOD 2 — INVESTMENT_ANALYSIS`:** Ana zincir: **`A0 (DISPATCH) → A1 → A2 → A3 → A4 → A5 → A0 (FINAL REVIEW)`**. `A_GITHUB` ve `GITHUB_2` yalnızca gerektiğinde **koşullu yan görevdir**.
- **`A0` Rapor Adlandırması:** `YYYYMMDD_A0_DISPATCH_REPORT.md` / `YYYYMMDD_A0_FINAL_REPORT.md` (çoklu oturumda `_S01`).

| Ajan | Prompt | Sabit Çıktı | Boyut | SHA-256 | Sonraki |
|---|---|---|---|---|---|
| `A0` | `PROMPT_A0.md` | `YYYYMMDD_A0_DISPATCH_REPORT.md | YYYYMMDD_A0_FINAL_REPORT.md` | `94,040` B | `3a8fafa85828dc93…` | `MOD 1: selected specialist | MOD 2: A1 (or PROJECT_OWNER after FINAL)` |
| `A_GITHUB` | `PROMPT_GITHUB.md` | `YYYYMMDD_A_GITHUB_REPORT.md` | `63,108` B | `98522806557c91a3…` | `GITHUB_2 (conditional) or A0 / PROJECT_OWNER` |
| `GITHUB_2` | `PROMPT_GITHUB_2.md` | `YYYYMMDD_GITHUB_2_REPORT.md` | `65,600` B | `9d0aeecbe11823ed…` | `A0 / PROJECT_OWNER (conditional return to chain)` |
| `A1` | `PROMPT_A1.md` | `YYYYMMDD_A1_REPORT.md` | `101,522` B | `382ca6ad88d565b9…` | `A2` |
| `A2` | `PROMPT_A2.md` | `YYYYMMDD_A2_REPORT.md` | `77,488` B | `5bd1f40bd39a609c…` | `A3` |
| `A3` | `PROMPT_A3.md` | `YYYYMMDD_A3_REPORT.md` | `64,612` B | `d873c23b70ecafde…` | `A4` |
| `A4` | `PROMPT_A4.md` | `YYYYMMDD_A4_REPORT.md` | `85,604` B | `c6ffda47663f82ef…` | `A5` |
| `A5` | `PROMPT_A5.md` | `YYYYMMDD_A5_REPORT.md` | `55,939` B | `9005cd2e1ecb6eff…` | `A0_FINAL_REVIEW (YYYYMMDD_A0_FINAL_REPORT.md)` |

## 4. Değişmez Kilitler (8/8 Korundu)
`LIVE_EXECUTION_ALLOWED=false` · `AUTO_EXECUTE_DEFAULT=false` · `PHASE_1_CORE_ONLY=true` · `ENABLE_PYRAMIDING=false` · `ENABLE_ASYMMETRIC_TPSL=false` · `ENABLE_CAPITAL_ROTATION=false` · `ENABLE_S_VOLUME_INST=false` · `ENABLE_S_VALUATION=false` · `null == OWNER_APPROVAL_PENDING == LOCKED` · `ODR-01..ODR-18` değişmedi.
