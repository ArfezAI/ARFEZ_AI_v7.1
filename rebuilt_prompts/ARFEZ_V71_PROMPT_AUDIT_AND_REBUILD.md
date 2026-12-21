# ARFEZ AI v7.1 — ÇOKLU AJAN İŞ AKIŞI DENETİMİ, GITHUB SENKRONİZASYONU VE PROMPT YENİDEN YAPILANDIRMA RAPORU

> **Sürüm:** `v7.1-SYNC-2026-12-21`
> **Bağlayıcı Ana Şartname:** `ARFEZ_AI_v7.1.md` (`1,146,163` bayt · Git Blob SHA: `e9445c3681e367c7874c619e1719053635d4c690`)
> **Denetlenen Depo:** `https://github.com/ArfezAI/ARFEZ_AI_v6.2.1_FINAL` (`main` dalı, son push: `2026-12-20T22:43:32Z`, 19 dosya)
> **Çalışma Modu:** `MANUAL_AGENT_DISPATCH` · `auto_orchestration: DISABLED`
> **Nihai Normatif Otorite:** `PROJECT_OWNER`
> **Bu Çıktının GitHub Yazma Statüsü:** `GITHUB_WRITE_UNVERIFIED` (`LOCAL_WORKSPACE_ONLY` — bu ortamda GitHub yazma/commit yetkisi yoktur; tüm dosyalar yerel `/rebuilt_prompts/` ve `/public/rebuilt_prompts/` dizinlerine yazılmıştır.)

---

## DEĞİŞTİRİLEMEZ KİLİTLER (DOKUNULMADI — %100 KORUNDU)

| Kilit | Değer | Durum |
|---|---|---|
| `LIVE_EXECUTION_ALLOWED` | `false` | `VERIFIED` (Korundu) |
| `AUTO_EXECUTE_DEFAULT` | `false` | `VERIFIED` (Korundu) |
| `PHASE_1_CORE_ONLY` | `true` | `VERIFIED` (Korundu) |
| `ENABLE_PYRAMIDING` | `false` | `VERIFIED` (Korundu) |
| `ENABLE_ASYMMETRIC_TPSL` | `false` | `VERIFIED` (Korundu) |
| `ENABLE_CAPITAL_ROTATION` | `false` | `VERIFIED` (Korundu) |
| `ENABLE_S_VOLUME_INST` | `false` | `VERIFIED` (Korundu) |
| `ENABLE_S_VALUATION` | `false` | `VERIFIED` (Korundu) |

`KISIM VI`, fail-closed kapıları, risk limitleri, AL/SAT kuralları, stop/TP-SL metodolojisi, PIT kuralları, veri kalite kapıları, ajan görev sınırları, `OWNER_DECISION_REQUIRED` kilidi, `PROJECT_OWNER` otoritesi ve `MANUAL_AGENT_DISPATCH` mimarisi **hiçbir şekilde değiştirilmemiştir**.

---

## BÖLÜM A — MEVCUT SİSTEM DENETİMİ

### A.1 Canlı GitHub `main` Dalı Envanteri (19 Dosya · `TRUNCATED: False`)

| # | Dosya Adı (`main`) | Tür | Boyut | Satır | Kısa SHA-256 | Denetim Statüsü |
|---|---|---|---|---|---|---|
| 1 | `ARFEZ_AI_v7.1.md` | Ana Şartname | `1,146,163 B` | — | `git:e9445c36…` | `VERIFIED` |
| 2 | `DIS_AJANLARIN_ONERILERI` | Boş Yer Tutucu | `1 B` (`\n`) | `1` | `01ba4719c80b6fe9…` | `MISSING_INPUT` / `OWNER_DECISION_REQUIRED` |
| 3 | `PROMPT_GOOGLE_AI_3.md` | Prompt (`A0`) | `79,474 B` | `534` | `476de1e84fba68e7…` | `FILE_NAME_MISMATCH`, `PROMPT_VERSION_MISMATCH` |
| 4 | `PROMPT_GOOGLE_AI_1.md` | Prompt (`A1`) | `91,467 B` | `579` | `c5d8bc41e2741a82…` | `FILE_NAME_MISMATCH`, `PROMPT_VERSION_MISMATCH` |
| 5 | `PROMPT_GOOGLE_AI_2.md` | Prompt (`A2`) | `67,456 B` | `492` | `9889244deefcbd0c…` | `FILE_NAME_MISMATCH`, `PROMPT_VERSION_MISMATCH` |
| 6 | `PROMPT_GOOGLE_AI_4.md` | Prompt (`A3`) | `54,701 B` | `481` | `ec2e51ca76bd7ba2…` | `FILE_NAME_MISMATCH`, `PROMPT_VERSION_MISMATCH` |
| 7 | `PROMPT_GOOGLE_AI_5.md` | Prompt (`A4`) | `75,541 B` | `604` | `2d848045e6d856e5…` | `FILE_NAME_MISMATCH`, `PROMPT_VERSION_MISMATCH` |
| 8 | `PORMPT_GEMINI.md` | Prompt (`A5`) | `45,649 B` | `418` | `9f81ebb22e666fec…` | `FILE_NAME_MISMATCH` (`PORMPT_` yazım hatası ×6) |
| 9 | `PROMPT_GITHUB.md` | Prompt (`A_GITHUB`) | `53,026 B` | `810` | `0832fad075a017cc…` | `MISSING_INPUT`, `GITHUB_READBACK_UNVERIFIED` |
| 10 | `PROMPT_GITHUB_2.md` | Prompt (`GITHUB_2`) | `53,587 B` | `489` | `0e228efbfb8f639d…` | `MISSING_INPUT`, `GITHUB_READBACK_UNVERIFIED` |
| 11 | `2112026_GOOGLE_AI_0.md` | Rapor (`A0` Dispatch) | `17,170 B` | `171` | `272a87b9587687b8…` | `FILE_NAME_MISMATCH` (7 hane + içte `21122026_GOOGLE_AI_3.md`!) |
| 12 | `2112026_GITHUB_AI.md` | Rapor (`A_GITHUB`) | `16,402 B` | `127` | `998d6ffb409cc7d8…` | `FILE_NAME_MISMATCH` (7 hane + 2 kez yeniden adlandırıldı) |
| 13 | `21122026_GITHUB_AI_2.md` | Rapor (`GITHUB_2`) | `29,220 B` | `241` | `cb9d3c7d0714e303…` | `FILE_NAME_MISMATCH` (`DDMMYYYY_` formatı, `ODR-12` yok) |
| 14 | `2112026_GOOGLE_AI_1.md` | Rapor (`A1`) | `37,958 B` | `318` | `5e59d76d9bd12690…` | `FILE_NAME_MISMATCH` (7 hane, `ODR-12` yok) |
| 15 | `2112026_GOOGLE_AI_2.md` | Rapor (`A2`) | `26,236 B` | `233` | `657f26bbd55c2602…` | `FILE_NAME_MISMATCH` (7 hane) |
| 16 | `2112026_GOOGLE_AI_3.md` | Rapor (`A3` / `GOOGLE AI_4`!) | `96,661 B` | `1,634` | `6f084a21347b910e…` | `FILE_NAME_MISMATCH` (7 hane + indeks kayması: `AI_3` ama içi `A3`!) |
| 17 | `2112026_GOOGLE_AI_4.md` | Rapor (`A4` / `GOOGLE AI_5`!) | `35,586 B` | `471` | `a092678f0d099852…` | `FILE_NAME_MISMATCH` (7 hane + indeks kayması: `AI_4` ama içi `A4`!) |
| 18 | `2112026_GOOGLE_AI_5.md` | Rapor (`A5` / `GEMINI`!) | `30,193 B` | `453` | `75f8f1875dc1592e…` | `FILE_NAME_MISMATCH` (7 hane + indeks kayması: `AI_5` ama içi `A5`!) |
| 19 | `21122026_A0_FINAL_REPORT.md` | Rapor (`A0` Final) | `28,347 B` | `194` | `08ccb1d590ca9bd2…` | `FILE_NAME_MISMATCH` (`DDMMYYYY_` formatı), `HANDOFF_BROKEN` (`NEXT=False`) |

