# ARFEZ AI v7.1 — Uygulama Geliştirme Deposu

> **Tek Bağlayıcı Şartname (SSOT):** [`ARFEZ_AI_v7.1.md`](./ARFEZ_AI_v7.1.md)  
> **SSOT Eşikler & Kilitler:** [`arfez_repo/config/thresholds.yaml`](./arfez_repo/config/thresholds.yaml)  
> **Uygulama Yol Haritası:** [`docs/APP_BUILD_ROADMAP.md`](./docs/APP_BUILD_ROADMAP.md)  
> **Çalışma Modu:** `MANUAL_AGENT_DISPATCH` · `auto_orchestration: DISABLED` · **Nihai Yetki:** `PROJECT_OWNER`

---

## Temiz Klasör Haritası (Tek Kaynak İlkesi)

```text
ARFEZ_AI_v7.1/
├── README.md                    # Bu başlangıç rehberi
├── ARFEZ_AI_v7.1.md             # TEK bağlayıcı ana şartname (EK-N.1 güncel)
├── src/                         # Aktif web uygulaması (React + TypeScript + Vite + Tailwind)
├── public/downloads/            # İndirilebilir paketler (P0 ZIP, arfez_repo ZIP, manifest, final rapor)
├── arfez_repo/                  # TEK kanonik Python motoru (44 dosya)
│   ├── arfez/core/              #   13 çekirdek modül (sell, risk, pit, gates, pipeline, vb.)
│   ├── config/thresholds.yaml   #   EK-F SSOT eşikleri ve 8 güvenlik kilidi
│   ├── tests/                   #   Doğrulama ve senaryo test paketi
│   └── reports/                 #   Doğrulama kanıt raporları
├── prompts/                     # TEK güncel ajan prompt seti (v7.1-SYNC-2026-12-21-P0)
│   ├── PROMPT_MANIFEST.json
│   └── PROMPT_A0..A5.md, PROMPT_GITHUB.md, PROMPT_GITHUB_2.md
└── docs/                        # Dokümantasyon ve tarihsel arşiv
    ├── APP_BUILD_ROADMAP.md     # Uygulama yazma yol haritası (modül → API → ekran)
    ├── 20261221_P0_REPAIR_FINAL_REPORT.md
    ├── ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md
    ├── ARFEZ_AI_v7.0.md         # Tarihsel v7.0 (salt okunur)
    ├── ARFEZ_AI_v7.0_ARCHIVE_NOTE.md
    └── archive/
        ├── historical_reports/  # 9 tarihsel ajan raporu (değiştirilmeden korundu)
        └── local_drafts/        # Eski yerel taslak kopyaları
```

> Kaldırılan mükerrer klasörler: `arfez_workspace/`, `arfez_live/`, `rebuilt_prompts/`, `public/rebuilt_prompts/`, `p0_repair/`, `public/p0_repair/` (tüm benzersiz içerikler yukarıdaki tekil klasörlere taşınarak sıfır veri kaybıyla sadeleştirildi).

---

## Hızlı Başlangıç

### 1. Web Arayüzü (React + Vite)
```bash
npm install
npm run dev      # http://localhost:3000
npm run lint     # tsc --noEmit
npm run build    # dist/ üretim derlemesi
```

### 2. Python Çekirdek Motoru & Testler (`arfez_repo/`)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e arfez_repo
python3 -m tests.run_all_tests   # arfez_repo/ dizininden çalıştırılır
```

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