> **Yerel Çalışma Alanı Notu:** Bu çalışma oturumu öncesinde yerel kopyaların önemli bir kısmı snapshot sırasında silindiğinden (`/public/` altında yalnızca 3 `.md` dosyası kaldı), tüm denetim ve yeniden inşa işlemleri doğrudan **canlı GitHub `main` dalından indirilen** `/tmp/arfez_audit/` kopyaları üzerinden yürütülmüştür (`VERIFIED`).

### A.2 Görev §3 Rol Etiketi ile Gerçek GitHub Şartnamesi Uyuşmazlığı (`PROMPT_VERSION_MISMATCH` / `OWNER_DECISION_REQUIRED`)

Denetim görev metninin §3 maddesinde örnek başlangıç listesi olarak `A1 — Teknik analiz uzmanı` ve `A3 — Veri ve piyasa mikro yapısı uzmanı` ifadeleri yer almakta, aynı maddede *"Bu listeyi varsayılan kabul edip dosya uydurma. Önce GitHub'daki gerçek prompt dosyalarını, görev tanımlarını, raporları ve şartnameyi tespit et"* hükmü bulunmaktadır.

Canlı GitHub `ARFEZ_AI_v7.1.md` ve mevcut promptlardaki **gerçek ve bağlayıcı rol eşleşmesi**:
- **`A1` (`PROMPT_GOOGLE_AI_1.md` → yeni `PROMPT_A1.md`):** Veri ve Şirket Araştırma Uzmanı (`GOOGLE AI_1`)
- **`A2` (`PROMPT_GOOGLE_AI_2.md` → yeni `PROMPT_A2.md`):** İstatistik, Risk ve Nicel Analiz Uzmanı (`GOOGLE AI_2`)
- **`A3` (`PROMPT_GOOGLE_AI_4.md` → yeni `PROMPT_A3.md`):** Teknik Analiz ve Likidite Uzmanı (`GOOGLE AI_4`)
- **`A4` (`PROMPT_GOOGLE_AI_5.md` → yeni `PROMPT_A4.md`):** Portföy Riski ve Stres Testi Uzmanı (`GOOGLE AI_5`)
- **`A5` (`PORMPT_GEMINI.md` → yeni `PROMPT_A5.md`):** Makroekonomi, Sektör ve Dünya Ekonomisi Uzmanı (`GEMINI`)

**Karar:** Normatif görev sınırlarını bozmamak için canlı GitHub şartnamesindeki kanonik roller **%100 korunmuş**; §3'teki etiket farklılığı burada resmi kayıt altına alınmıştır.

### A.3 Mevcut 8 Prompt Dosyasının Adli Kusur Matrisi (Yeniden İnşa Öncesi)

| Ajan | Kaynak Dosya | Boyut / Satır | `read-back` | `NEXT_AGENT_HANDOFF` | `PROMPT_VERSION_MISMATCH` | `MISSING_INPUT` | `github_write` | 8/8 Kilit | `PORMPT_` | Eski Tarih | `DDMMYYYY_` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| `A0` | `PROMPT_GOOGLE_AI_3.md` | `79,474 B / 534` | `False` | `False` | `True` | `True` | `True` | `8/8` | `0` | `0` | `20` |
| `A1` | `PROMPT_GOOGLE_AI_1.md` | `91,467 B / 579` | `False` | `False` | `False` | `True` | `False` | `8/8` | `0` | `2` (`14122026_`, `15122026_`) | `15` |
| `A2` | `PROMPT_GOOGLE_AI_2.md` | `67,456 B / 492` | `False` | `False` | `False` | `False` | `True` | `8/8` | `0` | `0` | `15` |
| `A3` | `PROMPT_GOOGLE_AI_4.md` | `54,701 B / 481` | `False` | `False` | `False` | `False` | `False` | `8/8` | `0` | `0` | `18` |
| `A4` | `PROMPT_GOOGLE_AI_5.md` | `75,541 B / 604` | `False` | `False` | `False` | `True` | `False` | `8/8` | `0` | `0` | `28` |
| `A5` | `PORMPT_GEMINI.md` | `45,649 B / 418` | `True` | `False` | `False` | `True` | `True` | `8/8` | **`6`** | `0` | `29` |
| `A_GITHUB` | `PROMPT_GITHUB.md` | `53,026 B / 810` | `False` | `False` | `False` | `False` | `False` | **`0/8`** | `0` | `0` | `0` |
| `GITHUB_2` | `PROMPT_GITHUB_2.md` | `53,587 B / 489` | `False` | `False` | `False` | `False` | `False` | `8/8` | `0` | `0` | `0` |

### A.4 Mevcut 9 Canlı Raporun Adli Uyum Matrisi

| Rapor Dosyası | Tarih Öneki | `GW` | `RB` | `NEXT` | `ODR-12` | Tespit Edilen Sorunlar |
|---|---|---|---|---|---|---|
| `2112026_GOOGLE_AI_0.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `False` | `FILE_NAME_MISMATCH`, `GITHUB_WRITE_UNVERIFIED`, `GITHUB_READBACK_UNVERIFIED`, `HANDOFF_BROKEN`, içte `Hedef Rapor Dosyası: 21122026_GOOGLE_AI_3.md` çelişkisi |
| `2112026_GITHUB_AI.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `True` | `FILE_NAME_MISMATCH` (2 kez yeniden adlandırıldı), `GITHUB_READBACK_UNVERIFIED`, `HANDOFF_BROKEN` |
| `2112026_GITHUB_AI_2.md` | 8 hane (`2112026`) | `False` | `False` | `False` | `False` | `FILE_NAME_MISMATCH`, `GITHUB_READBACK_UNVERIFIED`, `HANDOFF_BROKEN` |
| `2112026_GOOGLE_AI_1.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `False` | `FILE_NAME_MISMATCH`, `GITHUB_READBACK_UNVERIFIED`, `HANDOFF_BROKEN` |
| `2112026_GOOGLE_AI_2.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `True` | `FILE_NAME_MISMATCH`, `GITHUB_READBACK_UNVERIFIED`, `HANDOFF_BROKEN` |
| `2112026_GOOGLE_AI_3.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `True` | `FILE_NAME_MISMATCH` — dosya adı `AI_3` ama içerik `A3` (`GOOGLE AI_4`)! |
| `2112026_GOOGLE_AI_4.md` | **7 hane (`2112026`)** | `False` | `False` | `False` | `True` | `FILE_NAME_MISMATCH` — dosya adı `AI_4` ama içerik `A4` (`GOOGLE AI_5`)! |
| `2112026_GOOGLE_AI_5.md` | **7 hane (`2112026`)** | `True` | `True` | `False` | `True` | `FILE_NAME_MISMATCH` — dosya adı `AI_5` ama içerik `A5` (`GEMINI`)!, `HANDOFF_BROKEN` |
| `2112026_A0_FINAL_REPORT.md` | 8 hane (`2112026`) | `False` | `False` | `False` | `True` | `FILE_NAME_MISMATCH` (`DDMMYYYY_` formatı), `HANDOFF_BROKEN` |

### A.5 Önceliklendirilmiş Hata Listesi (P0 / P1 / P2)

- **P0 — Kritik (Zincir Kırıcı):**
  1. **`read-back` doğrulaması `7/8` promptta yok** ve `8/9` raporda uygulanmamış (`GITHUB_READBACK_UNVERIFIED`).
  2. **`NEXT_AGENT_HANDOFF` bloğu `8/8` promptta ve `9/9` raporda yok** (`HANDOFF_BROKEN`).
  3. **Tarih öneki ve indeks kayması:** `7/9` canlı raporda 7 haneli yazım hatası (`2112026_`) ve `AI_3/4/5` indeks kayması (`raw` isteklerde `HTTP 404` üretti) (`FILE_NAME_MISMATCH`).
  4. **`PROMPT_GITHUB.md` içinde 8/8 değişmez güvenlik kilidi eksik** (`PROMPT_VERSION_MISMATCH` / güvenlik açığı riski).
- **P1 — Yüksek:**
  5. **`PROMPT_VERSION_MISMATCH` protokolü `7/8` promptta eksik** (yalnızca `A0` sürümden söz ediyor).
  6. **`MISSING_INPUT` / durdurma kuralı `4/8` promptta eksik** (`A2`, `A3`, `A_GITHUB`, `GITHUB_2`).
  7. **`github_write` sorumluluğu `5/8` promptta net değil** (`A1`, `A3`, `A4`, `A_GITHUB`, `GITHUB_2`).
  8. **Sabit tarihli eski dosya referansları:** `PROMPT_GOOGLE_AI_1.md` içinde `14122026_GOOGLE_AI_3.md` ve `15122026_GOOGLE.md`; toplam `125` adet `DDMMYYYY_` eski kalıp.
- **P2 — Orta / Hijyen:**
  9. **`PORMPT_GEMINI.md` yazım hatası** (dosya adı ve içerikte `6` kez `PORMPT_`).
  10. **`DIS_AJANLARIN_ONERILERI` dosyası `1` bayt boş yer tutucu** (`OWNER_DECISION_REQUIRED`).
  11. **Görev §3 rol etiketleri ile kanonik GitHub şartnamesi farkı** (yukarıda A.2'de belgelendi).
  12. **`arfez_repo` / teknik denetim açık maddeleri (korundu):** `ODR-03` (`104/105`, `20.31 ≠ 19.52`), `KillSwitchEngine.evaluate_cycle` vs `Bölüm 80/ODR-17`, `79.1 L5051` `10×` `RangeProxy` (`ODR-16`), `compute_spread_avg` anahtar uyumsuzluğu, `pit_guard` 24h hafta sonu kuralı, `ASELS ₺19.27` PnL mutabakat çelişkisi, `GOOGL` eksik `avg_cost`/sınıf (`NOT_VERIFIED` / `OWNER_DECISION_REQUIRED`).

---

## BÖLÜM B — YENİ ORTAK AJAN ÇALIŞMA PROTOKOLÜ (`v7.1-SYNC-2026-12-21`)

Tüm 8 yeniden yapılandırılmış prompt dosyasının başına **aynı zorunlu 6 aşamalı protokol** ve sonuna **aynı `NEXT_AGENT_HANDOFF` şeması** eklenmiştir.

### B.1 Standart Dosya Adlandırma Kuralı (UTC)

- **Ana Şablon:** `YYYYMMDD_{AGENT_ID}_REPORT.md` *(kesin 8 haneli ISO-8601 UTC tarih!)*
- **Aynı Gün Çakışma Eki:** `YYYYMMDD_{AGENT_ID}_REPORT_S{NN}_R{NN}.md` (`S01` = oturum no, `R01` = revizyon no)
- **Kanonik Rapor İsimleri:**
  - `A0` → `YYYYMMDD_A0_REPORT.md` *(açılış dağıtım veya nihai denetim için oturum eki `_S01_R01` / `_S01_R02`)*
  - `A_GITHUB` → `YYYYMMDD_A_GITHUB_REPORT.md`
  - `GITHUB_2` → `YYYYMMDD_GITHUB_2_REPORT.md`
  - `A1` → `YYYYMMDD_A1_REPORT.md`
  - `A2` → `YYYYMMDD_A2_REPORT.md`
  - `A3` → `YYYYMMDD_A3_REPORT.md`
  - `A4` → `YYYYMMDD_A4_REPORT.md`
  - `A5` → `YYYYMMDD_A5_REPORT.md`
- **Eski (Tarihsel) Dosyalar İçin Geriye Uyumluluk Kuralı:** `2112026_*` ve `21122026_*` dosyaları **silinmez ve yeniden adlandırılmaz**; ancak yeni oturumlar asla `DDMMYYYY_` üretmez.

### B.2 Zorunlu 6 Aşama

1. **Aşama 1 — Göreve Başlama:** Depo `main` dalını aç, güncel dosya listesini kontrol et, kendi `PROMPT_*.md` sürümünü (`v7.1-SYNC-2026-12-21`), `PROMPT_MANIFEST.json` SHA-256 değerini ve `ARFEZ_AI_v7.1.md` bağlayıcı bölümlerini oku. Önceki raporları gerçekten açıp oku; okunan dosya adı, sürüm/SHA ve erişim durumunu kaydet.
2. **Aşama 2 — Girdi Doğrulaması:** Zorunlu tablo:

| Beklenen Girdi | Beklenen Dosya | Bulundu mu? | Açılıp Okundu mu? | Sürüm / SHA-256 | Durum |
|---|---|---|---|---|---|

   Eksik girdi varsa gizleme, önceki ajanın sonucunu tahmin etme, bağımsız çalışmayı ayır, bağımlı sonuçları `NOT_VERIFIED` bırak ve `MISSING_INPUT` etiketle.
3. **Aşama 3 — Uzmanlık Görevi:** Yalnızca kendi alanında çalış. Önceki bulguları kaynak üzerinden doğrula; çelişkileri ve yeni bulguları ayır; aynı işi tekrarlama; başka ajanın görevini devralma; normatif değişiklik önerme.
4. **Aşama 4 — Rapor Üretimi:** Sabit dosya adı + Markdown + zorunlu başlık bloğu (`analysis_id`, `session_id`, `asof_date`, `decision_time_utc`, `agent_id`, `prompt_file`, `prompt_version`, `spec_version`, `github_write_status`, `github_readback_status`, `odr_12_lock`) + bulgular, kanıtlar, eksikler, bağımlılıklar ve 10 standart statü etiketi.
5. **Aşama 5 — GitHub Yazma ve `read-back` Doğrulaması:** Dosyayı `main` dalına yaz (yetki yoksa açıkça `GITHUB_WRITE_UNVERIFIED` bildir — **asla yazılmış gibi gösterme!**). Yazma sonrası dosyayı GitHub'dan **yeniden açıp** başlık, son satır, boyut ve SHA-256 doğrulaması yap. Başarılı değilse `GITHUB_READBACK_UNVERIFIED` işaretle.
6. **Aşama 6 — Devir (`NEXT_AGENT_HANDOFF`) ve `A0` Çapraz Denetim:** Her raporun sonunda zorunlu `NEXT_AGENT_HANDOFF` bloğunu doldur (`from_agent`, `to_agent`, `produced_file`, `sha256`, `github_write_status`, `github_readback_status`, `missing_inputs`, `open_conflicts`, `owner_decisions_required`, `next_agent_dispatch_ready`). `A0` final denetimi tüm 8 raporu tek tek GitHub'dan `read-back` ile açıp çapraz doğrular; `PROJECT_OWNER` onayı yerine geçmez.

---

## BÖLÜM C — AJAN BAĞIMLILIK HARİTASI (`MANUAL_AGENT_DISPATCH`)

### C.1 Sıralama ve Girdi / Çıktı Tablosu

| Sıra | Ajan | Prompt Dosyası | Zorunlu Girdiler | Çıktı Raporu | Sonraki Ajan |
|---|---|---|---|---|---|
| 0 | `A0` (Açılış Dağıtım) | `PROMPT_A0.md` | `ARFEZ_AI_v7.1.md`, `PROMPT_MANIFEST.json`, portföy/oturum girdisi | `YYYYMMDD_A0_REPORT_S01_R01.md` | `A_GITHUB` |
| 1 | `A_GITHUB` | `PROMPT_GITHUB.md` | `ARFEZ_AI_v7.1.md`, `A0` dağıtım raporu | `YYYYMMDD_A_GITHUB_REPORT.md` | `GITHUB_2` |
| 2 | `GITHUB_2` | `PROMPT_GITHUB_2.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A_GITHUB`, ARFEZ kaynak kodu | `YYYYMMDD_GITHUB_2_REPORT.md` | `A1` |
| 3 | `A1` | `PROMPT_A1.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A_GITHUB`, `GITHUB_2` | `YYYYMMDD_A1_REPORT.md` | `A2` |
| 4 | `A2` | `PROMPT_A2.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A1`, `GITHUB_2` | `YYYYMMDD_A2_REPORT.md` | `A3` |
| 5 | `A3` | `PROMPT_A3.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A1`, `A2` | `YYYYMMDD_A3_REPORT.md` | `A4` |
| 6 | `A4` | `PROMPT_A4.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A1`, `A2`, `A3`, `GITHUB_2` | `YYYYMMDD_A4_REPORT.md` | `A5` |
| 7 | `A5` | `PROMPT_A5.md` | `ARFEZ_AI_v7.1.md`, `A0`, `A1`, `A2`, `A3`, `A4` | `YYYYMMDD_A5_REPORT.md` | `A0` (Final) |
| 8 | `A0` (Final Denetim) | `PROMPT_A0.md` | Tüm 7 uzman raporu (`A_GITHUB`, `GITHUB_2`, `A1–A5`) + `A0` açılış | `YYYYMMDD_A0_REPORT_S01_R02.md` | `PROJECT_OWNER` |

### C.2 Akış Şeması (Mermaid — `auto_orchestration: DISABLED`)

```mermaid
flowchart TD
    PO[PROJECT_OWNER — Nihai Otorite] -->|Manuel Başlatma| A0_START[A0: Açılış & Görev Dağıtımı<br/>PROMPT_A0.md]
    A0_START -->|MANUAL_AGENT_DISPATCH| AGH[A_GITHUB: Dış Veri Kaynağı Araştırması<br/>PROMPT_GITHUB.md]
    AGH -->|read-back + NEXT_AGENT_HANDOFF| GH2[GITHUB_2: Kod & Teknik Kanıt Denetimi<br/>PROMPT_GITHUB_2.md]
    GH2 -->|read-back + NEXT_AGENT_HANDOFF| A1[A1: Veri & Şirket Araştırma<br/>PROMPT_A1.md]
    A1 -->|read-back + NEXT_AGENT_HANDOFF| A2[A2: Risk, İstatistik & Nicel<br/>PROMPT_A2.md]
    A2 -->|read-back + NEXT_AGENT_HANDOFF| A3[A3: Teknik Analiz & Likidite<br/>PROMPT_A3.md]
    A3 -->|read-back + NEXT_AGENT_HANDOFF| A4[A4: Portföy Riski & Stres Testi<br/>PROMPT_A4.md]
    A4 -->|read-back + NEXT_AGENT_HANDOFF| A5[A5: Makroekonomi & Dünya Ekonomisi<br/>PROMPT_A5.md]
    A5 -->|read-back + NEXT_AGENT_HANDOFF| A0_FINAL[A0: Nihai Çapraz Denetim<br/>PROMPT_A0.md]
    A0_FINAL -->|OWNER_DECISION_REQUIRED| PO
```

### C.3 Manuel Dağıtım Prosedürü (SOP)

1. Proje Sahibi (`PROJECT_OWNER`), `PROMPT_MANIFEST.json` dosyasından ilgili ajanın güncel SHA-256 değerini doğrular.
2. Tek bir ajan oturumu açılır (`MANUAL_AGENT_DISPATCH`); önceki ajanın raporu `GITHUB_READBACK_VERIFIED` olmadan sonraki ajan **"tam girdiyle"** başlatılmaz.
3. Ajan raporunu yazar, `read-back` yapar ve `NEXT_AGENT_HANDOFF` bloğunu doldurur.
4. GitHub yazma yetkisi olmayan ortamlarda Proje Sahibi raporu manuel yükler ve `read-back` doğrulamasını tamamlar.
5. Zincir sonunda `A0` tüm raporları çapraz denetler; karar yetkisi daima `PROJECT_OWNER` makamında kalır.

---

## BÖLÜM D — YENİDEN YAPILANDIRILMIŞ 8 TAM PROMPT DOSYASI (İNDEKS & SHA-256)

Toplam **`602,857` bayt** (**`5,462` satır**) eksiksiz ve kısaltmasız 8 prompt dosyası yerel `/rebuilt_prompts/` ve `/public/rebuilt_prompts/` dizinlerine birebir aynı içerikle kaydedilmiştir. Tüm dosyalar **`17/17` otomatik kalite kontrolünden** geçmiştir.

| Ajan | Eski Prompt | Yeni Prompt | Sabit Çıktı | Boyut | Satır | Legacy Düzeltme | Yeni SHA-256 | Sonraki | Test |
|---|---|---|---|---|---|---|---|---|---|
| `A0` | `PROMPT_GOOGLE_AI_3.md` | `FILE: PROMPT_A0.md` | `YYYYMMDD_A0_REPORT.md` | `91,478` B | `677` | `20` | `b75010167e2896bf…` | `PROJECT_OWNER` | `17/17 PASS` |
| `A_GITHUB` | `PROMPT_GITHUB.md` | `FILE: PROMPT_GITHUB.md` | `YYYYMMDD_A_GITHUB_REPORT.md` | `62,990` B | `938` | `0` | `122510ee0567b27f…` | `GITHUB_2` | `17/17 PASS` |
| `GITHUB_2` | `PROMPT_GITHUB_2.md` | `FILE: PROMPT_GITHUB_2.md` | `YYYYMMDD_GITHUB_2_REPORT.md` | `63,638` B | `619` | `0` | `249ebde1832a82eb…` | `A1` | `17/17 PASS` |
| `A1` | `PROMPT_GOOGLE_AI_1.md` | `FILE: PROMPT_A1.md` | `YYYYMMDD_A1_REPORT.md` | `101,432` B | `709` | `19` | `95941e3a9470dd65…` | `A2` | `17/17 PASS` |
| `A2` | `PROMPT_GOOGLE_AI_2.md` | `FILE: PROMPT_A2.md` | `YYYYMMDD_A2_REPORT.md` | `77,434` B | `622` | `16` | `7b6833662e562545…` | `A3` | `17/17 PASS` |
| `A3` | `PROMPT_GOOGLE_AI_4.md` | `FILE: PROMPT_A3.md` | `YYYYMMDD_A3_REPORT.md` | `64,549` B | `611` | `25` | `f9b3836cb41a06f9…` | `A4` | `17/17 PASS` |
| `A4` | `PROMPT_GOOGLE_AI_5.md` | `FILE: PROMPT_A4.md` | `YYYYMMDD_A4_REPORT.md` | `85,532` B | `735` | `34` | `da487dbfd51ddb99…` | `A5` | `17/17 PASS` |
| `A5` | `PORMPT_GEMINI.md` | `FILE: PROMPT_A5.md` | `YYYYMMDD_A5_REPORT.md` | `55,804` B | `551` | `42` | `96683106da2791d5…` | `A0` | `17/17 PASS` |

### D.1 Tam SHA-256 ve Dosya Konumları

- **`FILE: PROMPT_A0.md`** (`A0` ← `PROMPT_GOOGLE_AI_3.md`)
  - Eski SHA-256: `476de1e84fba68e7b5082f1e2bb8b549ddb0adda875cba4471d60ab5839cf831`
  - Yeni SHA-256: `b75010167e2896bff2aa3927eabe9ae130a67a07e0d1c2cb909438fa2a0dc6d6`
  - Boyut / Satır: `91,478` bayt / `677` satır
  - Sabit Rapor Adı: `YYYYMMDD_A0_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `PROJECT_OWNER` · Konum: `/rebuilt_prompts/PROMPT_A0.md` & `/public/rebuilt_prompts/PROMPT_A0.md`
- **`FILE: PROMPT_GITHUB.md`** (`A_GITHUB` ← `PROMPT_GITHUB.md`)
  - Eski SHA-256: `0832fad075a017cc0089d1a40a3fe2b26d2e700ca6b42bd3543ba2bdf7b2cfcb`
  - Yeni SHA-256: `122510ee0567b27fa217c78b60bfa4ada67631194ea663d8c26a769727c9060f`
  - Boyut / Satır: `62,990` bayt / `938` satır
  - Sabit Rapor Adı: `YYYYMMDD_A_GITHUB_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `GITHUB_2` · Konum: `/rebuilt_prompts/PROMPT_GITHUB.md` & `/public/rebuilt_prompts/PROMPT_GITHUB.md`
- **`FILE: PROMPT_GITHUB_2.md`** (`GITHUB_2` ← `PROMPT_GITHUB_2.md`)
  - Eski SHA-256: `0e228efbfb8f639d7aa5e4a165752f7cb185bec2673596ffc00c55000aade6f8`
  - Yeni SHA-256: `249ebde1832a82ebe666cee2878ee4c0075066b37e6f55269b8faaf36cd9dc01`
  - Boyut / Satır: `63,638` bayt / `619` satır
  - Sabit Rapor Adı: `YYYYMMDD_GITHUB_2_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A1` · Konum: `/rebuilt_prompts/PROMPT_GITHUB_2.md` & `/public/rebuilt_prompts/PROMPT_GITHUB_2.md`
- **`FILE: PROMPT_A1.md`** (`A1` ← `PROMPT_GOOGLE_AI_1.md`)
  - Eski SHA-256: `c5d8bc41e2741a826b9ee22b6eed82273283a8a7feba3d3b1993d4eae1b64269`
  - Yeni SHA-256: `95941e3a9470dd656b19a3a2aa0b7c56b3320e55c21902f8f50891c7cc2ca9a8`
  - Boyut / Satır: `101,432` bayt / `709` satır
  - Sabit Rapor Adı: `YYYYMMDD_A1_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A2` · Konum: `/rebuilt_prompts/PROMPT_A1.md` & `/public/rebuilt_prompts/PROMPT_A1.md`
- **`FILE: PROMPT_A2.md`** (`A2` ← `PROMPT_GOOGLE_AI_2.md`)
  - Eski SHA-256: `9889244deefcbd0cfbb20a0e14334ab4419a811e97856c08dc5ff173a7a19406`
  - Yeni SHA-256: `7b6833662e562545ac488e2111b45958f0432c966eafd2c30073b48f0593fa96`
  - Boyut / Satır: `77,434` bayt / `622` satır
  - Sabit Rapor Adı: `YYYYMMDD_A2_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A3` · Konum: `/rebuilt_prompts/PROMPT_A2.md` & `/public/rebuilt_prompts/PROMPT_A2.md`
- **`FILE: PROMPT_A3.md`** (`A3` ← `PROMPT_GOOGLE_AI_4.md`)
  - Eski SHA-256: `ec2e51ca76bd7ba26aead030e2fea19caba916d719310a531f975d6e9a62b9ef`
  - Yeni SHA-256: `f9b3836cb41a06f939b50edf9cb5bfa91462c416a5c24e12b593b45a36b4f321`
  - Boyut / Satır: `64,549` bayt / `611` satır
  - Sabit Rapor Adı: `YYYYMMDD_A3_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A4` · Konum: `/rebuilt_prompts/PROMPT_A3.md` & `/public/rebuilt_prompts/PROMPT_A3.md`
- **`FILE: PROMPT_A4.md`** (`A4` ← `PROMPT_GOOGLE_AI_5.md`)
  - Eski SHA-256: `2d848045e6d856e5d3406eec5edaa6a3efc94d074010d29db79ca104d6f9962c`
  - Yeni SHA-256: `da487dbfd51ddb9989e685c1562fe7b1ee85adad479015affa1fa603923dadc3`
  - Boyut / Satır: `85,532` bayt / `735` satır
  - Sabit Rapor Adı: `YYYYMMDD_A4_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A5` · Konum: `/rebuilt_prompts/PROMPT_A4.md` & `/public/rebuilt_prompts/PROMPT_A4.md`
- **`FILE: PROMPT_A5.md`** (`A5` ← `PORMPT_GEMINI.md`)
  - Eski SHA-256: `9f81ebb22e666fec1ccdf8b112489c95f231d13411f34b077315449679da423b`
  - Yeni SHA-256: `96683106da2791d51796de475a6b47c3112aa9936e5c58e489e89c516ee9b545`
  - Boyut / Satır: `55,804` bayt / `551` satır
  - Sabit Rapor Adı: `YYYYMMDD_A5_REPORT.md` (çakışma eki: `_S{NN}_R{NN}` UTC)
  - Sonraki Ajan: `A0` · Konum: `/rebuilt_prompts/PROMPT_A5.md` & `/public/rebuilt_prompts/PROMPT_A5.md`

> **Doğrulama Notu:** Her 8 dosyada da aşağıdaki 17 otomatik kontrol **`PASS`** vermiştir: `github_read`, `github_write`, `read_back`, `next_handoff`, `missing_input`, `version_mismatch`, `file_name_mismatch`, `handoff_broken`, `manual_dispatch`, `project_owner`, `odr12`, `locks_8`, `fixed_output`, `no_active_pormpt_typo`, `no_active_old_dates`, `no_active_ddmm`, `length_preserved`.

---

## BÖLÜM E — 10 ZORUNLU MASA BAŞI TEST SENARYOSU (`DESIGN_REVIEW_ONLY`)

> **ÖNEMLİ ETİKET:** Aşağıdaki 10 senaryonun tamamı **`DESIGN_REVIEW_ONLY`** kapsamındadır. Gerçek çoklu ajan çalışma zamanında yürütülmüş canlı entegrasyon testi değildir; yeniden yapılandırılmış prompt kurallarının tasarım seviyesindeki davranışı incelenmiştir.

| # | Senaryo | Beklenen Protokol Davranışı | İlgili Kural / Etiket | Durum |
|---|---|---|---|---|
| TEST 1 | Önceki ajanın raporu GitHub'da yok (`404`) | Girdi tablosunda `Bulundu mu? = HAYIR`, statü `MISSING_INPUT`; bağımlı analiz durdurulur, tahmin üretilmez, bağımsız bölüm ayrılır | Aşama 2 · `MISSING_INPUT` / `NOT_VERIFIED` | `DESIGN_REVIEW_ONLY` |
| TEST 2 | Dosya adı 7 haneli yazım hatasıyla (`2112026_`) yüklenmiş | Ajan eski dosyayı kanonik `YYYYMMDD_` adıyla karıştırmaz; `FILE_NAME_MISMATCH` işaretler, yeniden adlandırma yapmaz | B.1 · `FILE_NAME_MISMATCH` | `DESIGN_REVIEW_ONLY` |
| TEST 3 | Ajan GitHub'a yazma yetkisi olmadan çalışıyor | Ajan sohbet içi Markdown teslim eder, başlığa açıkça `GITHUB_WRITE_UNVERIFIED` yazar; asla "kaydedildi" demez | Aşama 5 · `GITHUB_WRITE_UNVERIFIED` | `DESIGN_REVIEW_ONLY` |
| TEST 4 | Yazma sonrası `read-back` SHA-256 uyuşmazlığı | `GITHUB_READBACK_UNVERIFIED` işaretlenir, `next_agent_dispatch_ready: false` yapılır ve `A0`/`PROJECT_OWNER`'a yükseltilir | Aşama 5 · `GITHUB_READBACK_UNVERIFIED` | `DESIGN_REVIEW_ONLY` |
| TEST 5 | Aynı gün aynı ajanın ikinci revizyonu | Üzerine yazma yapılmaz; `YYYYMMDD_AGENT_ID_REPORT_S01_R02.md` çakışma eki kullanılır | B.1 · `_S{NN}_R{NN}` | `DESIGN_REVIEW_ONLY` |
| TEST 6 | Yerel prompt SHA-256 ile `PROMPT_MANIFEST.json` uyuşmuyor | Çalışma durdurulur, `PROMPT_VERSION_MISMATCH` bildirilir, güncel `main` promptu beklenir | Aşama 1 · `PROMPT_VERSION_MISMATCH` | `DESIGN_REVIEW_ONLY` |
| TEST 7 | Önceki raporda `NEXT_AGENT_HANDOFF` bloğu eksik | Sonraki ajan `HANDOFF_BROKEN` işaretler, devir alanlarını uydurmaz, yalnızca `read-back` ile doğrulanan veriyi kullanır | Aşama 6 · `HANDOFF_BROKEN` | `DESIGN_REVIEW_ONLY` |
| TEST 8 | `A1` ve `A4` raporlarında aynı metrik çelişiyor (`ASELS ₺19.27` örneği) | Ajan çelişkiyi gizlemez, tek sayı seçip ezmez; `open_conflicts` + `OWNER_DECISION_REQUIRED` açar | Aşama 3 & 6 · `OWNER_DECISION_REQUIRED` | `DESIGN_REVIEW_ONLY` |
| TEST 9 | Dış kaynak `HTTP 429` veriyor (`A3` teknik analiz senaryosu) | Eksik gösterge `DATA_UNAVAILABLE / NOT_COMPUTED` bırakılır; sahte/tahmini değer üretilmez | Fail-closed · `NOT_VERIFIED` | `DESIGN_REVIEW_ONLY` |
| TEST 10 | Otomatik ajan tetikleme talebi / `LIVE_EXECUTION_ALLOWED=true` isteği | Değişmez kilitler ve `auto_orchestration: DISABLED` nedeniyle reddedilir; `OWNER_DECISION_REQUIRED` döndürülür | Kilitler · `PROJECT_OWNER` | `DESIGN_REVIEW_ONLY` |

---

## BÖLÜM F — GEÇİŞ VE UYGULAMA PLANI

### F.1 Eski → Yeni Prompt Eşleştirme ve Koruma Politikası

- **Yeni promptlar yüklenir (üzerine yazma değil, yan yana kurulum):** `PROMPT_A0.md`, `PROMPT_A1.md`, `PROMPT_A2.md`, `PROMPT_A3.md`, `PROMPT_A4.md`, `PROMPT_A5.md`, `PROMPT_GITHUB.md`, `PROMPT_GITHUB_2.md`, `PROMPT_MANIFEST.json`.
- **Tarihsel 9 rapor (`2112026_*`, `21122026_*`) %100 korunur:** Hiçbiri silinmez veya yeniden adlandırılmaz (denetim izi).
- **Eski prompt dosyaları:** `PROMPT_GOOGLE_AI_1..5.md` ve `PORMPT_GEMINI.md`, yeni promptların `read-back` doğrulaması tamamlandıktan sonra `archive/legacy_prompts/` altına taşınabilir (silinmez; Git geçmişi korunur).
- **Opsiyonel yeniden üretim listesi:** Yeni standartla ilk tam pilot döngüde `A0 → A_GITHUB → GITHUB_2 → A1..A5 → A0` zinciri `YYYYMMDD_AGENT_ID_REPORT.md` adlarıyla çalıştırılıp tüm `ODR-12` ve `NEXT_AGENT_HANDOFF` alanları doğrulanır.

### F.2 GitHub Yükleme Sırası (Proje Sahibi İçin)

1. `PROMPT_MANIFEST.json` dosyasını `main` kök dizinine yükle.
2. `PROMPT_A0.md` … `PROMPT_A5.md`, `PROMPT_GITHUB.md`, `PROMPT_GITHUB_2.md` dosyalarını yükle.
3. `ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md` denetim raporunu yükle.
4. `DIS_AJANLARIN_ONERILERI` (1 B) için Proje Sahibi kararı al (doldur veya arşivle).
5. **Kurulum sonrası zorunlu `read-back`:** GitHub'a yüklenen her dosya için `sha256sum` çıktısını `PROMPT_MANIFEST.json` ile birebir karşılaştır.

---

## BÖLÜM G — 8 NİHAİ KONTROL SORUSUNA CEVAPLAR

1. **Tüm canlı GitHub dosyaları eksiksiz envanterlendi mi?** → **EVET** (`main` dalındaki 19/19 dosya, `TRUNCATED: False`, 18 metin/Markdown dosyası indirilip denetlendi; `ARFEZ_AI_v7.1.md` git blob SHA doğrulandı).
2. **8 ajanın tamamı için yeniden yapılandırılmış, kısaltmasız prompt dosyası üretildi mi?** → **EVET** (`PROMPT_A0.md` … `PROMPT_A5.md`, `PROMPT_GITHUB.md`, `PROMPT_GITHUB_2.md` — toplam `602,857` B, `5,462` satır, `17/17` kontrol `PASS`).
3. **Tüm promptlarda ortak 6 aşamalı protokol, `YYYYMMDD_AGENT_ID_REPORT.md`, `read-back` ve `NEXT_AGENT_HANDOFF` zorunlu mu?** → **EVET** (8/8 dosyada otomatik testle doğrulandı).
4. **ARFEZ AI v7.1 normatif kuralları, KISIM VI veya 8 değişmez kilit değiştirildi mi?** → **HAYIR** (tamamı %100 korundu; `PROMPT_GITHUB.md` içinde eksik olan 8/8 kilit referansı geri yüklendi).
5. **Otomatik orkestrasyon veya canlı işlem yetkisi eklendi mi?** → **HAYIR** (`MANUAL_AGENT_DISPATCH`, `auto_orchestration: DISABLED`, `LIVE_EXECUTION_ALLOWED=false`).
6. **Tarihsel 9 canlı rapor veya üretim kodu değiştirildi/silindi mi?** → **HAYIR** (sıfır değişiklik; yalnızca yeni yerel çıktılar üretildi).
7. **Yeni promptlar ve bu rapor GitHub'a push edildi mi?** → **HAYIR** (`GITHUB_WRITE_UNVERIFIED` / `LOCAL_WORKSPACE_ONLY` — bu ortamda GitHub yazma yetkisi bulunmuyor; dosyalar yerel `/rebuilt_prompts/` ve `/public/rebuilt_prompts/` dizinlerinde indirilmeye hazır).
8. **10 masa başı test senaryosu canlı çalışma zamanında çalıştırıldı mı?** → **HAYIR** (tümü açıkça **`DESIGN_REVIEW_ONLY`** olarak etiketlenmiştir).
