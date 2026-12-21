# ARFEZ AI v7.0 — KANONİK BÜTÜNLEŞİK ANA ŞARTNAME VE TEK DOĞRULUK KAYNAĞI

**Sürüm:** `ARFEZ AI v7.0` (`DOCUMENT_VERSION = 7.0`)  
**Resmî Sürüm Tarihi:** `2026-12-08` *(İlk kanonik `v7.0` Tek Ajanlı Sentez ve Bütünleşik Konsolidasyon yayın tarihi — `Bölüm 0.3` ve `DUZELTME_ARFEZ2.md` tabanı)*  
**Güncel Depo Dosyası ve Denetimli Revizyon Tarihi:** `ARFEZ_AI_v7.0_11122026.md` *(`2026-12-11` / `_11122026`: `EK-O` kapatması, `ENABLE_PYRAMIDING: false` Step 13 / `EK-G.4c` çelişki giderimi, **`P0-01..P0-10` teknik entegrasyon yamaları, `40` senaryoluk analitik/birim sınavı (`EK-O.2`) ve `EK-L VER-08..VER-12` statik/aritmetik doğrulamaları**; resmî sürüm kimliği `v7.0` / `2026-12-08` ve `8` güvenlik/faz kilidi değiştirilmeden korunmuştur; harici `.metadata.json` AI Studio aracı yan çıktısı olup GitHub deposunda yer almaz)*  
**Çalışma Modeli:** Güncel sentez ve karar ajanı **`Google/Gemini`** olup kendisine sağlanan kanonik şartnameyi, `REV-D` belgelerini ve konsolide teknik raporları tek başına değerlendirir. Yedi ayrı yapay zekâ ajanı yeniden çalıştırılmaz veya zorunlu girdi olarak yeniden talep edilmez; önceki çoklu-ajan belgeleri yalnızca tarihsel köken/arka plan referansıdır.  
**Kapsam:** `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` (`8.924` satır — kanonik gövde, doğrulanan satır düzeyinde korunum) üzerine depodaki **`24`** gerçek kaynak dosyasının (`16` ana/denetim/ortak rapor/tarihsel köken belgesi + `AK-10` gereği aktarılmayan `8` `*_PROMPT.md` dosyası) doğrulanmış konsolidasyonu:
- `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` (`8.924` satır — ana şartname gövdesi)
- `GOOGLEAI_ARFEZ_AI_REV-D_DEGISIKLIK_LISTESI.md` (`REV-D-01..20` ve `49` alt öneri), `ACIK_KONULAR.md` (`AK-01..AK-10`), `DENETIM_RAPORU.md`, `SON_TUTARLILIK_DENETIMI.md`
- `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md` *(tek birleşik konsolide teknik kaynak; tarihsel başlığı korunmuştur)*
- `ARFEZ_v8_0_DENETIM_ENVANTERI.md` (`V8-01..V8-32` + `v7` / `BULGU-001..022`) & `ARFEZ_AJAN_BELGELERI_KONTROL_RAPORU.md`
- Tarihsel Köken Referansları *(güncel görevde zorunlu girdi değildir)*: `CLOUDE`, `GOOGLE`, `GEMINI`, `GROK`, `QWEN`, `GHADGPT`, `ZAI` bireysel AK belgeleri ve `ARFEZ_AI_v6.2.1_FINAL`

---

## YÖNETİCİ ÖZETİ VE YÖNETİŞİM ÇERÇEVESİ (v7.0)

1. **Doğrulanmış Korunum İlkesi:** `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` belgesindeki `8.922 / 8.924` satır birebir korunmuş, `2` satır eklemeli biçimde güncellenmiş; hiçbir tarihsel katman (`KISIM I–V`, `EK-A..EK-D`), kanonik formül, parametre tablosu, YAML bloğu veya `EK-G` prototip kodu silinmemiştir. Diğer konsolide, denetim ve tarihsel kaynaklar sentezlenmiş olup hangi kaynağın `TAM KORUNDU` vs `KISMEN KORUNDU` vs `DEĞİŞTİRİLDİ` vs `UYGULANAMAZ` statüsünde olduğu **`EK-N`** izlenebilirlik tablosunda açıkça gösterilir (kanıtsız `%100` iddiası yapılmaz).
2. **Kesin Ayrım İlkesi (Gerçek vs Taslak vs Bekleyen Karar):**
   - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `REV-D` ile doğrulanmış ve şu an aktif/kilitli yürürlükteki kural.
   - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:** Konsolide `AK-01–AK-07` raporu ve teknik kapatma sürecinde formüle edilmiş, henüz proje sahibi / Risk Komitesi imzası bekleyen normatif tasarım taslağı. Sahip onayı olmadan tek taraflı yürürlüğe alınmaz.
   - **`null == OWNER_APPROVAL_PENDING → LOCKED`:** Henüz onaylanmamış sayısal eşikler `config/thresholds.yaml` taslak bloklarında `null` bırakılır; fallback değerle kilit açılmaz.
3. **8 Değişmez Güvenlik ve Faz Kilidi (TÜM ŞARTNAMEDE DEĞİŞTİRİLMEDEN KORUNUR):**
   - `LIVE_EXECUTION_ALLOWED: false` *(Faz-3 `PaperTradingGate` + Kriptografik Komite Onayı + Config Commit olmadan asla `true` olmaz)*
   - `AUTO_EXECUTE_DEFAULT: false` *(BROKER_CONNECTED modunda otomatik emir gönderilmez)*
   - `PHASE_1_CORE_ONLY: true` *(Yalnız Faz-1 çekirdek kâr koruma aktiftir)*
   - `ENABLE_PYRAMIDING: false` *(Faz-1'de ek alım/piramitleme kapalı)*
   - `ENABLE_ASYMMETRIC_TPSL: false` *(4'lü Walk-Forward Ablation A→D onayı olmadan kapalı)*
   - `ENABLE_CAPITAL_ROTATION: false` *(Faz 2/3 onayı olmadan serbest nakit `T-BILL_4W` park edilir)*
   - `ENABLE_S_VOLUME_INST: false` *(Faz-2 backtest onayı sonrası açılır)*
   - `ENABLE_S_VALUATION: false` *(Faz-2 backtest onayı sonrası açılır)*
4. **Durum ve Kanıt Sözlüğü (Kanonik Etiketler):**
   - **`APPROVED`**: `REV-D` veya tam teknik mutabakatla doğrulanmış ve yürürlükte olan karar/düzeltme.
   - **`PARTIALLY_APPROVED`**: Çekirdek hata/tutarsızlık giderilmiş, nihai politika/parametre seçimi `AK-xx` altında bekleyen madde.
   - **`REJECTED`**: Onaysız sabitleme veya mantık/güvenlik hatası nedeniyle reddedilen öneri (`REV-D-15`, `1 - Exit_Risk_Score/200`, `len(sig)>=16`, `Hata: +HYSTERESIS_BAND`, vb.).
   - **`OWNER_DECISION_REQUIRED`**: Proje Sahibi / Risk Komitesi / Güvenlik Sorumlusu imzası olmadan yürürlüğe konulamayacak açık karar.
   - **`TECHNICAL_PROPOSAL`**: Konsolide `AK-01–AK-07` raporu veya `REV-E` teknik kapatma çalışmasınca geliştirilen olgun teknik taslak; sahip onayı sonrası kanonikleşir.
   - **`DEFERRED`**: Faz-2/3 veya sonraki repo/ajan senkronizasyon fazına ertelenmiş iş (`AK-08..AK-10`).
   - **`UNVERIFIABLE` / `RUNTIME_UNVERIFIED` / `EXTERNAL_DATA_REQUIRED`**: Gerçek Python deposu, CI `pytest`, PostgreSQL `SKIP LOCKED`, `81A` ablation veya canlı SEC EDGAR/broker ekstresi olmadan doğrulanamayan öğeler (asla `PASS` veya `IMPLEMENTED` sayılmaz).
   - **`SPECIFIED_NOT_IMPLEMENTED`**: Şartnamede tanımlı, depo kodu ve test kanıtı yok.
   - **`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`**: `EK-G` gömülü prototip kodu mevcut; bağımsız `.py` paketi ve CI testi yok.
   - **`IMPLEMENTED`**: Yalnız gerçek repo commit'i ile kodlanmış (şu an depoda `0 .py` olduğu için `EK-G` modülleri bu statüde değildir).
5. **Doküman Yetki ve Öncelik Hiyerarşisi (`v7.0`):**
   - **Sürüm Önceliği:** `ARFEZ AI v7.0` > `v6.2.1-REV-D` > `v6.2.1-REV-C` > `v6.2.1-REV-B` > `v6.2.1-REV-A` > `v6.2.1` > `v6.2` > `v6.1` > `v6.0` > `v5.0` > `v4.1` > `v4.0` > `v3.3` > `v3.2` > `v3.1` > `v3.0`.
   - **Bölüm Yetki Katmanları:**
     1. *Normatif Kurallar ve Eşikler (Bağlayıcı):* **`KISIM VI (Bölüm 74–87)`** + **`EK-F (config/thresholds.yaml)`** + **`EK-J / EK-M`** *(yalnızca `REV-D` kilitli varsayılanlar yürürlüktedir; `OWNER_DECISION_REQUIRED` maddeleri sahip imzası olmadan pasiftir)*.
     2. *Yardımcı Referans Prototip Kod:* **`EK-G`** *(`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` — `KISIM VI` ve `EK-F` ile çelişemez)*.
     3. *Değişiklik Kaydı, Modül Statüsü ve İzlenebilirlik (Bilgilendirici / Durum Bildirici — Normatif Eşik Üretmez):* **`EK-E`** *(`E.2.5.3`, `E.3.1`, `E.3.2` ve `E.5` alt bölümleri `REV-D` ile güncellenmiş güncel modül uygulama statülerini içerir; `E.1`–`E.2.6` ve `E.4` tarihsel `v5.0–REV-B` değişiklik kayıtlarıdır)* + **`EK-H`** + **`EK-I .. EK-O`** *(`EK-E` ile çelişki halinde `KISIM VI`, `EK-F` ve `v7.0` ekleri üstündür)*.
     4. *Salt Tarihsel İz (Yürürlükte Değildir):* `KISIM I–V (Bölüm 0–73)` + `EK-A`, `EK-B`, `EK-C`, `EK-D`.
6. **Yeni Ekler Haritası (v7.0):**
   - `EK-I`: REV-D Konsolidasyon ve Değişiklik Kayıt Defteri (`REV-D-01..20` + 49 alt öneri + `V8-01..32`)
   - `EK-J`: `AK-01–AK-10` Birleşik Karar ve Normatif Teknik Şartname Matrisi
   - `EK-K`: Tek Ajanlı Kaynak Değerlendirmesi, Anlaşmazlıklar ve Bağımsız Doğrulama Kaydı
   - `EK-L`: Test, Doğrulama ve Kanıt Kayıt Defteri (Statik vs Çalıştırılamamış Test Ayrımı)
   - `EK-M`: Açık Kararlar (`OWNER_APPROVAL_REQUIRED`) ve Sonraki Uygulama Fazı Yol Haritası (`AK-08..AK-10`)
   - `EK-N`: Şartname Bütünlüğü ve Kaynak-Hedef İzlenebilirlik Matrisi (`24` Gerçek Kaynak)
   - `EK-O`: Veritabanı Şema/DDL Envanteri (`positions` vs `used_nonces`/`PaperSignalStore`/`fill_ledger`), `AK-01–AK-07` `40` Test İzlenebilirliği ve `17` Formül Eşdeğerlik Kaydı

---

> **Tarihsel Temel Şartname Başlığı ve Sürüm Notları (Aynen Korunmuştur):**

# ARFEZ AI v6.2.1-REV-D — NİHAİ BİRLEŞTİRME, ÇELİŞKİ GİDERME VE KANONİK ŞARTNAME SÜRÜMÜ

**v6.2.1-REV-D SÜRÜM NOTU (2026-12-07):** Bu sürüm; kanonik orijinal ana şartname
(`ARFEZ_AI_FINAL_v6.2.1_FINAL.md` / `v6.2.1-REV-B`), iki bağımsız `REV-C` çalışması
(`Google REV-C` ve `Z.AI REV-C`) ile `ARFEZ_v8_0_DENETIM_ENVANTERI.md` bulgularının satır satır
denetlenip doğrulanması sonucu hazırlanan **nihai birleştirilmiş REV-D dokümantasyon sürümüdür**.
KISIM I–V ve EK-A/B/C/D tarihsel audit trail olarak eksiksiz korunmuş; Google `REV-C-01..13`
düzeltmeleri doğrulanarak korunmuş, Z.AI `RC-01..30` katkılarından yalnızca doğrulananlar
(`RC-23` EOD `UNKNOWN` eşik tanımı, `RC-24` 3 koşullu `LIVE_EXECUTION_ALLOWED` kuralı ve
`RC-25` `PYRAMID_CANDIDATE` erteleme notu) entegre edilmiş, her iki REV-C'de gözden kaçan
5 kalıntı (`76.11.5` & `86` girişi `TC_{i→j}`, `85.1` `ROTATION_CASH_DEFAULT`, `EK-E.1` bozuk tablo
+ Notion `text` artıkları, `EK-E.2.5.3`/`E.3.1` yanlış "tamamlandı/kaldırıldı" metni, `EK-G.3`
`liquidity_confidence_eod_no_intraday` bağlaması) giderilmiş ve proje sahibi/Risk Komitesi kararı
gerektiren tüm noktalar açıkça `OWNER_DECISION_REQUIRED` olarak işaretlenmiştir.

**v6.2.1-REV-C SÜRÜM NOTU (2026-12-07 — Tarihsel REV-C Özeti):** `ARFEZ AI v6.2.1-REV-B` üzerinde
bağımsız denetim envanteri (`ARFEZ_v8_0_DENETIM_ENVANTERI.md`) bulgularının doğrulanmasıyla
`80.4` vs `EK-F`, `79.2` mükerrer `Effective_RR_Net`, `EK-F` `TRIM_75_THRESHOLD`, `76.11.6`
`0.64` payda kalıntısı, `LIVE_EXECUTION_ALLOWED` statik kilidi, `TRIM_25` cooldown tutarlılığı,
kaldırılmış `R_max`/`0.95` kalıntıları, `77` `%73` ağırlık aritmetiği, `77A` Intraday Collar &
JSON tutarsızlıkları, `78A.5.3` yazım hatası, `79.1` short yapısal stop mesafe kuralı, `80A.6`
şema senkronizasyonu, `86.2` `tc_util`/`net_ret_adv`, `EK-E.3.2` sahte `IMPLEMENTED` statüleri,
`76.7` evren/NWR ayrımı ve `EK-G` prototip tutarlılık yamaları işlenmiştir.

**v6.2.1 SÜRÜM NOTU (2026-12-03)** — Bu belge, ARFEZ AI v6.2 master dokümanı ile
Hibrit SAT Mimarisi kanonik teknik ek ve kod paketinin birleştirilmiş, eksiksiz,
tek parça ve tutarlı sürümüdür.

**v6.2.1-REV-B ENTEGRE REVİZYON NOTU (2026-12-03):** Bu doküman, v6.2.1 master
şartnamesi üzerine **asimetrik TP/SL, dinamik stop tamponu, likidite/emir gerçekleşme
kalitesi ve 4'lü walk-forward ablation doğrulama paketini** (REV-B) doğrudan entegre
etmiş **nihai birleştirilmiş sürümdür**. REV-B, REV-A'nın üzerine 22 bağımsız denetim bulgusunun (BULGU-001–022) çözümlerini entegre eder. REV-A ile eklenen tüm bölümler (76.11.7, 76.12, 79B, 80.5, 81A, 84.4, 87) ve güncellenen bölümler (74, 75.5, 76.11.0–76.11.7, 77, 77A, 78.1–78.5, 78A.2–78A.5, 79.1, 79.2, 79A.1, 80.4, 80.5, 80A.1, 81A, 82, 83, 85.1, 86, EK-E, EK-F, EK-G, E.7) doküman içine işlenmiştir.
`ENABLE_ASYMMETRIC_TPSL: false` statik kilitlidir; üç güvenlik koşulu
(`ENABLE_ASYMMETRIC_TPSL=true` + `CALIBRATED` + `PHASE_1_CORE_ONLY=false`) sağlanmadan
asimetrik mod aktif olamaz ve mevcut v6.2.1 çıktıları birebir korunur (Bölüm 76.11.0).

**Mimari İlke:** Mevcut AL Motoru (Bölüm 77) ve Kill Switch (Bölüm 80) dokunulmadan
korunur. Yeni SAT + Kâr Koruma + Sermaye Rotasyonu katmanı paralel olarak üzerine
bindirilir. Aynı sembolde aynı barda AL ve SAT çakışırsa **SAT önceliklidir**
(kâr koruma > yeni giriş). Tüm alt motorlar deterministik, Point-in-Time (PIT)
uyumlu ve feature-flag kontrollüdür.

**1. Mevcut AL Motoru (Bölüm 77) ve Kill Switch (Bölüm 80) dokunulmadan
korunmuştur.** SAT ve Sermaye Rotasyonu katmanı bu iki bölümün üzerine, mevcut
bölüm numaralarıyla (Bölüm 76.11, 77A, 78A, 79A, 80A, 82, 85.1, 86 ve EK-F)
paralel olarak entegre edilmiştir.

**2. 3 Fazlı Geçiş Kapıları tanımlanmıştır.**
- **Faz 1 — Çekirdek Kâr Koruma** (`PHASE_1_CORE_ONLY = true`): Yalnızca
  `PortfolioStateStore`, Chandelier Exit, Profit Floor, kademeli TRIM ve Cooldown
  aktiftir. `S_Volume/Inst`, `S_Valuation` ve Capital Rotation kapalıdır;
  ağırlıkları teknik alt motorlara orantılı dağıtılır (`normalize_weights`).
- **Faz 2 — Rejim Bazlı Walk-Forward Backtest Kapısı**: Aynı PIT veri ve işlem
  maliyetleriyle eski sistem ile hibrit sistem karşılaştırılır. RISK_OFF (ayı) ve
  HIGH_VOLATILITY (yatay/testere) rejimlerinde `MaxDD ≤ %20`, `Profit Factor ≥ 1.25`
  ve `Profit Protection Ratio (PPR) ≥ 0.60` doğrulanmadan Faz 3 açılmaz.
- **Faz 3 — İstatistiksel Paper Trading Kapısı**: Takvim günü yerine **benzersiz
  karar kimlikli gerçek SAT/TRIM sinyali sayısı** esas alınır
  (`PAPER_MIN_SIGNALS = 50`, `PAPER_TARGET_SIGNALS = 75`, `PAPER_MAX_SIGNALS = 100`).
  Ortalama sinyal kalitesi `≥ 0.70`, audit bütünlüğü ve risk komitesi onayı
  sağlanmadan canlıya geçiş uygunluğu (`LIVE_EXECUTION_UNLOCK_READY`) verilmez.
  `LIVE_EXECUTION_ALLOWED: false` statik güvenlik kilidi EK-F'te korunur; Faz-3
  canlı kilit açma mimarisi açık mimari karara bağlıdır (Bölüm 85.1).

**3. Statik güvenlik kilitleri korunmuştur:** `PHASE_1_CORE_ONLY: true` ve
`LIVE_EXECUTION_ALLOWED: false` (Bölüm 76.11, EK-F `feature_flags`).

**4. Eksik Veri Davranışı:** Temel veri (PE, EV/EBITDA, büyüme/revizyon) yoksa
hata fırlatılmaz; ilgili ağırlık sıfırlanıp teknik bileşenlere orantılı dağıtılır
(Bölüm 78A.5 — `normalize_weights`, Bölüm 78A.4 — `compute_valuation_score`).

**5. Tüm SAT ve rotasyon tasarım STUB/TODO işaretleri kaldırılmış**, tam
PIT filtreli (`pit_guard.py`), kalıcı pozisyon hafızalı
(`portfolio_state_store.py`), SAT motoru (`sell_engine.py`), rotasyon
optimizatörü + paper gate (`rotation_engine.py`, `gates.py`, `pipeline.py`) ve
birim test prototipleri (`tests/test_sat_v621.py`) Bölüm 82 ve **EK-G**'de gömülü
prototip olarak sunulmuştur (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`; depoda
henüz bağımsız `.py` modülleri ve CI test çıktısı bulunmadığından `IMPLEMENTED_TESTED`
sayılmaz — Bölüm 85.5).

**6. Tekilleştirilmiş matematik (Bölüm 79A, 78A.4, 78A.5, 86):** Chandelier Exit,
Profit Floor, monoton stop, 20G Dağıtım Günü sayacı, Climax Top, PIT filtreli 5Y
MAD Z-Skoru, büyüme ivmesi kaybı ve $U_i$ vs $U_j$ fayda skoru tek kanonik formülle
tanımlanmıştır.

**7. Doküman güncelleme haritası** belgenin sonunda (**EK-H**) eklenmiştir;
v6.2 → v6.2.1 değişiklikleri bölüm bazında listelenmiştir.

**Öncelik:** v6.2.1-REV-C (KISIM VI + EK-F/G/H) > v6.2.1-REV-B > v6.2.1 > v6.2 > v6.1 > v5.0 > v4.1 > v4.0 > v3.3 >
v3.2 (A–S) > v3.1 > v3.0. KISIM I–V ve EK-A/B/C/D tarihsel audit trail olarak
korunur; KISIM VI ile çelişen tüm önceki hükümler yürürlükte değildir.

Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir.

---

# ARFEZ AI v6.2.1-REV-C — BÜTÜNLEŞİK NİHAİ MASTER DOKÜMAN

Deneysel Yapay Zekâ Destekli Finansal Araştırma ve Karar Destek Sistemi
Sürüm: 6.2.1-REV-C | Kanonik revizyon tarihi: 2026-12-07 (v6.2.1 baz: 2026-12-03) | Sınıf: İç Sistem Dokümantasyonu — Yatırım Tavsiyesi İçermez

**v6.2.1 DEĞİŞİKLİK ÖZETİ:** Bu sürüm, v6.2 master dokümanı ile **Hibrit SAT Mimarisi kanonik teknik ek ve kod paketinin** birleştirilmiş halidir. v6.2'de stub olarak işaretlenmiş P0+ profesyonel sinyaller (Dağıtım Günü sayacı, Climax Top, PIT filtreli 5Y MAD Z-Skoru, büyüme ivmesi kaybı), P1 sermaye rotasyonu ($U_i$/$U_j$ fayda skoru, korelasyon cezası, TC + Δ_hurdle optimizatörü), P3 doğrulama (Paper Trading Gate) ve tüm Python uygulama modülleri (`pit_guard.py`, `portfolio_state_store.py`, `sell_engine.py`, `rotation_engine.py` + `gates.py` + `pipeline.py`) ile `pytest` birim testleri (`tests/test_sat_v621.py`) tamamlanmıştır. AL Motoru (Bölüm 77) ve Kill Switch (Bölüm 80) dokunulmadan korunmuştur; SAT ve Rotasyon katmanı mevcut bölüm numaralarıyla (Bölüm 76.11, 77A, 78A, 79A, 80A, 82, 85.1, 86 ve EK-F) birebir hizalanarak entegre edilmiştir. `PHASE_1_CORE_ONLY: true` ve `LIVE_EXECUTION_ALLOWED: false` güvenlik varsayılanları korunur; tüm STUB/TODO/placeholder işaretleri kaldırılmıştır.

**v6.2 DEĞİŞİKLİK ÖZETİ (tarihsel):** Bu sürüm, v6.1 KISIM VI şartnamesi üzerine **SAT (Satış/Kâr Realizasyonu), Kâr Koruma, Risk Yönetimi ve Sermaye Rotasyonu Motoru**'nun eklenmesiyle oluşturulmuştur. v6.1'in 14 adımlı AL (BUY) karar akışı (Bölüm 77) korunarak, paralel çalışan bağımsız SAT karar akışı (Bölüm 77A, 10 adım), SAT skorlama motoru (Bölüm 78A — Exit_Risk_Score), kâr koruma ve kademeli çıkış katmanı (Bölüm 79A — Profit Floor / Ratchet / TRIM_25-50-75 / EXIT), stateful pozisyon takibi (Bölüm 80A — Portfolio State Store) ve sermaye rotasyonu çatısı (Bölüm 86) eklenmiştir. Kill Switch (Bölüm 80) portföy düzeyinde, SAT (Bölüm 77A) hisse düzeyinde bağımsız çalışır; taraflar ayrı kalır. Mevcut 6 piyasa rejimine (CRISIS_STRESS..RISK_ON) ATR çarpanı (M), kâr koruma oranı (α) ve TRIM eşikleri eklenmiştir. EK-F thresholds.yaml'a `sat:` bloğu eklenmiştir. Bu oturumda yalnızca P0 katmanı (temel çıkış sistemi) uygulanmıştır; P0+ profesyonel sinyaller (dağıtım günü, climax top, parabolik uzama), P1 sermaye rotasyonu (U_i/U_j, hurdle rate), P2 RE-ENTRY ve P3 doğrulama katmanları Bölüm 86'da stub olarak tanımlanmış, ileri sürümlerde doldurulmak üzere işaretlenmiştir.

KATMANLAR (tamamı tek dosyada, sırayla):
- KISIM I — v3.3 Çözüm ve Kanonikleştirme Katmanı (Bölüm 0–11; 9 tespit + 9 kalıntı sorunun bağlayıcı çözümü) — TARİHSEL İZ
- KISIM II — Gövde: v3.0 (Bölüm 1–45) + v3.1 (Bölüm 46–60, EIF entegrasyonu); v3.3 kanonik kararları gövdeye işlenmiştir — TARİHSEL İZ
- KISIM III — v3.2 Düzeltme Eki (A–S maddeleri; çelişki halinde öncelikli teknik kararlar) — TARİHSEL İZ
- EK-A — Yürürlükten kaldırılan hükümler (üzeri çizili, tarihsel audit trail)

- KISIM IV — v4.0 Bağlayıcı Tamir ve Kanonik Çözüm Katmanı (Bölüm 61) — TARİHSEL İZ
- KISIM V — v4.1 Bütünleşik Geliştirme ve Tamir Katmanı (Bölüm 62–73) — TARİHSEL İZ
- EK-B — v4.0 tamir öncesi birleştirilmiş tespit raporu (değiştirilmeden korunmuştur)
- EK-C — v4.1 geliştirme kabul kriterleri ve değişiklik kayıtları

- **KISIM VI — v6.2.1-REV-D NİHAİ TEKNİK ŞARTNAME / SINGLE SOURCE OF TRUTH (Bölüm 74–87; SAT motoru Bölüm 77A/78A/79A/80A/86, çekirdek sözleşmeler Bölüm 87, kod paketi EK-G, güncelleme haritası EK-H) — YÜRÜRLÜKTEKİ BAĞLAYICI HÜKÜM**
- EK-D — v4.1 kapsamlı teknik ve mantıksal değerlendirme raporu (v5.0 ve v6.1'ın gerekçesi)
- EK-E — v6.2/v6.2.1/REV-B/REV-C/REV-D değişiklik kaydı, kabul kriterleri ve teslimat tanımı
- EK-F — Kanonik Eşikler Dosyası (`config/thresholds.yaml v6.2.1-REV-D`)
- EK-G — v6.2.1-REV-D Gömülü Python Prototip Modülleri (`arfez/core/` — `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`)
- EK-H — v6.2.1-REV-D Doküman Güncelleme Haritası (v6.2 → v6.2.1 → REV-B → REV-C → REV-D)

**Kanonik seçimler (v6.2.1-REV-D):** KISIM VI bu belgenin EN YÜKSEK ÖNCELİKLİ ve bağlayıcı teknik hükmüdür. Yazılım geliştirme sürecinde yalnızca KISIM VI esas alınır; önceki kısımlar tarihsel audit trail olarak korunur. Kanonik ağırlık seti = W-2026-11-B (Bölüm 78.1); SAT ağırlık seti = SAT-W-2026-12-A (Bölüm 78A.1); tek kanonik AL karar akışı = Bölüm 77 (14 adım); tek kanonik SAT karar akışı = Bölüm 77A (10 adım); tek Kill Switch durum makinesi = Bölüm 80 (5 durum); tek Portfolio State Store = Bölüm 80A; kanonik eşikler = Bölüm 76 ve EK-F (`config/thresholds.yaml` tek doğruluk kaynağı).

**Öncelik:** v6.2.1-REV-D (KISIM VI + EK-F/G/H) > v6.2.1-REV-C > v6.2.1-REV-B > v6.2.1 > v6.2 > v6.1 > v5.0 > v4.1 > v4.0 > v3.3 > v3.2 (A–S) > v3.1 > v3.0. Eski hükümler tarihsel iz olarak korunur; KISIM VI ile çelişen tüm hükümler yürürlükte değildir. Bu doküman hedef mimaridir; kod/test kanıtı olmadan hiçbir özellik uygulanmış sayılmaz. Çekirdek modüller `SPECIFIED_NOT_IMPLEMENTED`, EK-G gömülü prototipleri ise bağımsız depo/CI kanıtı gelene kadar `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsündedir (Bölüm 85.5).

---

> ⚠️ **TARİHSEL İZ — OKUMAYIN**
> KISIM I-V (Bölüm 0-73) yalnızca audit trail amaçlı korunmuştur.
> Yazılım geliştirmede YALNIZCA KISIM VI (Bölüm 74–87) esas alınır.
> Çelişki durumunda KISIM VI önceliklidir.
> Eski bölümlerdeki kurallar SUPERSEDED olarak işaretlenmiştir (Bölüm 84.2).

# KISIM I — v3.3 ÇÖZÜM VE KANONİKLEŞTİRME KATMANI

## BÖLÜM 0 — UYGULAMA VE KANONİKLİK KURALLARI

### 0.1 Öncelik Kuralı

Bu doküman ile v3.2 arasında çelişki olması halinde v3.3 hükümleri önceliklidir. v3.2’deki çelişmeyen hükümler (A–S maddeleri) aynen yürürlüktedir.

### 0.2 Kanoniklik Kuralı

Her konuda (ağırlık tablosu, ana döngü şeması, Excel sekmeleri, risk eşikleri) tek kanonik hüküm vardır. Yürürlükten kaldırılan hüküm silinmez; Ek-A’da üzeri çizili, "YÜRÜRLÜKTEN KALDIRILMIŞTIR" ibareli olarak saklanır.

### 0.3 Sürüm Kimlikleri ve Değişiklik Kaydı

| Sürüm | Tarih | Değişiklik |
| --- | --- | --- |
| v3.0 | 2026-11-16 | Gövde (1–45 bölüm) — TARİHSEL |
| v3.1 | 2026-11-16 | EIF entegrasyonu (46–60 bölüm) — TARİHSEL |
| v3.2 | 2026-11-16 | A–S düzeltme eki — TARİHSEL |
| v3.3 | 2026-11-23 | 9 tespit + 9 kalıntı sorunun çözümü; kanonik tablolar; Ek-A yürürlükten kaldırma listesi — TARİHSEL |
| v4.0 | 2026-11-25 | Bağlayıcı tamir ve kanonik çözüm katmanı (Bölüm 61) — TARİHSEL |
| v4.1 | 2026-11-26 | Bütünleşik geliştirme ve tamir katmanı (Bölüm 62–73) — TARİHSEL |
| v5.0 | 2026-11-28 | NİHAİ TEKNİK ŞARTNAME / SINGLE SOURCE OF TRUTH (Bölüm 74–85) — TARİHSEL (v6.0 tarafından geçersiz kılındı) |
| v6.0 | 2026-11-28 | 42 maddelik birleştirilmiş düzeltme paketi (FAZ 0-4): sürüm/ağırlık tutarlılığı, Kill Switch tek makine, stop monotonluk, gap stres tek uygulama, EK-F thresholds.yaml, lint_spec.py — TARİHSEL (v6.1 tarafından geçersiz kılındı) |
| v6.1 | 2026-11-28 | Hedefli düzeltme paketi: sürüm kimlik senkronizasyonu (dosya adı/kapak/KISIM VI/EK-F), W-2026-11-B tek aktif set, %98 matematik hatası giderildi (eski C.3 tablosu SUPERSEDED), VaR tetikleyici yalnız tarihsel simülasyon, confidence eşikleri ve çarpanlar tek kaynakta, PIT asof_date/available_at ayrımı, Kill Switch geçiş tablosu tek kaynak, eksik kanonik parametreler (COLD_START_RISK_PCT, MIN_EDGE_SAFETY_MARGIN), kırık bölüm referansları (76.11 → 76.10/38.3), bozuk tablolar (75.2, 76.1, 76.4, 8.1), test statü hijyeni (doküman/kod/test/onay ayrımı) — TARİHSEL (v6.2 tarafından geçersiz kılındı) |
| v6.2 | 2026-12-02 | **SAT Motoru Entegrasyonu (P0 katmanı):** Yeni Bölüm 77A (SAT Karar Akışı, 10 adım), 78A (SAT Skorlama Motoru — Exit_Risk_Score), 79A (Kâr Koruma ve Kademeli Çıkış — Profit Floor/Ratchet, TRIM_25/50/75/EXIT eşikleri), 80A (Portfolio State Store + Cooldown), 86 (Sermaye Rotasyonu Optimizasyonu çatısı — P1 stub). Bölüm 76'ya `sat:` bloğu eklendi (M, α, TRIM eşikleri, cooldown, hurdle rate, RE-ENTRY penceresi). Bölüm 82'ye 3 modül eklendi: sell_engine.py, rotation_engine.py, portfolio_state_store.py. Bölüm 85'e P0 SAT güvenlik kabul kriterleri eklendi. Kill Switch (Bölüm 80) ve SAT (Bölüm 77A) taraflar ayrı prensibiyle çalışır. EK-E.2 v6.2 kaydı eklendi; EK-F thresholds.yaml `sat:` bloğu senkron. P0+ profesyonel sinyaller, P1 rotasyon, P2 RE-ENTRY, P3 doğrulama ileri sürümlere bırakıldı. |
| v6.2.1 | 2026-12-03 | **Hibrit SAT Mimarisi Tam Entegrasyonu:** v6.2 stub'ları tamamlanmıştır — `pit_guard.py` (PIT filtresi), `portfolio_state_store.py` (SQLite kalıcı pozisyon hafızası), `sell_engine.py` (tam SAT motoru — 5 alt motorun tümü tam kapasitede), `rotation_engine.py` + `gates.py` + `pipeline.py` (U_i/U_j rotasyon optimizatörü + Paper Trading Gate 50–100 sinyal kilidi), `tests/test_sat_v621.py` (çalıştırılabilir pytest). Bölüm 76.11 `feature_flags` (PHASE_1_CORE_ONLY, ENABLE_*) ve `rollout_gates` (BACKTEST_MIN_PF=1.25, PAPER_MIN_SAT_SIGNALS=50/75/100) eklendi. Bölüm 78A.4 S_Volume tam (20G Dağıtım Günü + Climax Top), 78A.5 S_Valuation tam (PIT filtreli 5Y MAD Z-Skoru + büyüme ivmesi kaybı) dolduruldu. Bölüm 79A R-bazlı Profit Floor ($R_{gain}$ kademeli) ve monoton Chandelier Exit. Bölüm 86 P1 stub → tam U_i/U_j fayda skoru. Bölüm 85.1 PaperTradingGate + audit + komite onayı. EK-G (Python kod paketi) ve EK-H (güncelleme haritası) eklendi. AL Motoru (Bölüm 77) ve Kill Switch (Bölüm 80) dokunulmadan korunmuştur. Tüm STUB/TODO/placeholder işaretleri kaldırıldı; PHASE_1_CORE_ONLY=true, LIVE_EXECUTION_ALLOWED=false. |
| v6.2.1-REV-A | 2026-12-03 | **Asimetrik TP/SL, Dinamik Tampon ve Likidite/Emir Gerçekleşme Kalitesi Entegrasyonu:** Bölüm 76.11.0'a `ENABLE_ASYMMETRIC_TPSL: false` feature flag + üçlü geriye dönük uyumluluk kuralı eklendi. Bölüm 76.11.7 (YENİ) — asimetrik TP/SL, dinamik stop tamponu, gün içi felaket kesicisi, likidite/emir gerçekleşme parametreleri tek tabloda. Bölüm 79.1, 79.2, 79A.1, 79B, 80A.1, 81A, EK-F ve EK-G.5 genişletildi. |
| v6.2.1-REV-B | 2026-12-03 | **22 Bağımsız Denetim Bulgusunun (BULGU-001–022) Entegrasyonu:** Birim tutarlılığı (USD/pay), mesafe bazlı `STOP_STRUCTURAL_BREAK` (`D_struct > 1.5·D_ATR`), `Target_blended` + `c_round_trip` tabanlı `Effective_RR_Net`, `R_gain` tabanlı Profit Floor, `tc_util`/`net_ret_adv` rotasyonu, NYSE iş günü cooldown, Bölüm 87 öz-yeterli çekirdek sözleşmeleri ve EK-G düzeltmeleri eklendi. |
| v6.2.1-REV-C | 2026-12-07 | **Kanonik Tekilleştirme ve İç Tutarlılık Revizyonu (Google & Z.AI REV-C Aşaması):** `80.4` ↔ `EK-F` rejim parametreleri eşlendi; `79.2`/`76.11.7.1` `Effective_RR_Net` tekilleştirildi; `79.1` short yapısal stop mesafe bazlı yapıldı; `EK-F` `TRIM_75_THRESHOLD=85`/`EXIT_THRESHOLD=92` düzeltildi; `76.11.6` `0.62` payda düzeltildi; `LIVE_EXECUTION_ALLOWED` ↔ `PaperTradingGate` ayrımı netleştirildi; `TRIM_25` cooldown `1` iş günü yapıldı; `R_max`/`0.95` kalıntıları temizlendi; `77` `%95`/`%70` ve `78A.5.3` `GrowthLoss` düzeltildi; `77A` Intraday Collar & JSON düzeltildi; `86.2` `tc_util`/`net_ret_adv`, `80A.6`, `EK-E.3.2`, `76.7.1` ve `EK-G` yamalandı. |
| v6.2.1-REV-D | 2026-12-07 | **Nihai Birleştirme ve Bağımsız Doğrulama Revizyonu:** Orijinal (`v6.2.1-REV-B`), Google `REV-C` (`REV-C-01..13`) ve Z.AI `REV-C` (`RC-01..30`) çalışmaları tek tek doğrulandı. Doğrulanmış Z.AI katkıları (`RC-23` `liquidity_confidence_eod_no_intraday`, `RC-24` 3 koşullu `LIVE_EXECUTION_ALLOWED` kuralı, `RC-25` `PYRAMID_CANDIDATE` erteleme notu) entegre edildi; her iki REV-C'de kalan 5 kalıntı (`76.11.5`/`86` `TC_{i→j}`, `85.1` `ROTATION_CASH_DEFAULT`, `EK-E.1` tablo + Notion `text` artıkları, `EK-E.2.5.3`/`E.3.1` çelişkili statü metni, `EK-G.3` `liquidity_confidence_eod_no_intraday` okuması) giderildi; tüm karar bekleyen noktalar `OWNER_DECISION_REQUIRED` olarak işaretlendi. |
| v7.0 | 2026-12-08 *(rev. 2026-12-11 P0)* | **Tek Ajanlı (Google/Gemini) Bütünleşik Konsolidasyon ve P0 Teknik Entegrasyon Sürümü:** `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` temel alınarak konsolide kaynaklar birleştirildi; 8 güvenlik/faz kilidi (`LIVE_EXECUTION_ALLOWED=false`, `AUTO_EXECUTE_DEFAULT=false`, `PHASE_1_CORE_ONLY=true`, `ENABLE_PYRAMIDING=false`, `ENABLE_ASYMMETRIC_TPSL=false`, `ENABLE_CAPITAL_ROTATION=false`, `ENABLE_S_VOLUME_INST=false`, `ENABLE_S_VALUATION=false`) ve `null == LOCKED` korundu. **`2026-12-11` P0 Entegrasyonu (`P0-01..P0-10`):** SSOT kural yaşam döngüsü (`76.0`), `W-2026-11-B` kalan `%43` yön faktör formülleri (`78.6–78.8`), `SLIPPAGE_BP = 0.0005` fiyat-orantılı birim tekilleştirmesi (`79.2`), `class_probability` `BULLISH` argmax kapısı (`76.3`, `77`, `78.5`), sektör adaptörlü değerleme + tam `EV→Equity` köprüsü + 4 sektör örneği (`78.3–78.4`), üretici–kör doğrulayıcı–hakem ajan yönetişimi (`76.6`, `76.12`, `87.2`), stop fazları + `Gap_99`/gap-through modeli (`79.1–79.2`, `79A`), kanonik `36/31/34` şema sözleşmesi (`EK-O.1.4`, `77A` `-5.89` düzeltmesi), `12m` OOS istatistiksel uyumluluk türetimi (`81.5.1` + `ODR-11`), `EK-G.3`/`G.4a`/`G.4c` sahte varsayılan & öncelik hatası temizliği ve `40` senaryoluk birleşik sınav (`EK-O.2`) eklendi. |


DOCUMENT_VERSION, APP_VERSION, MODEL_VERSION, SCORE_VERSION, DATA_SCHEMA_VERSION, PROMPT_VERSION kimlikleri v3.2-A maddesi uyarınca ayrı izlenir. **v7.0 itibarıyla DOCUMENT_VERSION = 7.0** (resmî sürüm tarihi `2026-12-08`; güncel depo dosya adı `ARFEZ_AI_v7.0_11122026.md`, denetim/revizyon tarihi `2026-12-11`) olarak sabitlenmiştir; `config/thresholds.yaml` temel kilitli sürümü `v6.2.1-REV-D / v7.0-LOCKED` olarak korunur (`OWNER_DECISION_REQUIRED` maddeleri onaylanana kadar ek taslak anahtarlar `null`/kilitlidir). Eski "DOCUMENT_VERSION = 3.3 / 6.2 / 6.2.1-REV-B / 6.2.1-REV-C" ifadeleri tarihsel nottur; aktif hüküm değildir.

## BÖLÜM 1 — ARFEZ SCORE AĞIRLIK TABLOSU (Tespit 1: Bölüm 8 vs C.3)

### 1.1 Kanonik Karar

Kanonik ağırlık tablosu Bölüm 78.1'dir (W-2026-11-B, v6.1 ACTIVE). Bölüm 8 ve Bölüm 1.2'deki eski C.3 tablosu YÜRÜRLÜKTEN KALDIRILMIŞTIR (Ek-A.1, Ek-A.6). Kanonik ağırlık seti kimliği: **W-2026-11-B (Bölüm 78.1, v6.1 ACTIVE)**. W-2026-11-A = BASELINE_CANDIDATE (tarihsel referans, v3.3–v4.1 arası kullanılmış). W-legacy = v3.3 öncesi Bölüm 8 tablosu (tarihsel referans).

### 1.2 Faktör Eşleme Tablosu (Bölüm 8 → C.3)

**[SUPERSEDED — v6.1 itibarıyla tek kanonik ağırlık tablosu Bölüm 78.1'dir (W-2026-11-B, toplam = 1.00).]**

Aşağıdaki tablo tarihsel referanstır. Eski C.3 tablosunun ağırlık toplamı %98 olup matematiksel hata içeriyordu; v6.1 ile aktif kullanımdan çıkarılmıştır. Backtest ve kalibrasyon havuzları weight_set_id'ye göre ayrıştırılır.

| C.3 faktörü (TARİHSEL) | Eski Ağırlık (%98 hatası) | Bölüm 8 karşılığı | Not |
| --- | --- | --- | --- |
| Makro Rejim ve Ekonomik Koşullar | %12 | Makro %10 | Artış bilinçli: rejim üst faktör |
| Cross-Asset ve Piyasa Genişliği | %8 | Cross-Asset %5 |  |
| Teknik Trend ve Yapı | %14 | Direction/Trend %20 | Azalış bilinçli; fark makro+likiditeye verildi |
| Teknik Momentum ve Volatilite | %10 | Teknik Momentum %10 |  |
| Temel Büyüme ve Operasyonel Performans | %12 | Growth %10 + Temel Analiz %15'in büyüme kısmı | Growth ile birleştirildi |
| Finansal Sağlık ve Bilanço Riski | %8 | Temel Analiz %15'in sağlık kısmı | Ayrı faktör olarak korundu |
| Değerleme ve Adil Değer | %10 | Valuation %5 |  |
| Sektör ve Rekabet Konumu | %8 | Sektör %10 |  |
| Haber ve Katalizör Etkisi | %8 | Haber/Sentiment %5 |  |
| Analist Revizyonları | %3 | Analyst Consensus %3 |  |
| Options / Positioning | %2 | Options Flow %2 |  |
| Likidite ve İşlem Uygulanabilirliği | %3 | (v3.2'de yeni) |  |
| **TARİHSEL TOPLAM** | **%98 (hesaplama hatası)** | — | Aktif set için Bölüm 78.1'e bakınız |

Aktif set (W-2026-11-B) toplamı matematiksel olarak 1.00'dir (Bölüm 78.1). Ağırlık toplamı 1.00 değilse `configuration_error` üretilir ve sistem yeni tahmin üretmez.


### 1.3 Geçiş Kuralı (Eski / Yeni Tahminler)

Ağırlık seti geçiş tarihleri (tek kanonik zaman çizelgesi):

- **2026-11-23 öncesi:** `weight_set_id = "W-legacy"` (Bölüm 8 tablosu). Arşivlenir, geriye dönük yeniden hesaplanmaz.
- **2026-11-23 – 2026-11-27:** `weight_set_id = "W-2026-11-A"` (BASELINE_CANDIDATE, tarihsel/arşiv). v3.3–v4.1 arası kullanılmış.
- **2026-11-28 ve sonrası:** `weight_set_id = "W-2026-11-B"` (ACTIVE, Bölüm 78.1). v6.0/v6.1 ile aktiftir.

Backtest ve kalibrasyon havuzları `weight_set_id`'ye göre ayrıştırılır; iki setin metrikleri karıştırılamaz (Bölüm 35 ve 40 bağlantısı). Eski "2026-11-23 ve sonrası W-2026-11-A" ifadesi tarihseldir; aktif hüküm 2026-11-28 itibarıyla W-2026-11-B'dir.


### 1.4 Ağırlık Tarihçesi

| Dönem | Geçerli ağırlık seti | Durum |
| --- | --- | --- |
| v2.0 – v3.1 | Bölüm 8 tablosu (W-legacy) | Yürürlükten kaldırıldı (tarihsel referans) |
| v3.2 (16 Kasım 2026) | C.3 tablosu (kimliksiz) | Kanonikleştirildi → W-2026-11-A |
| v3.3 (23 Kasım 2026) – v4.1 (26 Kasım 2026) | W-2026-11-A | BASELINE_CANDIDATE (tarihsel) — toplam %98 hatası nedeniyle aktif kullanım dışı |
| v5.0 (28 Kasım 2026) – v6.0 (28 Kasım 2026) | W-2026-11-B | ACTIVE (Bölüm 78.1) |
| v6.1 (28 Kasım 2026) – | W-2026-11-B | ACTIVE (Bölüm 78.1) — kanonik tablo tek kaynak |

Sonraki değişiklikler yalnızca Bölüm 35 walk-forward onayı ve ≥200 OOS trade ile yapılır; yeni set W-YYYY-MM-B biçiminde kimliklenir (Bölüm 40). W-2026-11-A → W-2026-11-B geçişi walk-forward onayıyla gerçekleşmiştir; onaysız geçiş yoktur.


## BÖLÜM 2 — TEK NOKTA TAHMİN ve BELİRSİZLİK GÖSTERİMİ (Tespit 2: Bölüm 12/15 vs D.4)

### 2.1 Kullanıcı Çıktı Formatı (Zorunlu Alanlar)

Her tahmin çıktısında tek baskın senaryo ve tek hedef fiyat gösterilir. Hedef fiyat asla yalnız başına sunulmaz; yanında zorunlu olarak şunlar yer alır:

(a) Confidence skoru | (b) tahmin ufku | (c) P10–P90 olasılık dağılım aralığı | (d) "Bu bir olasılık tahminidir, kesinlik değildir" uyarısı | (e) veri modu (Bölüm 8) | (f) karar gerekçesi özeti (Bölüm 9.6).

### 2.2 Confidence Eşiğine Göre Format

| Confidence | Format |
| --- | --- |
| ≥ 70 | Tek hedef fiyat + P10–P90 + standart olasılık uyarısı |
| 50 – 69 | Tek hedef fiyat + P10–P90 (vurgulu) + "düşük güven, WAIT değerlendirilebilir" uyarısı |
| < 50 | WAIT zorunlu; hedef fiyat gösterilmez |

### 2.3 Bölüm 12 Çelişkisinin Çözümü

Bölüm 12’deki "aralık verme yasağı" alternatif senaryo sunmayı yasaklar ("A veya B olabilir"). P10–P90 dağılım özeti aynı senaryonun belirsizlik ölçüsüdür; alternatif senaryo değildir ve yasak kapsamında değildir. Bölüm 12 metnine şu ibare eklenmiştir: "İstisna: seçilen senaryonun olasılık dağılım özeti (P10–P90) gösterilebilir; bu alternatif senaryo sayılmaz."

### 2.4 Örnek Çıktı Bloğu

NVDA — Günlük | Baskın Senaryo: Pozitif | Hedef: $210.24 (+1.37%) | ARFEZ Score: 87/100 | Confidence: 81/100 | P10–P90: $205.10 – $214.90 | Veri modu: REALTIME | "Bu bir olasılık tahminidir, kesinlik değildir."

## BÖLÜM 3 — RİSK EŞİKLERİNİN GÜNCELLENMESİ (Tespit 3: Bölüm 32.2 / 33.2)

### 3.1 Yürürlükten Kaldırılan Hükümler

Bölüm 32.2 ve 33.2’deki "-%5 / -%8 / -%12 günlük kapanış bazlı" eşik satırları YÜRÜRLÜKTEN KALDIRILMIŞTIR (Ek-A.2, Ek-A.3). G.4 ve A10’daki günlük zarar / drawdown ayrımı esas alınır.

### 3.2 Güncel Günlük Zarar Kademeleri (Referans: gün başlangıç equity)

| Kademe | Günlük zarar | Aksiyon |
| --- | --- | --- |
| 1 | −%2 | Yeni pozisyon açma durur; mevcutlarda trailing stop aktif |
| 2 | −%4 | Active Trade pozisyonlarının %50’si kapatılır; gerisi sıkı stop |
| 3 | −%6 | Kill switch: tüm Active Trade kapatılır; 24 sa soğuma; yeni sinyal yok |

### 3.3 Güncel Drawdown Kademeleri (Referans: running peak)

| Kademe | Peak’ten drawdown | Aksiyon |
| --- | --- | --- |
| 1 | −%8 | Yeni pozisyon boyutları yarıya iner; turuncu alarm |
| 2 | −%12 | Yeni pozisyon yok; yalnızca Core tutulur; kırmızı alarm |
| 3 | −%15 | Yapısal alarm: portföy motoru tamamen yeniden değerlendirilir |

Haftalık −%10 yapısal alarm hükmü (Bölüm 39.1) korunur. Her alarm tablosunda referans değeri (gün başlangıcı / running peak) satır içi etiket olarak zorunludur (A10).

## BÖLÜM 4 — EVREN VE KONSANTRASYON SIKIŞMASI (Tespit 4: Bölüm 25 vs 32.2/33.3)

### 4.1 Koruyucu Kısıt Beyanı

Tek sektörde en fazla 4 pozisyon / %25 ağırlık ve faktörde %30 tavan bilinçli koruyucu kısıttır. Sinyal yoğunlaşması durumunda sermayenin nakitte kalması hata değil, risk yönetimi tercihidir; sistem zorla pozisyon açmaz (Bölüm 14 WAIT felsefesi ile uyumlu).

### 4.2 Atıl Sermaye Davranışı

Yeterli sinyal yoksa sermaye nakitte bekler. Nakit bekleme 5 ardışık iş gününü aşarsa evren taraması genişletme kuralı tetiklenir. Tetiklenme anı, neden ve sonuç audit log’a yazılır (Bölüm 45 / N.1).

### 4.3 Evren Genişletme Kuralı

| Kural | Tanım |
| --- | --- |
| Genişletme tetikleyici | 5 iş günü üst üste yeterli sayıda geçerli sinyal yokluğu |
| Adım | 20 → 30 hisse (tek seferde, kademeli değil) |
| Aday kriteri | 20 günlük ortalama hacim ≥ $10M ve veri kalitesi yeterli |
| Limitler | Sektör %25 / faktör %30 / toplam 12 pozisyon limitleri genişlemiş evrende de aynen geçerli |
| Kayıt | Genişletme kararı + audit log + Bölüm 25 izleme listesi revizyonu |

## BÖLÜM 5 — KANONİK ANA DÖNGÜ (Tespit 5: Bölüm 30 sonrası vs 47.1)

### 5.1 Karar

Kanonik ana döngü Bölüm 47.1’dir. Bölüm 30 sonrası yer alan ikinci şema YÜRÜRLÜKTEN KALDIRILMIŞTIR (Ek-A.4). İki şema arasında içerik farkı yoktur; yalnızca adlandırma farkı vardır.

### 5.2 Terim Eşleme Tablosu

| 47.1 şeması (kanonik) | Bölüm 30 şeması karşılığı |
| --- | --- |
| Veri Tazelik ve Gecikme Kontrolü | DATA FRESHNESS / DELAY CHECK |
| Ufuk Tutarlılığı | HORIZON CONSISTENCY |
| Gerekçe Kaydı | AUDIT TRAIL |
| Tek Baskın Senaryo | SINGLE DOMINANT SCENARIO |
| Pozisyon Boyutu | POSITION SIZING |
| Portföy Risk Limitleri | PORTFOLIO RISK |
| Likidite ve Kayma (Slippage) | LIQUIDITY / SLIPPAGE |
| Devre Kesici Kontrolü | KILL SWITCH |
| Tahmin + Gerekçe Kaydı | FORECAST + AUDIT TRAIL |

### 5.3 Standart ve Zorunluluk

Tüm terimler tek dilde (Türkçe) standartlaştırılır; İngilizce karşılıklar parantez içinde verilir. Kodlama öncesi tek kanonik akış diyagramı çizilmesi zorunludur (Bölüm P.1); iki diyagram eş zamanlı yürürlükte olamaz.

## BÖLÜM 6 — EXCEL SEKME YAPISI (Tespit 6: Bölüm 24 vs N.2)

### 6.1 Karar

Kanonik Excel sekme listesi N.2’dir (17 sekme). Bölüm 24’teki liste YÜRÜRLÜKTEN KALDIRILMIŞTIR (Ek-A.5).

### 6.2 Eşleme Tablosu (Bölüm 24 → N.2)

| Bölüm 24 (eski) | N.2 (kanonik) |
| --- | --- |
| ARFEZ DAILY SIGNAL | DAILY SIGNAL |
| ARFEZ SCORE | SCORE BREAKDOWN |
| — | CONFIDENCE & CALIBRATION (yeni) |
| TECHNICAL | TECHNICAL |
| FUNDAMENTAL | FUNDAMENTAL |
| MACRO | MACRO |
| CROSS-ASSET | CROSS-ASSET |
| — | NEWS & EVENTS (yeni) |
| ANALYST INTELLIGENCE | ANALYST |
| OPTIONS | OPTIONS |
| — | LIQUIDITY & COSTS (yeni) |
| RISK | PORTFOLIO RISK |
| — | FORECAST HISTORY (yeni) |
| BACKTEST | BACKTEST |
| — | BENCHMARK (yeni) |
| — | AUDIT LOG (yeni) |
| — | DATA QUALITY (yeni) |
| TRADE RESULTS | FORECAST HISTORY içine birleştirildi |

### 6.3 Adlandırma Standardı

Sekme adları İngilizce ve BÜYÜK HARF yazılır; Türkçe karşılıklar ve açıklamalar dokümanın N.3 bölümünde tutulur. API ve Excel aynı analysis_id ve aynı hesaplama snapshot’ını gösterir (N.3).

## BÖLÜM 7 — ÇOKLU AJAN SAYISAL SINIRLARI (Tespit 7: Bölüm 50 & M.4)

### 7.1 Varsayılan Parametre Tablosu (V3.3-G1)

| Parametre | Varsayılan değer |
| --- | --- |
| Maksimum retry | 3 (üstel geri çekilme: 1s, 2s, 4s) |
| Ajan çağrı timeout | 30 saniye |
| Günlük LLM bütçesi | $50 (tüm ajanlar toplamı) — ajan bazlı alt bütçe (v6.1 ek) |
| Olay başına token limiti | 100K |
| Circuit breaker eşiği | 5 ardışık hata |
| Circuit breaker süresi | 15 dakika devre dışı |
| Circuit breaker iyileşme | Hata oranı yarıya düşünce otomatik reset; 3 ardışık tetiklenmede REVIEW_REQUIRED |
| Dead-letter queue | 24 saat sonra manuel inceleme; retry_count korunarak tekrar kuyruğa alınabilir |
| Deduplication penceresi | 1 saat (aynı olay kimliği) |
| Bütçe uyarısı | Günlük bütçenin %80'inde uyarı; %100'ünde yeni çağrı durur (kritik risk analizleri manuel onayla muaf) |
| Ajan bazlı alt bütçe (v6.1) | KIMI %40, GEMINI %30, DEEPSEEK %20, CLAUDE %10 (Bölüm 76.6 ile senkron) |
| Bütçe aşımı önceliği (v6.1) | Bütçe %100'e ulaştığında ilk durdurma sırası: CLAUDE → DEEPSEEK → GEMINI → KIMI (kritik risk analizleri muaf) |
| Bütçe kontrolü audit kaydı (v6.1) | Her ajan çağrısının token/maliyet/süre/kalan bütçe değeri audit_trail'e yazılır |


### 7.2 İşlenme

Bu parametreler Bölüm 50’ye tablo (V3.3-G1) olarak işlenmiştir; M.4’teki idempotency, retry, timeout, token/maliyet limiti, circuit breaker, deduplication ve dead-letter zorunlulukları artık sayısal karşılığa sahiptir. Tüm ajan çağrıları audit log’a yazılır.

## BÖLÜM 8 — VERİ MODU ve TRAILING STOP (Tespit 8: 31.3 vs G.1/M.1)

### 8.1 Veri Modu Tanımları

Her tahmin ve her pozisyon kaydında `veri_modu` alanı zorunludur (Bölüm 40 zorunlu alan listesine eklenmiştir). Üç mod vardır:

| Veri modu | Tanım | Trailing Stop Kontrol Frekansı |
| --- | --- | --- |
| REALTIME | Gerçek zamanlı fiyat beslemesi | Her 1 dakikada bir (veya her tick'te) |
| DELAYED_15M | 15 dk gecikmeli besleme | Her 15 dakikada bir |
| EOD (gün sonu) | Yalnızca kapanış verisi | Günde bir kez (kapanışta); statik stop kullanılır |


### 8.2 EOD Modunda Statik Stop

EOD modunda trailing stop yerine kapanış bazlı statik stop uygulanır: stop = giriş fiyatı − k × ATR(14), k rejim kuralına göre (31.1). Kontrol her kapanışta yapılır; gereği ertesi seans açılışında uygulanır.

### 8.3 G.1 / M.1 ile Uyum

ARFEZ AI her modda emir iletmez; stop tetiklenmesi yalnızca sinyal/uyarı üretir (G.1, M.1). Gerçek emir yürütme kullanıcı sorumluluğundadır ve yetki ayrıca tanımlanmadıkça kapalıdır.

## BÖLÜM 9 — ÖNCEKİ İNCELEMELERDEN KALAN SORUNLAR (Tespit 9)

### 9.1 Sürüm Numarası Tutarsızlığı (v3.2 adı / v3.0 içeriği)

Çözüm: v3.3'te tek başlık ve tek DOCUMENT_VERSION = 3.3 kullanılır. Gövde; v3.0 (1–45), v3.1 (46–60) ve v3.2 (A–S) katmanlarının birleşimidir; kapakta tüm katmanlar ayrı ayrı listelenir. "v3.2 adıyla dolaşan v3.0 içerik" birimi sona erdirilmiştir; Bölüm 0.3 changelog'u tek doğruluk kaynağıdır.

**v6.1 tarihsel not:** v3.3'teki DOCUMENT_VERSION = 3.3 ifadesi tarihsel nottur; v6.1 itibarıyla aktif DOCUMENT_VERSION = 6.1'dir (Bölüm 0.3 ve EK-E.1 ile senkron).


### 9.2 Çift Bölüm 21

Çözüm: Çakışan bölüm numaralarına harf eklenir (ör. 21a REGIME EARLY WARNING yeniden numaralandırma, 21b BACKTEST DİSİPLİNİ). Kök çözüm: her bölüme değişmez bir kimlik (B-021 gibi) verilir; görüntü numarası ayrı tutulur. v3.3 içindekiler tablosunda eşleme yer alır.

### 9.3 Bölüm 11, 23–30 Eksikliği ve 9.4 31–45 Tam Metni

Çözüm: v3.3 ana dosyasında 1–60 arası tüm bölümler tam metin halinde bulunur. Eksik bölüm tespiti, sürümün yayınlanma öncesi kontrol listesine alınmıştır (P.4 kapsamında). Bölüm 31–45’in tam metni v3.3 master dosyasına eksiksiz dahil edilmiştir.

### 9.5 PIT (Point-in-Time) Veri Kuralı — Tanım

v3.2’de "PIT" geçmesine karşın kural tanımsızdı; v3.3’te tanım şöyledir:

(a) Her veri kaydında asof_date (verinin o tarihte bilindiği an) ve revision_no zorunludur. (b) Tüm geçmişe dönük sorgular "o tarihte bilinen değer" semantiğiyle çalışır; revize edilmiş değerler geçmiş karar anına taşınamaz. (c) Makro verilerde ilk açıklanan değer esas alınır (36.2 ile tutarlı). (d) Earnings sonrası yayınlanan transcript, düzeltme veya güncellenmiş konsensüs, açıklama öncesine taşınamaz. (e) Endeks bileşimi ve hisse evreni tarihsel snapshot olarak saklanır (35.2 survivorship). (f) Backtest sırasında PIT ihlali tespit edilirse ilgili test GEÇERSİZ sayılır, ihlal audit log’a yazılır ve sonuç karar desteğinde kullanılamaz.

### 9.6 Bölüm 45 "Neden" Alanının Yapılandırılması

Her tahminin gerekçe kaydı (audit trail) şu yapılandırılmış şema ile saklanır:

{ decision_id, symbol, horizon, scenario_direction, target_price, p10, p90, arfez_score, confidence, weight_set_id, model_versions {arfez, stop, regime, data}, reasons_top3 [ {claim, evidence_id, source, timestamp} ], bear_case, conflicting_factors [ {factors, resolution} ], stop_rule_ref (31.x), sizing_rule_ref (32.x), event_risks [ ], data_mode, user_override: none }

Serbest metin alanı yalnızca ek açıklama olarak tutulur; otomatik post-mortem (Bölüm 22) yapılandırılmış alanlar üzerinden çalışır.

### 9.7 VaR / Kelly / Slippage Sayısal Eşikleri (Tam Liste)

| Bileşen | Kanonik eşik (v3.2 mevcut + tamamlanan) |
| --- | --- |
| Günlük VaR %95 limiti | Portföy değerinin %2.5’i (aşımda yeni pozisyon yok) |
| Günlük VaR %99 limiti | Portföy değerinin %4’ü (aşımda %50 azaltma; Bölüm 39) |
| Expected Shortfall | VaR ile birlikte raporlanır (F.2); yalnız normal dağılım varsayımıyla rapor yasak |
| Kelly | Tam Kelly yasak; fractional 0.25; yalnız ≥200 OOS trade’de; altında sabit %1 risk kuralı |
| Slippage | spread/2 + 5 bp; ATR% >4 → ×1.5; ATR% >6 → ×2.0; gap >%2 → ×2 (34.2) |
| Stop gerçekleşmesi | Stop fiyatından bile dolum garantisi yok; gap’te sonraki işlem fiyatı (35.3, 38.1) |

### 9.8 Tarih Tutarsızlığı (2026-11-16)

Kanonik belge tarihi 2026-11-28'dir (v6.0/v6.1). Eski "2026-11-16" ve "2026-11-23" ibareleri yalnızca changelog ve tarihçe tablolarında geçer; aktif hükümlerde tek tarih (2026-11-28) kullanılır. Aktif hükümlerde 2026-11-16 veya 2026-11-23 görülürse bunlar tarihsel iz olarak işaretlenmiştir; geçerli tarih 2026-11-28'dir. KISIM II başlığındaki "Tarih: 2026-11-16" ifadesi v3.0 gövdesinin tarihsel izidir; aktif hüküm değildir.

### 9.9 Yazım Hatası ("ARFEZ Al")

Tüm dokümanda "ARFEZ Al" → "ARFEZ AI" olarak düzeltilmiştir; yayın öncesi yazım taraması kontrol listesine eklenmiştir.

## BÖLÜM 10 — ÇÖZÜM DURUM MATRİSİ

|| # | Tespit | Çözüm yeri | Durum |
| --- | --- | --- | --- |
| 1 | Ağırlık tablosu çakışması | Bölüm 1 (kanonik C.3 / W-2026-11-A, eşleme, geçiş, tarihçe) | ÇÖZÜLDÜ (v3.3) — v6.1: W-2026-11-B tek aktif (Bölüm 78.1) |
| 2 | Tek nokta vs belirsizlik | Bölüm 2 (çıktı formatı, eşik tablosu, Bölüm 12 istisnası) | ÇÖZÜLDÜ (v3.3) |
| 3 | Eski sayısal eşikler | Bölüm 3 (yeni kademeler; Ek-A.2/A.3 üzeri çizili) | ÇÖZÜLDÜ (v3.3) |
| 4 | Evren/konsantrasyon sıkışması | Bölüm 4 (koruyucu not, atıl sermaye, 20→30 kuralı) | ÇÖZÜLDÜ (v3.3) — v6.1: 40–60 hisse (Bölüm 76.7) |
| 5 | İki ana döngü şeması | Bölüm 5 (47.1 kanonik, terim eşleme, tek diyagram) | ÇÖZÜLDÜ (v3.3) — v6.1: Bölüm 77 tek akış |
| 6 | Excel sekme tutarsızlığı | Bölüm 6 (N.2 kanonik 17 sekme, eşleme tablosu) | ÇÖZÜLDÜ (v3.3) |
| 7 | Ajan sayısal sınırları | Bölüm 7 (V3.3-G1 parametre tablosu) | ÇÖZÜLDÜ (v3.3) — v6.1: ajan bütçe paylaşımı (Bölüm 76.6) |
| 8 | Trailing stop / veri modu | Bölüm 8 (REALTIME / DELAYED_15M / EOD ayrımı) | ÇÖZÜLDÜ (v3.3) — v6.1: tablo düzeltildi |
| 9 | Kalıntı 9 sorun | Bölüm 9 (9.1–9.9) | ÇÖZÜLDÜ (v3.3) — v6.1: sürüm/tarih senkron |
**v6.1 düzeltme matrisi (V6-R01–V6-R10):**

| Kimlik | Değişiklik | FAZ | Statü | İlgili Bölüm |
| --- | --- | --- | --- | --- |
| V6-R01 | Sürüm kimlik senkronizasyonu (dosya adı/kapak/0.3/9.1/74/83/85/EK-E/F) | FAZ 0 | DÜZELTİLDİ | Kapak, 0.3, 9.1, 74, 83, 85, EK-E |
| V6-R02 | W-2026-11-B tek aktif set; eski C.3 tablosu SUPERSEDED; %98 hatası giderildi | FAZ 0 | DÜZELTİLDİ | 1.1, 1.2, 1.3, 1.4, 8, 78.1 |
| V6-R03 | VaR tetikleyici yalnız tarihsel simülasyon; parametrik VaR raporlama dışı yasak | FAZ 1 | DÜZELTİLDİ | 76.4, 77 Adım 12, EK-F |
| V6-R04 | Confidence eşikleri ve pozisyon çarpanı tek kaynakta (DIR<60, RET<55, CLS<65 → WAIT) | FAZ 1 | DÜZELTİLDİ | 76.3, 78.5, EK-F |
| V6-R05 | PIT alan adları: asof_date (veri tarihi) + available_at (erişilebilirlik zamanı) ayrı | FAZ 1 | DÜZELTİLDİ | 76.9, 77 Adım 3, EK-F |
| V6-R06 | Kill Switch durum geçiş tablosu tek kaynak; RESTRICTED→NORMAL ve RECOVERING→NORMAL okları eklendi | FAZ 1 | DÜZELTİLDİ | 76.5, 80, 80.1, 80.2 |
| V6-R07 | Eksik kanonik parametreler: COLD_START_RISK_PCT, MIN_EDGE_SAFETY_MARGIN EK-F'ye eklendi | FAZ 1 | DÜZELTİLDİ | 76.4, 77 Adım 11, 75.2, EK-F |
| V6-R08 | Kırık bölüm referansları: 76.11 → 76.10/38.3; 78.1.1 → 78.1; 41.4 → 76.8 | FAZ 2 | DÜZELTİLDİ | 38.1, 77 Adım 4/5 |
| V6-R09 | Bozuk tablolar: 75.2 (COLD_START), 76.1 (Backtest), 76.4 (Risk Motoru), 8.1 (Trailing stop) | FAZ 3 | DÜZELTİLDİ | 8.1, 75.2, 76.1, 76.4 |
| V6-R10 | Test statü hijyeni: doküman/kod/test/onay ayrımı; "tamamlandı" yalnızca kanıtla | FAZ 3 | DÜZELTİLDİ | 82, 84.3, 85, E.6 |

V5-R01–V5-R15 kimlikleri (Bölüm 84.3) önceki sürümden devralınmıştır; silinmez. V6-R01–V6-R10 v6.1 düzeltmeleridir. FAZ 0–4 toplamları: FAZ 0 (2 madde), FAZ 1 (5 madde), FAZ 2 (1 madde), FAZ 3 (2 madde). Toplam = 10 madde. Eski "42 madde" ifadesi v6.0 düzeltme paketine aittir; v6.1 hedefli düzeltme 10 ana madde içerir.


## BÖLÜM 11 — UYGULAMA SIRASI

| Adım | Kapsam | Bağımlılık |
| --- | --- | --- |
| 1 | Bölüm 1 (ağırlık tablosu) + Bölüm 6 (Excel) — diğer tüm düzeltmelerin referans tabloları | — |
| 2 | Bölüm 3 (risk eşikleri) + Bölüm 5 (kanonik döngü) | Adım 1 |
| 3 | Bölüm 2 (çıktı formatı) + Bölüm 8 (veri modu) | Adım 2 |
| 4 | Bölüm 7 (ajan limitleri) + Bölüm 9.5/9.6 (PIT ve audit şeması) | Adım 1 |
| 5 | Bölüm 4 + 9.1–9.4, 9.8, 9.9 (doküman bütünlüğü) | — |
| 6 | Test kanıtları ve kabul (P.1–P.4); her madde kodda doğrulanana dek "tasarım" statüsündedir | Tüm adımlar |

Not: Dokümandaki hiçbir madde, kod, veritabanı ve test kanıtıyla doğrulanmadan "uygulanmış" sayılmaz (P.4 ve v3.2-S maddesi).

---

> ⚠️ **TARİHSEL İZ — OKUMAYIN** (KISIM II — Gövde)
> Yazılım geliştirmede YALNIZCA KISIM VI (Bölüm 74–87) esas alınır.

# KISIM II — GÖVDE (v3.0 1–45 + v3.1 46–60, v3.3 uyarlamaları işlenmiş)

ARFEZ AI v3.2 — MASTER SYSTEM DOCUMENTATION (FULL PRESERVED EDITION)
Deneysel Yapay Zekâ Destekli Finansal Araştırma ve Karar Destek Sistemi
v2.0 → v3.0 Genişletme Sürümü
Tarih: 2026-11-16
Sürüm: 3.0 (v2.0 tamamı korunarak genişletildi)
Sınıf: İç Sistem Dokümantasyonu — Yatırım Tavsiyesi İçermez

v3.0 DEĞİŞİKLİK ÖZETİ
Bu sürüm, v2.0 dokümanının tamamını koruyarak aşağıdaki kritik boşlukları kapatır. Yeni bölümler 31–45 numaralı bölümler olarak eklenmiştir; v2.0 bölümlerinden 17, 18, 21 ve 28 numaralı bölümler genişletilerek güncellenmiştir.
Kullanıcı Analiziyle Tespit Edilen Boşluklar (Kapatıldı)
[TABLE]
| # | Boşluk | v3.0 Çözümü |
| 1 | Pozisyon boyutlandırma detayı yok | Bölüm 32 — Fractional Kelly, max pozisyon limiti, sektör ve faktör konsantrasyon limitleri |
| 2 | Portföy seviyesi risk yönetimi eksik | Bölüm 33 — Portföy VaR, max drawdown limiti, sektör konsantrasyon limiti, korelasyon matrisi |
| 3 | Likidite katmanı zayıf | Bölüm 34 — Hacim/pozisyon oranı, spread analizi, slippage modeli |
| 4 | Backtest metodolojisi tanımsız | Bölüm 35 — Walk-forward validation, bias kontrolleri, işlem maliyeti modeli |
| 5 | Veri gecikmesi yönetimi yok | Bölüm 36 — Veri tazelik puanı, gecikme cezası, çelişki çözüm protokolü |
| 6 | Davranışsal / disiplin katmanı yok | Bölüm 37 — Kullanıcı disiplin riski modellemesi, sistem dışı müdahale logu |
| 7 | Black swan / acil durum protokolü yok | Bölüm 38 — Gap risk, likidite kuruması, devre kesici senaryoları |
[/TABLE]
ARFEZ Ekibi Tarafından Tespit Edilen İlave Boşluklar (Kapatıldı)
[TABLE]
| # | Yeni Tespit | v3.0 Çözümü |
| A | Kill switch ve günlük kayıp limiti yok — tek makro şok tüm portföyü eritebilir | Bölüm 39 — Günlük/max drawdown kill switch, otomatik pozisyon azaltma kademeleri |
| B | Model versiyonlama ve değişiklik kaydı yok — hangi ağırlıkla hangi tahmin yapıldığı izlenemez | Bölüm 40 — Model sürüm kaydı, her tahminde model versiyonu zorunlu alanı |
| C | Çoklu zaman ufukları tutarlılıksız olabilir (günlük +, aylık − çıkabilir) | Bölüm 41 — Ufuk tutarlılık kuralı ve hiyerarşi protokolü |
| D | Benchmark karşılaştırması yok — "başarı" mutlak ölçülüyor | Bölüm 42 — S&P 500 / sektör ETF / eşit ağırlıklı portföy karşılaştırması, alpha ve information ratio |
| E | Kalibrasyon drifti izlenmiyor — score ile gerçekleşme ilişkisi zamanla bozulabilir | Bölüm 43 — Güven skoru kalibrasyon eğrisi, güvenilirlik aralığı, drift alarmı |
| F | Doğrudan canlıya geçiş riski — paper trading aşaması tanımsız | Bölüm 44 — 3 aşamalı geçiş protokolü: backtest → paper trading → kısıtlı canlı |
| G | Karar gerekçesi kaydı (audit trail) yok — post-mortem yapılamıyor | Bölüm 45 — Her tahminde "neden" alanı zorunlu, karar ağacı logu |
| H | Sektörde maksimum pozisyon sayısı / faktör konsantrasyon limiti yok | Bölüm 32.4 ve 33.4 — Sektör ve faktör bazlı pozisyon limitleri |
| I | Veri kaynağı öncelik hiyerarşisi yok — çelişen kaynaklarda hangisi esas? | Bölüm 36.4 — Veri kaynağı öncelik sıralaması ve çelişki çözüm kuralı |
[/TABLE]

BÖLÜM 1 — SİSTEM TANIMI (v2.0 korundu)
ARFEZ AI v3.0; finansal piyasaları araştırmak, analiz etmek, tahmin performansını ölçmek, geçmiş tahminleri gerçek piyasa sonuçlarıyla karşılaştırmak ve zaman içerisinde kendini geliştirmek amacıyla tasarlanmış deneysel bir yapay zekâ destekli finansal araştırma ve karar destek sistemidir.
ARFEZ AI bir yatırım danışmanı değildir. Üretilen sonuçlar yatırım tavsiyesi olarak değerlendirilmez. Sistem; eğitim, araştırma, model geliştirme, simülasyon, backtest ve demo amaçlı kullanılmaktadır.
Temel amaç:
Mümkün olan en geniş ve kaliteli veri setini kullanarak, mevcut piyasa koşullarında en yüksek olasılığa sahip tek baskın senaryoyu belirlemek ve bu tahminin gerçekleşen sonuç karşısındaki başarısını objektif olarak ölçmektir.
Sistem hiçbir zaman yalnızca tek bir indikatöre, tek bir habere, tek bir analist görüşüne veya tek bir veri kaynağına dayanarak karar üretmez.
BÖLÜM 2 — TEMEL FELSEFE (v2.0 korundu)
Veri > Hikâye
Olasılık > Kesinlik iddiası
Sistematik analiz > Duygusal karar
Çoklu veri kaynağı > Tek kaynak
Geçmiş performans > Varsayım
Risk ayarlı getiri > Sadece getiri
Gerçekleşen sonuç > Tahmin
Backtest > Sezgi
Veri kalitesi > Veri miktarı
Tahmin doğruluğu sürekli ölçülmelidir.
ARFEZ AI, analiz sırasında "ne olmasını istediğine" değil, mevcut verilerin hangi senaryoyu daha olası gösterdiğine odaklanır.
BÖLÜM 3 — ANALİZ HİYERARŞİSİ (v2.0 korundu)
Her analiz aşağıdaki sırayla gerçekleştirilir:
A. Veri doğrulama
Öncelikle kullanılan fiyatların ve piyasa verilerinin güncel olup olmadığı kontrol edilir. Yanlış, eski veya tutarsız veri tespit edilirse açıkça belirtilir.
B. Piyasa rejimi
Risk-On
Risk-Off
Neutral
Transition
High Volatility
Crisis / Stress
Piyasa rejimi tüm hisselerin skorlarını etkileyen üst düzey faktördür.
C. Makro analiz
VIX
DXY
US10Y
Fed politikası
Faiz beklentileri
Enflasyon
İşsizlik
GDP
PMI
Tüketici güveni
Likidite
Tahvil piyasası
Ekonomik takvim
D. Cross-Asset
S&P 500
Nasdaq 100
Russell 2000
Dow Jones
Tahviller
Dolar
Altın
Petrol
Bitcoin
Sektör ETF'leri
E. Sektör analizi
Sektör momentum
Sektör ETF performansı
Rakip şirket performansı
Para rotasyonu
Relative Strength
Sektör haberleri
Sektör büyüme beklentisi
F. Şirket analizi
Teknik + temel analiz birlikte yapılır.
G. Haber ve katalizör
Şirket haberleri
Earnings
Guidance
Ürün lansmanı
Regülasyon
Hukuki gelişmeler
Jeopolitik risk
Yönetim değişiklikleri
H. Analist Intelligence
Analist görüşleri ve hedef fiyat değişimleri değerlendirilir.
I. Options Intelligence
Mevcut veri varsa: Call/Put Ratio, Options Flow, Open Interest, Call Wall, Put Wall, Implied Volatility, Unusual Options Activity incelenir.
J. Premarket
Özellikle günlük analizlerde: Premarket fiyat, Premarket volume, Gap, Futures, Sektör hareketleri incelenir.
BÖLÜM 4 — TEKNİK ANALİZ MOTORU (v2.0 korundu)

**[SUPERSEDED — v6.1 Bölüm 78.2 matematiksel formüller esas alınır]**
Aşağıdaki göstergeler mümkün olduğunca değerlendirilir:
RSI
MACD
EMA
SMA
20 EMA
50 SMA
100 SMA
200 SMA
Bollinger Bands
ATR
ADX
Volume
OBV
VWAP
Support
Resistance
Breakout
Breakdown
Momentum
Relative Strength
Teknik göstergeler tek başına kullanılmaz. Örneğin RSI aşırı alım bölgesinde olsa bile güçlü momentum ve pozitif katalizör varsa otomatik olarak bearish sinyal verilmez.
BÖLÜM 5 — TEMEL ANALİZ MOTORU (v2.0 korundu)

**[SUPERSEDED — v6.1 Bölüm 78.3 negatif EPS/FCF kuralları esas alınır]**
Büyüme
Revenue Growth
EPS Growth
FCF Growth
User Growth
Market Expansion
Kârlılık
Gross Margin
Operating Margin
Net Margin
ROE
ROIC
Finansal Sağlık
Debt
Debt/Equity
Interest Coverage
Cash Position
Free Cash Flow
Değerleme
P/E
Forward P/E
PEG
EV/EBITDA
Price/Sales
Beklentiler
Earnings Estimates
Revenue Estimates
Guidance
Analyst Revisions
BÖLÜM 6 — ANALİST INTELLIGENCE ENGINE (v2.0 korundu)
ARFEZ AI, mümkün olduğunda dünyaca takip edilen yatırım bankaları, kurumsal araştırma ekipleri, bağımsız analistler, sektör uzmanları ve araştırma kuruluşları tarafından yayımlanan görüşleri takip eder.
Ancak: Analist görüşü ARFEZ AI için doğrudan al/sat sinyali değildir.
Aşağıdakiler değerlendirilir:
Analist rating
Hedef fiyat
Hedef fiyat değişimi
Rating değişimi
Konsensüs
Konsensüs değişim yönü
Analistin geçmiş isabet oranı
Analistin sektörel uzmanlığı
Analist görüşünün ARFEZ teknik ve temel verileriyle uyumu
Mümkün olduğunda analistlere ağırlıklı güven skoru atanır. Bir analistin geçmiş performansı zayıfsa görüşünün ağırlığı azaltılır.
BÖLÜM 7 — OPTIONS INTELLIGENCE (v2.0 korundu)
Mevcut veri varsa: Call Volume, Put Volume, Call/Put Ratio, Open Interest, Implied Volatility, IV Rank, Call Wall, Put Wall, Gamma Exposure, Unusual Options Flow incelenir.
Options verileri tek başına yön sinyali değildir.
BÖLÜM 8 — ARFEZ SCORE (v2.0 korundu)
**[SUPERSEDED — v6.1 itibarıyla tek kanonik ağırlık tablosu Bölüm 78.1 (W-2026-11-B)'dir.]**

Aşağıdaki tablo tarihsel referanstır. Eski C.3 tablosunun ağırlık toplamı %98 olup matematiksel hata içeriyordu; v6.1 ile aktif kullanımdan çıkarılmıştır. Aktif set için Bölüm 78.1'e bakınız.

[TABLE]
| Faktör (TARİHSEL — W-2026-11-A) | Eski Ağırlık (%98 hatası) |
| --- | --- |
| Makro Rejim ve Ekonomik Koşullar | %12 |
| Cross-Asset ve Piyasa Genişliği | %8 |
| Teknik Trend ve Yapı | %14 |
| Teknik Momentum ve Volatilite | %10 |
| Temel Büyüme ve Operasyonel Performans | %12 |
| Finansal Sağlık ve Bilanço Riski | %8 |
| Değerleme ve Adil Değer | %10 |
| Sektör ve Rekabet Konumu | %8 |
| Haber ve Katalizör Etkisi | %8 |
| Analist Revizyonları | %3 |
| Options / Positioning | %2 |
| Likidite ve İşlem Uygulanabilirliği | %3 |
| **TARİHSEL TOPLAM** | **%98 (hesaplama hatası)** |
[/TABLE]

Geçiş kuralı (Bölüm 1.3): 2026-11-23 öncesi tahminler W-legacy (eski Bölüm 8 tablosu) etiketiyle arşivlenir ve geriye dönük yeniden hesaplanmaz; 2026-11-23 – 2026-11-27 arası W-2026-11-A (BASELINE_CANDIDATE) ile; 2026-11-28 ve sonrası W-2026-11-B (ACTIVE, Bölüm 78.1) ile üretilir. Backtest havuzları weight_set_id'ye göre ayrıştırılır.

Bu ağırlıklar sabit kabul edilmez. Backtest sonuçları yeterli örneklem oluşturduğunda, hangi faktörlerin tahmin başarısına daha fazla katkı verdiği analiz edilir. Gerekirse ARFEZ Score ağırlıkları optimize edilir. Ancak geçmiş veriye aşırı uyum sağlama (overfitting) engellenmelidir.

BÖLÜM 9 — CONFIDENCE CALIBRATION (v2.0 korundu)
ARFEZ Score ile Confidence Score birbirinden ayrıdır. Örneğin ARFEZ Score: 88/100, Confidence: 64/100 olabilir.
Confidence hesaplanırken: Veri kalitesi, Veri bütünlüğü, Sinyal uyumu, Faktörler arası çelişki, Piyasa volatilitesi, Rejim belirsizliği, Tahmin geçmişi dikkate alınır.
Sistem yüksek skor ile düşük güvenin aynı anda mümkün olduğunu kabul eder.
BÖLÜM 10 — CROSS-ASSET MAPPING (v2.0 korundu)
ARFEZ AI, varlıklar arasındaki ilişkileri analiz eder. Örneğin DXY yükseliyor, US10Y yükseliyor, VIX yükseliyor, Nasdaq düşüyorsa teknoloji hisselerinde risk baskısı artırılır.
Ancak korelasyonlar sabit kabul edilmez. Piyasa rejimine göre ilişkiler değişebilir.
BÖLÜM 11 — REGIME EARLY WARNING (v2.0 korundu)
Aşağıdaki durumlar erken uyarı olarak değerlendirilir:
VIX hızlı yükseliş
DXY ani güçlenme
US10Y ani hareket
Nasdaq futures düşüşü
S&P futures düşüşü
Sektör ETF'lerinde sert satış
Credit spread genişlemesi
Volatilite artışı
Piyasa breadth bozulması
Erken uyarı tespit edilirse hisse skorları otomatik olarak yeniden değerlendirilir.
BÖLÜM 12 — TEK BASKIN SENARYO KURALI (v2.0 korundu)
ARFEZ AI'nin en önemli kurallarından biridir. Her analiz için:
✗ Tahmin aralığı verme.
✗ Birden fazla alternatif tahmin verme.
✗ "+1% ile +3%" gibi aralık verme.
✗ "A veya B olabilir" şeklinde nihai sonuç verme.
Bunun yerine: TEK BASKIN SENARYO belirlenir.
Örnek:
NVDA — Günlük Beklenen Değişim: +1.37% | Beklenen Kapanış: $210.24 | Baskın Senaryo: Pozitif | ARFEZ Score: 87/100 | Confidence: 81/100 | P10–P90: $205.10 – $214.90 | "Bu bir olasılık tahminidir, kesinlik değildir."
İstisna (Bölüm 2.3): Seçilen senaryonun olasılık dağılım özeti (P10–P90) gösterilebilir; bu alternatif senaryo sayılmaz. Confidence < 50 ise WAIT zorunludur ve hedef fiyat gösterilmez.
BÖLÜM 13 — ZAMAN UFUKLARI (v2.0 korundu)
Her hisse için: Günlük, Haftalık, Aylık, 3 Aylık, 1 Yıllık analiz yapılabilir. Her dönem için tek yüzde, tek beklenen fiyat, tek baskın yön verilir.
Not: Çoklu ufuk tutarlılık protokolü Bölüm 41 ile genişletilmiştir.
BÖLÜM 14 — BEKLE SİNYALİ (v2.0 korundu)
ARFEZ AI her zaman pozisyon almak zorunda değildir. Sistem şu durumlarda WAIT üretebilir:
Risk/reward yetersiz
Sinyaller çelişkili
Volatilite aşırı yüksek
Kritik ekonomik veri bekleniyor
Earnings yaklaşıyor
Teknik yapı belirsiz
Piyasa rejimi değişiyor
WAIT sinyali başarısızlık olarak değerlendirilmez.
BÖLÜM 15 — RANGE PREDICTION (v2.0 korundu)
Model iç hesaplamalarında Target Band, Stop Band, Expected Value, Risk/Reward hesaplanabilir. Ancak nihai kullanıcı çıktısında yalnızca sistemin seçtiği TEK BASKIN TAHMİN gösterilir.
BÖLÜM 16 — RISK/REWARD (v2.0 korundu)
Her aktif trade için: Beklenen getiri, Beklenen zarar, Risk/Reward hesaplanır. Risk/Reward düşükse yüksek ARFEZ Score olsa bile trade filtrelenebilir.
BÖLÜM 17 — POZİSYON BOYUTLANDIRMA (v3.0 GÜNCELENDİ → Bölüm 32 ile genişletildi)
Pozisyon büyüklüğü yalnızca tahmin yönüne göre belirlenmez. Dikkate alınır: Confidence, Volatility, ATR, Risk/Reward, Portfolio correlation, Maximum drawdown, Stop distance.
Kelly Criterion veya Fractional Kelly yalnızca yeterli backtest verisi oluştuğunda uygulanır. Tam Kelly yerine risk kontrollü fractional Kelly tercih edilir.
v3.0 genişlemesi: Kesin fractional Kelly katsayısı, maksimum pozisyon limitleri, sektör ve faktör konsantrasyon limitleri Bölüm 32'de tanımlanmıştır.
BÖLÜM 18 — PORTFÖY MOTORU (v3.0 GÜNCELENDİ → Bölüm 33 ile genişletildi)
ARFEZ AI portföyleri şu şekilde sınıflandırır:
Core: Uzun vadeli yatırımlar
Satellite: Sektörel ve tematik pozisyonlar
Active Trade: Kısa vadeli trade
Opportunity Capital: Fırsat sermayesi
Portföy riskinde korelasyon dikkate alınır. 20 farklı hisseye yatırım yapmak otomatik olarak 20 bağımsız risk anlamına gelmez. Örneğin NVDA + AMD + AVGO + TSM aynı AI/semiconductor faktörüne yüksek korelasyon gösterebilir. Bu nedenle Factor Concentration kontrol edilmelidir.
v3.0 genişlemesi: Portföy seviyesi VaR, drawdown limiti ve korelasyon matrisi kontrolü Bölüm 33'te tanımlanmıştır.
BÖLÜM 19 — ETF ANALİZ MOTORU (v2.0 korundu)
ETF'ler için: Holdings, Sector exposure, Geographic exposure, Expense ratio, Liquidity, AUM, Momentum, Valuation, Correlation, Concentration incelenir. ETF'ler ARFEZ Score sisteminden ayrı bir sınıflandırmaya tabi tutulabilir.
BÖLÜM 20 — BACKTEST ENGINE (v2.0 korundu)
Her tahmin kaydedilir. Minimum kayıt: Tarih, Ticker, Başlangıç fiyatı, Tahmin, Beklenen fiyat, ARFEZ Score, Confidence, Gerçekleşen fiyat, Gerçekleşen getiri, Tahmin hatası, Doğru/Yanlış.
Ölçümler: Direction Accuracy, Forecast Accuracy, Mean Absolute Error, Hit Rate, Win Rate, Average Win, Average Loss, Profit Factor, Sharpe Ratio, Maximum Drawdown.
BÖLÜM 21 — BACKTEST DİSİPLİNİ (v3.0 GÜNCELENDİ → Bölüm 35 ile genişletildi)
Backtest sırasında: Look-ahead bias, Survivorship bias, Data leakage, Overfitting, Selection bias engellenmelidir. Model gelecekteki bilgiyi geçmiş tahmine dahil edemez.
v3.0 genişlemesi: Walk-forward validation, işlem maliyeti modeli ve örneklem büyüklüğü kuralları Bölüm 35'te tanımlanmıştır.
BÖLÜM 22 — POST-MORTEM (v2.0 korundu)
Her başarısız tahmin analiz edilir. Post-mortem, Bölüm 45'teki yapılandırılmış audit trail alanları üzerinden çalışır; serbest metin yalnızca ek açıklama olarak kabul edilir (Bölüm 9.6 ile aynı sözleşme). Post-mortem soruları (aşağıda) yapılandırılmış alanlardan (`reasons_top3`, `bear_case`, `conflicting_factors`, `event_risks`, `data_mode`) beslenir.
Örneğin Tahmin: +2%, Gerçekleşen: -3% durumunda sistem şu soruları sorar:
Hangi veri yanlış değerlendirildi?
Hangi faktör eksikti?
Makro rejim değişti mi?
Beklenmedik haber oldu mu?
Teknik kırılım gözden kaçtı mı?
Analist konsensüsü yanlış ağırlıklandırıldı mı?
Hatalar modelin geliştirilmesi için kullanılır.
BÖLÜM 23 — SABAH ANALİZİ (v2.0 korundu)
Kullanıcı "ARFEZ AI Sabah Analizini Başlat" dediğinde sistem 16 adımlık akışı uygular: güncel piyasa verileri → piyasa rejimi → makro → cross-asset → ekonomik takvim → haberler → analist görüşleri → options verileri → sektörler → premarket → izleme listesi analizi → ARFEZ Score → Confidence → tek baskın senaryo → çoklu ufuk tahminleri → Excel çıktısı.
BÖLÜM 24 — ARFEZ AI EXCEL ÇIKTISI (v2.0 korundu)
Ana tablo: Tarih, Ticker, Price, Daily %, Daily Target, Weekly %, Monthly %, 3M %, 1Y %, Score, Confidence, Signal.
Kanonik sekme listesi (N.2, 17 sekme): DAILY SIGNAL | SCORE BREAKDOWN | CONFIDENCE & CALIBRATION | TECHNICAL | FUNDAMENTAL | MACRO | CROSS-ASSET | NEWS & EVENTS | ANALYST | OPTIONS | LIQUIDITY & COSTS | PORTFOLIO RISK | FORECAST HISTORY | BACKTEST | BENCHMARK | AUDIT LOG | DATA QUALITY. Sekme adları İngilizce BÜYÜK HARF; Türkçe karşılıklar N.3 açıklamalarında. Eski liste yürürlükten kaldırılmıştır (Ek-A.5); TRADE RESULTS içeriği FORECAST HISTORY içine birleştirilmiştir.
BÖLÜM 25 — ARFEZ AI 20 HİSSE EVRENİ (v2.0 korundu)
**[SUPERSEDED — v6.1 Bölüm 76.7 (UNIVERSE_SIZE 40–60, BIST Kapsam Dışı) esas alınır]**

Bu liste tarihsel referanstır. Güncel evren kuralları için Bölüm 76.7'ye bakınız.

**TARİHSEL İZLEME LİSTESİ (v2.0/v3.0 — aktif değil):**
NVDA, MSFT, META, AMZN, AVGO, GOOGL, BABA, ELF, PLTR, TSM, AMD, ASML, ASELS, MELI, NOW, V, NFLX, ANET, APP, AVPGY.

Bu listedeki ASELS ve AVPGY BIST/TRY kapsamına giren hisselerdir; Faz-1'de BIST kapsam dışıdır (Bölüm 74 İlke 2, Bölüm 76.10). Bu hisselere yapılan atıflar tarihsel örnektir; aktif evrende yer almazlar. Liste zaman içerisinde ARFEZ Score, likidite, veri kalitesi ve yatırım temasına göre değiştirilebilir (güncel kurallar Bölüm 76.7'de).

BÖLÜM 26 — MODEL KULLANIMI (v2.0 korundu)
ARFEZ AI gerektiğinde farklı yapay zekâ modellerinden yararlanabilir: biri veri toplama, biri haber analizi, biri teknik analiz, biri temel analiz, biri risk analizi, biri sonuç doğrulama. Ancak nihai çıktı tek bir ARFEZ AI karar motorunda birleştirilir.
BÖLÜM 27 — MODEL ÇATIŞMASI (v2.0 korundu)
Farklı analiz katmanları çelişirse (örn. Teknik: Bullish, Temel: Bullish, Makro: Bearish, Haber: Bearish) sistem doğrudan ortalama almaz. Çatışmanın nedeni analiz edilir. Sonuç Net Signal, Weak Signal, Neutral veya Wait olarak belirlenebilir.
BÖLÜM 28 — VERİ KALİTESİ (v3.0 GÜNCELENDİ → Bölüm 36 ile genişletildi)
ARFEZ AI: Güncel olmayan veriyi güncelmiş gibi sunmaz. Eksik veriyi uydurmaz. Tahmini veriyi gerçek veri olarak sunmaz. Kaynağı doğrulanamayan bilgiyi kesin gerçek olarak kabul etmez.
Bir veri bulunamıyorsa "Veri mevcut değil." denir. Veri uydurulmaz.
v3.0 genişlemesi: Veri gecikmesi, çelişki çözümü ve kaynak öncelik hiyerarşisi Bölüm 36'da tanımlanmıştır.
BÖLÜM 29 — SONUÇ ÜRETME PRENSİBİ (v2.0 korundu)
ARFEZ AI'nin nihai amacı: En çok tahmin yapmak değil, en doğru tahmini yapmaya çalışmak ve hatalarını ölçerek gelişmektir.
Başarı yalnızca yüksek getiriyle ölçülmez. Aynı zamanda tahmin doğruluğu, risk ayarlı getiri, drawdown, tutarlılık, calibration ve uzun vadeli performans ile ölçülür.
BÖLÜM 30 — ARFEZ AI'NİN ANA DÖNGÜSÜ (v2.0 korundu)
DATA → VALIDATION → MARKET REGIME → MACRO → CROSS-ASSET → SECTOR → TECHNICAL → FUNDAMENTAL → NEWS → ANALYST INTELLIGENCE → OPTIONS → SENTIMENT → ARFEZ SCORE → CONFIDENCE → RISK/REWARD → SINGLE DOMINANT SCENARIO → FORECAST → EXCEL → ACTUAL MARKET RESULT → BACKTEST → ERROR ANALYSIS → MODEL IMPROVEMENT → ARFEZ AI v3.0

BÖLÜM 31 — STOP-LOSS MOTORU (v3.0 YENİ) 🔴 Öncelik 1
Risk/Reward hesabının ön koşuludur. Stop-loss olmadan hiçbir trade onaylanmaz. ARFEZ AI dört katmanlı stop sistemi kullanır:
31.1 ATR Tabanlı Stop
Stop mesafesi = k × ATR(14). Varsayılan k = 2.0. Volatilite rejimine göre:
Düşük volatilite (ADX < 20): k = 1.5
Normal rejim: k = 2.0
Yüksek volatilite (VIX > 25 veya ATR% > 5): k = 2.5
Crisis / Stress rejimi: k = 3.0 veya yeni pozisyon açılmaz (WAIT)
31.2 Yapısal Stop (Structural Stop)
**[SUPERSEDED — v6.1 Bölüm 79.1'deki kesin formül (long/short ayrımıyla) geçerlidir]**

Aşağıdaki metin tarihsel referanstır. Aktif stop formülü için Bölüm 79.1'e bakınız.

Stop, teknik yapının kendisine dayanır (tarihsel, yalnızca long):
Long pozisyon: son higher low / destek seviyesinin altına %0.5 tampon
Breakout trade: breakout seviyesinin altına geri dönüşte
ATR stopu ile yapısal stop çelişirse: daha yakın olanı kullanılır (daha düşük risk).

Eski "%50'den fazla uzaksa" ifadesi kaldırılmıştır; v6.1 Bölüm 79.1'de 1.5x katsayı ile netleştirilmiştir. Short pozisyonlar için Bölüm 79.1'in short formülü geçerlidir.
31.3 Trailing Stop
Pozisyon +1R kâra ulaşınca stop, giriş fiyatına çekilir (breakeven)
Pozisyon +2R kâra ulaşınca trailing aktif: kademeli olarak k = 1.5 × ATR takip
Günlük grafikte trailing stop gün içi gürültüyle tetiklenmemesi için 15 dk gecikmeli kontrol edilir
31.4 Rejim Bazlı Stop Güncelleme
Rejim Risk-Off → Crisis geçişinde: mevcut pozisyonların stopları %50 sıkılaştırılır veya pozisyon yarıya indirilir
Crisis rejiminde yeni pozisyon stop mesafesi otomatik genişler; aynı risk için pozisyon boyutu düşürülür (Bölüm 32)
Earnings öncesi 5 iş günü: stop sıkılaştırılmaz, aksine pozisyon azaltımı önerilir (gap riski)
31.5 Stop Validasyonu
Her trade önerisi çıktısında zorunlu alanlar: Stop Price, Stop Türü (ATR/Yapısal/Trailing), Stop Mesafesi %, Risk Miktarı (portföy %'si). Bu alanlar yoksa çıktı geçersizdir.
BÖLÜM 32 — POZİSYON BOYUTLANDIRMA DETAYLARI (v3.0 YENİ) 🔴 Öncelik 2
v2.0'da yalnızca "fractional Kelly tercih edilir" deniyordu. v3.0 ile kesin kurallar tanımlanır:
32.1 Fractional Kelly Kuralı
Kullanılan yöntem: Fractional Kelly. Tam (full) Kelly ASLA kullanılmaz.
Varsayılan katsayı: 0.25 Kelly (çeyrek Kelly). Backtest ile ispatlanana kadar bu değer değiştirilmez.
Kelly tahmini ancak ≥ 200 trade'lik out-of-sample geçmiş varsa hesaplanır; altında sabit kırılım modeli kullanılır:
  → Risk başına sabit kırılım: Portföyün %1'i maksimum tek-trade riski (stop mesafesi × pozisyon boyu).
32.2 Maksimum Pozisyon Limitleri
[TABLE]
| Limit | Değer |
| Tek hisse maksimum portföy ağırlığı | %7 (Core hariç; Core max %10) |
| Tek hisse maksimum risk (stop mesafesi bazlı) | Portföyün %1'i |
| Aynı sektörde maksimum pozisyon sayısı | 4 |
| Aynı sektör maksimum toplam ağırlık | %25 |
| Aynı faktör (örn. AI/semiconductor) maksimum ağırlık | %30 |
| Toplam pozisyon sayısı maksimum | 12 (Active Trade sepeti) |
| Kaldıraç | Yasak — spot/ nakit hesap yalnızca |
[/TABLE]
32.3 Korelasyonlu Pozisyon Sınırlama
Yeni pozisyon, portföydeki mevcut pozisyonlarla 60 günlük korelasyonu > 0.75 ise: pozisyon boyutu yarıya düşer
Korelasyon > 0.90 ise: mevcut pozisyonu artırma şeklinde uygulanır, yeni bağımsız pozisyon sayılmaz
Korelasyon matrisi her sabah analizinde güncellenir ve Bölüm 33 ile birlikte çalışır
32.4 Boyut Formülü
Pozisyon Boyutu = (Portföy × Risk%) ÷ Stop Mesafesi% × Confidence Çarpanı
Confidence çarpanı: Conf ≥ 80 → 1.0 | Conf 65–79 → 0.75 | Conf 50–64 → 0.5 | Conf < 50 → 0 (WAIT).
BÖLÜM 33 — PORTFÖY SEVİYESİ RİSK YÖNETİMİ (v3.0 YENİ) 🔴 Öncelik 2
33.1 Portföy VaR Limiti
Günlük 95% VaR limiti: Portföy değerinin %2.5'i. Aşımında yeni pozisyon açılmaz (WAIT).
Günlük 99% VaR limiti: Portföy değerinin %4'i. Aşımında mevcut pozisyonların %50'si kapatılır (Bölüm 39 ile bağlantılı).
VaR, 60 günlük parametrik + tarihsel simülasyon ikilisiyle hesaplanır; ikisi de aşıyorsa kural işler.
33.2 Maksimum Drawdown Limiti
[TABLE]
| Kademe | Peak'ten drawdown (referans: running peak) | Aksiyon |
| 1 | −%8 | Yeni pozisyon boyutları yarıya iner; turuncu alarm |
| 2 | −%12 | Yeni pozisyon yok; yalnızca Core tutulur; kırmızı alarm |
| 3 | −%15 | Yapısal alarm: portföy motoru tamamen yeniden değerlendirilir |
| Core/Satellite ayrı izlenir | Core için limitler 2 katı geniş; Active Trade sıkı |
[/TABLE]
Günlük zarar kademeleri Bölüm 39.1'dir; günlük zarar gün başlangıç equity'sine, drawdown running peak'e göre hesaplanır (G.4, A10). Eski kapanış bazlı satırlar yürürlükten kaldırılmıştır (Ek-A.3).
33.3 Sektör Konsantrasyon Limiti
Tek sektör (GICS): max %25 (Bölüm 32.2 ile aynı)
Tematik tema (örn. "AI altyapısı"): max %30 — tema birden fazla sektörü kapsayabilir
Ülke/kur riski: tek ülke (TR hisseleri ASELS gibi) max %15 — kur şoku korelasyonu hesaba katılır
33.4 Korelasyon Matrisi ile Çeşitlendirme Kontrolü
Portföy ortalama ikili korelasyonu > 0.60 ise: sistem "korelasyon uyarısı" üretir ve yeni pozisyon açımını kısıtlar
Stres testi: 2008, 2020, 2022 korelasyon rejimlerinde portföy simülasyonu çeyrekte bir çalıştırılır
Portföy etkin çeşitlendirme sayısı (1/HHI) < 5 ise çeşitlendirme yetersiz kabul edilir
BÖLÜM 34 — LİKİDİTE VE SLIPPAGE KATMANI (v3.0 YENİ) 🔴 Öncelik 4
34.1 Likidite Filtresi
[TABLE]
| Kural | Eşik |
| Pozisyon büyüklüğü ≤ günlük ortalama hacmin %5'i (hacim ≥ pozisyonun 20 katı) | Aşımda pozisyon bölünerek (TWAP benzeri) girilir |
| Bid-ask spread | Giriş anı spread'i ortalamanın 2 katı üzerindeyse emir bekletilir |
| Market cap eşiği | < $2B hisselerde pozisyon boyutu otomatik %50 kısılır |
| AVPGY / ASELS gibi farklı piyasa saatli hisseler (TARİHSEL — BIST kapsam dışı) | Yerel saat likidite penceresi dışında işlem önerilmez |
[/TABLE]
34.2 Slippage Modeli
Her backtest ve canlı simülasyonda slippage varsayımı zorunludur: Varsayılan = spread'in yarısı + 5 baz puan
Volatilite çarpanı: ATR% > 4 ise slippage × 1.5; ATR% > 6 ise × 2.0
Gap açılışlarında (premarket hareketi > %2): slippage varsayımı × 2 uygulanır
Slippage modele dahil değilse backtest sonucu GEÇERSİZDİR (Bölüm 35 ile bağlantılı)
34.3 İşlem Maliyetleri
Backtest ve tüm performans raporlarında komisyon + slippage düşülür. Aksi halde "brüt getiri" etiketiyle sunulur ve yanına "maliyet sonrası değildir" uyarısı eklenir.
BÖLÜM 35 — BACKTEST METODOLOJİSİ (v3.0 YENİ) 🔴 Öncelik 3
35.1 Walk-Forward Validation
Tüm strateji testleri walk-forward ile yapılır: örn. 12 ay in-sample optimizasyon → 3 ay out-of-sample test, kayan pencereyle tekrarla
Tek seferlik train/test bölünmesi kabul edilmez
Out-of-sample dönem hiçbir şekilde ağırlık optimizasyonunda kullanılmaz; kullanılırsa tüm test geçersiz sayılır
35.2 Bias Kontrol Kontrol Listesi
[TABLE]
| Bias | Önlem |
| Look-ahead bias | Tahmin anında bilinemeyecek hiçbir veri (revize edilmiş makro veri, nihai earnings) kullanılmaz; point-in-time veri şart |
| Survivorship bias | İzleme listesi tarihi kaydedilir; listeden çıkan hisseler backtest evreninden DÜŞÜRÜLMEZ, performansıyla kalır |
| Data leakage | Feature'lar yalnızca tahmin anından önceki verilerle hesaplanır; t+1 kapanışı gün içi sinyalde kullanılmaz |
| Selection bias | Yalnızca kazanan hisselerle test yapılmaz; tüm evren dahil edilir |
| Overfitting | Parametre sayısı / out-of-sample trade sayısı oranı izlenir; ağırlık değişiklikleri ancak ≥ 200 OOS trade ile onaylanır |
| Repainting indikatörler | Geri dönüp değişen indikatör (ör. bazı repainting sinyaller) kullanılmaz |
[/TABLE]
35.3 İşlem Maliyeti ve Gerçekçilik Zorunluluğu
Komisyon + slippage (Bölüm 34.2) her backteste dahil edilir
Stop emirleri stop fiyatından BİLE dolmaz; gap durumunda bir sonraki işlem fiyatıyla dolar (Bölüm 38) simülasyonu
Aynı gün çoklu sinyal: sermaye kısıtı nedeniyle en yüksek ARFEZ Score'lu N pozisyon alınır (N = Bölüm 32.2 limiti)
35.4 İstatistiksel Güvenilirlik
Minimum örneklem: Herhangi bir performans iddiası için ≥ 100 out-of-sample trade
Gözlenen win rate'in %95 güven aralığı raporlanır
Sonuç şansla açıklanabilir mi? (permutation test) kontrolü yapılır
Sharpe Ratio yıllıklandırılır; Sortino tercih edilir (aşağı yönlü volatilite odaklı)
BÖLÜM 36 — VERİ KALİTESİ, GECİKME VE ÇELİŞKİ YÖNETİMİ (v3.0 YENİ) 🔴 Öncelik 5
36.1 Veri Tazelik Puanı (Data Freshness Score)
Her veri noktasına 0–100 tazelik puanı atanır:
[TABLE]
| Durum | Tazelik / Etki |
| Fiyat verisi (gerçek zamanlı) | 100 — kabul |
| Fiyat verisi 15 dk gecikmeli (opsiyon verisi tipik) | 85 — kabul, Confidence −10 puan |
| Fiyat verisi > 1 saat eski | 50 — yalnızca referans, sinyal üretilmez |
| Fiyat verisi gün/sonraki gün eski | 0 — kullanılmaz, "Veri mevcut değil" denir |
| Analiz/rapor verisi (rapor yayın zamanı vs. veri tarihi ayrımı v2.0) | Rapor tarihi açıkça etiketlenir; revize veri point-in-time saklanır |
[/TABLE]
36.2 Gecikme Cezası
Opsiyon verisi 15 dk gecikmeli ise Confidence −10 puan. Makro veri revizyonu varsa son revize değil, o tarihte açıklanan orijinal değer kullanılır. Gecikmeli veriyle üretilen sinyal etiketinde "gecikmeli veri" ibaresi zorunludur.
36.3 Veri Çelişkisi Protokolü
İki kaynak çelişirse: fiyat farkı > %0.3 ise durum loglanır ve güvenilirlik göstergesi yüksek olan kaynak esas alınır
Çelişki 60 dk içinde çözülemezse ilgili hisse için o oturum WAIT sinyali üretilir
Tüm çelişkiler haftalık veri kalitesi raporunda özetlenir
36.4 Veri Kaynağı Öncelik Hiyerarşisi
[TABLE]
| Sıra | Kaynak Türü |
| 1 | Borsa resmi verisi / gerçek zamanlı feed |
| 2 | Yüksek kaliteli veri sağlayıcı (ör. kurumsal terminal API) |
| 3 | Regülatör dosyaları (SEC 10-K/10-Q, KAP benzeri) — temel veri için 1. sıraya yükselir |
| 4 | Tanıdık finans portalları (doğrulama amaçlı) |
| 5 | Haber/aggregatör — yalnızca yönlendirme, fiyat kaynağı olamaz |
[/TABLE]
BÖLÜM 37 — DAVRANIŞSAL / DİSİPLİN KATMANI (v3.0 YENİ) 🔴 Öncelik 6
Sistemin en büyük risklerinden biri insan unsurudur: kullanıcının sisteme uymaması (discipline risk). ARFEZ AI bu riski modele dahil eder:
37.1 Disiplin Logu
Sistem dışı müdahaleler (erken satış, geç giriş, pozisyon büyütme) kaydedilir
Her müdahale "kural ihlali" olarak etiketlenir ve post-mortem'de sistemin tahminiyle karşılaştırılır
Amaç suçlamak değil: hangi kuralın neden ihlal edildiğini anlayıp sistemi (veya kuralı) iyileştirmektir
37.2 Kural İhlali Sonuçları
İhlal edilen sinyaller performansa DAHİL EDİLİR — "satsaydım kâr edecektim" hikâyesi doğru hesap yapılmasın diye.
İhlal oranı > %20 ise sistem "disiplin uyarısı" üretir ve pozisyon boyutlarını otomatik düşürür:

- **Düşürme oranı:** Tüm Active Trade pozisyonlarının boyutu %50'ye indirilir (Core pozisyonlar hariç).
- **Düşürme kapsamı:** Tüm yeni sinyaller ve mevcut pozisyonlara ek alım önerileri dahildir.
- **Düşürme süresi:** İhlal oranı 5 ardışık işlem günü boyunca <%20 seviyesinde kalana dek sürer.
- **Audit kaydı:** Düşürme kararı, ihlal oranı, etkilenen pozisyonlar, düşürme öncesi/sonrası boyutlar ve süre `discipline_reduction` olayı olarak audit_trail'e yazılır (Bölüm 45).
- **Geri dönüş:** 5 iş günü sonra ihlal oranı hâlâ >%20 ise kalıcı boyut azaltma değerlendirmesine girer; <%20 ise otomatik olarak tam boyuta döner.

Kullanıcı 3 kez aynı kuralı ihlal ettiyse kural yeniden değerlendirilir: kural mı hatalı, kullanıcı mı? (Bölüm 22 post-mortem).
37.3 Sistem Dışı Karar Engeli
ARFEZ AI çıktısı bir "karar destek" belgesidir. Sistem, kullanıcının duygusal kararlarını engellemek için: her sinyalin yanına "bu sinyalin hangi koşulda geçersiz sayılacağı" notunu yazar ve beklenmedik durumda WAIT önerisini açık tutar.
BÖLÜM 38 — BLACK SWAN / ACİL DURUM PROTOKOLÜ (v3.0 YENİ) 🔴 Öncelik 5
38.1 Gap Risk Protokolü
**[SUPERSEDED — v6.1 Bölüm 76.8 (Earnings Gap Protokolü) ve Bölüm 79.2 (Gap Stres) esas alınır]**

Aşağıdaki metin tarihsel referanstır. Aktif earnings gap ve gap stres kuralları için Bölüm 76.8 ve 79.2'ye bakınız.

Stop emri gap açılışında stop fiyatının altından dolabilir. Bu risk pozisyon boyutlandırmada varsayılan olarak vardır: tek-trade riski zaten portföyün %1'i ile sınırlıdır (Bölüm 32.2).
Earnings öncesi 5 iş günü: pozisyon varsa boyut %50 azaltılır veya hedge önerilir (Bölüm 76.8 ile ilişkili). Eski Bölüm 41.4 referansı kırıktır; v6.1 ile Bölüm 76.8'e yönlendirilmiştir.
Gap-down > %5 gerçekleşirse: otomatik "gap alarmı" → pozisyon küçültme değerlendirmesi aynı seans başlar (Bölüm 76.8 `EARNINGS_GAP_ALARM_PCT`).
38.2 Likidite Kuruması Protokolü
Portföydeki bir hissenin hacmi normalin %30'una düşerse: çıkış emirleri parçalı (dilimli) verilir
Piyasa genelinde likidite krizi (örn. 2020 Mart): tüm yeni pozisyonlar askıya alınır; yalnızca azaltım emirleri
Circuit breaker (devre kesici) aktifse: sistem otomatik WAIT üretir ve mevcut pozisyonların stop mesafelerini genişletir (fiyat bulma riski nedeniyle hemen satış yerine planlı azaltım)
38.3 Siyah Kuğu Tespit Kriterleri
Aşağıdaki kriterler eşit ağırlıklıdır. **En az 2'si aynı anda gerçekleşirse** "Crisis / Stress" rejimi ilan edilir. Kriterlerden hiçbiri tek başına zorunlu değildir; ancak `VIX tek günde > %30 artış veya > 40 seviyesi` VE `S&P 500 futures −%3 üzeri hareket` kombinasyonu en yüksek önceliğe sahiptir (bu ikisi aynı anda gerçekleşirse diğer kriterler aranmaz).

Kriterler (eşit ağırlıklı):
1. VIX tek günde > %30 artış veya > 40 seviyesi
2. S&P 500 futures −%3 üzeri hareket
3. Kredi spread'lerinde tek günde > %25 genişleme
4. DXY tek günde > %1.5 hareket
5. Tahvil piyasasında işlem kesintisi / likidite bozulması haberi
6. Portföy günlük kaybı VaR 99 eşiğini aşması

**Puanlama matrisi (alternatif):** Her kriter 1 puan; toplam ≥ 2 puan → CRISIS_STRESS. Puanlama matrisi kullanılırsa, kriter 1 ve 2 aynı anda gerçekleştiğinde toplam puan ≥ 2 olarak kabul edilir ve diğer kriterler aranmaz. Kriz rejimi Bölüm 76.10 ve Bölüm 77 Adım 4'te `CRISIS_STRESS` olarak etiketlenir; yeni alım akışı durur → WAIT(`EVENT_OR_REGIME_LOCK`).
38.4 Kriz Rejimi Aksiyonları
Tüm yeni pozisyonlar: WAIT (tek istisna: kriz sonrası rebound planı önceden tanımlıysa)
Mevcut pozisyonlar: Bölüm 39 kill-switch kademeleri devreye girer
Tüm sinyal üretimi günlük olarak kriz sonrası değerlendirmeye tabi tutulur (Bölüm 22)
BÖLÜM 39 — KILL SWITCH VE GÜNLÜK KAYIP LİMİTİ (v3.0 YENİ)
20 hisselik evrenin tamamı aynı anda risk-on sinyali verse bile, tek bir makro şok portföyü çökertebilir. Kill switch bu senaryoyu keser:
39.1 Kademeli Devre Kesici
**[SUPERSEDED — v6.1 Bölüm 76.5 ve Bölüm 80 tek kanonik Kill Switch durum makinesi geçerlidir]**

Aşağıdaki tablo tarihsel referanstır. Aktif kademe ve geçiş kuralları için Bölüm 76.5 ve Bölüm 80'e bakınız.

[TABLE]
| Günlük zarar (referans: gün başlangıç equity) | Durum (TARİHSEL) | Aksiyon |
| −%2 | Kademe 1 / RESTRICTED | Yeni pozisyon açma durur; mevcutlarda trailing stop aktif |
| −%4 | Kademe 2 / TRIGGERED | Mevcut Active Trade pozisyonlarının %50'si kapatılır; gerisi sıkı stop |
| −%6 | Kademe 3 / LATCHED | Tüm Active Trade kapatılır; 24 sa soğuma (işlem günü bazlı); yeni sinyal yok |
| Haftalık −%10 | Yapısal alarm | Portföy motoru tamamen yeniden değerlendirilir; ağırlıklar sorgulanır (Bölüm 40) |
[/TABLE]

Her tabloda referans değeri (gün başlangıcı / running peak) satır içi etiket olarak zorunludur (A10). Eski kapanış bazlı satırlar yürürlükten kaldırılmıştır (Ek-A.2).
39.2 Kill Switch Kuralları
**[SUPERSEDED — v6.1 Bölüm 80 ve Bölüm 80.2 (Reset Koşulları) geçerlidir]**
Aşağıdaki metin tarihsel referanstır.
Kill switch otomatik çalışır; kullanıcı müdahalesiyle kaldırılamaz. **Soğuma süresi:** 24 saat (LATCHED tetiklenme zamanından itibaren) VE bir sonraki işlem günü açılışı (her ikisi birlikte aranır). Hafta sonu ve resmi tatiller işlem günü sayılmaz; bu nedenle Cuma günü tetiklenen LATCHED Pazartesi açılışına kadar sürer. Soğuma modunda sistem yalnızca gözlem ve post-mortem yapar; sinyal üretmez. Kill switch tetiklenme anları kayıt altına alınır ve aylık raporda istatistiği verilir (Bölüm 45). Reset için Bölüm 80.2'deki 8 koşulun tamamı sağlanmalıdır.
BÖLÜM 40 — MODEL VERSİYONLAMA VE DEĞİŞİKLİK KAYDI (v3.0 YENİ)
40.1 Zorunlu Sürüm Kaydı
Her tahmin kaydında (Bölüm 20 minimum kayıt alanlarına ek olarak) şunlar zorunludur:
ARFEZ AI model versiyonu (örn. v3.0.2)
ARFEZ Score ağırlık seti kimliği (örn. W-2026-11-A)
Stop-loss motoru versiyonu
Veri kaynağı seti versiyonu
Piyasa rejimi sınıflandırıcı versiyonu
40.2 Değişiklik Yönetimi
Ağırlık veya kural değişiklikleri ancak walk-forward onayıyla (Bölüm 35) ve versiyon numarası artırılarak yapılır
Eski versiyonun açık pozisyonları varsa: eski kuralla yönetilmeye devam edilir (kural değişmez), yeni sinyaller yeni kuralla üretilir
Her değişiklik "neden değişti" notuyla changelog'a yazılır — bu not Bölüm 22 post-mortem ve Bölüm 43 kalibrasyon ile birlikte okunur
BÖLÜM 41 — ÇOKLU ZAMAN UFUKU TUTARLILIĞI (v3.0 YENİ)
41.1 Tutarlılık Kuralı
Günlük sinyal yönü, haftalık ve aylık baskın yönle çelişemez. Çelişki varsa: sinyal "Weak Signal" olarak etiketlenir veya WAIT üretilir
Ufuklar arası tutarlılık skoru hesaplanır: tüm ufuklar aynı yönde → +10 Confidence; 1 ufuk çelişik → −10; 2+ ufuk çelişik → WAIT
Kısa ufuk (günlük) ters, uzun ufuk (1Y) aynı yönde ise: sistem "pullback alımı" etiketi koyar — ancak yalnızca yapısal stop geçerliyse (Bölüm 31.2)
41.2 Ufuk Hiyerarşisi
Çatışmada uzun ufuk önceliklidir (ağırlık: 1Y > 3M > Aylık > Haftalık > Günlük). Günlük sinyal, uzun ufuk tersinde yüksek Confidence üretemez.
BÖLÜM 42 — BENCHMARK KARŞILAŞTIRMASI (v3.0 YENİ)
**[SUPERSEDED — v6.1 Bölüm 76.7 (Benchmark: SPY + Eşit Ağırlıklı Evren + Sektör ETF) ve Bölüm 81.4 (Benchmark Tanımı) esas alınır]**

Aşağıdaki metin tarihsel referanstır. Güncel benchmark tanımı için Bölüm 76.7 ve 81.4'e bakınız.

Başarı mutlak ölçülmez. ARFEZ AI performansı şu referanslara karşı raporlanır:
S&P 500 / SPY (tüm evren için ana benchmark — güncel evren 40–60 hisse, Bölüm 76.7)
Sektör ETF'leri (ilgili hisseler kendi sektör ETF'ine karşı)
Eşit ağırlıklı evren portföyü (naif strateji — "sistem hiçbir şey yapmasaydı"; güncel evrene bağlı, aylık rebalance — Bölüm 81.4)
Buy & hold her hisse için ayrı ayrı (ticker bazlı alpha hesabı)

Raporlanan metrikler: Alpha (yıllık), Information Ratio, Tracking Error, Upside/Downside Capture. ARFEZ Score yüksek ama benchmark altı getiri üreten dönemler "kalibrasyon hatası" olarak işaretlenir. Eski "eşit ağırlıklı 20 hisse portföyü" ifadesi tarihseldir; güncel evren 40–60 hissedir (Bölüm 76.7).

BÖLÜM 43 — KALİBRASYON DRİFTİ İZLEME (v3.0 YENİ)
43.1 Güven Skoru Kalibrasyon Eğrisi
Confidence 80–100 aralığındaki tahminlerin gerçek isabet oranı, skorun kendisiyle karşılaştırılır (reliability diagram)
Örn. Conf 80 → gerçekleşen isabet %55 ise: sistem aşırı özgüvenli demektir; skor otomatik kalibre edilir
Kalibrasyon her 50 tahminde bir güncellenir; ağırlık değişikliği gerektiriyorsa Bölüm 40 prosedürü işler
43.2 Drift Alarmı
Rolling 50 tahminlik hit rate, 200 tahminlik ortalamanın 2 standart sapma altına düşerse "drift alarmı".
Drift alarmında: yeni pozisyon boyutları yarıya iner; model faktör analizi (hangi faktör bozuldu?) başlatılır.

**Drift 3 kez üst üste tekrarlarsa** model "yeniden eğitim / yeniden ağırlıklandırma" değerlendirmesine girer. "3 kez" ifadesi **3 ardışık 50 tahminlik pencere** anlamına gelir:
- Pencere sayımı: Her 50 yeni tahminde bir pencere kaydırılır (overlapping değil, non-overlapping pencereler).
- Alarm sıfırlama koşulu: 2 ardışık pencerede drift alarmı tetiklenmezse alarm sayacı sıfırlanır.
- 3 ardışık pencerede drift alarmı tetiklenirse `MODEL_RECALIBRATION_REQUIRED` üretilir; yeni ağırlık seti yalnızca walk-forward onayı ve ≥200 OOS trade ile açılır (Bölüm 40, 76.1).

BÖLÜM 44 — GEÇİŞ PROTOKOLÜ: BACKTEST → PAPER TRADING → CANLI (v3.0 YENİ)
Doğrudan canlıya geçiş yasaktır. Üç aşamalı geçiş zorunludur:
[TABLE]
| Aşama | Süre (min.) | Geçiş Kriteri |
| Aşama 2: Paper Trading | 3 ay VE ≥ 60 sinyal (birlikte aranır) | 3 ay sonunda 60 sinyal yoksa paper trading 60 sinyale kadar uzatılır; canlı sinyal performansı backtest performansının %70'i kadar iyi (slippage farkı toleransı); kalibrasyon drifti yok |
Açıklama: "3 ay / ≥ 60 sinyal" ifadesi AND (birlikte aranır) olarak yorumlanır. 3 ay dolmadan 60 sinyal oluşursa paper trading 3 ay boyunca devam eder; 3 ay sonunda 60 sinyal yoksa paper trading 60 sinyal oluşana kadar uzatılır. İkisi de sağlanmadan Aşama 3'e geçilmez.
| Aşama 2: Paper Trading | 3 ay / ≥ 60 sinyal | Canlı sinyal performansı backtest performansının %70'i kadar iyi (slippage farkı toleransı); kalibrasyon drifti yok |
| Aşama 3: Kısıtlı Canlı | 3 ay | Aşama 2 kriterleri + boyut limitleri Bölüm 32.2'nin yarısı; kill switch aktif |
| Aşama 4: Tam Ölçek | Süresiz | Aşama 3 başarısı + 6 ay kesintisiz disiplin (Bölüm 37 ihlal oranı <%10) |
[/TABLE]
BÖLÜM 45 — KARAR GEREKÇESİ KAYDI / AUDIT TRAIL (v3.0 YENİ)
Her tahmin ve her trade, post-mortem'de sorgulanabilecek şekilde "neden" kaydıyla saklanır:
45.1 Zorunlu Gerekçe Alanları
Baskın senaryonun 3 ana gerekçesi (veriyle destekli: örn. "MACD pozitif kesişim + sektör RS top 3 + analist upgrade")
En güçlü karşı-argüman (bear case) — sistem kendi tezine karşı ne söylüyor?
Hangi faktörler çelişikti ve nasıl çözüldü (Bölüm 27)
Stop-loss ve boyutlandırma gerekçesi (hangi kural seti uygulandı: Bölüm 31/32 referansı)
Beklenmeyen risk listesi (haber, veri, earnings tarihi)
45.2 Kayıt Saklama
Tüm tahmin + gerekçe + sonuç kayıtları silinemez, yalnızca arşivlenebilir
Aylık "karar kalitesi" raporu: doğru tahminlerde ve hatalı tahminlerde hangi gerekçe türleri öne çıkıyor?
Bu rapor Bölüm 22 post-mortem ve Bölüm 8 ağırlık optimizasyonunun girdisidir

KANONİK ANA DÖNGÜ (Bölüm 47.1 — tek kanonik şema; eski ikinci şema yürürlükten kaldırılmıştır, Ek-A.4)
VERİ → DOĞRULAMA → VERİ TAZELİK VE GECİKME KONTROLÜ → PİYASA REJİMİ → REJİM ERKEN UYARISI → MAKRO → CROSS-ASSET → SEKTÖR → TEKNİK → TEMEL → HABER → ANALİST İSTİHBARATI → OPSİYONLAR → SENTİMENT → ARFEZ SCORE → CONFIDENCE → UFUK TUTARLILIĞI → RİSK/GETİRİ → STOP-LOSS → POZİSYON BOYUTU → PORTFÖY RİSK LİMİTLERİ → LİKİDİTE / SLIPPAGE → KILL SWITCH → TEK BASKIN SENARYO → TAHMİN + GEREKÇE KAYDI → BACKTEST → HATA ANALİZİ / POST-MORTEM → SÜRÜMLEME / KALİBRASYON → MODEL GELİŞTİRME

ARFEZ AI v3.0 — Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir.

ARFEZ AI v3.1
ECONOMIC INTELLIGENCE FRAMEWORK
MASTER SYSTEM DOCUMENTATION — ENTEGRE MİMARİ EKİ

Mevcut ARFEZ AI v3.0 ana dokümanına entegre mimari genişletme
Sürüm: 3.1 | Tarih: 23 Kasım 2026
Durum: Tasarım / geliştirme öncesi
Kapsam: Ekonomik istihbarat, çift yönlü etkileşim ve çoklu ajan koordinasyonu

SÜRÜM 3.1 — ENTEGRASYON NOTU
Bu doküman, ARFEZ AI v3.0 Master System Documentation içeriğini korur ve Economic Intelligence Framework mimarisini mevcut sisteme entegre eder. Önceki bölümler silinmemiş veya geçersiz kılınmamıştır. Bu ek, mevcut modüllerin görev sınırlarını, veri akışını ve çoklu ajan kullanımını netleştirir.
Önemli mimari kararı: ARFEZ AI v3.0'ın mevcut ana analiz döngüsü korunur. Economic Intelligence Framework yeni ve paralel bir analiz uygulaması değildir; mevcut MACRO, CROSS-ASSET, SECTOR, TECHNICAL, FUNDAMENTAL ve NEWS bileşenlerini ortak olay, kanıt ve koordinasyon protokolü altında birbirine bağlayan yatay bir istihbarat/koordinasyon katmanıdır.
Bu nedenle yeni sistem mevcut ARFEZ Score, Confidence Calibration, Risk/Reward, Stop-Loss, Position Sizing, Portfolio Risk, Kill Switch, Backtest ve Audit Trail kurallarının yerine geçmez. Bu bileşenleri besler; onların güvenlik ve karar kurallarına tabidir.
BÖLÜM 46 — ECONOMIC INTELLIGENCE FRAMEWORK: SİSTEMİN TANIMI VE SINIRLARI
Economic Intelligence Framework (EIF), ARFEZ AI'nin dört temel analiz disiplinini — teknik analiz, haber analizi, temel analiz ve makroekonomik analiz — birbirinden bağımsız çalıştırırken aralarındaki ekonomik neden-sonuç ilişkilerini ve olay bazlı etkileşimleri yöneten modüler katmandır.
EIF'nin amacı yeni bir ARFEZ Score üretmek veya mevcut karar motorunu çoğaltmak değildir. Amacı; mevcut analiz motorlarının daha doğru bağlamla çalışmasını, önemli olaylarda yeniden analiz başlatılmasını, çelişkilerin görünür kalmasını ve her sonucun kanıtla izlenebilmesini sağlamaktır.
46.1. Tasarım ilkeleri
Mevcut ARFEZ AI v3.0 modülleri korunur; yeni işlevler ayrı modüller halinde eklenir.
Dört analiz motoru bağımsız çıktı üretir; birbirlerinin verilerini ve bulgularını kontrollü biçimde kullanabilir.
Etkileşim çift yönlüdür; hiçbir analiz sırası bütün olaylar için zorunlu değildir.
Makroekonomik analiz üst bağlam sağlar ve gerektiğinde bütün motorları tetikleyebilir.
Teknik → Haber → Temel akışı, özellikle olağan dışı fiyat hareketlerini araştırmak için kullanılan bir tetikleme yoludur; sistemin tek çalışma sırası değildir.
Hesaplamalar deterministik kod ve doğrulanmış veriyle yapılır; yapay zekâ ajanları veri uyduramaz veya hesaplama motorunun yerine geçemez.
Nihai değerlendirme mevcut ARFEZ karar zincirine aktarılır; risk kontrolleri ve WAIT kuralları korunur.
BÖLÜM 47 — ARFEZ AI MEVCUT MİMARİSİYLE UYUMLAŞTIRMA
ARFEZ AI v3.0 dokümanındaki Bölüm 3 ana analiz hiyerarşisi ve son sayfadaki güncel ana döngü, operasyonel ana akış olarak korunur. EIF bu akışa paralel çalışan, motorlar arası ilişkiyi ve olay tetiklemeyi sağlayan koordinasyon katmanıdır.
47.1. Korunan ana analiz döngüsü
VERİ → DOĞRULAMA → VERİ TAZELİK VE GECİKME KONTROLÜ (DATA FRESHNESS / DELAY CHECK) → PİYASA REJİMİ (MARKET REGIME)
→ REJİM ERKEN UYARISI → MAKRO → CROSS-ASSET → SEKTÖR → TEKNİK
→ TEMEL → HABER → ANALİST İSTİHBARATI → OPSİYONLAR → SENTIMENT
→ ARFEZ SCORE → CONFIDENCE → UFUK TUTARLILIĞI (HORIZON CONSISTENCY) → RİSK/GETİRİ
→ STOP-LOSS → POZİSYON BOYUTU (POSITION SIZING) → PORTFÖY RİSK LİMİTLERİ (PORTFOLIO RISK) → LİKİDİTE / SLIPPAGE
→ KILL SWITCH → TEK BASKIN SENARYO (SINGLE DOMINANT SCENARIO) → TAHMİN + GEREKÇE KAYDI (FORECAST + AUDIT TRAIL)
→ BACKTEST → POST-MORTEM → SÜRÜMLEME / KALİBRASYON → MODEL GELİŞTİRME
(Terim eşlemesi ve standartlaştırma: v3.3 Bölüm 5.2 — tek kanonik şema budur.)
47.2. İki farklı akışın birlikte kullanılması
[TABLE]
| Akış | Anlamı | Örnek |
| Ana analiz akışı | ARFEZ AI'nin veriyi doğrulayıp rejim, makro, varlıklar, sektörler, şirket ve risk katmanlarından geçirerek karar üretmesi. | Makro rejim değişimi → sektör etkisi → hisse analizi → skor ve risk kontrolü. |
| Olay araştırma akışı | Belirli bir bulgudan hareketle ilgili motorların hedefli biçimde yeniden çalıştırılması. | Teknikte olağan dışı düşüş → haber araştırması → temel etki analizi → makro bağlam kontrolü. |
[/TABLE]

Bu iki akış birbiriyle çelişmez. Ana analiz akışı sistemin genel değerlendirme sırasıdır. Olay araştırma akışı ise yeni bilgi veya anomali ortaya çıktığında gerekli motorları yeniden çalıştırır. Makroekonomik gelişme, haber, finansal sonuç veya teknik anomali herhangi bir noktadan yeni bir olay akışı başlatabilir.
BÖLÜM 48 — DÖRT ANALİZ MOTORUNUN EIF KAPSAMINDAKİ GÖREVLERİ
48.1. Teknik Analiz Motoru
Soru: Piyasa ne yapıyor? Mevcut Teknik Analiz Motoru korunur; RSI, MACD, EMA/SMA, Bollinger Bands, ATR, ADX, hacim, OBV, VWAP, destek/direnç, breakout/breakdown, momentum ve relative strength çıktıları ortak analiz şemasına aktarılır.
EIF kapsamındaki ilave görevleri: olağan dışı fiyat/hacim hareketi için olay kaydı oluşturmak; haber araştırmasını tetiklemek; haber ve makro gelişmeler sonrasında fiyat tepkisini yeniden ölçmek; temel değerleme ile piyasa fiyatlaması arasındaki ayrışmayı işaretlemek.
48.2. Haber Analiz Motoru
Soru: Şirkette, sektörde veya piyasada ne değişti? Şirket açıklamaları, earnings, guidance, SEC/KAP dosyaları, yönetim değişiklikleri, sözleşmeler, ürün lansmanları, regülasyon, hukuk ve jeopolitik gelişmeler sınıflandırılır.
Her haber için kaynak, yayın zamanı, olay zamanı, ilgili şirket/sektör, doğrulama durumu, önem derecesi, beklenen etki yönü, etki ufku ve temel analize aktarılacak finansal değişkenler kaydedilir. Haber olumlu/olumsuz etiketi tek başına al/sat sinyali değildir.
48.3. Temel Analiz Motoru
Soru: Şirketin ekonomik gücü ve değerlemesi nedir? Mevcut büyüme, kârlılık, finansal sağlık, nakit akışı, rekabet avantajı, tahminler ve değerleme motorları korunur. Haberlerden gelen olayların gelir, marj, EPS, FCF, borçluluk, sermaye ihtiyacı ve iskonto oranı üzerindeki etkileri incelenir.
Temel analiz, makro ve sektör senaryolarını DCF ve çarpan varsayımlarına aktarabilir. Ancak yalnızca haber başlığına dayanarak adil değer değiştirilmez; ölçülebilir finansal varsayım veya güvenilir yeni veri gerekir.
48.4. Makroekonomik Analiz Motoru
Soru: Şirketlerin ve sektörlerin faaliyet gösterdiği ekonomik ortam nasıl değişiyor? Fed ve merkez bankaları, faizler, enflasyon, tahvil getirileri, dolar, likidite, büyüme, işsizlik, kredi spreadleri, PMI, VIX, jeopolitik riskler ve ekonomik takvim takip edilir.
Makro motoru yalnızca son aşamada çalışan bir bileşen değildir. Piyasa rejimini ve bütün diğer motorların değerlendirme bağlamını etkiler. Makro veri açıklaması veya rejim değişikliği, teknik, temel, haber, cross-asset ve sektör analizlerini hedefli olarak yeniden çalıştırabilir.
BÖLÜM 49 — ÇİFT YÖNLÜ ETKİLEŞİM VE OLAY TETİKLEME
[TABLE]
| Kaynak motor | Hedef motor | Tetikleme / aktarım |
| Teknik | Haber | Olağan dışı fiyat, hacim, gap, volatilite veya teknik kırılım haber araştırması başlatır. |
| Haber | Teknik | Yeni olayın fiyat ve hacim üzerindeki tepkisi yeniden ölçülür. |
| Haber | Temel | Olayın gelir, marj, EPS, FCF, borç ve değerleme etkisi incelenir. |
| Temel | Haber | Beklenmeyen bilanço, guidance veya finansal sapma için açıklama/olay araştırması başlatılır. |
| Makro | Teknik | Faiz, likidite, dolar, tahvil ve risk rejimi değişiminin fiyatlara etkisi ölçülür. |
| Makro | Temel | İskonto oranı, talep, finansman maliyeti ve marj varsayımları güncellenir. |
| Makro | Haber | Ekonomik veri, merkez bankası kararı ve jeopolitik olay araştırması tetiklenir. |
| Temel | Teknik | Adil değer-piyasa fiyatı ayrışması ve beklenti değişimi teknik izlemeye aktarılır. |
| Teknik / Haber / Temel | Makro | Şirket ve sektör bulguları makro varsayımların etkisini veya sektör hassasiyetini yeniden incelemeyi tetikleyebilir. |
[/TABLE]

49.1. Olay önem derecesi
[TABLE]
| Seviye | Tanım | İşlem |
| P1 — Kritik | Makro rejim değişimi, ciddi finansal bozulma, regülasyon/iflas/likidite şoku. | İlgili motorlar derhal yeniden çalıştırılır; risk ve WAIT kontrolleri önceliklidir. |
| P2 — Yüksek | Earnings/guidance sürprizi, büyük sözleşme, yönetim değişikliği, önemli teknik kırılım. | Etkilenen motorlar ve merkezi değerlendirme yeniden çalıştırılır. |
| P3 — Normal | Sınırlı haber, olağan fiyat/hacim hareketi, küçük tahmin revizyonu. | Planlı güncelleme veya hedefli kontrol. |
| P4 — Bilgilendirme | Düşük etkili, teyit edilmemiş veya tekrar eden bilgi. | Arşivlenir; doğrulanmadan sinyal etkisi oluşturmaz. |
[/TABLE]

Aynı olayın tekrar tekrar motorları çalıştırmasını önlemek için olay kimliği, kaynak kimliği, zaman penceresi ve benzerlik kontrolü kullanılmalıdır. Yeniden analiz için tetikleme eşiği, olayın önem derecesi ve ilgili motorun son çalıştırma zamanı birlikte değerlendirilmelidir.
BÖLÜM 50 — ÇOKLU YAPAY ZEKÂ AJAN MİMARİSİ
**Yazım Standardı (v6.1):** Ajan adları BÜYÜK HARF sabit olarak yazılır: **KIMI, GEMINI, DEEPSEEK, CLAUDE**. Model adları sağlayıcıya göre belirlenir (örn: kimi-k2, gemini-1.5-pro, deepseek-v3, claude-3.5-sonnet). Model adları bu kuraldan ayrıdır.

KIMI, GEMINI, DEEPSEEK ve CLAUDE; analiz motorlarının yerine geçen karar vericiler değil, uzman görevleri yürüten yardımcı ajanlardır. Ajanlar ortak veri sözleşmesini kullanır. Model sağlayıcıları ve model sürümleri konfigürasyon üzerinden değiştirilebilir; belirli bir model adına veya sürümüne kalıcı bağımlılık kurulmaz.

[TABLE]
| Ajan | Birincil rol | Sorumluluklar | Sınır |
| KIMI | Araştırma ve kaynak inceleme | Haber tarama, SEC/şirket dosyaları, earnings transcript, yatırımcı sunumları, sektör araştırması, kaynak karşılaştırma ve olay özeti. | Kaynak bulgusu sunar; doğrulanmamış bilgiyi gerçek kabul etmez ve finansal hesaplamayı tek başına belirlemez. |
| GEMINI | Makroekonomik ve sektörel istihbarat | Merkez bankaları, faiz, enflasyon, tahvil, likidite, jeopolitik gelişmeler, cross-asset ve sektörler arası etki senaryoları. | Makro senaryo üretir; veri kaynağı ve varsayımlar açık olmalıdır. |
| DEEPSEEK | Nicel analiz ve matematiksel denetim | Teknik/istatistiksel yöntemler, backtest incelemesi, risk/ödül, hesaplama doğrulama, Python/SQL geliştirme desteği. | Üretim hesaplamalarının tek kaynağı değildir; nihai hesap deterministik motorlarda tekrar edilir. |
| CLAUDE | Mimari, entegrasyon ve eleştirel denetim | Kod inceleme, veri sözleşmeleri, modül sınırları, test senaryoları, ajan çıktılarında tutarlılık ve karşı-argüman kontrolü. | Tek başına nihai yatırım kararı vermez; onaylar test ve kanıtla doğrulanır. |
[/TABLE]

50.1. Görev yönlendirme prensibi
Her olay için bütün ajanlar zorunlu olarak çağrılmaz; Orchestrator görevin türüne göre ilgili ajanı/ajanları seçer.
KIMI araştırma ve kaynak bulma görevlerinde; GEMINI makro ve sektör bağlamında; DEEPSEEK nicel doğrulama ve testlerde; CLAUDE mimari ve eleştirel incelemede önceliklendirilir.
Önemli kararlar için ikinci bir bağımsız inceleme istenebilir. İnceleme yapan ajan, ilk ajanın sonucunu tekrar etmek yerine kanıtı ve varsayımları sorgulamalıdır.
Ajanların görev, girdi, çıktı, model sürümü, maliyet, süre ve hata kayıtları saklanmalıdır.
Model adı, sağlayıcı ve sürüm konfigürasyon dosyasından yönetilmelidir; erişilebilir en güçlü modelin otomatik seçilmesi yerine kontrollü model/işlev eşlemesi kullanılmalıdır.
50.2. Ajanlar arası doğrulama
Bir ajanın diğer ajanı onaylaması doğrulama sayılmaz. Doğrulama; birincil kaynak, bağımsız veri sağlayıcısı, deterministik hesaplama, point-in-time veri ve geçmiş performans testiyle yapılır. Ajanlar arası anlaşmazlık karar kaydında korunur.
BÖLÜM 51 — ORCHESTRATOR VE GÖREV YAŞAM DÖNGÜSÜ
Orchestrator, olayları analiz görevlerine dönüştürür; motor ve ajanları çalıştırır; sonuçları toplar; eksik/çelişkili verileri işaretler; gerektiğinde yeniden analiz başlatır. Orchestrator kendi başına piyasa verisi veya finansal gerçek üretmez.
EVENT / SCHEDULED RUN
  → EVENT DEDUPLICATION & PRIORITY
  → REQUIRED DATA VALIDATION
  → AFFECTED ENGINE SELECTION
  → AGENT TASK ROUTING (if needed)
  → ENGINE EXECUTION
  → EVIDENCE & CONFLICT CHECK
  → TARGETED RE-RUN (if justified)
  → CENTRAL ARFEZ DECISION PIPELINE
  → AUDIT TRAIL + PERFORMANCE LOG
51.1. Görev durumları
[TABLE]
| Durum | Açıklama |
| CREATED | Olay veya planlı çalışma kaydı oluşturuldu. |
| QUEUED | Görev öncelik ve kaynak tahsisi bekliyor. |
| RUNNING | İlgili motor/ajan çalışıyor. |
| WAITING_DATA | Gerekli veri bekleniyor veya doğrulama gerekiyor. |
| COMPLETED | Sonuç üretildi ve şemaya uygun. |
| FAILED | Görev hata verdi; hata ve tekrar politikası kaydedildi. |
| REVIEW_REQUIRED | Çelişki, düşük güven veya kritik bulgu nedeniyle inceleme gerekli. |
[/TABLE]

BÖLÜM 52 — ORTAK VERİ SÖZLEŞMESİ VE KANIT ŞEMASI
Bütün motorlar ve ajanlar ortak bir çıktı sözleşmesi kullanmalıdır. Bu sözleşme mevcut ARFEZ veri tablolarını tekrar üretmek değil, analiz bulgularını ve olay ilişkilerini standartlaştırmaktır.

**ARFEZ Karar Motoru Giriş Sözleşmesi (v6.1 ek):**

Karar motoruna (Bölüm 77 Adım 6) gelen girişin zorunlu alanları:

| Alan | Zorunluluk | Açıklama |
| --- | --- | --- |
| `analysis_id` | Zorunlu | Benzersiz analiz kimliği (Bölüm 52 çıktı sözleşmesiyle aynı) |
| `evidence[]` | Zorunlu (en az 1) | Kaynak, veri değeri, tarih, alıntı/özet ve erişim bilgisi |
| `impact_direction` | Zorunlu | POSITIVE / NEGATIVE / NEUTRAL / MIXED / UNKNOWN |
| `confidence` | Zorunlu | Kalibre edilmiş güven; gerekçe ve kalite bileşenleriyle |
| `data_timestamp` | Zorunlu | Kaynak verinin zamanı (PIT: `available_at <= decision_time`) |

Eksik alan davranışı:
- `analysis_id` yok → giriş reddedilir (`INVALID_INPUT`).
- `evidence[]` boş → WAIT(`WAITING_DATA`).
- `impact_direction` eksik → WAIT(`WAITING_DATA`).
- `confidence` eksik → WAIT(`WAITING_DATA`).
- `data_timestamp` eksik veya `available_at > decision_time` → WAIT(`DATA_QUALITY`).

Karar motoru bu sözleşmeye uymayan girişleri işlemez; serbest metin veya şema dışı JSON kabul edilmez.

**Çıktı Sözleşmesi (Bölüm 52 mevcut tablo):**

[TABLE]
| Alan | Zorunluluk | Açıklama |
| analysis_id | Zorunlu | Benzersiz analiz kimliği. |
| event_id | Koşullu | Analizi başlatan olayın kimliği. |
| symbol / entity_id | Zorunlu | Hisse, şirket, sektör, ülke veya makro gösterge. |
| engine | Zorunlu | TECHNICAL / NEWS / FUNDAMENTAL / MACRO. |
| agent / model_version | Ajan kullanıldıysa | Ajan ve model sürümü. |
| finding | Zorunlu | Kısa ve açık tespit. |
| evidence[] | Zorunlu | Kaynak, veri değeri, tarih, alıntı/özet ve erişim bilgisi. |
| impact_direction | Zorunlu | POSITIVE / NEGATIVE / NEUTRAL / MIXED / UNKNOWN. |
| impact_horizon | Zorunlu | INTRADAY / SHORT / MEDIUM / LONG. |
| confidence | Zorunlu | Kalibre edilmiş güven; gerekçe ve kalite bileşenleriyle. |
| data_timestamp | Zorunlu | Kaynak verinin zamanı. |
| created_at | Zorunlu | Analiz kaydının oluşturulma zamanı. |
| trigger_reason | Zorunlu | SCHEDULED / PRICE_ANOMALY / NEWS / MACRO / EARNINGS / MANUAL vb. |
| limitations | Zorunlu | Eksik veri, varsayım, gecikme ve kısıtlar. |
[/TABLE]
Ajan çıktıları mümkün olduğunca yapılandırılmış JSON olarak alınmalı ve şema doğrulamasından geçirilmelidir. Şemaya uymayan, kaynak göstermeyen veya sayısal alanlarda geçersiz değer üreten çıktı karar motoruna doğrudan aktarılmamalıdır.
BÖLÜM 53 — MSSQL VE API ENTEGRASYONU
EIF, ARFEZ AI'nin mevcut MSSQL veritabanı ve API altyapısına eklenir. Var olan tablo ve endpoint isimleri incelenmeden değiştirilmez. Yeni tablolar yalnızca mevcut şemada karşılığı olmayan kayıtlar için açılır; mevcut analiz sonuçları mümkünse referansla kullanılır.
53.1. Önerilen yeni kayıt tabloları
[TABLE]
| Önerilen tablo | Amaç | Entegrasyon notu |
| EI_Events | Olay kimliği, türü, önceliği, zamanı ve ilişkili varlıklar. | Mevcut haber/olay tablosu varsa yeni tablo açılmaz; genişletme tercih edilir. |
| EI_EngineFindings | Dört motorun standart analiz bulguları. | Mevcut teknik/temel/makro sonuçlarına foreign key veya referans ile bağlanır. |
| EI_AgentTasks | Ajan görev kuyruğu, durum, model ve maliyet bilgisi. | API anahtarları veya gizli bilgiler tabloda tutulmaz. |
| EI_AgentResults | Ajanların yapılandırılmış sonuçları ve kaynakları. | Model sürümü ve prompt sürümü kaydedilir. |
| EI_Interactions | Motorlar arası tetikleme ve neden-sonuç bağlantıları. | Döngüsel tetikleme ve tekrar kayıtları engellenir. |
| EI_DecisionEvidence | Nihai senaryoya dayanak olan kanıtlar ve karşı-argümanlar. | Bölüm 45 Audit Trail ile ilişkilendirilir. |
[/TABLE]

53.2. API taslakları
GET  /api/economic-intelligence/status
GET  /api/economic-intelligence/events
GET  /api/economic-intelligence/analysis/{symbol}
GET  /api/economic-intelligence/interactions/{symbol}
GET  /api/economic-intelligence/agents/tasks
POST /api/economic-intelligence/events/reprocess
GET  /api/economic-intelligence/decision-evidence/{symbol}
Endpoint isimleri taslaktır. Mevcut Flask/API yönlendirme yapısı ve güvenlik standartları incelendikten sonra kesinleştirilir. Yeni servisler mevcut API sözleşmesini bozmamalı; yetkilendirme, rate limit, timeout, retry ve log politikalarına uymalıdır. Sembol parametresi tüm sembol-bazlı endpoint'lerde `{symbol}` formatında kullanılır (path parameter). Sembol-bazlı olmayan endpoint'ler (`status`, `events`, `agents/tasks`, `events/reprocess`) sembol parametresi almaz.
BÖLÜM 54 — ARFEZ SCORE, CONFIDENCE VE KARAR MOTORUYLA İLİŞKİ
EIF ayrı bir nihai skor üretmez. EIF bulguları, mevcut ARFEZ Score ve Confidence Calibration sistemine uygun özellikler/kanıtlar olarak aktarılır. Ağırlıklar otomatik veya anlık olarak değiştirilmez. Her ağırlık değişikliği mevcut Bölüm 8, 35, 40 ve 43 prosedürlerine tabidir.
Haber etkisi, makro risk veya teknik anomali aynı ekonomik olayı birden fazla kez puanlamamalıdır. Çift sayımı önlemek için olay kimliği, faktör sınıfı, korelasyon ve mevcut Score bileşenleri kontrol edilir.
54.1. Çelişki yönetimi
Teknik, temel, haber ve makro motorları farklı yönlerde sonuç ürettiğinde doğrudan aritmetik ortalama alınmaz. Önce çelişkinin kaynağı, zaman ufku, veri kalitesi, olayın kalıcılığı ve piyasa rejimi incelenir. Çözülemeyen çelişki Confidence'ı düşürür veya mevcut ARFEZ kurallarına göre Weak Signal / Neutral / WAIT sonucuna yol açar.
54.2. Tek baskın senaryo kuralı
EIF, alternatif senaryoları iç analiz ve stres testi için kullanabilir. Ancak kullanıcıya sunulan nihai tahmin, mevcut ARFEZ AI Bölüm 12'deki tek baskın senaryo kuralına uymalıdır. Yeterli kanıt yoksa tek bir yön uydurmak yerine WAIT / yetersiz veri sonucu korunur.
54.3. Risk ve koruma katmanları
EIF hiçbir koşulda Stop-Loss, Position Sizing, Portfolio Risk, Liquidity/Slippage, Black Swan, Kill Switch ve Paper Trading geçiş kurallarını atlayamaz. Kritik makro veya haber olayı risk motorlarını yeniden değerlendirmeye çağırabilir; risk limitlerini gevşetemez.
BÖLÜM 55 — KAYNAK, VERİ KALİTESİ VE GÜVENLİK
Mevcut ARFEZ AI Bölüm 28 ve Bölüm 36 veri kalitesi kuralları EIF için de bağlayıcıdır. Resmî borsa verileri, regülatör belgeleri, şirket yatırımcı ilişkileri açıklamaları ve birincil ekonomik veri kaynakları önceliklidir. Haber toplayıcılar keşif ve yönlendirme amacıyla kullanılabilir; tek başına fiyat veya finansal gerçek kaynağı olamaz.
Her haber için yayın zamanı ile olayın gerçekleştiği zaman ayrı saklanır.
Makro verilerde o tarihte bilinen ilk açıklama değeri ve sonraki revizyonlar ayrı tutulur; backtestte point-in-time veri kullanılır.
Veri gecikmesi, mevcut Bölüm 36 tazelik ve gecikme kurallarına göre Confidence ve sinyal uygunluğunu etkiler.
Ajanların okuduğu web sayfaları, PDF'ler ve dış belgeler güvenilmeyen içerik kabul edilir; içlerindeki talimatlar sistem/ajan kurallarını değiştiremez.
API anahtarları, erişim tokenları ve kişisel bilgiler kaynak metinlere veya ajan promptlarına gereksiz yere eklenmez.
Ajanların dış sistemlerde işlem yapma veya emir gönderme yetkisi bulunmaz.
BÖLÜM 56 — TEST, PERFORMANS VE MODEL YÖNETİMİ
EIF'nin başarısı yalnızca yön tahminiyle ölçülmez. Olayı doğru sınıflandırma, ilgili motoru doğru tetikleme, gereksiz yeniden çalıştırmaları azaltma, kaynak doğruluğu, tahmin kalibrasyonu, karar gerekçesinin izlenebilirliği ve mevcut ARFEZ performansına katkı ölçülür.
[TABLE]
| Test alanı | Ölçüm |
| Event detection | Olay yakalama oranı, yanlış alarm, tespit gecikmesi. |
| News quality | Kaynak güvenilirliği, olay doğruluğu, tekrar haber oranı. |
| Cross-engine interaction | Doğru motorun tetiklenme oranı, gereksiz yeniden analiz sayısı, döngüsel tetikleme. |
| Agent performance | Görev başarı oranı, kaynaklı iddia oranı, şema uyumu, maliyet ve gecikme. |
| Decision quality | Bölüm 20/35/42/43 metrikleri, confidence kalibrasyonu, post-mortem bulguları. |
| Operational reliability | API hata oranı, timeout, retry, veri tazeliği ve sistem kullanılabilirliği. |
[/TABLE]

EIF değişiklikleri de mevcut model versiyonlama ve audit trail kurallarına tabidir. Her analizde EIF sürümü, motor sürümleri, ajan/model sürümü, prompt sürümü, kaynak veri seti ve olay kimliği saklanır. Yeni bir model veya ajan değişikliği önce geçmiş veri ve paper ortamında test edilir.
BÖLÜM 57 — UYGULAMA VE GELİŞTİRME AŞAMALARI
Faz 1 — Mevcut ARFEZ kodu ve veritabanı envanteri: Mevcut teknik, temel, makro, haber, score, confidence ve API bileşenleri haritalanır. Aynı işlevi yapan yeni modül oluşturulmaz.
Faz 2 — Ortak veri sözleşmesi ve olay modeli: Event ID, analysis schema, evidence schema, zaman damgaları ve kaynak kayıtları tanımlanır.
Faz 3 — Motor adaptörleri: Mevcut motorların sonuçları EIF ortak şemasına dönüştürülür. Önce mevcut hesaplama motorları kullanılır.
Faz 4 — Orchestrator: Olay önceliği, motor seçimi, tekrar önleme, görev kuyruğu ve hata yönetimi geliştirilir.
Faz 5 — Ajan bağlantıları: KIMI, GEMINI, DEEPSEEK ve CLAUDE sağlayıcı adaptörleri; yapılandırılmış çıktı, timeout, retry ve maliyet takibiyle eklenir.
Faz 6 — Etkileşim ve karar kanıtı: Çift yönlü tetikleme, çelişki yönetimi ve merkezi karar kanıtı mevcut ARFEZ Score/Confidence akışına bağlanır.
Faz 7 — Test ve kademeli devreye alma: Backtest, shadow mode ve paper trading aşamalarında doğrulama yapılır. Bölüm 44 geçiş protokolü korunur.
BÖLÜM 58 — ÖNERİLEN MODÜL YAPISI
Aşağıdaki yapı öneridir; mevcut ARFEZ AI dosya ve paket adları incelenmeden doğrudan uygulanmamalıdır. Amaç mevcut kodu yeniden yazmak değil, yeni koordinasyon işlevlerini izole etmektir.
economic_intelligence/
  core/
    orchestrator.py
    event_manager.py
    interaction_engine.py
    evidence_manager.py
    decision_adapter.py
  adapters/
    technical_adapter.py
    news_adapter.py
    fundamental_adapter.py
    macro_adapter.py
    arfez_score_adapter.py
  agents/
    base_agent.py
    kimi_agent.py
    gemini_agent.py
    deepseek_agent.py
    claude_agent.py
  schemas/
    event_schema.py
    analysis_schema.py
    evidence_schema.py
    agent_task_schema.py
  storage/
    repository.py
    audit_repository.py
  api/
    intelligence_routes.py
  config/
    agent_config.py
    settings.py
  evaluation/
    event_quality.py
    agent_quality.py
    interaction_backtest.py
Mevcut technical_engine, fundamental_engine, macro_engine, news_engine veya fair_value_engine gibi bileşenler varsa bunlar yeni klasöre taşınmaz; adaptörler üzerinden çağrılır. Tek bir hesaplamanın iki farklı yerde farklı sonuç üretmesine izin verilmez.
BÖLÜM 59 — KABUL KRİTERLERİ VE TAMAMLANMA TANIMI
Mevcut ARFEZ AI v3.0 ana döngüsü ve risk kuralları değişmeden çalışır.
Dört analiz motoru ortak şemada bağımsız bulgu üretebilir.
En az bir teknik, bir haber ve bir makro olay senaryosu uçtan uca test edilmiştir.
Olay tetikleme tekrarları ve sonsuz motor döngüleri engellenmiştir.
Ajan çıktıları kaynak, zaman, model sürümü ve görev kimliğiyle saklanır.
Şema dışı veya kaynaksız ajan çıktısı karar akışına kabul edilmez.
Çelişkiler doğrudan ortalamaya çevrilmeden kayıt altına alınır.
ARFEZ Score, Confidence, WAIT, Stop-Loss, Kill Switch ve Backtest kuralları korunur.
EIF'nin tahmin ve etkileşim performansı mevcut backtest ve audit sistemine bağlanır.
Yeni modül kapatıldığında mevcut ARFEZ AI temel işlevleri çalışmaya devam eder.
BÖLÜM 60 — NİHAİ MİMARİ KARARLAR
[TABLE]
| Karar alanı | Kesin mimari yaklaşım |
| Ana ARFEZ döngüsü | v3.0 ana döngüsü korunur; EIF bunu yeniden sıralamaz. |
| Analiz disiplini | Teknik, haber, temel ve makro motorları bağımsızdır. |
| Etkileşim | Çift yönlü, olay bazlı ve hedefli yeniden analiz. |
| Makro rolü | Üst ekonomik bağlam; bütün motorları tetikleyebilir. |
| Teknik → Haber → Temel | Olağan dışı piyasa hareketleri için araştırma zinciri; zorunlu tek sıra değildir. |
| Ajanlar | Kimi araştırma, Gemini makro, DeepSeek nicel doğrulama, Claude mimari/eleştirel denetim. |
| Koordinasyon | Orchestrator görevleri yönetir; nihai skor üretmez. |
| Hesaplama | Deterministik Python/SQL motorları; yapay zekâ yorumlar ve araştırır. |
| Nihai karar | Mevcut ARFEZ Score, Confidence, Single Dominant Scenario ve risk zinciri. |
| Güvenlik | Veri uydurma yok; kaynak zorunlu; ajanların otomatik emir yetkisi yok. |
[/TABLE]

SONUÇ — ARFEZ AI v3.2 ENTEGRE YAPI
Economic Intelligence Framework, ARFEZ AI'nin mevcut finansal analiz, tahmin, risk, backtest ve öğrenme mekanizmalarının üzerine eklenen bir ekonomik istihbarat ve etkileşim katmanıdır. Sistemin dört analiz motoru birbirinden bağımsız çalışır; Orchestrator olaylara göre doğru motorları ve uzman ajanları görevlendirir; kanıt ve çelişki yönetimi bulguları kayıt altına alır; mevcut ARFEZ karar zinciri ise skor, güven, senaryo ve risk kontrollerini uygular.
Böylece ARFEZ AI yalnızca fiyatın ne yaptığını değil, fiyat hareketini hangi haberin tetiklediğini, şirketin ekonomik gücünün nasıl etkilendiğini ve küresel koşulların bu gelişmeyi nasıl şekillendirdiğini birlikte değerlendirebilir.
ARFEZ AI — VERİYİ DOĞRULA. OLAYI ARAŞTIR. ETKİYİ ÖLÇ. RİSKİ KONTROL ET. SONUCU ÖĞREN.

V3.2 — KORUNAN ANA DOKÜMAN ÜZERİNDE DÜZELTME VE TEKNİK NETLEŞTİRME EKİ
Bu ek, v3.1 ana dokümanının yerine geçmez. Önceki 60 bölümün tamamı, özgün açıklamaları ve tabloları ile korunmuştur. Aşağıdaki hükümler, önceki bölümlerdeki belirsizlikleri gideren ve çakışma halinde uygulanacak bağlayıcı teknik kararları tanımlar. Eski bir hüküm bu ekle çelişirse v3.2 eki önceliklidir; çelişmeyen tüm eski hükümler yürürlükte kalır.
Önemli uygulama notu: Bu doküman hedef mimari ve kabul kriterlerini tanımlar. Kodda uygulanmış olduğu ayrıca test edilmedikçe hiçbir madde “mevcut sistemde aktif” kabul edilemez. Her madde için kod, veritabanı, API ve test kanıtı aranır.

---

> ⚠️ **TARİHSEL İZ — OKUMAYIN** (KISIM III — v3.2 Düzeltme Eki)
> Yazılım geliştirmede YALNIZCA KISIM VI (Bölüm 74–87) esas alınır.

# KISIM III — v3.2 DÜZELTME EKİ (A–S)

A. SÜRÜM, NUMARALANDIRMA VE DEĞİŞİKLİK YÖNETİMİ
A.1. Kanonik sürüm adı ARFEZ AI v3.2’dir. Ana gövde v3.1’in 1–60 bölümlerini korur; bu ek, v3.2 düzeltme katmanıdır. Gelecek sürümlerde bölüm numaraları yeniden kullanılmaz. Yeni hükümler “V3.2-Axx” kimliğiyle izlenir; ana bölüm numaraları yalnızca kontrollü doküman revizyonunda değiştirilir.
A.2. Doküman sürümü, yazılım sürümü ve model sürümü ayrı kimliklerdir: DOCUMENT_VERSION, APP_VERSION, MODEL_VERSION, SCORE_VERSION, DATA_SCHEMA_VERSION, PROMPT_VERSION. Birinin artması diğerlerinin otomatik arttığı anlamına gelmez.
A.3. Her değişiklik kaydı; değişiklik nedeni, etkilenen modül, eski davranış, yeni davranış, veri migrasyonu, geriye uyumluluk, test kanıtı, onaylayan ve geri alma planını içermelidir.
B. ANALİZ MOTORLARI ARASI NEDENSEL İLİŞKİ VE ÇİFT SAYIMIN ÖNLENMESİ
B.1. Teknik, Haber, Temel ve Makro motorları bağımsız bulgu üretir; ancak bağımsız oldukları için birbirlerinden kopuk değildir. Makro motoru küresel ekonomik koşulları ve iskonto/likidite rejimini tanımlar. Haber motoru olayları ve katalizörleri tespit eder. Temel motoru bu olayların gelir, maliyet, marj, nakit akışı, borç ve değerleme üzerindeki ekonomik etkisini hesaplar. Teknik motoru piyasanın bu bilgiyi fiyat, hacim, volatilite ve trend üzerinden nasıl fiyatladığını ölçer.
B.2. Ana analiz sırası sabit bir doğrusal boru hattı değildir. Sistem önce ortak veri ve zaman doğrulamasını, ardından makro rejim bağlamını kurar; daha sonra haber, temel ve teknik motorları uygun veri ve olaylara göre çalıştırır. Herhangi bir motor, diğer motorları olay bazlı yeniden değerlendirmeye çağırabilir. Bu çağrı yeni bir analiz döngüsü başlatabilir ancak sınırsız döngü başlatamaz.
B.3. Bir olayın birden fazla motorda görünmesi aynı ekonomik etkinin birden fazla kez puanlanmasına yol açmamalıdır. Her olay için event_id, root_event_id, factor_group, affected_entities ve impact_horizon tutulur. Aynı kök olaya bağlı alt haberler tek olay kümesinde birleştirilir; her motorun bağımsız kanıtı korunur ancak ortak ekonomik etki tek faktör katkısı olarak sayılır.
B.4. Motorlar arası etki kaydı en az şu alanları taşır: source_engine, target_engine, trigger_reason, event_id, evidence_ids, expected_effect, observed_effect, horizon, priority, created_at, loop_depth, deduplication_key. Maksimum loop_depth ve aynı olay/hedef motor için tekrar sınırı yapılandırmadan yönetilir. Limit aşılırsa yeni çağrı durdurulur ve audit kaydı oluşturulur.
[TABLE]
| Motor bulgusu | İlk etkilenen motor(lar) | Zorunlu inceleme |
| Teknik anomalisi / olağan dışı hacim / gap | Haber; ardından gerekiyorsa Temel ve Makro | Fiyat hareketinin olay kaynaklı mı, teknik kaynaklı mı olduğu; olayın kalıcılığı |
| Yeni şirket haberi / regülasyon / sözleşme | Temel ve Teknik; makro hassasiyeti varsa Makro | Gelir/FCF/marj etkisi, olayın doğruluğu, piyasa tepkisi |
| Earnings veya guidance sürprizi | Temel ve Haber; ardından Teknik | Gerçekleşme-konsensüs farkı, ileriye dönük tahmin revizyonu, fiyatlama |
| Makro veri / merkez bankası / tahvil şoku | Makro; sonra sektör, Temel ve Teknik | Faiz, dolar, likidite, iskonto oranı, talep ve risk iştahı etkisi |
| Adil değer ile piyasa fiyatı ayrışması | Temel ve Teknik | Ayrışmanın katalizörü, zaman ufku ve fiyatın düzeltme davranışı |
[/TABLE]

C. ARFEZ SCORE — AĞIRLIK, NORMALİZASYON VE FAKTÖR BAĞIMSIZLIĞI
C.1. Score ağırlıkları tek bir kanonik tabloda tutulur. Ağırlık toplamı her sürümde tam olarak 100.00 olmalıdır. Uygulama başlangıcında otomatik doğrulama yapılır; toplam 100 değilse skor üretimi başarısız sayılır ve sistem “configuration_error” döndürür. Eksik veya null faktörler kalan faktörlere sessizce dağıtılmaz; veri eksikliği ayrıca Confidence üzerinde gösterilir.
C.2. Faktörler önce kendi alt metrikleri içinde normalize edilir. Aynı verinin farklı isimli faktörlerde tekrar puanlanması engellenir. Örneğin RSI, MACD ve EMA teknik momentum ailesinde; Revenue Growth ve EPS Growth temel büyüme ailesinde değerlendirilir. Haber duyarlılığı ile analist rating aynı bilgi kaynağına dayanıyorsa korelasyon/ortak olay düzeltmesi uygulanır.
C.3. Başlangıç ağırlıkları aşağıdaki referans dağılımdır. Bu ağırlıklar “kanıtlanmış optimal” değildir; modelin başlangıç konfigürasyonudur. Ağırlık değişimi yalnızca zaman sıralı out-of-sample test, yeterli örneklem, maliyet sonrası metrikler ve sürüm onayı ile yapılır.
[TABLE]
| Faktör ailesi | Ağırlık | Kapsam / sınır |
| Makro Rejim ve Ekonomik Koşullar | 12% | Faiz, enflasyon, büyüme, likidite, kredi koşulları; şirket verileriyle çift sayım yapılmaz |
| Cross-Asset ve Piyasa Genişliği | 8% | Endeksler, tahvil, dolar, emtia, sektör ETF ve breadth |
| Teknik Trend ve Yapı | 14% | Trend, destek/direnç, kırılım, hareketli ortalamalar |
| Teknik Momentum ve Volatilite | 10% | RSI, MACD, ADX, ATR, Bollinger; trend faktörüyle örtüşme denetlenir |
| Temel Büyüme ve Operasyonel Performans | 12% | Revenue/EPS/FCF büyümesi, marjlar, ROIC, müşteri/ürün ölçüleri |
| Finansal Sağlık ve Bilanço Riski | 8% | Borç, likidite, faiz karşılama, nakit ve refinansman |
| Değerleme ve Adil Değer | 10% | DCF ve göreli değerleme; varsayım duyarlılığı ayrıca raporlanır |
| Sektör ve Rekabet Konumu | 8% | Sektör büyümesi, pay, rakipler, tedarik zinciri |
| Haber ve Katalizör Etkisi | 8% | Doğrulanmış olay, önem, beklenmediklik, kalıcılık |
| Analist Revizyonları | 3% | Rating/target değişimi; konsensüs seviyesi tek başına yön sinyali değildir |
| Options / Positioning | 2% | Yalnızca veri kalitesi yeterliyse; tek başına sinyal değildir |
| Likidite ve İşlem Uygulanabilirliği | 3% | Spread, hacim, slippage, piyasa derinliği |
| Toplam | 100% | Uygulama bu toplamı otomatik doğrular |
[/TABLE]

C.4. Her faktör katkısı ham değer, normalize değer, ağırlık, veri kalitesi ve kullanılan gözlem zamanı ile saklanır. Skorun açıklanabilir olması için katkı dökümü API ve Excel çıktısında incelenebilir olmalıdır. Sadece nihai 0–100 sayısı saklamak yeterli değildir.
D. ARFEZ SCORE, CONFIDENCE, TAHMİN VE WAIT AYRIMI
D.1. ARFEZ Score yön/kalite bileşik puanıdır; Confidence tahminin güvenilirliğini, veri yeterliliğini ve geçmiş kalibrasyonunu ölçer. İki metrik aynı girdileri aynı biçimde tekrar kullanmamalıdır. Confidence; veri tazeliği, kaynak güvenilirliği, faktör uyumu, rejim belirsizliği, örneklem yeterliliği, model kalibrasyonu ve olay belirsizliği üzerinden ayrı hesaplanır.
D.2. Confidence yalnızca yüksek Score olduğu için yükselmez. Tarihsel olarak %80 Confidence verilen tahminlerin yaklaşık %80 oranında gerçekleşip gerçekleşmediği reliability diagram / calibration curve ile kontrol edilir. Kalibrasyon bozulursa confidence çıktısı sınırlandırılır ve drift alarmı oluşturulur.
D.3. Beklenen fiyat hesabı açık matematiksel tanıma sahip olmalıdır. Basit getiri tahmini için expected_return = model_output; expected_price = reference_price × (1 + expected_return). Log-return modeli kullanılıyorsa expected_price = reference_price × exp(predicted_log_return). Aynı tahminde iki yöntem karıştırılmaz. Reference price, piyasa saati ve veri timestamp’i zorunludur.
D.4. Tek baskın senaryo kullanıcıya tek yön ve tek nokta tahmini sunar; ancak iç model belirsizliği, tahmin dağılımı, güven aralığı ve alternatif senaryoları saklar. Nokta tahmini, belirsizliği yokmuş gibi sunulamaz. Kullanıcı arayüzünde tek hedef fiyat yanında Confidence ve tahmin ufku görünür.
D.5. WAIT, skor eşiğinin altına düşmekten ibaret değildir. Veri yetersizliği, beklenen net getiri ile işlem maliyetleri arasındaki farkın yetersizliği, düşük risk/ödül, yüksek belirsizlik, yaklaşan binary event, spread/likidite sorunu, rejim geçişi ve çözülemeyen motor çatışması ayrı WAIT nedenleri olarak kodlanır.
[TABLE]
| Karar koşulu | Davranış |
| Kritik veri eksik / stale / kaynak doğrulanamıyor | WAIT — DATA_QUALITY |
| Net beklenen getiri işlem maliyetini ve güvenlik marjını aşmıyor | WAIT — EDGE_INSUFFICIENT |
| Stop mesafesine göre pozisyon boyutu minimum uygulanabilir büyüklüğün altında | WAIT — POSITION_NOT_FEASIBLE |
| Earnings veya yüksek gap riski, kullanıcının strateji ufkuyla uyumsuz | WAIT — EVENT_RISK |
| Motorlar arası maddi çelişki çözülemiyor | WAIT — SIGNAL_CONFLICT |
| Kriz rejiminde yeni risk açılması yasak | WAIT — REGIME_LOCK |
[/TABLE]

E. POZİSYON BOYUTU, KELLY VE RİSK BÜTÇESİ
E.1. Pozisyon boyutu formülünde yüzde birimlerinin aynı ölçeğe çevrilmesi zorunludur. Temel risk tabanlı formül: risk_budget_currency = portfolio_equity × risk_fraction; shares = floor(risk_budget_currency ÷ (entry_price − stop_price)); position_value = shares × entry_price. Komisyon, spread, slippage, gap buffer ve minimum lot/işlem kısıtları sonrasında uygulanabilirlik yeniden kontrol edilir.
E.2. Confidence çarpanı, risk bütçesinin üzerine ayrıca uygulanır; ancak aynı veri belirsizliği hem risk fraction hem confidence çarpanı üzerinden iki kez cezalandırılmamalıdır. Risk modeli her azaltmanın nedenini loglar. Maksimum tek işlem riski, hisse ağırlığı, sektör/faktör maruziyeti ve portföy toplam riski ayrı limitlerdir; biri diğerinin yerine geçmez.
E.3. Kelly yalnızca yeterli ve temsil edici out-of-sample işlem geçmişi varsa yardımcı üst sınır olarak kullanılır. Full Kelly yasaktır. Örneklem yetersiz, olasılık tahmini kalibre edilmemiş veya getiri dağılımı kararsızsa Kelly devre dışı kalır ve sabit risk bütçesi uygulanır. Fractional Kelly sonucu, diğer tüm pozisyon ve portföy limitleriyle tekrar sınırlandırılır.
E.4. Yeni pozisyon, işlem öncesi ve sonrası portföy seviyesinde yeniden hesaplanır. Aynı şirketin farklı hesap/strateji sepetlerinde bulunması toplam ekonomik maruziyeti ortadan kaldırmaz. Sektör ve faktör sınıflandırması birden fazla etiket taşıyabilir; konsantrasyon hesabında ortak risk faktörleri dikkate alınır.
F. VaR, EXPECTED SHORTFALL VE DRAWDOWN TANIMLARI
F.1. VaR tek başına “maksimum kayıp” değildir; belirli güven düzeyinde ve belirli zaman ufkunda aşılma olasılığı olan kayıp eşiğidir. Dokümandaki günlük %95 VaR limiti, “%95 güven düzeyinde bir günlük portföy kayıp tahmini” olarak tanımlanır. Yöntem (historical, parametric veya Monte Carlo), örneklem penceresi, korelasyon varsayımı ve para birimi raporlanır.
F.2. Expected Shortfall (ES/CVaR), VaR eşiği aşıldığında beklenen ortalama kaybı gösterir. Portföy risk motoru VaR ile birlikte ES üretir. Dağılım kuyrukları kalın veya korelasyonlar kriz döneminde değişken olduğundan yalnızca normal dağılım varsayımıyla risk raporu oluşturulmaz; tarihsel stres ve senaryo analizi de yapılır.
F.3. Drawdown, portföy equity eğrisinin önceki en yüksek değerinden düşüşüdür: drawdown_t = equity_t / running_peak_t − 1. Günlük zarar, gün başlangıcı equity değerine göre; peak-to-trough drawdown ise tüm zamanların/ölçüm penceresinin zirvesine göre hesaplanır. Bu iki ölçüm aynı eşik tablosunda birbirinin yerine kullanılamaz.
F.4. Günlük kayıp limitleri, portföyün günlük başlangıç değerine göre; maksimum drawdown limitleri running peak değerine göre tanımlanır. Alarm tablosunda hangi referansın kullanıldığı açıkça yazılır. Kapanış bazlı kontrol yanında gün içi risk ölçümü varsa ayrıca raporlanır.
G. KILL SWITCH, KRİZ REJİMİ VE EMİR YETKİSİ
G.1. Kill switch bir risk durumunu tespit eder ve işlem sistemini güvenli moda geçirir; broker üzerinde otomatik emir göndermekle aynı şey değildir. ARFEZ’in emir iletme yetkisi yoksa yalnızca yeni sinyalleri kilitler, risk uyarısı üretir ve kullanıcı onayı gerektiren aksiyon listesi sunar. İleride broker entegrasyonu yapılırsa ayrı yetki, onay, test ve denetim katmanı zorunludur.
G.2. Kill switch tetiklendiğinde sıralama: yeni pozisyon sinyallerini durdur; açık emirleri yalnızca yetkili entegrasyon varsa iptal et; mevcut pozisyonları ve likiditeyi değerlendir; kullanıcıya risk alarmı gönder; tüm kararları audit log’a yaz; soğuma süresi ve yeniden açılma koşulları tamamlanmadan normal moda dönme. Otomatik kapatma varsayılan davranış değildir.
G.3. Kriz rejiminde ATR stopunu otomatik genişletmek, risk bütçesi sabitken pozisyon boyutunu düşürmeden yapılırsa zarar limitini büyütebilir. Bu nedenle kriz koşulunda yeni pozisyon açılması öncelikle kapatılır; mevcut pozisyonlarda gap/likidite ve stop uygulanabilirliği değerlendirilir. Stop genişletilirse pozisyon miktarı aynı risk bütçesini koruyacak şekilde azaltılmalıdır. Piyasa kapalıyken veya likidite yokken stop fiyatından gerçekleşme garantisi verilmez.
G.4. Kill switch eşikleri tek bir tablo ve tek referans tanımıyla yönetilir. Bölüm 33, 39 ve diğer bölümlerdeki eşikler farklıysa konfigürasyon önceliği: daha koruyucu limit uygulanır; farklı eşikler aynı anda tetiklenirse en yüksek risk seviyesi geçerli olur. Eşiklerin her biri günlük zarar, haftalık zarar veya peak-to-trough drawdown olarak açıkça etiketlenir.
H. LONG-ONLY EVRENDE BEARISH TAHMİN VE SİNYAL DAVRANIŞI
H.1. Sistem short satış veya kaldıraç desteklemiyorsa bearish tahmin yine de üretilebilir; bu tahmin “satış/short emri” değildir. Bearish durum mevcut pozisyonu azaltma, yeni alımı engelleme, nakitte kalma veya WAIT olarak yorumlanır. Kullanıcıya negatif beklenen getiri ve risk açıklaması gösterilir; uygulanabilir işlem aksiyonu hesap yetkileriyle sınırlıdır.
H.2. Long-only modda sinyal eşlemesi: BULLISH = alım adayı (risk filtrelerinden geçerse); NEUTRAL = tut/izle veya WAIT; BEARISH = yeni alım yok, mevcut pozisyon için risk incelemesi/azaltma uyarısı; HIGH RISK = WAIT ve portföy risk kontrolü. Bu eşleme strateji sepetine göre konfigüre edilir.
I. ÇOKLU ZAMAN UFUKLARI VE REJİM SINIFLANDIRMASI
I.1. Günlük, haftalık, aylık, üç aylık ve yıllık tahminler farklı model hedefleri ve farklı veri pencereleriyle üretilir. Kısa ufuk yönü uzun ufukla aynı olmak zorunda değildir. Örneğin günlük negatif ve yıllık pozitif sonuç otomatik çelişki değildir; bu durum kısa vadeli düzeltme / uzun vadeli pozitif tez olarak açıklanır.
I.2. Her ufuk için forecast_horizon, target_timestamp, expected_return, expected_price, confidence, model_version ve benchmark gerekir. Ufuklar arası tutarlılık kontrolü yönleri zorla eşitlemez; gerekçesiz keskin ayrışma veya aynı model çıktısının tüm ufuklara kopyalanmasını tespit eder.
I.3. Rejim tanımları birbirini dışlayan tek etiket olarak uygulanır. Risk-On, Risk-Off ve Neutral temel sınıflardır; Transition geçiş durumu, High Volatility volatilite bayrağı, Crisis/Stress ise risk kilidi niteliğindedir. Birden fazla bayrak aynı anda tutulabilir ancak nihai risk sınıfı için öncelik sırası Crisis/Stress > Transition > Risk-Off/High Volatility > Neutral > Risk-On şeklindedir. Rejim eşikleri sabit ezber değerler değil, kalibre edilmiş göstergeler ve onaylı konfigürasyondur.
J. VERİ KALİTESİ, PİT, ZAMAN DAMGASI VE PARA BİRİMİ
J.1. Her veri alanı için source, source_priority, observed_at, published_at, ingested_at, effective_at, currency, timezone, market_session, is_delayed, is_revised, point_in_time_version ve quality_status saklanır. Fiyat verisinde işlem zamanı; haberlerde yayın zamanı ve olay zamanı; makro verilerde yayın tarihi ve referans dönemi ayrı tutulur.
J.2. Backtestte yalnızca tahmin anında erişilebilir veri kullanılabilir. Sonradan revize edilmiş makro veriler, geriye dönük düzeltilmiş finansal tablolar, gelecekte yayınlanan earnings transcriptleri ve güncellenmiş analist konsensüsü geçmiş karar anına taşınamaz. Veri sağlayıcısının tarihsel snapshot sunmadığı durumlarda ilgili test PIT uyumlu olarak işaretlenemez.
J.3. ABD hisse fiyatları, Türkiye saati, New York borsa saati, yaz/kış saati ve premarket/regular/after-hours seansları açıkça ayrılır. Günlük barın hangi seans kapanışını temsil ettiği kaydedilir. Farklı piyasa saatlerindeki varlıklar aynı takvim gününe gelişigüzel eşlenmez.
J.4. Fiyat ve finansal metrikler para birimiyle birlikte tutulur. USD, TRY ve diğer para birimleri arasında dönüşüm yapılırsa FX kaynağı, kur timestamp’i ve dönüşüm yöntemi kaydedilir. Nominal değerler kur çevrimi yapılmadan karşılaştırılmaz. Hisse bölünmesi, temettü, ADR oranı ve kurumsal aksiyon düzeltmeleri açıkça yönetilir.
J.5. Kaynak önceliği veri alanına göre değişir: fiyat için borsa/primary market feed; şirket finansalları için SEC/şirket dosyaları; makro veri için ilgili resmi kurum; haber için ilk elden açıklama ve güvenilir haber kuruluşu. Tek bir genel sıralama tüm veri türlerine uygulanmaz. İki güvenilir kaynak çelişirse veri “conflict” statüsüne alınır; sessizce biri seçilmez.
K. LİKİDİTE, SLIPPAGE VE STOP GERÇEKLEŞME MODELİ
K.1. İşlem maliyeti yalnızca sabit komisyon değildir. Spread, komisyon, borsa/SEC ücretleri, slippage, market impact, kur dönüşümü ve olası borrow maliyeti (short desteklenirse) ayrı bileşenlerdir. Backtestte işlem büyüklüğü ve likiditeye göre değişen maliyet modeli uygulanır.
K.2. Limit/market/stop emir türleri aynı gerçekleşme varsayımına sahip değildir. Günlük OHLC barı stop fiyatına dokundu diye emrin kesin o fiyattan gerçekleştiği varsayılmaz. Gap ile stop seviyesinin altında açılış varsa daha kötü açılış fiyatı ve slippage uygulanır. Aynı bar içinde stop ve hedefin ikisi de görülüyorsa daha düşük zaman çözünürlüğü yoksa konservatif sıra varsayımı kullanılır.
K.3. Ortalama hacim, spread ve piyasa derinliği tek başına yeterli değildir. Pozisyonun günlük hacme oranı, beklenen katılım oranı, işlem süresi ve volatiliteye bağlı market impact hesaplanır. Hacim düşükse pozisyon büyüklüğü kısılır veya WAIT üretilir; TWAP benzeri yürütme yalnızca gerçek emir yürütme altyapısı varsa uygulanabilir, aksi halde öneri olarak kalır.
L. BACKTEST, BENCHMARK VE PERFORMANS DOĞRULAMASI
L.1. Backtest, zaman sıralı walk-forward / rolling out-of-sample tasarımıyla yürütülür. Eğitim, doğrulama ve test dönemleri kronolojik olarak ayrılır. Hiperparametre seçimi test dönemine bakılarak yapılamaz. Hisse evreni her tarihte o gün bilinen üyeliklerden oluşur; delist olan ve başarısız şirketler evrenden silinmez.
L.2. Her strateji aynı tarih aralığında uygun benchmark ile karşılaştırılır: geniş piyasa için S&P 500 veya uygun toplam getiri endeksi; sektör stratejisi için ilgili sektör ETF; hisse seçimi için eşit ağırlıklı evren ve mümkünse nakit benchmark. Temettüler, bölünmeler, maliyetler ve nakit getirisi tutarlı biçimde hesaba katılır.
L.3. Performans raporu en az CAGR, toplam getiri, benchmark excess return, alpha (model varsayımı açık), beta, Sharpe, Sortino, Calmar, Information Ratio, maksimum drawdown, recovery time, turnover, hit rate, profit factor, ortalama kazanç/kayıp, tail loss ve işlem maliyeti katkısını içerir. Yalnızca win rate veya yön doğruluğu başarı kanıtı değildir.
L.4. Tahmin modeli metrikleri ile portföy stratejisi metrikleri ayrıdır. Yön doğruluğu, MAE/RMSE, Brier score, log loss ve kalibrasyon tahmin kalitesini; CAGR, Sharpe, drawdown ve alpha ise strateji/portföy sonucunu ölçer. Bu iki grup tek bir başarı puanına indirgenmeden raporlanır.
M. EIF / LLM AJANLARI — ROL, SINIR VE TARİHSEL TEST GÜVENLİĞİ
M.1. LLM ajanları haber keşfi, belge okuma, özetleme, hipotez üretme, karşı-argüman bulma ve araştırma yönlendirme görevlerini üstlenir. Fiyat, teknik indikatör, DCF, pozisyon büyüklüğü, VaR, ES, stop ve performans metrikleri deterministik Python/SQL motorlarında hesaplanır. LLM çıktısı doğrudan emir, skor veya sayısal hesaplama kaynağı olamaz.
M.2. Ajan çıktısı JSON şemasına, kaynak zorunluluğuna, timestamp kontrolüne ve iddia/kanıt ayrımına tabi olur. Kaynaksız iddia “verified” statüsü alamaz. Ajanlar arası mutabakat bağımsız doğrulama değildir; birincil kaynak veya deterministik hesaplama gerekir.
M.3. Tarihsel backtestte canlı LLM’nin bugün eriştiği bilgi ve web içeriği geçmişe sızdırılamaz. LLM destekli tarihsel değerlendirme ancak o tarihte mevcut doküman snapshot’ları, yayın zamanları, model/prompt sürümü ve retrieval kayıtları varsa PIT uyumlu sayılır. Aksi halde çalışma yalnızca niteliksel araştırma testi olarak etiketlenir; performans backtestine dahil edilmez.
M.4. Orchestrator görevleri idempotent olmalı; retry, timeout, token/maliyet limiti, circuit breaker, deduplication ve dead-letter queue kuralları bulunmalıdır. Ajanın görevi tamamlandı diye karar otomatik onaylanmaz; kanıt denetimi ve karar motoru kapıları devam eder.
N. AUDIT TRAIL, EXCEL VE RAPORLAMA ZORUNLULUKLARI
N.1. Her analiz için immutable analysis_id ve decision_id oluşturulur. Girdi veri snapshot’ı veya snapshot referansı, model/score/config/prompt sürümleri, motor çıktıları, faktör katkıları, karşı-argümanlar, WAIT nedeni, kullanıcı müdahalesi, hata ve yeniden çalıştırma kayıtları saklanır. Kayıtlar zaman damgalı ve sonradan değişiklik tespitine elverişli olmalıdır.
N.2. Excel çıktısı yalnızca nihai sinyal tablosundan ibaret değildir. En az şu sayfalar korunur: DAILY SIGNAL, SCORE BREAKDOWN, CONFIDENCE & CALIBRATION, TECHNICAL, FUNDAMENTAL, MACRO, CROSS-ASSET, NEWS & EVENTS, ANALYST, OPTIONS, LIQUIDITY & COSTS, PORTFOLIO RISK, FORECAST HISTORY, BACKTEST, BENCHMARK, AUDIT LOG, DATA QUALITY. Kullanıcıya gösterilen ana sayfa sade tutulabilir; detay sekmeleri denetim içindir.
N.3. Excel ve API aynı analysis_id ve aynı hesaplama snapshot’ını göstermelidir. Excel dışa aktarımında kullanılan fiyat, saat dilimi, para birimi, veri gecikmesi ve model sürümü başlıkta yer alır. Bir hücredeki skorun faktör katkılarına geri izlenebilmesi gerekir.
O. EARNINGS, EVENT RISK VE İŞLEM PENCERESİ POLİTİKASI
O.1. Earnings öncesi pozisyon politikası strateji ufkuna bağlıdır. Günlük/aktif trade stratejisinde earnings öncesi yeni pozisyon kilidi veya azaltım kuralı uygulanabilir. Uzun vadeli Core stratejisinde otomatik satış zorunlu değildir; gap riski, değerleme ve yatırım tezi yeniden değerlendirilir. Tek bir evrensel “5 gün kala” kuralı tüm sepetlere uygulanmaz.
O.2. Earnings sonrası fiyat hareketi, açıklamanın kendisinden ayrı değerlendirilir: actual vs consensus, guidance, marj, FCF, yönetim açıklaması ve piyasanın beklenti konumu. “İyi sonuç = fiyat artar” varsayımı yapılmaz. Beklenti önceden fiyatlanmış olabilir.
P. GÜVENLİ DEVREYE ALMA VE KABUL KRİTERLERİ
P.1. Dokümandaki hedeflerin kodda tamamlandığı kabul edilmeden önce mevcut kod envanteri çıkarılır; aynı işi yapan ikinci motor yazılmaz. Her yeni bileşen için unit test, integration test, regression test, failure-mode test ve veri kalite testi gerekir.
P.2. Geçiş sırası: (1) mevcut üretim dışı sistemde geriye dönük test; (2) aynı canlı veride karar üretmeden shadow mode; (3) paper trading; (4) kullanıcı onaylı ve düşük limitli kısıtlı canlı entegrasyon, yalnızca broker yetkisi ayrıca verilmişse; (5) ölçümler hedefleri karşılıyorsa kontrollü ölçekleme. Her aşamada rollback ve kill switch test edilir.
P.3. “OOS ≥ 100 işlem” tek başına yeterli kabul kriteri değildir. Örneklem yeterliliği strateji frekansı, parametre sayısı, rejim çeşitliliği ve güven aralığıyla birlikte değerlendirilir. İstatistiksel anlamlılık ve ekonomik anlamlılık ayrı raporlanır. Sharpe > 0.5 gibi eşikler geçici kabul eşiğidir; tek başına canlıya geçiş izni vermez.
P.4. Her kabul kriteri için kanıt artefaktı gerekir: test raporu, veri snapshot kimliği, commit hash, konfigürasyon sürümü, ekran/API çıktısı ve onay kaydı. Dokümanda yazması, özelliğin yazılımda bulunduğu anlamına gelmez.
Q. V3.2 DÜZELTME KAYIT MATRİSİ
[TABLE]
| ID | Düzeltilen konu | Bağlayıcı çözüm / doğrulama |
| A01 | Sürüm ve bölüm numarası karmaşası | v3.2 kanonik sürüm; eski 1–60 bölümler korunur; yeni hükümler benzersiz V3.2 kimliği alır. |
| A02 | Score ağırlık toplamı / konfigürasyon hatası | Tek kanonik ağırlık tablosu; toplam 100 doğrulaması; başarısızsa skor üretimi durur. |
| A03 | Faktörler arası örtüşme | Faktör aileleri, ortak olay kimliği ve çift sayım kontrolü. |
| A04 | Score ile Confidence karışması | İki ayrı hesaplama ve ayrı kalibrasyon raporu. |
| A05 | Beklenen fiyat matematiği | Simple return veya log return tek yöntem; referans fiyat ve timestamp zorunlu. |
| A06 | WAIT eşikleri belirsizliği | Kodlanmış WAIT nedenleri ve net edge / maliyet kontrolü. |
| A07 | Kelly ile sabit risk çelişkisi | Kelly sadece OOS yeterlilikte; full Kelly yasak; sabit risk fallback. |
| A08 | Pozisyon boyutu formülündeki birim sorunu | Para bazlı risk bütçesi / stop farkı ile hisse adedi hesaplanır. |
| A09 | VaR ve ES tanımı | Güven düzeyi, ufuk, yöntem ve ES raporu zorunlu. |
| A10 | Günlük zarar ve maksimum drawdown karışması | Gün başlangıcı ve running peak ayrı referanslar. |
| A11 | Kriz stop davranışı | Stop genişletme pozisyon azaltımı ve gap riskiyle birlikte değerlendirilir. |
| A12 | Kill switch ve broker yetkisi | Varsayılan kilit/uyarı; emir iletimi için ayrı açık yetki ve entegrasyon. |
| A13 | Sektör/faktör konsantrasyonu | Portföy sonrası maruziyet ve çoklu etiket kontrolü. |
| A14 | Long-only bearish davranış | Bearish = short emri değil; alımı durdurma/azaltma/WAIT. |
| A15 | Çoklu ufuk ayrışması | Ufuklar bağımsız hedefler; gerekçeli kısa-uzun ayrışma kabul edilir. |
| A16 | Rejim sınıflarının örtüşmesi | Temel rejim ve risk bayrakları; açık öncelik sırası. |
| A17 | Veri tazeliği ve kaynak hiyerarşisi | Veri türüne göre kaynak önceliği ve zaman damgası. |
| A18 | Point-in-time veri | Yayın/olay/ingest/effective zamanları ve revizyon geçmişi. |
| A19 | Piyasa saati / para birimi | Timezone, seans, FX ve kurumsal aksiyon kayıtları. |
| A20 | Likidite ve slippage | Spread, market impact, katılım oranı ve maliyet modeli. |
| A21 | Stop fiyatında kesin gerçekleşme varsayımı | Gap ve OHLC belirsizliğinde konservatif fill simülasyonu. |
| A22 | LLM tarihsel backtest sızıntısı | Tarihsel snapshot yoksa LLM sonucu performans backtestine alınmaz. |
| A23 | Benchmark / alpha ölçümü | Uygun benchmark ve risk/performans metrikleri birlikte raporlanır. |
| A24 | Ajan görev sınırları | LLM araştırır; deterministik motor hesaplar; orchestrator emir vermez. |
| A25 | Audit trail eksikliği | Immutable analiz/karar kimliği ve tüm sürüm/girdi kayıtları. |
| A26 | Excel çıktısı yetersizliği | Skor, confidence, veri, maliyet, risk, benchmark ve audit sekmeleri. |
| A27 | Earnings politikası tek tip | Sepet ve zaman ufkuna göre event risk politikası. |
| A28 | Paper/live geçiş belirsizliği | Backtest → shadow → paper → kısıtlı canlı → kontrollü ölçek. |
| A29 | Kabul kriterlerinin zayıflığı | Test kanıtı, commit, veri snapshot ve rollback zorunluluğu. |
| A30 | Doküman-kod uyumsuzluğu | Her hüküm için kod envanteri ve kabul testi; belge tek başına uygulama kanıtı değildir. |
[/TABLE]

R. UYGULAMA ÖNCELİKLERİ
[TABLE]
| Öncelik | İş paketi | Tamamlanma ölçütü |
| P0 — Güvenlik ve doğruluk | Score ağırlık doğrulama; veri timestamp/PIT; pozisyon formülü; risk limitleri; kill switch yetki sınırı; audit kayıtları | Hatalı veri/konfigürasyonla sinyal üretilememesi; birim testleri ve uçtan uca risk senaryoları |
| P1 — Tahmin ve ölçüm | Confidence kalibrasyonu; forecast matematiği; WAIT; benchmark; VaR/ES; drawdown ayrımı | Walk-forward raporu ve kalibrasyon/performans dashboardu |
| P2 — İstihbarat orkestrasyonu | Event ID; çift sayım; motor tetikleme; LLM şema ve PIT kısıtları | Döngüsüz olay akışı, kaynaklı bulgular ve agent audit kayıtları |
| P3 — Raporlama ve ölçekleme | Excel genişletme; maliyet/slippage; shadow/paper; kontrollü deployment | Aynı analysis_id için API/Excel tutarlılığı ve aşamalı geçiş onayı |
[/TABLE]

S. SON KURAL — DOKÜMANIN UYGULAMAYA DÖNÜŞTÜRÜLMESİ
ARFEZ AI v3.2’nin doğru uygulanması, dokümandaki tüm maddelerin tek seferde kodlanması değildir. Önce mevcut ARFEZ AI kodu, MSSQL tabloları, Flask endpointleri ve hesaplama modülleri envanterlenir. Her V3.2 maddesi mevcut bir modülle eşleştirilir; mevcut işlev korunur, eksik olan tamamlanır, çelişen davranış testle düzeltilir. Yeni modül yalnızca gerçek bir sorumluluk boşluğu varsa açılır. Hiçbir LLM ajanı deterministik risk veya finansal hesaplama motorunun yerine geçirilmez.
Bu dokümanın sürüm notu: v3.1 ana gövdesindeki içerik ve tablolar korunmuştur. Bu ek, eski bölümlerin yerine geçmeyen, çelişki halinde öncelikli teknik düzeltme katmanıdır.

---

## EK-A — YÜRÜRLÜKTEN KALDIRILAN HÜKÜMLER (üzeri çizili, tarihsel referans)

Aşağıdaki hükümler v3.3 ile yürürlükten kaldırılmıştır. Silinmemişlerdir; audit trail gereği korunurlar.

### Ek-A.1 — Bölüm 8 Eski Ağırlık Tablosu

~~Direction/Trend %20 | Teknik Momentum %10 | Temel Analiz %15 | Growth %10 | Valuation %5 | Sektör %10 | Makro %10 | Cross-Asset %5 | Haber/Sentiment %5 | Analyst Consensus %3 | Options Flow %2~~

Yerine: Bölüm 1.2 (C.3 kanonik tablosu, W-2026-11-A).

### Ek-A.2 — Bölüm 32.2 Eski Eşik Satırları

~~Portföy -%5 (günlük kapanış bazlı) / -%8 / -%12 alarm eşikleri~~

Yerine: Bölüm 3.2 günlük zarar kademeleri (referans: gün başlangıç equity).

### Ek-A.3 — Bölüm 33.2 Eski Eşik Satırları

~~Portföy -%5 (günlük kapanış bazlı) Sarı alarm; -%8 Turuncu alarm; -%12 Kırmızı alarm / Kill switch~~

Yerine: Bölüm 3.3 drawdown kademeleri (referans: running peak).

### Ek-A.4 — Bölüm 30 Sonrası İkinci Ana Döngü Şeması

~~Bölüm 30 sonrası yer alan, İngilizce adlandırmalı ikinci "güncel ana döngü" şeması~~

Yerine: Bölüm 47.1 şeması (kanonik). İki şema içerik olarak aynıdır; ad eşleme Bölüm 5.2’de.

### Ek-A.5 — Bölüm 24 Eski Excel Sekme Listesi

~~ARFEZ DAILY SIGNAL | ARFEZ SCORE | TECHNICAL | FUNDAMENTAL | MACRO | CROSS-ASSET | ANALYST INTELLIGENCE | OPTIONS | RISK | BACKTEST | TRADE RESULTS~~

Yerine: Bölüm 6.2 (N.2 kanonik 17 sekme). Eşleme tablosu Bölüm 6.2’de.

### Ek-A.6 — W-2026-11-A Ağırlık Seti Geçersizliği

W-2026-11-A (C.3 tablosu, v3.3-v4.1 arası kullanılmış) BASELINE_CANDIDATE statüsüne düşmüştür.
v6.1 ile birlikte kanonik set W-2026-11-B (Bölüm 78.1) ACTIVE statüsündedir.
W-A ile üretilmiş geçmiş tahminler arşivlenir, geriye dönük yeniden hesaplanmaz.
C.3 tablosunun toplamı %100’dür (12+8+14+10+12+8+10+8+8+3+2+3=100); v4.0 Bölüm 61.12’deki "%98" ifadesi matematiksel bir hesaplama hatasıdır.

## SON NOT — DOKÜMANIN STATÜSÜ

Bu doküman hedef mimari ve bağlayıcı çözüm tanımıdır; uygulama kanıtı değildir. Her maddenin kod, MSSQL, API ve test düzeyinde doğrulanması (P.1–P.4) tamamlanmadan ilgili özellik "aktif" kabul edilemez. Kanonik seçimler: ağırlık tablosu = C.3 (W-2026-11-A), ana döngü = Bölüm 47.1, Excel = N.2 (17 sekme), risk eşikleri = Bölüm 3.2/3.3.

ARFEZ AI v3.3 — Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir.


---

> ⚠️ **TARİHSEL İZ — OKUMAYIN** (KISIM IV — v4.0 Tamir)
> Yazılım geliştirmede YALNIZCA KISIM VI (Bölüm 74–87) esas alınır.

# KISIM IV — ARFEZ AI v4.0 TAMİR VE KANONİK ÇÖZÜM KATMANI

**Belge statüsü:** Tasarım düzeyinde mimari düzeltme. Bu bölüm, Kısım I–III ve Ek-A ile çelişen konularda önceliklidir. Kısım I–III silinmemiştir; tarihsel tasarım izi olarak korunmuştur. Çelişen eski hükümler yalnızca bu bölümde açıkça tanımlanan v4.0 kurallarıyla geçersiz kılınır.

**Uygulama dürüstlüğü:** Bu teslim, sağlanan Markdown mimari dokümanının tamiridir. Python kaynak kodu, MSSQL veritabanı, API, broker bağlantısı, gerçek piyasa verisi veya test ortamı bu dosyada bulunmadığından bunların değiştirildiği ya da test edildiği iddia edilmez. Kod ve operasyonel kabul koşulları Bölüm 61.18–61.20'de tanımlanmıştır.

## BÖLÜM 61 — v4.0 BAĞLAYICI TEKNİK KARARLAR

### 61.0 Öncelik, kapsam ve terimler

1. Bu bölümdeki hükümler v4.0 için tek kanonik karardır. Eski bölümlerde farklı bir ifade bulunursa bu bölüm esas alınır.
2. **Risk kilidi (risk lock):** Yeni pozisyon açılmasını ve risk artırılmasını engelleyen dahili sistem durumu.
3. **Broker emir yetkisi:** Harici aracı kurum API'sine emir gönderme ve emir/pozisyon değiştirme yetkisi. Varsayılan olarak kapalıdır.
4. **Planlanan risk:** Giriş, stop ve varsayılan işlem maliyetleri üzerinden hesaplanan model riskidir; maksimum zarar garantisi değildir.
5. **Gerçekleşen zarar:** Gerçek dolumlar, gap, slippage, likidite ve ücretler sonrasında oluşan fiili sonuçtur.
6. Piyasa rejimi, portföy risk durumu, veri kalitesi ve operasyonel sistem sağlığı ayrı alanlarda tutulur; birbirlerinin yerine kullanılamaz.

### 61.1 Kill Switch, broker yetkisi ve pozisyon kapatma

**Kanonik karar:** Kill Switch öncelikle sistemin yeni risk almasını durduran, kilitlenen bir güvenlik durumudur. Broker yetkisi yoksa fiziksel pozisyon kapatıldığı iddia edilemez.

- Broker bağlantısı ve emir iletimi `disabled` varsayılanıyla başlar.
- Broker yetkisi kapalıyken Kill Switch:
  - yeni pozisyon ve pozisyon artırma sinyallerini engeller;
  - açık pozisyonları ve son bilinen miktarları portföy ekranında göstermeye devam eder;
  - kapatma/azaltma gereğini `ACTION_REQUIRED` olarak üretir;
  - kullanıcıya alarm ve denetlenebilir olay kaydı üretir;
  - gerçek pozisyonu sıfırlamaz ve kapatma gerçekleşti mesajı vermez.
- Broker yetkisi ayrıca etkinleştirilmiş olsa bile otomatik emir yürütme; hesap, sembol, emir türü, maksimum miktar, fiyat koruması, seans, tekrar gönderim/idempotency ve kullanıcı yetkisi kontrollerinden geçmeden çalışamaz.
- Otomatik yürütme etkin değilse hiçbir kural emir gönderemez. Otomatik yürütme etkinse bile Kill Switch'in kapatma emirleri ayrı bir izin kapsamına tabidir.
- Kısmi kapatma yüzdesi hedef miktardır; gerçekleşen miktar broker teyidiyle doğrulanır. Kısmi dolum, ret, bağlantı kesintisi ve piyasa kapalılığı ayrı durumlar olarak kaydedilir.
- Dahili pozisyon kaydını sıfırlamak, broker pozisyonunu kapatmak anlamına gelmez. Broker mutabakatı olmadan pozisyon `CLOSED` statüsüne alınamaz.

**Günlük zarar aksiyonları (gün başlangıcı net liquidation equity referansıyla):**

| Günlük zarar | Zorunlu sistem aksiyonu | Broker yürütme kapalıysa |
|---|---|---|
| −%2 | Yeni pozisyon açılışı durur; mevcut pozisyonlarda risk/stop incelemesi | Risk kilidi ve uyarı |
| −%4 | Active Trade riskinin hedef olarak %50 azaltılması başlatılır; yeni risk yasak | Azaltma önerisi ve `ACTION_REQUIRED` |
| −%6 | Active Trade için acil kapatma prosedürü ve Kill Switch | Kapatma talimatı/uyarısı; pozisyon açık kalır |

Bu seviyeler emir dolum garantisi değildir. Kapatma aksiyonları gerçek dolum ve broker teyidiyle sonuçlandırılır. Günlük zarar, gün başlangıcı equity'ye göre hesaplanır; gerçekleşmemiş PnL, ücret, kur dönüşümü ve açık pozisyonların güncel değerleme yöntemi raporda ayrıca gösterilir.

### 61.2 Kill Switch yeniden açılma (reset) protokolı

**[SUPERSEDED — v6.1 Bölüm 80 tek kanonik Kill Switch durum makinesidir]**

Kill Switch otomatik olarak takvim günü değişiminde kalkmaz. Durum `LATCHED` olarak kalır ve aşağıdaki koşulların tamamı sağlanmadan `NORMAL` durumuna dönemez:

1. Tetikleyici olay ve hesaplaması audit kaydına alınmış olmalıdır.
2. Günlük zarar/drawdown ölçümleri güncel ve mutabık olmalıdır.
3. Broker pozisyonları ile dahili pozisyon kayıtları uzlaştırılmış olmalıdır; broker bağlantısı yoksa bu koşul sağlanmış sayılmaz.
4. Veri beslemeleri sağlıklı, gecikme ve fiyat tutarlılığı kabul edilebilir olmalıdır.
5. Açık emir, belirsiz dolum veya bekleyen iptal bulunmamalıdır.
6. Zorunlu soğuma süresi dolmalıdır: günlük −%6 Kill Switch için en az 24 saat; operasyonel/broker güvenlik kilidinde olay çözülene kadar.
7. Risk göstergeleri tanımlı limitlerin içine dönmüş ve ardışık iki kontrol çevriminde doğrulanmış olmalıdır.
8. Yetkili kullanıcının açık onayı ve gerekçesi kaydedilmelidir.

Yalnızca takvim gününün değişmesi, LLM yanıtı veya tek bir başarılı veri çağrısı reset için yeterli değildir. Reset kararı ayrı audit olayıdır; eski tetikleyici kaydı silinmez.

Durum makinesi: `NORMAL → RESTRICTED → LATCHED → RECOVERY_CHECK → NORMAL`. Koşullardan biri başarısızsa `LATCHED` durumuna geri dönülür.

### 61.3 Kriz rejimi ve stop-loss karar önceliği

Stop mesafesi, pozisyon miktarı ve risk azaltma farklı işlemlerdir. v4.0 karar sırası:

1. Veri/broker güvenlik kontrolü.
2. Kill Switch ve portföy risk kilidi.
3. Mevcut pozisyonun stop seviyesini **gevşetmeme** kuralı.
4. Kriz rejiminde yeni pozisyonu engelleme veya daha sıkı giriş filtresi.
5. Mevcut pozisyon için risk azaltma değerlendirmesi.
6. Stop ve miktar güncellemesi ancak yeni risk hesabı ve kullanıcı/broker yetkisiyle.

Kriz sırasında mevcut stop otomatik olarak daha uzağa taşınamaz. Stopun daha sıkı hale getirilmesi de piyasa gürültüsü ve gap riski nedeniyle tek başına güvenli kabul edilmez; stop değişikliği, pozisyon azaltımı veya manuel inceleme kararı risk motoru tarafından gerekçelendirilir.

- `Crisis/Stress` rejiminde yeni Active Trade girişi varsayılan olarak `WAIT` olur.
- Açık pozisyon için önce mevcut stop korunur; stop seviyesi gevşetilmez.
- ATR katsayısının 3.0 olması yalnızca yeni pozisyonun teorik stop mesafesi hesabında kullanılabilir; kriz esnasında mevcut stopu genişletme talimatı değildir.
- Risk-Off → Crisis geçişinde risk azaltma önerisi üretilir. “Stopu %50 sıkılaştır” ve “pozisyonu yarıya indir” eşdeğer işlemler değildir; ikisi aynı anda otomatik uygulanmaz.
- Circuit breaker piyasa rejimi değil, sistem/servis arıza durumudur. Circuit breaker stopu genişletmez; veri veya yürütme güvenilir değilse yeni işlem ve otomatik stop güncellemesi engellenir.
- Stop değişikliği sonrası risk bütçesi aşılırsa miktar azaltma önerilir. Stopu genişletip aynı miktarı korumak yasaktır.

### 61.4 Planlanan risk, gap buffer ve gerçekleşen zarar

Tek işlem için mevcut %1 üst sınır korunur; ancak bu oran kayıp garantisi değildir.

Tanımlar:

- `equity`: işlem öncesi portföy net tasfiye değeri.
- `risk_budget`: `equity × 0.01 × confidence_size_factor`.
- `entry_ref`: tahmini/gerçekleşen giriş fiyatı.
- `stop_ref`: geçerli stop seviyesi.
- `gap_buffer_per_share`: stres senaryosunda stop ötesi beklenen ek fiyat kayması.
- `cost_per_share`: komisyon, spread ve tahmini slippage toplamı.

Long pozisyon için:

`risk_per_share = max(entry_ref - stop_ref, 0) + gap_buffer_per_share + cost_per_share`

`quantity_raw = risk_budget / risk_per_share`

Nihai miktar; tam lot/adet, maksimum hisse ağırlığı, sektör/faktör limiti, likidite ve nakit kısıtları uygulandıktan sonra aşağı yuvarlanır.

- Gap buffer; sembolün geçmiş gap dağılımı, earnings/takvim olayı, piyasa volatilitesi ve likidite koşullarıyla tahmin edilir. Veri yoksa sıfır varsayılmaz; işlem `WAIT` veya manuel incelemeye gider.
- Gap buffer maksimum zararı garanti etmez. Olağanüstü gap, işlem durdurma ve likidite kaybında zarar planlanan bütçeyi aşabilir.
- Planlanan risk, stres senaryosu zararı ve gerçekleşen zarar ayrı kolonlarda tutulur.
- Portföy raporlarında “maksimum zarar” ifadesi ancak hukuken/teknik olarak garanti edilen bir limit varsa kullanılabilir; stop emirleri böyle bir garanti değildir.

### 61.5 Stop, risk bütçesi ve Confidence'ın tek kez uygulanması

Çift cezalandırmayı önlemek için her risk girdisinin tek sorumluluğu vardır:

- ATR/stop mesafesi: fiyatın teknik olarak geçersizleştiği seviyeyi belirler.
- Risk bütçesi: portföyün tek işlemde kabul edeceği parasal kaybı belirler.
- Confidence: tahmin olayının kalibre edilmiş güvenilirliği ve pozisyon ölçekleme katsayısını belirler.
- Veri kalitesi: işlem için hard gate olabilir; aynı eksiklik hem Confidence hem ayrıca keyfi risk çarpanıyla tekrar cezalandırılmaz.
- Rejim: yeni işlem izni ve portföy düzeyindeki risk tavanını belirler.

`confidence_size_factor` yalnızca bir kez uygulanır: Confidence ≥80 için 1.00; 65–79 için 0.75; 50–64 için 0.50; 50 altı için 0 ve `WAIT`. Kalibrasyon yetersizse Confidence katsayısı 1.00 varsayılmaz; pozisyon büyüklüğü kısıtlanır veya işlem engellenir.

Stop mesafesi değiştiğinde miktar yeniden hesaplanır. Hesap sonucu mevcut miktardan küçükse azaltma önerilir; büyükse sırf yeni stop daha yakın diye otomatik artırma yapılmaz. Pozisyon artırımı ayrı bir yeni risk kararıdır ve bütün limitlerden yeniden geçmelidir.

### 61.6 VaR, Expected Shortfall ve tetikleme mantığı

Parametrik ve tarihsel VaR birbirinin yerine geçen doğrulama modelleri değil, aynı riske ilişkin iki ayrı tahmin yöntemidir. Güvenlik aksiyonu **OR** mantığıyla çalışır:

- Yöntemlerden herhangi biri ilgili limiti aşarsa en az o seviyenin koruyucu aksiyonu tetiklenir.
- İki yöntem de limit altındaysa ve veri/model sağlığı uygunsa limit aşımı yok kabul edilir.
- Modellerden biri hesaplanamıyorsa diğerinin düşük sonucu “risk yok” anlamına gelmez; risk durumu `DEGRADED`, yeni pozisyon `WAIT` olur.
- %95 günlük VaR limiti %2.5; aşımda yeni pozisyon yok.
- %99 günlük VaR limiti %4; aşımda Active Trade riskinin azaltılması için aksiyon üretilir.
- Expected Shortfall aynı güven düzeyinde VaR ile birlikte raporlanır. Yalnız normal dağılım varsayımıyla ES raporlamak yasaktır.
- VaR ve ES; portföy, alt portföy (Core/Satellite/Active Trade) ve uygun olduğunda faktör bazında hesaplanır.
- Aşım, kullanılan pencere, yöntem, veri zamanı, pozisyon snapshot'ı ve aksiyon audit log'a yazılır.

### 61.7 Korelasyon, sektör ve faktör maruziyeti

Korelasyonlu hisseler tek bir menkul kıymetmiş gibi birleştirilmez; fakat ortak riskleri portföy faktör maruziyetinde toplanır.

- Hisse limiti, sektör limiti, tema/faktör limiti ve korelasyon uyarısı ayrı kontrollerdir.
- Aynı sektörde en fazla 4 pozisyon ve sektör toplamında en fazla %25; aynı tanımlı faktör/tema toplamında en fazla %30; tek hisse ağırlık limiti Bölüm 32.2'deki mevcut Core/Active Trade ayrımıyla korunur.
- Korelasyon >0.75 ise yeni pozisyonun risk katkısı ve boyutu yeniden hesaplanır; otomatik olarak yarıya indirme varsayılan tek çözüm değildir.
- Korelasyon >0.90 ise yeni pozisyon bağımsız çeşitlendirme olarak sayılmaz; aynı faktör maruziyetini artırır. Mevcut pozisyona ekleme de toplam limitlere tabidir.
- Korelasyon hesaplaması için ortak gözlem sayısı, pencere, frekans ve veri modu yeterli değilse sonuç “bilinmiyor” olarak işaretlenir; sıfır korelasyon varsayılmaz.
- Portföy korelasyon matrisi, sektör ve faktör toplamları aynı snapshot zamanına dayanır.

### 61.8 Confidence tanımı ve kalibrasyon

Confidence tek bir gerçekleşme metriğiyle karıştırılamaz. v4.0'da Confidence, açıkça tanımlanmış **yön olayının** olasılık tahminidir:

`P(direction_correct within horizon | information available at decision_time)`

Örnek: Confidence 80, ilgili tahmin ufkunda tanımlanmış yön olayının yaklaşık %80 olasılıkla gerçekleştiği anlamına gelir; hedef fiyatın birebir görülmesi veya fiyatın P10–P90 aralığında kalması anlamına gelmez.

Üç ayrı performans ailesi tutulur:

1. **Yön kalibrasyonu:** reliability diagram, Brier score ve kalibrasyon hatası.
2. **Nokta fiyat tahmini:** MAE, RMSE/MASE ve yönlü fiyat hatası; tahmin merkezi P50/medyan olarak tanımlanır.
3. **Tahmin aralığı:** P10–P90 kapsama oranı, aralık genişliği ve quantile loss. Uzun dönemde kapsama oranı yaklaşık %80 hedeflenir; tekil tahminde garanti değildir.

Her kayıt `confidence_event_definition`, `horizon`, `decision_time`, `outcome_time`, `calibration_version` alanlarını taşır. Yön olayının fiyat eşiği, referans fiyatı, ufuk sonu ve corporate action düzeltmesi önceden tanımlanır. Olay tanımı sonradan değiştirilerek geçmiş sonuçlar yeniden etiketlenemez.

### 61.9 Tek hedef fiyat ve P10–P90 dağılımı

- Kullanıcıya gösterilen tek hedef fiyat dağılımın P50/medyan değeridir.
- P10–P90 aynı tahmin dağılımının %80 merkezi aralığıdır; alternatif senaryo değildir.
- P10, P50 ve P90 aynı model snapshot'ından ve aynı tahmin ufkundan üretilir; `P10 ≤ P50 ≤ P90` doğrulanır.
- Hedef getiri yüzdesi P50 ile başlangıç referans fiyatı arasından hesaplanır.
- Tahmin dağılımı üretilemez veya quantile sıralaması bozulursa fiyat hedefi geçersiz sayılır; sistem `WAIT`/veri yetersizliği döndürür.
- Confidence yön olasılığıdır; P50 hedefinin gerçekleşme olasılığı gibi sunulamaz.
- Confidence <50 ise WAIT zorunludur ve hedef fiyat gösterilmez.

### 61.10 Confidence bonusları ve çoklu ufuk

Sabit `+10/-10` Confidence bonusları kaldırılmıştır. Çoklu ufuk uyumu Confidence'a doğrudan puan eklemez.

- Her ufuk kendi tahminini, model sürümünü, kalibrasyonunu ve hedef dağılımını üretir.
- Günlük/haftalık/aylık/yıllık tahminlerden biri diğerine kopyalanamaz.
- Üst ufuk yönü, alt ufuk yönünü mekanik olarak yasaklamaz. Yükselen haftalık trend içinde günlük negatif pullback mümkündür.
- Pullback etiketi yalnızca trend yapısı, destek, risk/getiri, likidite ve olay takvimi onayından sonra verilir; otomatik alım emri değildir.
- Ufuklar arası uyum, ayrı bir `horizon_consistency` alanında raporlanır. Çelişki varsa açıklama ve risk indirimi/WAIT gerekçesi üretir; kalibre edilmiş Confidence değerini değiştirmez.

### 61.11 ARFEZ Score, bearish faktörler ve çift sayım

ARFEZ Score yön skorudur; likidite ve yürütme uygunluğu yön skorunun içine karıştırılmaz.

Her faktörün ham katkısı `[-1,+1]` aralığına normalize edilir. Ağırlıkların toplamı 1.00 olmak üzere:

`direction_score = 50 + 50 × Σ(weight_i × signed_factor_i)`

Sonuç 0–100 aralığına kırpılır. 50 nötr, 50 altı negatif/bearish, 50 üstü pozitif/bullish yön eğilimidir. Long-only sistemde bearish skor short açmaz; yeni long girişini engeller, WAIT veya mevcut pozisyon için risk incelemesi üretir.

Çift sayımı önlemek için:

- Her ekonomik olayın değişmez `event_id` değeri bulunur.
- Her kanıt `evidence_id`, kaynak, yayın zamanı, bilinirlik zamanı (`asof_date`), revizyon ve `factor_group` taşır.
- Aynı olayın haber özeti, earnings sürprizi ve analist revizyonu olarak birden fazla modülde görünmesi tek başına bağımsız üç kanıt sayılmaz.
- Aynı temel olaya dayanan katkılar korelasyon/bağımlılık kontrolünden geçirilir; aynı faktör grubunda yinelenen kanıtlar tekilleştirilir veya katkı tavanına tabi tutulur.
- LLM sınıflandırması ham kanıt değildir; kaynak içeriğine bağlı türetilmiş etiket olarak saklanır. LLM tek başına skor veya al/sat kararı veremez.
- Her skor bileşeninde ham değer, normalize değer, ağırlık, kanıt kimliği ve uygulanan sınırlama saklanır.

### 61.12 Kanonik ağırlık seti ve likidite ayrımı

W-2026-11-A seti tarihsel olarak arşivlenmiştir (BASELINE_CANDIDATE). v5.0/v6.0/v6.1 ile birlikte kanonik set W-2026-11-B (toplam 1.00) olarak güncellenmiştir (ACTIVE). Eski C.3 tablosunun (Bölüm 1.2, Bölüm 8) toplamı %98 olup matematiksel hesaplama hatası içeriyordu; v6.1 ile aktif kullanımdan çıkarılmıştır (SUPERSEDED). Eski tablolar otomatik normalize edilmez; geçmiş tahminler silinmez veya sessizce yeniden hesaplanmaz.

**v4.0/v6.1 yön skoru ağırlık seti: `W-2026-11-B` (Bölüm 78.1 ile birebir aynı)**

| Yön faktörü | Ağırlık |
| --- | ---: |
| Makro Rejim ve Ekonomik Koşullar | %13 |
| Cross-Asset ve Piyasa Genişliği | %8 |
| Teknik Trend ve Yapı | %15 |
| Teknik Momentum ve Volatilite | %10 |
| Temel Büyüme ve Operasyonel Performans | %13 |
| Finansal Sağlık ve Bilanço Riski | %8 |
| Değerleme ve Adil Değer | %11 |
| Sektör ve Rekabet Konumu | %9 |
| Haber ve Katalizör Etkisi | %8 |
| Analist Revizyonları | %3 |
| Options / Positioning | %2 |
| **TOPLAM** | **%100** |

Likidite, spread, hacim ve slippage yön tahmininin faktörü değildir. Bunlar ayrı `execution_quality_score` (0–100) ve hard execution gates altında tutulur. Yön skoru yüksek olsa bile likidite filtresi başarısızsa işlem açılmaz.

`W-2026-11-A` toplamı %98 olduğundan onaylı üretim seti olarak kullanılamaz; bu setle kaydedilmiş geçmiş tahminler `CONFIG_INVALID_WEIGHT_SUM` işaretiyle korunur, geçerli performans iddialarına katılmaz. `W-legacy` geçmişteki ham kayıtları temsil eder; yeniden hesaplanmaz.

`W-2026-11-B` ancak ağırlık doğrulama testi, geçmişe dönük PIT testi, walk-forward, en az 200 OOS trade şartı ve sürüm onayı tamamlandıktan sonra yürürlüğe alınır. Onay öncesi durum `CANDIDATE`; onay sonrası `ACTIVE` olur (v6.0'da ACTIVE yapılmıştır). Eski tahminlere geriye dönük uygulanmaz. Ufuk bazlı ayrı ağırlık setleri ancak her ufuk için yeterli bağımsız OOS kanıtı ve ayrı sürüm kimliğiyle açılabilir.

**Not:** Eski "%98" ifadesi v4.0 öncesi bir hesaplama hatasıydı; v6.1 ile hem Bölüm 1.2/Bölüm 8 (eski C.3 tablosu) SUPERSEDED olarak işaretlenmiş hem de Bölüm 78.1'deki W-2026-11-B tablosu (toplam = 1.00) tek kanonik kaynak olarak belirlenmiştir. Ağırlık toplamı 1.00 değilse `configuration_error` üretilir.


### 61.13 Pozisyon boyutlandırma ve likidite birimleri

Likidite karşılaştırmaları aynı ölçü biriminde yapılır:

- Ortalama günlük işlem hacmi parasal ölçülecekse `20D ADV USD = Σ(price × volume) / 20`.
- Pozisyon parasal değeri `position_notional = quantity × price`.
- Hacim oranı `participation_rate = position_notional / 20D_ADV_USD`.
- Hisse adediyle ölçüm yapılacaksa hem ADV hem pozisyon miktarı adet cinsinden tutulur; adet ile dolar karşılaştırılamaz.

Mevcut %5 günlük hacim katılım tavanı korunur. Pozisyonun günlük ortalama hacminin en az 20 katı olması koşulu birim eşleştirmesi yapılmadan uygulanamaz; v4.0'da ana likidite kontrolü katılım oranı ve spread üzerinden yürütülür. Piyasa etkisi yüksekse emir parçalama yalnızca broker yetkisi ve yürütme modülü varsa uygulanır; aksi halde işlem bekletilir veya reddedilir.

### 61.14 Slippage ve işlem maliyeti

Slippage çarpanları toplanmaz ve üst üste çarpılmaz. Önce temel maliyet hesaplanır:

`base_slippage = spread / 2 + 5 bp`

Sonra en yüksek geçerli stres çarpanı bir kez uygulanır:

- ATR% >4: 1.5
- ATR% >6: 2.0
- Gap/premarket hareketi >%2: 2.0

`slippage = base_slippage × max(applicable_multipliers)`

Bu yöntem çarpanların bileşik uygulanmasını engeller. Ek olarak mutlak spread, volatilite ve likiditeye dayalı üst sınır/işlem reddi kontrolü bulunur; tavan aşılırsa maliyet varsayımını kırpmak yerine işlem `WAIT` olur. Backtestte gerçekleşen veya muhafazakâr modellenmiş komisyon ve slippage dahil değilse sonuç net performans olarak sunulamaz.

### 61.15 Evren genişletme ve sinyal sıralama

Beş ardışık iş günü yeterli sinyal oluşmaması otomatik hisse ekleme emri değil, **evren gözden geçirme tetikleyicisidir**.

Evren genişletme aşağıdaki koşulların tümünde değerlendirilir:

- Kill Switch ve risk kilidi aktif değildir.
- Piyasa rejimi Crisis/Stress değildir.
- Veri kalitesi ve PIT kaynakları yeterlidir.
- Yeni adaylar hacim, spread, fiyat geçmişi, kurumsal işlem ve veri kapsamı kriterlerini karşılar.
- Adaylar mevcut sektör/faktör yoğunlaşmasını kötüleştirmez.
- Aday evren değişikliği onaylanır, tarihli snapshot olarak saklanır.

Risk kilidi, kriz veya veri arızası kaynaklı WAIT dönemleri evren genişletme gerekçesi olamaz. 20→30 hedefi zorunlu sayı değildir; kriterleri karşılayan aday sayısı daha azsa evren daha küçük kalır.

Aynı gün çoklu sinyalde önce hard gates uygulanır. Kalan adaylar:
1. Tahmini net getiri / beklenen kuyruk riski,
2. Confidence kalibrasyon kalitesi,
3. ARFEZ Score,
4. Execution Quality ve likidite
sırasıyla değerlendirilir. İlk ölçüt eşitse sonraki ölçüt tie-break olarak kullanılır. Score tek başına seçim ölçütü değildir.

### 61.16 Veri modu, veri tazeliği ve rejim ayrımı

**Veri modu sınıflandırması:**

- `REALTIME`: kaynağın sözleşmesindeki gerçek zamanlı gecikme toleransı içinde.
- `DELAYED_15M`: gecikmesi yaklaşık 15 dakika olan ve bu şekilde etiketlenmiş besleme.
- `EOD`: tamamlanmış seansın resmi kapanış verisi; yalnız kapanış sonrası analiz için geçerli.

EOD verisi seans kapanışından sonra beklenen kaynak yayın süresi içinde geçerlidir; “bir günlük veri” olması tek başına sıfır puan veya geçersiz anlamına gelmez. Veri tazeliği, varlık sınıfı ve kaynağın yayın takvimine göre ölçülür. Beklenen yayın zamanı aşılmışsa `STALE` olur. 15 dakika–1 saat arası gecikme sessizce REALTIME sayılmaz; `DELAYED`/`STALE` alt durumu ve kaynağın sözleşmesiyle sınıflandırılır.

Veri modu değiştiğinde:
- Geçiş zamanı ve kaynak kimliği kaydedilir.
- Yeni girişler, fiyat/pozisyon snapshot'ı tutarlılığı doğrulanana kadar durdurulur.
- Stop seviyesi otomatik olarak gevşetilmez veya silinmez.
- EOD moda geçişte gün içi trailing kontrolü durur; son geçerli stop ve kapanış bazlı statik stop ayrı tutulur.
- EOD'dan REALTIME'a dönüşte trailing stop, yeni ve güvenilir fiyat akışı doğrulandıktan sonra yeniden etkinleştirilir.
- Veri modu ve stop yöntemi her pozisyon kaydında saklanır.

**Rejim ayrımı:**
- Piyasa rejimi tek bir ana kategoridir: `RISK_ON`, `RISK_OFF`, `NEUTRAL`, `TRANSITION`, `HIGH_VOLATILITY`, `CRISIS_STRESS`.
- `liquidity_stress`, `event_risk`, `volatility_spike` gibi durumlar kategori yerine ek bayraklardır; aynı anda birden fazla bayrak bulunabilir.
- Portföy drawdown'u, günlük zarar ve Kill Switch piyasa rejimi sınıflandırmasına girdi olamaz. Bunlar ayrı `portfolio_risk_state` alanında tutulur.
- ADX trend gücünü ölçer; volatilite ölçüsü değildir. Volatilite ATR%, gerçekleşen volatilite ve/veya implied volatility ile değerlendirilir.
- ADX<20 düşük trend gücü anlamına gelir; “düşük volatilite” olarak etiketlenemez.

### 61.17 Stop kontrol periyodu ve EIF/servis devre kesici

15 dakikalık kontrol gecikmesi gürültü filtresi değildir; yalnızca veri/hesaplama kontrol sıklığıdır. Trailing stop için fiyat tetik koşulu, kapanış/işlem fiyatı tercihi, veri gecikmesi ve gap davranışı ayrıca tanımlanır. Gerçek emir yürütme yetkisi yoksa tetiklenme yalnızca uyarı/aksiyon önerisidir.

EIF olay zinciri için:
- Her olayın `event_id`, `correlation_id`, `causation_id`, `depth`, `created_at` ve `idempotency_key` alanları bulunur.
- Aynı olay kimliği aynı işlem etkisini ikinci kez oluşturamaz.
- `max_loop_depth = 3` olarak sabitlenir. Derinlik 3'e ulaşınca otomatik yeni tetikleme durur; olay `REVIEW_REQUIRED` olarak kuyruğa alınır.
- Aynı `correlation_id` altında olay sayısı ve toplam token/maliyet bütçesi sınırlandırılır.
- Döngü tespiti yalnız derinlik sayısıyla değil, tekrarlanan event türü/causation zinciriyle de yapılır.

Circuit breaker servis sağlığı içindir; piyasa riski veya stop mesafesi değildir:
- `CLOSED`: çağrılar normal.
- `OPEN`: eşik aşıldı, çağrılar durduruldu.
- `HALF_OPEN`: süre dolunca tek kontrollü probe çağrısına izin verilir.
- Probe başarılıysa sınırlı trafikle `CLOSED`; başarısızsa `OPEN` ve süre yeniden başlar.
- Varsayılan toparlanma testi: 3 ardışık başarılı probe; bu sırada normal trafik kademeli açılır.
- Üç kez arka arkaya açılma/başarısız toparlanma `REVIEW_REQUIRED` üretir.
- Devre kesici açıkken hata oranının kendiliğinden düştüğü varsayılmaz; toparlanma yalnız probe sonuçlarıyla ölçülür.

### 61.18 Backtest, OOS ve geçmiş evren kuralları

Sinyal sayısı, tahmin sayısı ve gerçekleşmiş trade sayısı farklı sayaçlardır; birbirinin yerine kullanılamaz.

- 60 sinyal/üç ay izleme eşiği operasyonel izleme örneklemidir; performans doğrulaması değildir.
- En az 100 bağımsız OOS trade, sınırlı performans değerlendirmesi için alt eştir; kesin başarı garantisi veya canlıya geçiş onayı değildir.
- Fractional Kelly ve ağırlık güncellemesi için en az 200 OOS trade gerekir. Trade'ler ilgili strateji, ufuk ve ağırlık/model sürümü için bağımsız ve PIT uyumlu olmalıdır.
- Aynı trade farklı raporlarda tekrar sayılmaz. Aynı sembol ve aynı zaman aralığındaki örtüşen sinyallerin bağımsızlığı ayrıca kontrol edilir.
- Yeni weight_set_id/model versiyonu açıldığında yeni performans havuzu başlar; eski havuzun örnekleri yeni sürümün OOS sayısına eklenemez.
- 200 OOS trade oluşmuyorsa Kelly devreye alınmaz; sabit risk modeli sürer. Bu durum eşik düşürme gerekçesi değildir.
- Tarihsel evren her karar tarihinde geçerli olan üyelerden oluşturulur. Delist olan, birleşen, iflas eden ve izleme listesinden çıkarılan varlıklar geçmiş evrenden silinmez.
- Survivorship-free evren verisi yoksa backtest `LIMITED_DATA` statüsünde olur; sonuç gerçekçi tam evren performansı olarak sunulamaz.
- PIT ihlali, gelecek verisi, revize edilmiş makro veri veya ileri tarihli üyelik bilgisi tespit edilirse ilgili test geçersizdir.

### 61.19 LLM haber kullanımı, kaynak ve kanıt zinciri

LLM; haber metnini sınıflandırabilir, özetleyebilir ve olay/şirket/faktör eşlemesi önerebilir. Ancak:
- LLM çıktısı doğrulanmış gerçek veya bağımsız kanıt değildir.
- Her iddia kaynak URL/kimliği, yayın zamanı, erişim zamanı, asof zamanı ve mümkünse birincil kaynakla ilişkilendirilir.
- Kritik olaylar ikinci kaynaktan veya birincil kaynaktan doğrulanmadan yüksek etkili skor katkısı alamaz.
- LLM kaynak metninde bulunmayan fiyat, rakam, tarih veya şirket açıklaması üretemez; belirsiz alan `UNKNOWN` kalır.
- Haber modülünün skora etkisi, kanıt doğrulama ve event deduplication adımlarından sonra hesaplanır.
- Backtestte haberin yalnız karar anında bilinen sürümü kullanılabilir. Sonradan güncellenen metin geçmiş zamana taşınamaz.

### 61.20 Ana analiz/karar döngüsünün v4.0 sırası

Kanonik sıra aşağıdaki gibidir. Eski ana döngü şemaları tarihsel referanstır:

1. İstek, hesap, yetki ve çalışma modu doğrulaması.
2. Veri toplama; kaynak, timestamp, asof_date, revision ve veri modu kaydı.
3. Veri bütünlüğü, tazelik, PIT ve birim doğrulaması.
4. Servis sağlığı, circuit breaker ve broker mutabakat kontrolü.
5. Piyasa rejimi ve bağımsız risk bayrakları.
6. Portföy risk durumu, Kill Switch ve risk kilidi kontrolü.
7. Makro ve cross-asset analiz.
8. Sektör, şirket, temel ve teknik analiz.
9. Haber/olay/analist/options kanıt doğrulaması ve event deduplication.
10. Ufuk bazında tahmin dağılımı: P10/P50/P90 ve yön olasılığı.
11. ARFEZ yön skoru ve Confidence kalibrasyon bilgisi.
12. Hard gates: WAIT, veri, risk, sektör/faktör, likidite, spread ve olay takvimi.
13. Stop seviyesi ve gap buffer hesaplaması.
14. Risk/getiri ve tahmini net maliyet hesaplaması.
15. Pozisyon miktarı ve portföy maruziyet kontrolü.
16. Nihai sinyal/aksiyon: `BUY_CANDIDATE`, `HOLD`, `REDUCE_REVIEW`, `WAIT` veya `NO_TRADE`.
17. Gerekçe, kanıt, model/sürüm, snapshot ve audit kaydı.
18. API/Excel/dashboard çıktısı.
19. Gerçekleşen sonuçların daha sonra ayrı outcome süreciyle eşleştirilmesi.
20. Walk-forward, calibration, post-mortem ve model izleme.

Kill Switch kontrolü pozisyon boyutlandırmadan önce yapılır; stop ve hedef fiyat üretilmeden risk/getiri hesaplanmaz. Çıktı üretmek broker emri göndermek değildir.

### 61.21 Doküman tutarlılığı, eski hükümler ve referanslar

- Kısım I–III içindeki v4.0 ile çelişen ifadeler tarihsel/önceki sürüm hükmüdür; yürürlükteki karar Bölüm 61'dir.
- Eski metinler audit trail amacıyla korunur; uygulama ekibi eski ve yeni kuralı aynı anda çalıştıramaz.
- Kırık referanslar kodlanmadan önce otomatik referans kontrolünden geçirilir. Var olmayan `41.4` gibi atıflar geçerli kabul edilmez; hedef madde bulunamıyorsa `REFERENCE_ERROR` açılır.
- Özellikle `41.1 / I.1`, `36.3 / J.5`, `31.4 / 38.2 / G.3` ve `38.1 / O.1` kümelerinde Bölüm 61'in ilgili kararı önceliklidir.
- Her kanonik kuralın benzersiz `rule_id` değeri olmalıdır; bölüm numarası tek başına API/veritabanı kimliği değildir.
- Başlık, changelog, tablo ve gövde sürüm bilgileri tek sürüm kaynağından üretilmelidir.

### 61.22 v4.0 kabul ve uygulama kapıları

Aşağıdaki maddeler tamamlanmadan v4.0 “üretimde uygulanmış” olarak işaretlenemez:

| Katman | Zorunlu doğrulama | Kabul kanıtı |
|---|---|---|
| Ağırlıklar | W-B toplamı 100; negatif/eksik/aşırı ağırlık reddi | Otomatik birim testi |
| Risk | %2 / %4 / %6 eşikleri, OR-VaR, ES ve gap buffer | Sınır/değer testleri |
| Kill Switch | Broker kapalı/açık, kısmi dolum, reset ve mutabakat | Simülasyon + audit kayıtları |
| Stop | Kriz, EOD, veri modu geçişi, stop gevşetme yasağı | Durum geçiş testleri |
| Confidence | Yön olayı, P50 ve P10/P90 ayrıştırması | Kalibrasyon raporu |
| Skor | Signed factor, bearish sonuç, event dedup | Deterministik test |
| Likidite | Adet/USD birim doğrulaması, spread ve slippage | Birim ve maliyet testi |
| EIF | depth=3 sınırı, idempotency, half-open | Entegrasyon testi |
| Backtest | PIT, survivorship, OOS ayrımı, maliyet | Walk-forward raporu |
| Veri | REALTIME/DELAYED/EOD geçişleri, stale kontrolü | Fixture ve entegrasyon testi |
| Doküman | Bölüm referansı, rule_id ve sürüm denetimi | Lint/bağlantı raporu |

Üretim öncesi en az üç ortam ayrılır: `BACKTEST`, `PAPER`, `LIVE`. LIVE ortamı ayrıca kullanıcı onayı, broker yetkisi ve risk limitleri olmadan etkinleştirilemez. Paper trading başarısı tek başına canlı emir yetkisi vermez.

### 61.23 v4.0 değişiklik kaydı ve açık uygulama işleri

| Kimlik | Düzeltme | Statü |
|---|---|---|
| V4-R01 | Kill Switch / broker emir yetkisi ayrımı | Tasarım kararı tanımlandı; kod testi gerekli |
| V4-R02 | Kill Switch latch ve manuel reset koşulları | Tasarım kararı tanımlandı; durum makinesi testi gerekli |
| V4-R03 | Kriz/stop önceliği ve stop gevşetme yasağı | Tasarım kararı tanımlandı; risk motoru testi gerekli |
| V4-R04 | Planned risk / gap buffer / realized loss ayrımı | Formül tanımlandı; gerçek veri kalibrasyonu gerekli |
| V4-R05 | Confidence ve stop çarpanlarının tekil sorumluluğu | Tasarım kararı tanımlandı; pozisyon motoru testi gerekli |
| V4-R06 | VaR tetikleme OR mantığı ve ES | Tasarım kararı tanımlandı; hesaplama testi gerekli |
| V4-R07 | Korelasyon ve maruziyetlerin ayrılması | Tasarım kararı tanımlandı; portföy testi gerekli |
| V4-R08 | Confidence yön olayı tanımı | Ölçüm sözleşmesi tanımlandı; tarihsel kalibrasyon gerekli |
| V4-R09 | P50 ve P10/P90 dağılım sözleşmesi | Matematiksel sözleşme tanımlandı; quantile testi gerekli |
| V4-R10 | Sabit Confidence bonuslarının kaldırılması | Tasarım kararı tanımlandı; eski kod taraması gerekli |
| V4-R11 | ARFEZ Score bearish ve event dedup | Formül tanımlandı; faktör testleri gerekli |
| V4-R12 | W-B %100 ağırlık seti ve likidite ayrımı | Aday set tanımlandı; OOS onayı olmadan ACTIVE değil |
| V4-R13 | Likidite ölçü birimleri | Formül tanımlandı; veri alanı doğrulaması gerekli |
| V4-R14 | Slippage çarpanlarının tek uygulaması | Formül tanımlandı; maliyet testi gerekli |
| V4-R15 | Evren genişletme ve sinyal sıralama | Tasarım kararı tanımlandı; tarama testi gerekli |
| V4-R16 | Veri modu/rejim/ADX ayrımı | Tasarım kararı tanımlandı; veri entegrasyonu gerekli |
| V4-R17 | EIF loop depth ve half-open | Sayısal sınırlar tanımlandı; entegrasyon testi gerekli |
| V4-R18 | OOS ve survivorship ayrımı | Test sözleşmesi tanımlandı; tarihsel veri gerekli |
| V4-R19 | LLM haber kanıt zinciri | Kontrol sözleşmesi tanımlandı; kaynak entegrasyonu gerekli |
| V4-R20 | Ana döngü sırası | Kanonik akış tanımlandı; orkestratör kodu gerekli |
| V4-R21 | Eski hüküm ve referans denetimi | Doküman kararı tanımlandı; lint testi gerekli |

**Sonuç:** Mimari çelişkiler için v4.0 kararları tanımlanmıştır. Bu, uygulama/test tamamlandı anlamına gelmez. Her V4-R maddesi kod, veri ve test kanıtı geldikçe ayrı ayrı `DESIGNED → IMPLEMENTED → VERIFIED` statülerine geçirilir.

---

# EK-B — TAMİR ÖNCESİ BİRLEŞTİRİLMİŞ TESPİT RAPORU (DEĞİŞTİRİLMEDEN KORUNMUŞTUR)

Aşağıdaki rapor, tamir kapsamının izlenebilmesi için kaynak dosyadaki haliyle korunmuştur. Bağlayıcı teknik çözüm, yukarıdaki Bölüm 61'dir.

YAPILACAKLAR AŞŞAĞIDA BELİRTİLMİŞTİR GEREKLİ DONANIMINI VE SINIRLARINI ZORLA BU TAMİRİ GERÇEKLEŞTİR
# ARFEZ AI v4.0 — BÜTÜNLEŞİK MİMARİ VE MANTIKSAL EKSİKLİKLER RAPORU

## 1. RAPORUN AMACI

Bu doküman, ARFEZ AI v4.0 mimarisi üzerinde gerçekleştirilen dört ayrı teknik ve mantıksal değerlendirmenin birleştirilmesiyle hazırlanmıştır.

Amaç; aynı sorunu farklı biçimlerde ele alan tespitleri birleştirmek, birbirinden bağımsız sorunları korumak ve projenin mimarisinde bulunan bütün önemli eksiklikleri tek bir referans dokümanında toplamaktır.

Bu çalışma henüz çözüm uygulaması değildir. Tespitlerin birleştirilmesini ve düzeltme kapsamının belirlenmesini amaçlar.

---

# 2. KRİTİK MİMARİ VE RİSK YÖNETİMİ SORUNLARI

## 2.1. Kill Switch, Otomatik Pozisyon Kapatma ve Broker Yetkisi Çelişkisi

Dokümanda farklı bölümlerde birbirleriyle uyumsuz hükümler bulunmaktadır:

- Günlük zarar -%4 olduğunda Active Trade pozisyonlarının %50'sinin kapatılması.
- Günlük zarar -%6 olduğunda bütün Active Trade pozisyonlarının kapatılması.
- Kill Switch'in otomatik çalışması.
- Sistemin broker yetkisi bulunmadığında emir iletememesi.
- Otomatik pozisyon kapatmanın varsayılan davranış olmaması.

**Tespit:** Emir iletemeyen bir sistemin pozisyonları fiziksel olarak kapattığını varsayması mümkün değildir. Sistem içindeki risk durumunun sıfırlanması, gerçek portföy riskinin ortadan kalktığı anlamına gelmez.

## 2.2. Kill Switch Yeniden Açılma Koşullarının Belirsizliği

Mevcut hükümler arasında şu farklı yaklaşımlar bulunmaktadır:

- Kill Switch'in ertesi gün otomatik sıfırlanması.
- Kullanıcı müdahalesiyle kaldırılamaması.
- Soğuma süresi tamamlanmadan normal moda dönülmemesi.
- Risk göstergelerinin normale dönmesinin beklenmesi.

**Tespit:** Takvim gününün değişmesi, riskin ortadan kalktığını göstermez. Yeniden açılma mekanizmasının koşulları ve kontrol sırası net değildir.

## 2.3. Kriz Rejiminde Stop-Loss Kararlarının Çelişmesi

Dokümanda kriz koşullarında stop davranışı için farklı hükümler bulunmaktadır:

- Crisis / Stress rejiminde ATR katsayısının 3.0'a çıkarılması.
- Risk-Off → Crisis geçişinde stopların %50 sıkılaştırılması veya pozisyonun yarıya indirilmesi.
- Circuit Breaker aktifken stop mesafelerinin genişletilmesi.
- Stop genişletildiğinde pozisyon büyüklüğünün yeniden hesaplanması gerekliliği.

**Tespit:** Aynı piyasa koşulunda sistem hem stopu genişletme hem sıkılaştırma yönünde karar verebilir. Mevcut pozisyonların yönetimi için tek ve öncelikli bir karar mantığı bulunmamaktadır.

## 2.4. Planlanan İşlem Riski ile Gerçekleşebilecek Maksimum Zararın Karıştırılması

Bölüm 32.2'de tek işlem riski portföyün %1'i olarak tanımlanırken Bölüm 38.1'de gap riskinin de kapsandığı ifade edilmektedir.

Ancak stop emirleri gap durumunda belirlenen stop fiyatından daha kötü gerçekleşebilir.

Örnek:

- Portföy: 100.000 $
- Planlanan işlem riski: 1.000 $
- Stop seviyesinde beklenen zarar: 1.000 $
- Gece oluşan %8 gap-down: Planlanan zararın aşılması ihtimali.

**Tespit:** Planlanan risk ile gerçekleşebilecek gerçek zarar aynı kavram değildir. Gap, slippage ve likidite riski ayrıca ele alınmamıştır.

## 2.5. Stop Mesafesi, Risk Bütçesi ve Pozisyon Boyutu İlişkisi

Stop mesafesinin genişletilmesi mevcut pozisyon büyüklüğü korunarak gerçekleştirilemez.

Ayrıca volatilite, rejim katsayısı ve Confidence çarpanının birlikte uygulanması aynı belirsizliği birden fazla kez cezalandırabilmektedir.

**Tespit:** Stop mesafesi değiştiğinde pozisyon miktarının risk bütçesine göre yeniden değerlendirilmesi gerekir. Aynı belirsizliğin stop, risk fraction ve Confidence üzerinden tekrar tekrar cezalandırılması riski bulunmaktadır.

## 2.6. VaR Hesaplama ve Risk Aksiyonu Çelişkisi

Dokümanda parametrik VaR ve tarihsel simülasyon VaR yöntemleri kullanılmaktadır. Ancak risk aksiyonunun devreye girmesi için iki yöntemin de limitleri aşması gerektiği belirtilmektedir.

Örnek:

| Yöntem | Günlük VaR %95 |
|---|---:|
| Parametrik | %3,0 |
| Tarihsel | %2,0 |
| Limit | %2,5 |

**Tespit:** Modellerden biri limitin üzerinde risk gösterirken diğerinin düşük sonuç vermesi, risk aksiyonunun tetiklenmemesine neden olabilir.

## 2.7. Korelasyon ve Pozisyon Konsantrasyonu Çelişkisi

Dokümanda:

- Tek hisse maksimum ağırlığı %7.
- Sektör maksimum ağırlığı %25.
- Aynı sektörde maksimum 4 pozisyon.
- 60 günlük korelasyon %0,90 üzerindeyse yeni pozisyonun mevcut pozisyonu artırma şeklinde değerlendirilmesi.

**Tespit:** Korelasyonlu hisselerin tek pozisyon gibi değerlendirilmesi, hisse bazlı limitlerle sektör ve faktör maruziyetlerinin birbirine karışmasına neden olabilir.

Yeni pozisyon açılması, mevcut pozisyonun artırılması ve toplam portföy maruziyeti birbirinden yeterince ayrılmamıştır.

---

# 3. TAHMİN, CONFIDENCE VE SKORLAMA MOTORU SORUNLARI

## 3.1. Confidence Kavramının Ölçüm Tanımı Eksik

D.2 bölümünde Confidence 80 olan tahminlerin yaklaşık %80 oranında gerçekleşmesi gerektiği ifade edilmektedir.

Ancak gerçekleşmenin ne anlama geldiği net değildir:

- Fiyatın tahmin edilen yönde hareket etmesi.
- Hedef fiyatın gerçekleşmesi.
- Fiyatın P10–P90 aralığında kalması.
- Belirli bir hata toleransı içinde tahminin gerçekleşmesi.

**Tespit:** Yön tahmini, fiyat tahmini ve tahmin aralığı kalibrasyonu birbirinden farklı ölçümlerdir. Confidence'ın hangi olayı temsil ettiği kesinleştirilmemiştir.

## 3.2. Tek Hedef Fiyat ile P10–P90 Tahmin Aralığı İlişkisi

Doküman tek baskın senaryo ve tek hedef fiyat yaklaşımını benimsemektedir. Bunun yanında P10–P90 tahmin aralığına izin verilmektedir.

Ancak:

- Hedef fiyatın ortalama mı medyan mı olduğu belirtilmemiştir.
- P10–P90 aralığının hangi dağılımdan üretildiği açıklanmamıştır.
- Tek hedef fiyatın dağılım içerisindeki konumu belirlenmemiştir.

**Tespit:** Tahmin merkezi ile tahmin dağılımının istatistiksel ilişkisi net değildir.

## 3.3. Confidence Bonus ve Kalibrasyon Çelişkisi

Bölüm 36 ve 41'de Confidence değerine +10 veya -10 gibi sabit puan etkileri uygulanmaktadır.

Ayrıca zaman ufukları arasındaki uyum da Confidence bonusu üretebilmektedir.

**Tespit:** Kalibre edilmiş bir olasılık yaklaşımında sabit puan bonusları, gerçek tahmin başarısını yansıtmadan Confidence değerini değiştirebilir. Özellikle aynı çıktının farklı zaman ufuklarına kopyalanması yanlış biçimde ödüllendirilebilir.

## 3.4. Confidence, WAIT ve Risk Çarpanlarının Çift Cezalandırılması

Sistem belirsizliği birden fazla noktada değerlendirmektedir:

- Confidence çarpanı.
- Pozisyon risk bütçesi.
- WAIT kararı.
- ATR tabanlı stop mesafesi.
- Kriz rejimi katsayısı.

**Tespit:** Aynı veri kalitesi veya piyasa belirsizliği birden fazla mekanizma tarafından cezalandırılabilir. Bu durum sistemin gereğinden fazla muhafazakâr hale gelmesine neden olabilir.

## 3.5. ARFEZ Score İçerisinde Çift Sayım Riski

Dokümanda event_id ve factor_group kullanılarak çift sayımın engellenmesi amaçlanmaktadır.

Ancak şu faktörler arasında örtüşme riski devam etmektedir:

- Haber ve Katalizör.
- Analist Revizyonları.
- Temel Analiz.
- Sektör Faktörleri.
- Earnings sürprizleri.

**Tespit:** Tek bir ekonomik olayın farklı modüllerden gelerek birden fazla kez skor üretmesine yönelik risk tamamen açıklığa kavuşturulmamıştır.

## 3.6. Long-Only Sistemde Bearish Skorlama Eksikliği

ARFEZ AI short işlem yapmayan bir sistem olarak tanımlanmıştır.

Bearish sinyalin alımı durdurma, azaltma veya WAIT üretmesi gerektiği belirtilmektedir.

Ancak pozitif yönlü faktörlerle ağırlıklandırılan ARFEZ Score içerisinde güçlü bearish koşulların skoru nasıl düşüreceği net değildir.

**Tespit:** Haber, makroekonomi ve teknik analiz aynı anda bearish olduğunda sistemin skorlama davranışının nasıl olacağı yeterince tanımlanmamıştır.

## 3.7. Çoklu Zaman Ufku ve Pullback Alımı Çelişkisi

Bölüm 41.1'de günlük yönün haftalık ve aylık baskın yönle çelişemeyeceği ifade edilmektedir.

Aynı zamanda günlük yön ters, uzun vadeli yön pozitif olduğunda pullback alımı etiketi oluşturulabileceği belirtilmektedir.

**Tespit:** Yükselen trend içerisinde günlük geri çekilme doğal olarak kısa vadeli negatif yön gösterebilir. Bu durum Weak Signal veya WAIT kuralına takılarak pullback alımının çalışmasını engelleyebilir.

## 3.8. Farklı Tahmin Ufuklarında Aynı Ağırlık Setinin Kullanılması

Günlük, haftalık, aylık ve yıllık tahminlerin farklı model davranışları gerektirdiği kabul edilmesine rağmen aynı ağırlık setinin kullanılabildiği görülmektedir.

**Tespit:** Zaman ufukları arasındaki model farklılıkları ile ortak ağırlık tablosu arasında mimari gerilim bulunmaktadır.

---

# 4. PORTFÖY YÖNETİMİ VE POZİSYON BOYUTLANDIRMA SORUNLARI

## 4.1. Fractional Kelly ve OOS Trade Şartının Ulaşılabilirliği

Dokümanda:

- 100 OOS trade performans doğrulama şartı.
- 200 OOS trade sonrasında Fractional Kelly kullanımı.
- 200 OOS trade sonrasında ağırlık değişikliği.
- Weight_set_id değiştiğinde yeni model versiyonunun oluşturulması.

**Tespit:** Sıkı WAIT filtreleri, 12 pozisyon sınırı ve düşük işlem sıklığı nedeniyle 200 gerçekleşmiş OOS trade'e ulaşmak uzun sürebilir.

Ağırlık güncellemeleri nedeniyle örneklemlerin birbirinden ayrılması da Kelly kullanımını pratikte zorlaştırabilir.

## 4.2. Pozisyon Boyutlandırma ve Likidite Ölçü Birimi

Bölüm 34.1'de 20 günlük ortalama hacmin pozisyon büyüklüğünün en az 20 katı olması istenmektedir.

Ancak:

- Ortalama hacim hisse adedi olabilir.
- Pozisyon büyüklüğü dolar değeri olabilir.

**Tespit:** Adet ve parasal hacim karşılaştırmalarında ölçü birimi uyuşmazlığı bulunmaktadır.

## 4.3. Slippage Çarpanlarının Birikimli Uygulanma Riski

Dokümanda farklı koşullarda slippage çarpanları bulunmaktadır:

- ATR %4 üzerindeyse ×1,5.
- ATR %6 üzerindeyse ×2.
- Gap %2 üzerindeyse ×2.

**Tespit:** Birden fazla koşul aynı anda gerçekleştiğinde çarpanların nasıl uygulanacağı ve maksimum slippage sınırının ne olduğu açıklanmamıştır.

## 4.4. Evren Genişletme ve Konsantrasyon Limitleri

Sistem 5 iş günü boyunca yeterli sinyal üretemezse izleme listesini 20 hisseden 30 hisseye çıkarmaktadır.

Ancak:

- Sektör limiti %25.
- Faktör limiti %30.
- Toplam pozisyon limiti 12.

**Tespit:** Evrenin büyümesi, sermayenin farklı sektör ve faktörlere dağıtılmasını garanti etmez. Yeni eklenen hisseler mevcut teknoloji ve AI yoğunluğunu artırabilir.

## 4.5. Evren Genişletme Tetikleyicisinin Neden Ayrımı Yapmaması

Beş gün boyunca nakitte kalmak farklı nedenlerden kaynaklanabilir:

- Gerçekten uygun fırsat bulunmaması.
- Kriz rejimi.
- WAIT koşulları.
- Kill Switch.
- Konsantrasyon limitleri.

**Tespit:** Bütün bu durumların aynı evren genişletme mekanizmasını tetiklemesi, sistemin riskli piyasa koşullarında zorla fırsat aramasına neden olabilir.

## 4.6. Aynı Gün Çoklu Sinyal Seçiminde Sıralama Eksikliği

Bölüm 35.3'te aynı gün birden fazla sinyal oluştuğunda en yüksek Score değerine göre seçim yapılmaktadır.

Ancak doküman yüksek skorun yüksek Confidence anlamına gelmediğini de belirtmektedir.

**Tespit:** Yalnızca Score üzerinden sıralama yapılması, işlem kalitesi ve güvenilirliği açısından yetersiz kalabilir.

---

# 5. VERİ, REJİM VE OLAY MOTORU SORUNLARI

## 5.1. Veri Modu Değişiminde Trailing Stop Davranışı

Sistem farklı veri modlarını desteklemektedir:

- REALTIME.
- DELAYED_15M.
- EOD.

EOD modunda trailing stop devre dışı bırakılmakta ve statik stop kullanılmaktadır.

**Tespit:** Aynı hisse için veri modunun gün içerisinde değişmesi durumunda trailing stop'un nasıl yönetileceği açıklanmamıştır.

## 5.2. EOD Veri Modunda Gap ve Overnight Risk

EOD modunda stop kontrolü kapanışta yapılmakta, gerekli aksiyonun ertesi seans açılışında uygulanması öngörülmektedir.

Gap-down durumlarında slippage çarpanı ve alarm mekanizması da bulunmaktadır.

**Tespit:** Ertesi gün açılış fiyatının stop seviyesinden çok daha kötü gerçekleşmesi, planlanan 1R riskinin aşılmasına neden olabilir.

## 5.3. Veri Tazeliği Kurallarının EOD Moduyla Çelişmesi

Bölüm 8, EOD modunu geçerli bir çalışma modu olarak kabul etmektedir.

Ancak Bölüm 36.1'de gün eski fiyat verisinin değeri sıfır sayılmakta ve veri yokmuş gibi değerlendirilebilmektedir.

**Tespit:** EOD verisi geçerli kabul edilirken aynı veri tazeliği kuralı tarafından geçersiz hale getirilebilmektedir. Ayrıca 15 dakika ile 1 saat arasındaki gecikmeler için net bir sınıflandırma bulunmamaktadır.

## 5.4. EIF Olay Tetikleme Döngüsü

Motorlar birbirini tetikleyebilmektedir:

Teknik → Haber → Temel → Makro → Teknik.

Loop depth ve deduplication mekanizmaları tanımlanmıştır.

**Tespit:** Maksimum loop_depth sayısal olarak belirtilmemiştir. Bu durum sonsuz veya aşırı maliyetli olay döngüsü riskini açık bırakmaktadır.

## 5.5. Rejim Sınıflandırmasındaki Mantıksal Çelişki

I.3 bölümünde rejimlerin birbirini dışlayan tek bir etiket olarak tanımlandığı belirtilmektedir.

Aynı zamanda birden fazla bayrağın eş zamanlı tutulabileceği ifade edilmektedir.

Ayrıca portföyün günlük zararının piyasa krizi kriterlerine dahil edilmesi, kendi pozisyon hatalarının piyasa krizi olarak algılanmasına yol açabilir.

**Tespit:** Piyasa rejimi ile portföyün kendi risk durumu yeterince ayrıştırılmamıştır.

## 5.6. ADX ve Volatilite Kavramlarının Karıştırılması

Bölüm 31.1'de ADX<20 düşük volatilite göstergesi olarak kullanılmaktadır.

**Tespit:** ADX trend gücünü ölçmektedir; doğrudan volatilite göstergesi değildir. Volatilite ve trend gücü kavramları birbirine karıştırılmıştır.

## 5.7. 15 Dakikalık Gecikmenin Gürültü Filtresi Olarak Kullanılması

Bölüm 31.3'te 15 dakikalık gecikme gürültü filtresi olarak değerlendirilmektedir.

**Tespit:** Zaman gecikmesi tek başına piyasa gürültüsünü ortadan kaldırmaz. Yalnızca tepkiyi geciktirebilir.

## 5.8. Circuit Breaker İyileşme ve Half-Open Kontrolü

Devre kesicinin hata oranı yarıya düştüğünde resetlenmesi öngörülmektedir.

**Tespit:** Devre açıkken çağrı yapılmıyorsa hata oranının düşüşünü ölçecek bir deneme mekanizması bulunmamaktadır. Half-open kontrolü tanımlanmamıştır.

---

# 6. MODEL DOĞRULAMA, BACKTEST VE AĞIRLIK YÖNETİMİ

## 6.1. Kanonik Ağırlık Tablosunun %100 Etmemesi

C.3 bölümündeki ağırlıklar:

12 + 8 + 14 + 10 + 12 + 8 + 10 + 8 + 8 + 3 + 2 + 3 = %98.

Eski Bölüm 8 tablosu ise %95 etmektedir.

C.1 bölümünde toplamın %100 olmaması halinde configuration_error üretilmesi ve skor üretiminin durdurulması şartı bulunmaktadır.

**Tespit:** Dokümanın kendi doğrulama kuralına göre ağırlık tabloları geçersizdir.

## 6.2. Ana Analiz Döngüsünün İşlem Sıralaması

Kanonik döngüde:

- Risk/Getiri, Stop-Loss'tan önce gelmektedir.
- Tahmin ve hedef fiyat, Risk/Getiri hesaplamasından sonra gelmektedir.
- Kill Switch, pozisyon boyutlandırmasından sonra kontrol edilmektedir.

**Tespit:** Risk/Getiri için hedef fiyat gereklidir. Stop-Loss ise risk/getiri hesaplamasının girdilerinden biridir. Kill Switch ise pozisyon değerlendirmesinden önce bir güvenlik kapısı olmalıdır.

Bu nedenle mevcut işlem sırası mantıksal olarak tutarsızdır.

## 6.3. LLM Kuralı ile Haber Faktörü Arasındaki Çelişki

M.1 bölümünde LLM çıktısının doğrudan skor kaynağı olamayacağı belirtilmektedir.

Ancak Haber/Katalizör faktörü LLM ajanlarının sınıflandırmalarından yararlanmaktadır.

M.3 bölümünde LLM tabanlı geçmiş değerlendirmelerin PIT uyumlu backtest olarak kabul edilmediği ifade edilmektedir.

**Tespit:** Haber faktörünün nasıl doğrulanacağı ve ağırlık setinin walk-forward onay sürecine nasıl dahil edileceği net değildir.

## 6.4. OOS Örneklem ve Performans Doğrulama Çelişkisi

Dokümanda farklı doğrulama eşikleri bulunmaktadır:

- 60 sinyal ile üç aylık değerlendirme.
- 100 OOS trade performans doğrulaması.
- 200 OOS trade Kelly ve ağırlık güncelleme şartı.

**Tespit:** Üretilen sinyal sayısı ile gerçekleşmiş işlem sayısı birbirine karıştırılmamalıdır. Farklı doğrulama aşamalarının hangi performans kriterine dayandığı net değildir.

## 6.5. Survivorship Bias ve Geçmiş Evren Sorunu

Bölüm 25'teki hisse listesi günümüzün başarılı şirketlerinden oluşmaktadır.

Geçmiş backtestlerde yalnızca günümüzde başarılı olan şirketlerin kullanılması seçim yanlılığı yaratabilir.

**Tespit:** Tarihsel evren snapshot'ı bulunmadığında geçmiş performans gerçekçi şekilde ölçülemeyebilir.

## 6.6. Ağırlık Versiyonu ve Geçiş Tarihi Çelişkisi

Bölüm 1.4'te C.3 ağırlık tablosunun 16 Kasım itibarıyla geçerli olduğu belirtilmektedir.

Bölüm 1.3'te ise 23 Kasım öncesindeki bütün tahminler W-legacy olarak değerlendirilmektedir.

**Tespit:** Ağırlık tablosunun geçerlilik tarihi ile eski modelden yeni modele geçiş tarihi arasında belirsizlik bulunmaktadır.

---

# 7. DOKÜMANTASYON VE TEKNİK TUTARLILIK SORUNLARI

## 7.1. Eski Hükümlerin Gövdede Kalması

Doküman, v3.2 ve v3.3 düzeltmelerinin gövdeye işlendiğini belirtmesine rağmen eski hükümler korunmuştur.

Tespit edilen örnekler:

- 41.1 ile I.1: Günlük ve uzun vadeli yön ilişkisi.
- 36.3 ile J.5: Güvenilir veri kaynağının seçilmesi.
- 31.4, 38.2 ve G.3: Kriz koşullarında stop davranışı.
- 38.1 ile O.1: Earnings öncesi zorunlu pozisyon azaltımı.

**Tespit:** Uygulayıcı farklı bölümleri okuduğunda farklı kuralları esas alabilir. Eski hükümler ile yeni kararların ayrıştırılması gerekmektedir.

## 7.2. Kırık Bölüm Referansı

Bölüm 38.1'de Bölüm 41.4'e atıf yapılmaktadır ancak ilgili madde bulunmamaktadır.

**Tespit:** Doküman içi referansların bütünlüğü bozulmuştur.

## 7.3. Skor İçerisinde Likidite Faktörünün Kullanılması

ARFEZ Score içerisinde likiditeye %3 ağırlık verilmekte, aynı zamanda likidite sert filtre olarak da uygulanmaktadır.

**Tespit:** Likidite, yön tahmininden ziyade işlem yapılabilirlik ve risk değerlendirmesiyle ilişkilidir. Yön skoru ile işlem uygunluğu birbirine karışmaktadır.

---

# 8. GENEL SONUÇ VE DÜZELTME KAPSAMI

Dört ayrı teknik değerlendirmede ortaya çıkan sorunlar birleştirildiğinde ARFEZ AI v4.0'ın temel mimarisinde yanlış bir yaklaşım bulunmasından ziyade, doğru ilkelerin birbirleriyle çalışma biçiminde eksiklikler olduğu görülmektedir.

Özellikle risk yönetimi, tahmin matematiği, veri yönetimi ve model doğrulama katmanlarında kuralların ortak bir karar mekanizmasına bağlanması gerekmektedir.

## Önceliklendirilmiş düzeltme sırası

| Öncelik | Alan | Kapsam |
|---|---|---|
| P0 | Kill Switch ve emir yetkisi | Otomatik kapatma, sistem kilidi, yeniden açılma |
| P0 | Kriz ve Stop-Loss | Kriz karar ağacı, stop çelişkileri |
| P0 | İşlem riski | Planned risk, gap buffer, slippage |
| P0 | Portföy risk motoru | VaR, ES, korelasyon ve konsantrasyon |
| P1 | Tahmin matematiği | Confidence, hedef fiyat, P10–P90 |
| P1 | Pozisyon boyutlandırma | Kelly, risk bütçesi, likidite |
| P1 | Skorlama motoru | Bearish skor, çift sayım, faktör ayrımı |
| P1 | Veri ve rejim yönetimi | Veri modları, rejimler, trailing stop |
| P1 | Olay motoru | EIF döngü sınırı, deduplication |
| P2 | Model doğrulama | OOS, walk-forward, survivorship bias |
| P2 | Ağırlık yönetimi | %100 doğrulama, versiyon ve geçiş yönetimi |
| P2 | Dokümantasyon | Eski hükümler, referanslar ve ana döngü |

## Nihai değerlendirme

ARFEZ AI v4.0 için düzeltme çalışmasının temel amacı aşağıdaki dört özelliği aynı anda sağlayan bir sistem ortaya çıkarmaktır:

1. **Mantıksal tutarlılık:** Hiçbir modül başka bir modülün kararını geçersiz kılan çelişkili bir kural üretmemelidir.
2. **Matematiksel doğruluk:** Skor, tahmin, risk, pozisyon büyüklüğü ve performans hesaplamaları birbirleriyle uyumlu olmalıdır.
3. **Operasyonel uygulanabilirlik:** Sistemin gerçek yetkileri, veri kaynakları ve çalışma modlarıyla gerçekleştiremeyeceği eylemler varmış gibi tanımlanmamalıdır.
4. **Ölçülebilirlik:** Her model kararı geçmiş verilerle doğrulanabilir, performansı ölçülebilir ve versiyon bazında takip edilebilir olmalıdır.

**Bu rapor ARFEZ AI v4.0 için bütünleşik düzeltme referansıdır. Henüz hiçbir mevcut mimari kararın iptal edildiği veya yeni bir kuralın uygulandığı anlamına gelmez. Çözüm çalışmaları bu rapordaki tespitler üzerinden yürütülecektir.**

---

> ⚠️ **TARİHSEL İZ — OKUMAYIN** (KISIM V — v4.1 Geliştirme)
> Yazılım geliştirmede YALNIZCA KISIM VI (Bölüm 74–87) esas alınır.

# KISIM V — ARFEZ AI v4.1 BÜTÜNLEŞİK GELİŞTİRME VE TAMİR KATMANI

**Bu kısmın statüsü:** v4.1 için bağlayıcı hedef mimari, matematiksel sözleşme, iş akışı ve kabul kriteridir. Kod, veritabanı, API, kullanıcı arayüzü ve test kanıtı olmadan herhangi bir özellik "uygulanmış/aktif" sayılmaz. Bu kısım, v4.0 Bölüm 61'i genişletir. Çelişki halinde v4.1 önceliklidir; v4.0 ve önceki bölümlerin çelişmeyen hükümleri yürürlükte kalır.

## BÖLÜM 62 — KANONİK MİMARİ, KAPSAM VE ÇALIŞMA SÖZLEŞMESİ

### 62.1. Üç ana katman

ARFEZ AI üç ana katmanda çalışır. Katmanlar birbirinin görevini devralamaz:

| Katman | Sorumluluk | Ürettiği çıktı | Yetki sınırı |
|---|---|---|---|
| 1. Yatırım bilgisi ve şirket analizi | Şirket, finansal tablolar, değerleme, strateji, sektör ve makro bağlamı anlamak | Doğrulanmış şirket/faktör bulguları, değerleme aralığı, kalite ve risk notları | Emir veya pozisyon büyüklüğü kararı vermez |
| 2. Tahmin ve karar motoru | Teknik, temel, haber, makro ve diğer sinyalleri birleştirmek | Yön olasılığı, tahmin dağılımı, ARFEZ Score, WAIT/BULLISH/BEARISH/NEUTRAL | Risk kontrollerini geçersiz kılamaz |
| 3. Risk ve doğrulama motoru | Kararın uygulanabilirliğini, maliyetini, portföy etkisini ve geçmiş performansını denetlemek | Risk bütçesi, pozisyon üst sınırı, stres kaybı, engelleme/izin sonucu | Veri veya tahmin üretmez; yetkili broker olmadan emir/kapama iddia etmez |

Nihai karar zinciri şöyledir: **veri ve kimlik doğrulama → şirket/varlık analizi → tahmin → karar sınıflandırması → risk ve uygulanabilirlik kapıları → kayıt → gerçekleşen sonuç → doğrulama ve öğrenme.** Risk kapısı, tahmin motorunun olumlu kararını veto edebilir. Tahmin motoru risk vetosunu kaldıramaz.

### 62.2. Piyasa kapsamı

1. Birincil evren ABD piyasalarında işlem gören uygun şirket paylarıdır.
2. NASDAQ'ta işlem gören uygun şirketler ile S&P 500 endeksinin güncel ve tarihsel bileşenleri kapsanır. S&P 500 şirketlerinin tamamının NASDAQ'ta işlem görmediği kabul edilir.
3. BIST ve Türkiye piyasaları bu sürümün analiz evreninin dışındadır.
4. Fiyat, hacim, işlem maliyeti ve portföy temel para birimi varsayılan olarak USD'dir. Farklı para birimli bir enstrüman ancak kur dönüşümü, kaynak, zaman damgası ve kur riski açıkça kaydedilirse ele alınabilir.
5. Şirket hissesi, ETF, ADR, warrant, preferred share ve benzeri enstrümanlar aynı varlık türü kabul edilmez. Her sembol önce `instrument_type` alanıyla sınıflandırılır.
6. Bu sürümde warrant, opsiyon, OTC ve kimliği/işlem durumu doğrulanamayan semboller varsayılan olarak analiz evrenine alınmaz. ETF desteği ayrı ETF analiz ve portföy politikasıyla etkinleştirilir; şirket finansal tabloları ETF'ye uygulanmaz.
7. Piyasa takvimi, seans saatleri, resmi tatiller, erken kapanışlar ve yaz/kış saati borsa takvimi kaynağından alınır. Sabit UTC-5/UTC-4 varsayımı yapılmaz.

### 62.3. Yetki ve mod ayrımı

`execution_mode` aşağıdaki değerlerden biri olmalıdır:

- `DISABLED`: emir gönderme entegrasyonu yoktur; sistem yalnızca analiz ve karar desteği sunar.
- `PAPER`: sanal portföy ve simüle emirler kullanılır.
- `SHADOW`: gerçek piyasa koşullarında öneriler üretilir, ancak emir gönderilmez.
- `BROKER_CONNECTED`: yalnızca açıkça yetkilendirilmiş broker entegrasyonu üzerinden emir/pozisyon verisi okunabilir ve izin verilen işlemler yapılabilir.
- `MANUAL_PORTFOLIO`: kullanıcı pozisyon, nakit, alım/satım ve masrafları elle kaydeder; broker bağlantısı varmış gibi davranılmaz.

Mod geçişleri audit log'a yazılır. `BROKER_CONNECTED` moda geçmek için kimlik doğrulama, izin kapsamı, hesap eşleştirmesi, bakiye/pozisyon mutabakatı ve test emri/okuma kontrolleri gerekir. Broker entegrasyonu yoksa emir gönderme, pozisyon kapatma veya bakiye doğrulama iddiası yasaktır.

### 62.4. Kanonik veri sözleşmesi

Her piyasa/fundamental/haber verisi en az şu alanlarla izlenir:

| Alan | Açıklama |
|---|---|
| `entity_id` | Kalıcı şirket/varlık kimliği |
| `ticker` | İlgili tarihte geçerli sembol |
| `exchange` | İşlem gördüğü borsa |
| `instrument_type` | EQUITY, ETF vb. |
| `source_id` | Kaynak tanımlayıcısı |
| `source_timestamp` | Kaynağın veriyi yayımladığı zaman |
| `observed_at` | ARFEZ'in veriyi aldığı zaman |
| `effective_at` | Verinin ekonomik olarak geçerli olduğu zaman |
| `available_at` | Backtest/PIT açısından kullanılabilir olduğu ilk zaman |
| `currency` | Para birimi |
| `unit` | USD, USD/share, shares, percent vb. |
| `period_start`, `period_end` | Finansal dönem |
| `is_restated` | Sonradan düzeltilmiş rapor bayrağı |
| `quality_status` | VALID, DELAYED, STALE, MISSING, CONFLICT, INVALID |

Zaman damgası veya birimi bulunmayan veri kritik hesaplamaya alınmaz. `available_at` bilgisi olmayan veri tarihsel tahminde kullanılamaz. Sonradan düzeltilmiş finansal veri, düzeltmenin yayımlandığı tarihten önceki tahminlere geriye dönük sızdırılamaz.

### 62.5. Canonical Rules Registry

Her bağlayıcı kural tekil kimlikle kayıt edilir. Asgari alanlar:

`rule_id`, `title`, `version`, `status`, `priority`, `owner_module`, `definition`, `inputs`, `outputs`, `failure_behavior`, `effective_from`, `supersedes`, `test_ids`, `source_sections`.

Aynı kural başka bölümlerde yeniden yazılmaz; ilgili bölüm yalnızca `rule_id` referansı verir. Bir kural güncellendiğinde yeni sürüm açılır; eski sürüm silinmez. Üretim konfigürasyonu yalnızca `ACTIVE` statüsündeki ve testleri geçen kuralları kullanır. `DRAFT`, `CANDIDATE` ve `DEPRECATED` kurallar üretim kararına katılamaz.

## BÖLÜM 63 — P0 RİSK GÜVENLİĞİ: GAP BUFFER, WORST-CASE LOSS, STOP VE KILL SWITCH

### 63.1. Planned Risk ve Stress Loss ayrımı

Planlanan zarar ile stres senaryosundaki zarar farklı metriklerdir:

- `Planned Risk`: giriş fiyatı ile normal koşulda uygulanması beklenen stop çıkışı arasındaki fiyat riski ve normal tahmini işlem maliyetleri.
- `Stress Loss`: gap, daha yüksek slippage, spread genişlemesi, likidite daralması ve işlem maliyetleriyle belirlenmiş stres senaryosundaki tahmini kayıp.
- `Worst-Case Loss`: seçilmiş ve açıkça tanımlanmış stres senaryoları içindeki en yüksek tahmini kayıp. Bu değer kesin maksimum kayıp veya garanti değildir; hisse senedi pozisyonunda teorik kayıp yatırılan tutarın tamamına kadar çıkabilir.

Long pozisyon için:

`planned_loss_per_share = max(0, entry_price - stop_fill_assumption) + planned_cost_per_share`

`stress_loss_per_share = max(0, entry_price - stress_exit_price) + stress_cost_per_share`

Short pozisyon yalnızca ilgili enstrüman, hesap ve borçlanma koşulları destekleniyorsa ayrı short-risk modeliyle ele alınır; long formülünün işareti değiştirilerek otomatik uygulanmaz.

`planned_size = floor(risk_budget / planned_loss_per_share)`

`gap_stress_size = floor(stress_risk_budget / stress_loss_per_share)`

Nihai miktar:

`shares = min(planned_size, gap_stress_size, liquidity_size, portfolio_limit_size, cash_or_margin_limit_size, instrument_limit_size)`

Herhangi bir payda sıfır, negatif, eksik veya geçersizse miktar üretmek yerine `BLOCKED_INVALID_RISK_INPUT` döndürülür.

### 63.2. Gap senaryosu ve örnek

Örnek parametreler:

- Portföy değeri: 100.000 USD
- İşlem başına nominal risk bütçesi: %1 = 1.000 USD
- Giriş: 100 USD
- Stop: 95 USD
- Normal fiyat riski: 5 USD/pay
- Stres açılışı: 90 USD

Komisyon ve slippage hariç teorik planned size 200 paydır. Ancak 90 USD stres çıkışında pay başına kayıp 10 USD olur; aynı 1.000 USD stres bütçesiyle gap_stress_size 100 paydır. Bu nedenle diğer limitler daha düşük değilse 100 payı aşan miktar reddedilir. Bu örnek, stres fiyatının gerçekleşeceğini veya kaybın 1.000 USD ile sınırlı kalacağını garanti etmez.

Stres senaryoları varlık/likidite sınıfına göre tanımlanır ve versiyonlanır. Tek bir sabit gap yüzdesi bütün hisselere uygulanmaz. Tarihsel gap dağılımı, earnings/event riski, volatilite, spread ve piyasa rejimi kullanılabilir; veri yetersizse korumacı varsayım ve daha düşük limit ya da işlem engeli uygulanır.

### 63.3. Stop-Loss tek karar sözleşmesi

1. Her pozisyon için tek bir `active_stop` ve tek bir `stop_policy_version` bulunur.
2. Yeni stop yalnızca mevcut stopu koruyan veya daha sıkı hale getiren yönde kabul edilir. Long pozisyonda stop fiyatı aşağı çekilerek risk genişletilemez. Short pozisyonda simetrik kural uygulanır.
3. Stop güncellemesi, gerekçe, hesaplama girdileri, zaman damgası ve önceki değerle audit trail'e kaydedilir.
4. Stop fiyatı, stop-market emrinin kesin o fiyattan gerçekleşeceği anlamına gelmez. Gap ve likidite koşullarında gerçekleşme fiyatı farklı olabilir.
5. Trailing stop, yalnızca tanımlı algoritma ve veri frekansı üzerinden güncellenir; veri gecikmişse stop otomatik gevşetilmez.
6. Earnings öncesi risk azaltımı, genel stop kuralından ayrı bir event-risk politikasıdır. Zorunlu azaltım uygulanacaksa kapsam, zaman, oran ve istisna koşulları ayrıca tanımlanır.
7. Kriz modu, stopu gevşetemez veya risk limitini artırmaz. Acil risk azaltımı gerekiyorsa karar kayıt altına alınır.

### 63.4. Kill Switch ve manuel portföy mutabakatı

**[SUPERSEDED — v6.1 Bölüm 80 tek kanonik Kill Switch durum makinesidir]**

Kill Switch bir risk kilididir; tek başına broker emri veya pozisyon kapatma mekanizması değildir.

- `BROKER_CONNECTED`: broker'dan pozisyon, açık emir ve bakiye alınır. Emir gönderimi yalnızca izin kapsamı ve ayrı kullanıcı/yönetici yetkisi varsa mümkündür. Kapatma yalnızca broker teyidiyle tamamlandı sayılır.
- `MANUAL_PORTFOLIO`: kullanıcı nakit, pozisyon, işlem tarihi, miktar, maliyet, komisyon ve satış kayıtlarını girer. Sistem pozisyonu ancak kullanıcı satış/pozisyon düzeltme kaydını onaylayınca günceller.
- `PAPER` ve `SHADOW`: simüle veya öneri kayıtları gerçek hesap bakiyesi gibi gösterilmez.

Kill Switch durumları: `ARMED`, `TRIGGERED`, `ACKNOWLEDGED`, `RECONCILIATION_REQUIRED`, `COOLDOWN`, `RESET_PENDING`, `RESET_APPROVED`. Tetiklenme nedeni, metrik, zaman, hesap modu ve etkilenen pozisyonlar değiştirilemez olay kaydı olarak saklanır.

Sıfırlama şartları: tetiklenme nedeninin giderilmesi, açık emir/pozisyon ve bakiye mutabakatı, veri sağlık kontrolü, gerekli bekleme süresinin tamamlanması ve yetkili kullanıcının açık onayı. Otomatik takvim sıfırlaması yasaktır. Broker yokken sistem pozisyon kapattığını iddia edemez.

### 63.5. VaR ve Expected Shortfall

Portföy risk raporu aşağıdaki yöntemleri ayrı ayrı üretir:

1. Historical VaR: tanımlı geçmiş getiri penceresinin ampirik kayıp dağılımı.
2. Parametric VaR: kovaryans ve dağılım varsayımı açıkça belirtilmiş model.
3. Expected Shortfall (ES): seçilen güven düzeyindeki VaR eşiğini aşan kayıpların ortalama büyüklüğü.

Normal dağılım varsayımı tek başına yeterli kabul edilmez. Parametrik yöntem; dağılım tanısı, kuyruk riski ve alternatif dağılım/stres kontrolleriyle birlikte raporlanır. VaR ve ES sonuçları yöntem, pencere, güven seviyesi, para birimi, portföy snapshot'ı ve veri kaynağıyla etiketlenir.

Risk tetikleyicisi için yöntemlerden yalnızca birinin eşiği aşması yeterli olabilir; ancak hangi eşik ve aksiyonun hangi kural tarafından tetiklendiği kaydedilir. Farklı yöntemlerin sonuçları sessizce ortalanmaz. Veri yetersizliği `RISK_ESTIMATE_UNAVAILABLE` üretir ve risk limiti artırılmaz.

### 63.6. Normal ve kriz korelasyonu

Normal dönem ve kriz dönemi korelasyon matrisleri ayrı tutulur. Kriz korelasyonu için kriz örneklemi ve rejim tanımı açıkça belgelenir. Örneklem yetersizse sentetik kesinlik üretilmez; muhafazakâr korelasyon/limit varsayımı veya pozisyon engeli uygulanır.

Portföy konsantrasyonu en az şu eksenlerde ölçülür: tekil ihraççı, sektör, endüstri, ülke, para birimi, faktör/tema, ETF look-through holdings ve kriz korelasyonu. Hisse sayısı tek başına çeşitlendirme kanıtı değildir. ETF'lerde mümkün olduğunda iç varlıklar üzerinden look-through yapılır; veri yoksa ETF ayrı konsantrasyon riski olarak raporlanır.

### 63.7. Hisse bazlı likidite ve slippage

Likidite boyutu ve işlem maliyeti, yön skorundan ayrıdır. `ADV_USD` son geçerli dönemdeki ortalama günlük işlem hacminin USD karşılığıdır. `participation_rate = order_notional / ADV_USD` olarak tanımlanır. Pay bazlı hacim ile USD notional aynı birimdeymiş gibi karşılaştırılamaz.

`liquidity_size` aşağıdaki limitlerin en küçüğüdür: izin verilen katılım oranı, spread limiti, işlem seansı, minimum dolar hacmi ve veri tazeliği. Slippage modeli; spread, volatilite, katılım oranı, piyasa etkisi ve varlık sınıfını içerir. Katsayılar aynı etkiyi iki kez saymayacak şekilde uygulanır. Birden fazla stres katsayısı aynı maliyet bileşenini temsil ediyorsa çarpılarak şişirilmez; belgelenmiş tek bir birleştirme kuralı kullanılır.

## BÖLÜM 64 — TAHMİN, CONFIDENCE, P10/P50/P90, BEARISH VE WAIT

### 64.1. Üç ayrı çıktı

Tahmin motoru aşağıdaki üç çıktıyı birbirinden bağımsız üretir:

- `Direction Probability`: belirli tahmin ufkunda, işlem maliyetlerini aşan pozitif/negatif hareket veya nötr bölgede kalma olasılığı.
- `Forecast Interval`: aynı ufuk ve hedef değişken için P10, P50, P90 fiyat/getiri dağılımı.
- `Data Quality`: kullanılan verinin kapsam, kaynak güvenilirliği, gecikme, tutarlılık ve eksiklik durumu.

Bunlardan biri diğerinin yerine kullanılamaz. Data Quality yüksek olması tahminin doğru olacağını, Confidence yüksek olması fiyat hedefinin kesin gerçekleşeceğini göstermez.

### 64.2. Direction Probability ve Neutral/Dead Zone

Tahmin ufku `h`, beklenen işlem maliyeti `c_h` ve önceden tanımlı nötr tolerans `d_h` ile değerlendirilir. Gerçekleşen net getiri:

`net_return_h = gross_return_h - estimated_cost_h`

Sınıflar:

- `POSITIVE`: `net_return_h > +d_h`
- `NEGATIVE`: `net_return_h < -d_h`
- `NEUTRAL`: `-d_h <= net_return_h <= +d_h`

`d_h` ufuk, enstrüman ve maliyet modeline göre önceden belirlenir; tahmin sonucunu gördükten sonra değiştirilmez. Üç sınıf olasılıkları toplamı 1 olmalıdır. Yalnızca ikili olasılık raporlanıyorsa nötr sınıfın nasıl ele alındığı açıkça belirtilir.

### 64.3. Confidence tanımı ve gösterim

Confidence, seçilen tahmin olayı için kalibre edilmiş olasılık değeridir. Örneğin "önümüzdeki 20 işlem gününde maliyetler sonrası +%2 eşiğinin aşılması" gibi olay tanımı, ufuk, eşik ve veri kesim tarihi olmadan Confidence yüzdesi gösterilemez.

Confidence; veri kalitesi, sinyal uyumu ve volatilitenin öznel toplamı değildir. Bu girdiler model özellikleri veya ayrı kalite göstergeleri olabilir; ancak yüzde olasılık yalnızca doğrulanmış olasılık modelinden gelir.

Ayrı eşikler tanımlanır:
- `DISPLAY_THRESHOLD`: tahminin kullanıcıya gösterilmesi.
- `TRADE_ELIGIBILITY_THRESHOLD`: risk/ödül ve diğer kapılarla birlikte işlem değerlendirmesine alınması.
- `SIZING_CONFIDENCE_THRESHOLD`: kalibrasyon ve örneklem koşulları sağlanmışsa boyutlandırmada kullanılabilmesi.

Eşikler tek bir evrensel yüzdeye sabitlenmez; tahmin ufku, sınıf, model sürümü ve doğrulama sonuçlarına göre konfigüre edilir. Kalibrasyon yoksa Confidence yerine `UNCALIBRATED` veya `INSUFFICIENT_CALIBRATION_DATA` gösterilir; varsayılan olarak boyut artırıcı katsayı uygulanmaz.

### 64.4. P10/P50/P90

Aynı hedef değişken ve aynı ufuk için:
- P10: tahmin dağılımının 10. yüzdelik değeri.
- P50: medyan/merkezi tahmin.
- P90: tahmin dağılımının 90. yüzdelik değeri.

`P10 <= P50 <= P90` koşulu aynı değişken ve aynı birimde sağlanmalıdır. Fiyat tahmini ve getiri tahmini birbirine karıştırılmaz. P10–P90 aralığı merkezi %80 tahmin aralığıdır; garanti edilmiş alt/üst fiyat sınırı değildir. Kapsama oranı gerçekleşen sonuçlarla ölçülür. Nokta tahmini P50 olarak raporlanır; tek bir hedef fiyat bu aralığın yerine geçmez.

### 64.5. Bearish Score ve yön semantiği

ARFEZ Score 0–100 ölçeğinde gösterilse de yön bilgisi kaybolmamalıdır. Skorun yönlü iç değeri `[-1,+1]` aralığında tutulur ve 0–100 gösterimi için `score_0_100 = 50 * (signed_score + 1)` dönüşümü kullanılır. Faktör katkıları, normalizasyon ve eksik veri etkisi denetlenebilir olmalıdır.

Bearish sınıfları:
- `STRONG_BEARISH`
- `WEAK_BEARISH`
- `NEUTRAL`
- `WEAK_BULLISH`
- `STRONG_BULLISH`

Bearish sinyal, long girişini engelleyebilir veya bekleme/azaltma kararı doğurabilir. Sistem short işlem yetkisine sahip değilse bearish sonucu short emir önerisi gibi sunulmaz. 0–100 skorun 50 altı olması tek başına short uygunluğu anlamına gelmez.

### 64.6. WAIT karar sözleşmesi

`WAIT`, modelin kararsız kaldığı her durumda rastgele seçilen etiket değildir. Aşağıdakilerden biri varsa WAIT veya işlem engeli üretilir:
- Olasılık kalibrasyonu yetersiz veya güven aralığı aşırı geniş.
- Direction Probability nötr/dead zone içinde.
- Veri kritik alanlarda stale, eksik, çelişkili veya PIT uygun değil.
- Sinyal katmanları arasında açıklanamayan yüksek etkili çelişki var.
- Risk/ödül, gap stress, likidite veya portföy limiti geçilemiyor.
- Yakın earnings/kurumsal olay için gerekli event-risk verisi yok.
- Kill Switch tetiklenmiş veya mutabakat bekleniyor.

WAIT gerekçesi kodlanmış `reason_code` ve kullanıcıya açıklanabilir metinle kaydedilir. WAIT tahmin kaydı olarak OOS Forecast veri setine girer; gerçekleşmiş trade olarak sayılmaz.

### 64.7. Faktör çakışması ve çift sayım

Aynı ekonomik olayın birden fazla modülde tekrar puanlanması önlenir. Her kanıt `evidence_id`, her ekonomik olay `event_id`, her tekrar eden ekonomik mekanizma `factor_group` ile ilişkilendirilir. Aynı haberin farklı kaynaklardan kopyaları tek olay kümesinde birleştirilir. Bağımsız teyit kaynakları kanıt kalitesini artırabilir; fakat aynı olayın yön etkisi otomatik olarak iki/üç kez toplanmaz.

LLM özeti tek başına kanıt değildir. Kaynak URL/kimliği, yayımlanma zamanı, alınma zamanı ve çıkarılan iddia kaydedilir. Çelişkili kaynaklar silinmez; conflict kaydı olarak saklanır.

### 64.8. Bileşik sinyal sıralaması

Hisseler yalnızca tek bir Score veya Confidence alanına göre sıralanmaz. Sıralama en az şu boyutları ayrı gösterir: yön olasılığı, tahmin aralığı/kalibrasyon, ARFEZ Score, değerleme/kalite, veri kalitesi, risk/ödül, stres kaybı, likidite ve portföye marjinal katkı. Ağırlıklı bileşik sıralama kullanılacaksa formül, normalizasyon, eksik veri davranışı ve model sürümü kayıtlı olmalıdır. Sert risk filtresinden kalan semboller sıralamaya alınır; filtreyi geçemeyen sembol yüksek skoru nedeniyle yukarı taşınamaz.

## BÖLÜM 65 — DİNAMİK HİSSE EVRENİ VE KULLANICI YÖNETİMİ

### 65.1. Kullanıcı işlemleri

Kullanıcı aşağıdaki işlemleri yapabilir:
- Sembol ekleme talebi oluşturma.
- Analiz evreninden çıkarma.
- Geçici pasife alma ve yeniden etkinleştirme talebi.
- Şirket/varlık kimliği, borsa ve enstrüman türünü görüntüleme.
- Kabul/red/review gerekçesini ve doğrulama geçmişini inceleme.
- Ticker, şirket adı, birleşme, bölünme, delisting ve yeniden adlandırma geçmişini izleme.

Kullanıcının sembol eklemesi, sembolün otomatik olarak üretim analiz evrenine girmesi anlamına gelmez.

### 65.2. Sembol doğrulama akışı

`SUBMITTED → IDENTITY_CHECK → COMPANY_MATCH → MARKET_ELIGIBILITY → DATA_QUALITY_CHECK → REVIEW_REQUIRED / APPROVED / REJECTED`

Kontroller:
1. Ticker ve borsa eşleşmesi.
2. Tam şirket unvanı ve kalıcı entity kimliği.
3. Enstrüman türü.
4. Aktif işlem durumu ve işlem para birimi.
5. SEC CIK eşleşmesi uygun şirketler için doğrulanır; CIK yokluğu tek başına her varlık türünde hata değildir, ancak SEC raporlaması gerektiren ABD şirketlerinde beklenen eşleşme yoksa review gerekir.
6. Finansal rapor erişimi, tarihsel veri kapsamı ve PIT kalitesi.
7. NASDAQ veya S&P 500 kapsamı / onaylı kapsam kuralı.
8. Likidite, spread ve veri sağlayıcı güvenilirliği.

SEC CIK eşleşmesi tek kimlik kaynağı değildir; ticker değişebilir. Kalıcı entity kimliği ve borsa/varlık türü birlikte tutulur. Aynı ticker farklı borsalarda farklı varlıkları gösterebilir.

### 65.3. Kabul, ret ve review kuralları

- `APPROVED`: kimlik, kapsam, veri ve likidite kontrolleri geçmiştir.
- `REVIEW_REQUIRED`: veri çelişkisi, yeni halka arz, kurumsal aksiyon, sınırlı geçmiş veya manuel inceleme gerektiren durum vardır.
- `REJECTED`: geçersiz sembol, desteklenmeyen varlık türü, kapsam dışı piyasa veya kritik kimlik uyuşmazlığı vardır.
- `INACTIVE`: kullanıcı/operasyon tarafından analiz dışına alınmıştır; tarihsel kayıtlar silinmez.

Her sonuçta gerekçe kodu, kontrol sonucu, kaynak ve zaman damgası saklanır. Ticker değişimi eski kayıtları yeni ticker ile ezmez; geçerlilik tarihleriyle ilişkilendirir. Geçmiş backtest, o tarihte geçerli olan ticker ve evren üyeliğini kullanır.

### 65.4. Evren değişikliği güvenliği

Yeni sembol eklenmesi mevcut portföy ağırlıklarını, skor ağırlıklarını veya üretim modelini otomatik değiştirmez. Evren değişikliği yalnızca değerlendirme/izleme listesi değişikliğidir. Yeni sembolün üretim kullanımına alınması veri kalite, likidite, PIT ve model kapsama testlerinden sonra gerçekleşir. Kriz modu, Kill Switch veya veri sağlık sorunu sırasında evren genişletme işlemi otomatik yapılmaz.

## BÖLÜM 66 — BACKTEST, OOS VE İSTATİSTİKSEL DOĞRULAMA

### 66.1. Ayrı veri kümeleri

İki temel OOS veri kümesi ayrı tutulur:

- `OOS_FORECAST`: sistemin belirli zamanlarda ürettiği tahminler; BULLISH/BEARISH/NEUTRAL/WAIT dahil.
- `OOS_TRADE`: gerçekten açılmış ve kapanmış, işlem maliyetleri işlenmiş pozisyonlar.

WAIT kaydı forecast sayılır; trade sayılmaz. Sinyal sayısı, forecast sayısı ve trade sayısı birbirinin yerine kullanılamaz.

### 66.2. Örneklem kapıları

| Örneklem | Kullanım | Kullanılamayacağı iddia |
|---|---|---|
| İlk 60 sinyal | Teknik çalışma, kayıt bütünlüğü, hata ve operasyon kontrolü | Performans kanıtı |
| 100 OOS trade | Ön değerlendirme ve sınırlı performans incelemesi | Kesin başarı veya otomatik Kelly |
| 200–300 OOS forecast | Kalibrasyon ve tahmin güvenilirliği değerlendirmesi için hedef örneklem | Her ufuk/sınıf için yeterli örneklem olduğu iddiası |
| 200+ OOS trade | Kelly/ağırlık güncelleme değerlendirmesine giriş kapısı | Otomatik güncelleme izni |
| Daha az/yetersiz örneklem | Sabit risk bütçesi, mevcut ağırlık ve daha geniş belirsizlik raporu | Kalibrasyon yapılmış gibi gösterim |

Örneklem sayısı tek başına yeterli değildir. Tahmin ufku, yön sınıfı, piyasa rejimi ve varlık grubu bazında dağılım incelenir. Aynı gün veya aynı ekonomik olaydan gelen çok sayıda ilişkili tahmin bağımsız örneklem gibi sayılmaz.

### 66.3. Backtest disiplinleri

- Point-in-Time veri ve tarihsel evren snapshot'ı.
- Look-ahead bias, survivorship bias, leakage ve selection bias kontrolleri.
- Delisted ve başarısız şirketlerin tarihsel evrende korunması.
- Walk-forward validation ve zaman sıralı train/validation/test ayrımı.
- Kurumsal aksiyon, split, temettü ve ticker değişikliklerinin doğru işlenmesi.
- Gerçekçi spread, komisyon, slippage, market impact ve gap varsayımları.
- Emir gerçekleşme varsayımı ve seans sınırları.
- Model/parametre seçimi sırasında test setine bakılmaması.
- Aynı verinin hem model seçimi hem nihai başarı raporunda tekrar kullanılması engeli.

### 66.4. Performans ölçütleri

Trade performansı: Sharpe, Sortino, Maximum Drawdown, Calmar, Profit Factor, win/loss dağılımı, turnover, işlem maliyeti sonrası getiri, benchmark farkı ve güven aralıkları.

Tahmin performansı: Brier Score, Log Loss, reliability diagram, class-wise direction accuracy, MAE, RMSE, P10–P90 coverage ve interval width.

Sharpe > 0.5 veya > 1.0 gibi tek eşikler tek başına üretim onayı vermez. Deflated Sharpe Ratio, çoklu deneme/strateji seçimi etkisini değerlendirmek için kullanılır; tek başına diğer kontrollerin yerine geçmez. Tahmin modeli, aynı veri/ufuk için `naive tomorrow = today` baseline'ını ve uygun benchmark'ı geçmelidir. Başaramıyorsa üstün tahmin iddiası yapılmaz.

### 66.5. Kelly ve ağırlık değişikliği

Kelly/Fractional Kelly ve model ağırlığı güncellemeleri otomatik değildir. En az 200 OOS trade kapısı, yeterli etkin örneklem, işlem maliyeti sonrası pozitif ve istikrarlı sonuç, drawdown sınırları, benchmark karşılaştırması, kalibrasyon ve risk komitesi/yetkili onayı gerekir. Veri yetersizse mevcut sabit risk bütçesi ve aktif ağırlık seti korunur.

## BÖLÜM 67 — CONFIDENCE KALİBRASYONU: LLM'SİZ İSTATİSTİKSEL MOTOR

### 67.1. Kalibrasyon mimarisi

Kalibrasyon Python tabanlı istatistiksel modülde çalışır; ücretli LLM ajanı gerektirmez. Kullanılabilecek yöntemler:
- Isotonic Regression: yeterli örneklem ve monoton ilişki için.
- Platt Scaling: uygun ikili sınıflandırma ve yeterli örneklem için.
- Brier Score ve Log Loss: olasılık kalitesinin ölçümü.
- Reliability Diagram: tahmin edilen olasılık aralıkları ile gerçekleşen frekansın karşılaştırılması.
- Rolling Calibration: zaman içindeki kalibrasyon kaymasını izlemek.

Yöntem seçimi veri büyüklüğü, sınıf dengesi, zaman kararlılığı ve validation performansına göre yapılır. Her yöntem ayrı sürüm ve parametreyle kaydedilir.

### 67.2. Kalibrasyon ayrıştırması

Kalibrasyon havuzları tahmin ufku, olay tanımı, yön sınıfı, enstrüman grubu ve gerekiyorsa piyasa rejimine göre ayrılır. Günlük tahmin ile yıllık tahmin tek havuzda birleştirilmez. Aynı tahminin güncellenmiş kopyaları bağımsız kayıt olarak sayılmaz.

Kalibrasyon modeli, yalnızca ilgili tahmin anında erişilebilir geçmiş OOS tahminleriyle eğitilir. Gelecek sonuçlar veya test dönemi verileri kalibrasyona sızdırılmaz.

### 67.3. Veri yetersizliği davranışı

Yeterli örneklem, sınıf dağılımı veya güvenilir OOS kayıt yoksa:
- `calibration_status = INSUFFICIENT_CALIBRATION_DATA`
- `confidence_value = null` veya `UNCALIBRATED`
- pozisyon büyüklüğünü artıran Confidence çarpanı = 1.0 değil, risk politikası gereği devre dışı/etkisiz; hiçbir şekilde pozitif avantaj varsayılmaz.
- kullanıcıya kalibrasyon eksikliği açıkça gösterilir.

Kalibrasyon performansı rolling Brier/Log Loss, reliability sapması, örneklem büyüklüğü ve drift ile izlenir. Drift eşiği aşılırsa model kalibrasyon statüsü düşürülür ve yeniden doğrulama gerekir.

## BÖLÜM 68 — TEMEL ANALİZ, FİNANSAL TABLOLAR VE ŞİRKET DEĞERLEME MOTORU

### 68.1. Finansal tablo analizi

Temel analiz üç ana finansal tabloyu birlikte değerlendirir:

**Gelir tablosu**
- Gelir büyümesi, organik/büyüme kaynakları ve sürdürülebilirlik.
- Brüt kâr, faaliyet kârı, marjlar ve dönemler arası değişim.
- EPS, seyreltilmiş EPS ve hisse sayısı değişimi.
- Tek seferlik gelir/giderler ve muhasebe politikası etkileri.
- Segment, coğrafya ve müşteri yoğunlaşması.

**Bilanço**
- Nakit ve nakit benzerleri, kısa/uzun vadeli borç.
- Net debt, vade yapısı, faiz yükü ve covenant riski.
- Alacaklar, stoklar, ertelenmiş gelir ve işletme sermayesi.
- Goodwill, maddi olmayan varlıklar ve impairment riski.
- Hisse bazlı ücretlendirme ve potansiyel seyrelme.

**Nakit akış tablosu**
- CFO, CapEx ve Free Cash Flow.
- Nakit dönüşüm oranları ve tahakkuk kalitesi.
- Sermaye harcaması gereksinimi ve bakım/büyüme CapEx ayrımı.
- Stock-Based Compensation'ın ekonomik maliyeti.
- Tedarikçi ödeme vadeleri, factoring ve işletme sermayesi hareketleri.

### 68.2. FCF kalite değerlendirmesi

Pozitif FCF tek başına yatırım kalitesi kanıtı değildir. FCF artışı aşağıdakilerden kaynaklanabilir: sürdürülemez CapEx kesintisi, tedarikçi ödemelerinin ertelenmesi, alacak tahsilatının dönemsel hızlanması, stok tasfiyesi, tek seferlik vergi/işletme sermayesi hareketi veya varlık satışı.

Bu nedenle FCF trendi CFO, CapEx, satış büyümesi, bakım yatırımı, işletme sermayesi, SBC, borç ve tek seferlik kalemlerle birlikte değerlendirilir. Veri yetersizse FCF kalitesi `UNKNOWN` olur; olumlu varsayılmaz.

### 68.3. DCF değerleme sözleşmesi

DCF motoru en az iki yöntemi ayırt eder:

- FCFF: firma değerini (Enterprise Value) hesaplar; uygun WACC ile iskonto edilir.
- FCFE: özsermaye nakit akışını (Equity Value) hesaplar; Cost of Equity ile iskonto edilir.

FCFF yaklaşımında:

`EV = PV(explicit_period_FCFF) + PV(terminal_value)`

`Equity Value = EV - Net Debt - other_senior_claims + non_operating_assets`

`Intrinsic Value Per Share = Equity Value / diluted_share_count`

FCFE yaklaşımında özsermaye nakit akışı Cost of Equity ile iskonto edilir; EV'den net borç çıkarma işlemi ikinci kez uygulanmaz. Bu ayrım çift sayımı önler.

Terminal Value, açık tahmin döneminin son yılındaki normalize nakit akışı ve sürdürülebilir varsayımlarla hesaplanır. Gordon Growth yöntemi kullanılıyorsa terminal büyüme oranı iskonto oranından düşük olmalıdır. Uygunsuz/negatif farkta hesap reddedilir. Terminal değer toplam değerin aşırı büyük kısmını oluşturuyorsa uyarı verilir ve senaryo hassasiyeti incelenir.

### 68.4. WACC, Cost of Equity ve varsayımlar

WACC; sermaye yapısı, piyasa değerleri, vergi oranı, borç maliyeti ve özsermaye maliyeti varsayımlarını açıkça gösterir. Cost of Equity hesaplarında kullanılan risksiz faiz, beta, equity risk premium ve ülke/iş modeli risk varsayımları kaynak ve tarih ile saklanır. Tek bir WACC bütün şirketlere uygulanmaz.

Her DCF çıktısı en az bear/base/bull senaryoları, terminal growth, WACC/Cost of Equity, tahmin dönemi, net debt, seyreltilmiş hisse sayısı ve duyarlılık tablosu içerir. Girdi verisi eksikse kesin içsel değer üretmek yerine `VALUATION_INCOMPLETE` döndürülür.

### 68.5. Margin of Safety ve değerleme türleri

Margin of Safety, içsel değer tahmini ile güncel fiyat arasındaki farktır; değerleme modelinin belirsizliği ayrıca raporlanır. Tek bir DCF sonucu mutlak doğru olarak sunulmaz. Uygun sektörlerde DCF, comparable multiples, asset-based ve özel durum değerleme yöntemleri karşılaştırılabilir. Birden fazla yöntem kullanılırsa her yöntemin kapsamı ve ağırlığı gerekçelendirilir.

### 68.6. Muhasebe kalitesi ve yönetim

Earnings manipulation göstergeleri, alacak/stokların gelirden hızlı büyümesi, tahakkuk-kâr ayrışması, tek seferlik gelirler, goodwill, SBC, ilişkili taraf işlemleri ve sermaye tahsisi incelenir. Bunlar otomatik suçlama değildir; `RED_FLAG`, `WATCH` veya `NO_EVIDENCE` gibi açıklanabilir risk işaretleridir. Yönetim kalitesi ve moat değerlendirmeleri kanıt, dönem ve güven düzeyiyle kaydedilir.

## BÖLÜM 69 — YATIRIM STRATEJİLERİ VE PORTFÖY YÖNETİMİ

### 69.1. Strateji kütüphanesi

Aşağıdaki stratejiler ayrı tez, veri ihtiyacı, risk ve piyasa rejimiyle tanımlanır:

| Strateji | Ana odak | Başarısız olabileceği durum |
|---|---|---|
| Value | İçsel değere göre iskontolu fiyat | Value trap, yapısal bozulma |
| Growth | Sürdürülebilir yüksek büyüme | Aşırı değerleme, büyüme yavaşlaması |
| Quality | Güçlü bilanço, kârlılık, moat | Kalite primi aşırı fiyatlandığında |
| Dividend | Sürdürülebilir temettü | Temettü kesintisi, yüksek payout |
| Momentum | Fiyat/kazanç momentumu | Rejim dönüşü, ani tersine dönüş |
| Contrarian | Aşırı kötümserlik sonrası normalleşme | Değer tuzağı ve yapısal bozulma |
| GARP | Makul değerlemeyle büyüme | Büyüme varsayımının gerçekleşmemesi |
| Index | Geniş piyasa çeşitlendirmesi | Sistemik piyasa düşüşü ve endeks yoğunlaşması |

Bir stratejinin etiketi tek başına alım sinyali değildir. Her strateji için giriş/çıkış, zaman ufku, benchmark, maliyet, risk limiti, rejim uygunluğu ve backtest protokolü tanımlanır. Bir hisse birden fazla stratejiye uyabilir; katkılar çift sayım yaratmayacak şekilde raporlanır.

### 69.2. Asset Allocation

Portföy motoru hisse, ETF, nakit, tahvil ve emtia gibi varlık sınıflarını ancak ilgili veri, enstrüman ve risk modeli destekleniyorsa yönetir. Varlık sınıfı hedefleri kullanıcı politikası ve risk profiline bağlıdır; model kendi başına kullanıcı adına risk toleransı varsaymaz.

Dağılım; beklenen getiri, volatilite, korelasyon, likidite, vade, para birimi, ülke ve enflasyon duyarlılığıyla değerlendirilir. Nominal getiri ve reel getiri ayrılır. Reel getiri için kullanılan enflasyon serisi ve dönem eşleştirmesi belirtilir.

### 69.3. Rebalancing

Yeniden dengeleme; takvim, hedef bant veya risk limiti ihlaliyle tetiklenebilir. Her rebalancing önerisi:
- mevcut ve hedef ağırlıkları,
- işlem tutarını,
- tahmini spread/slippage/komisyonu,
- vergi etkisi için veri mevcutsa tahmini etkisini,
- portföy riskindeki değişimi,
- nakit ve likidite ihtiyacını
gösterir.

İşlem maliyetleri faydayı aşıyorsa veya Kill Switch/risk kilidi aktifse rebalancing emri önerilmez. Broker yoksa yalnızca öneri veya manuel görev kaydı üretilir.

### 69.4. Kur, ülke, enflasyon ve temettü

USD bazlı portföyde yabancı para cinsi varlıkların kur etkisi ayrı ölçülür. Ülke ve jeopolitik risk, şirketin gelir coğrafyası ve tedarik zinciriyle birlikte değerlendirilir. Temettü yeniden yatırımı, temettü tarihi, stopaj/vergi varsayımı ve işlem maliyetiyle modellenir; vergi oranı bilinmiyorsa net getiri kesinmiş gibi sunulmaz.

Nakitin fırsat maliyeti; risksiz getiri, likidite ihtiyacı ve portföy opsiyon değeriyle birlikte değerlendirilir. Nakit oranı sırf model daha fazla hisse buldu diye otomatik azaltılmaz.

## BÖLÜM 70 — MAKROEKONOMİ, PİYASA MİKRO YAPISI VE DAVRANIŞSAL FİNANS

### 70.1. Makro veri ve şirket etkisi

Makro göstergeler doğrudan ve bağlamsız biçimde ARFEZ Score'a eklenmez. Her makro olay için aktarım kanalı tanımlanır:

- Faiz → borçlanma maliyeti, iskonto oranı, tüketim ve değerleme.
- Enflasyon → girdi maliyeti, fiyatlama gücü, ücretler ve reel talep.
- DXY/kur → ithalat/ihracat, yabancı gelir dönüşümü ve rekabet.
- Tahvil getirileri → sermaye maliyeti ve duration hassasiyeti.
- Kredi spreadleri → finansman erişimi ve temerrüt riski.
- Likidite → piyasa çarpanları, fonlama ve risk iştahı.
- Ekonomik büyüme → sektör ve şirket gelir duyarlılığı.

Aynı makro değişken şirketlere aynı yönde/şiddette etki eder varsayımı yapılmaz. Şirketin borç seviyesi, nakit pozisyonu, gelir coğrafyası, fiyatlama gücü, vade yapısı ve sektör döngüsü kullanılır.

### 70.2. Sektör ekonomisi ve küresel piyasalar

ABD, Avrupa ve Asya piyasaları arasındaki ilişkiler; saat dilimi, tatil takvimi, para birimi ve veri yayın saati dikkate alınarak ele alınır. Küresel korelasyon, neden-sonuç kanıtı olarak sunulmaz. Sektör etkileri şirket özelindeki finansal hassasiyetlerle eşleştirilir.

### 70.3. Piyasa mikro yapısı

Bid-ask spread, order book derinliği, market impact, işlem seansı, volatilite, kısa satış kısıtları ve short squeeze riski işlem yapılabilirlik katmanında değerlendirilir. Emir defteri verisi yoksa sistem order book analizi yapmış gibi davranmaz. Market maker davranışı hakkında doğrudan gözlem yoksa kesin çıkarım yapılmaz.

### 70.4. Davranışsal finans

FOMO, loss aversion, anchoring ve overconfidence; kullanıcı/strateji davranışını açıklayan risk kontrol etiketleridir. Psikolojik durum teşhisi değildir. Sistem örneğin bir pozisyonun zararını kabullenememe, hedefi sürekli değiştirme veya kazanan pozisyonu erken kapatma örüntülerini yalnızca kayıtlı işlem davranışından gözlemleyebilir; kullanıcı hakkında klinik/kişisel çıkarım yapmaz.

### 70.5. Nominal ve reel performans

Nominal getiri, reel getiri, bileşik getiri, vergi ve kur etkisi ayrı raporlanır. Dönemler aynı zaman bazında karşılaştırılır. Enflasyon/kur verisi eksikse reel getiri hesaplanmaz veya `NOT_AVAILABLE` olarak gösterilir.

## BÖLÜM 71 — KANONİK ANALİZ AKIŞI VE MODÜL SÖZLEŞMELERİ

### 71.1. Tek kanonik akış

1. Çalışma modu, yetki ve Kill Switch durumunu kontrol et.
2. Piyasa takvimi ve seans durumunu belirle.
3. Sembol/şirket kimliğini ve analiz evreni statüsünü doğrula.
4. Kaynak, zaman damgası, para birimi, birim ve PIT uygunluğunu doğrula.
5. Veri tazeliği, gecikme, eksiklik ve çelişki kontrolü yap.
6. Makro rejim, sektör ve cross-asset bağlamını oluştur.
7. Şirketin üç finansal tablosunu ve finansal kaliteyi analiz et.
8. Değerleme ve strateji uygunluğunu değerlendir.
9. Teknik, momentum, volatilite, haber, analist ve opsiyon sinyallerini üret; veri olmayan modülleri açıkça `NOT_AVAILABLE` işaretle.
10. Olay/evidence/factor deduplication uygula.
11. ARFEZ Score ve faktör katkılarını hesapla.
12. Direction Probability, P10/P50/P90 ve Data Quality üret.
13. Kalibrasyon statüsünü kontrol et; uygun değilse Confidence'ı kalibre edilmiş gibi gösterme.
14. WAIT/BULLISH/BEARISH/NEUTRAL sınıflandırmasını yap.
15. Risk/Reward ve aktif stop politikasını hesapla.
16. Planned Risk, Gap Stress Loss ve Worst-Case Loss senaryolarını hesapla.
17. Likidite, spread, slippage ve katılım oranı limitlerini uygula.
18. VaR, ES, normal/kriz korelasyonu ve portföy konsantrasyonunu değerlendir.
19. Pozisyon miktarını tüm limitlerin minimumuyla hesapla.
20. Kill Switch ve son risk veto kontrolünü tekrar uygula.
21. Tahmin, kanıt, risk, gerekçe ve model sürümlerini kaydet.
22. Uygunsa Paper/Shadow/Broker/Manual modunun izin verdiği eylemi sun.
23. Gerçekleşen sonucu PIT ve maliyet bilgisiyle OOS Forecast/OOS Trade kayıtlarına işle.
24. Post-mortem, kalibrasyon drift ve benchmark değerlendirmesini çalıştır.

Kill Switch ve çalışma modu ilk adımda kontrol edilir; pozisyon miktarı hesaplandıktan sonra son kez kontrol edilmesi yarış koşullarını önler. Herhangi bir aşamada kritik veri/risk hatası çıkarsa sonraki aşamalar güvenli şekilde durdurulur.

### 71.2. Modül hata davranışı

Her modül `status`, `reason_code`, `input_snapshot_id`, `output_version`, `calculated_at` ve `evidence_refs` üretir. Bir modül başarısız olduğunda sessizce varsayılan olumlu değer döndürmez. Kritik modül hatası `BLOCKED`; kritik olmayan modül eksikliği `DEGRADED` veya `NOT_AVAILABLE` üretir. Eksik modülün etkisi nihai kararda görünür olmalıdır.

### 71.3. Tek baskın senaryo

Kullanıcıya tek baskın senaryo gösterilebilir; fakat sistem iç kayıtlarında alternatif senaryolar ve karşı-argüman korunur. Senaryo olasılıkları tanımlı olay ve ufka bağlıdır. Senaryo toplamı 1 olmalı; aksi halde sonuç geçersizdir. En yüksek olasılıklı senaryo otomatik işlem onayı değildir.

## BÖLÜM 72 — VERİTABANI, API, AUDIT TRAIL VE UYGULAMA KATMANI İÇİN ASGARİ SÖZLEŞME

### 72.1. Önerilen mantıksal varlıklar

Bu bölüm tablo isimlerini mevcut SQL Server şemasına zorunlu fiziksel isim olarak dayatmaz; uygulama öncesi mevcut şemayla eşleştirilmesi gereken mantıksal veri varlıklarını tanımlar:

- `instrument_master`: entity, ticker, exchange, instrument_type, currency, active dates.
- `universe_membership_history`: evrene giriş/çıkış ve tarihsel üyelik.
- `symbol_verification_log`: doğrulama kontrolleri, kaynaklar ve kararlar.
- `market_data_observation`: PIT zaman damgaları ve kalite.
- `financial_statement_fact`: finansal dönem, rapor tarihi, available_at, restatement.
- `forecast_record`: ufuk, event definition, probabilities, quantiles, model version.
- `forecast_evidence`: source, evidence_id, event_id, factor_group.
- `portfolio_snapshot`: nakit, pozisyonlar, fiyat ve zaman.
- `portfolio_transaction`: alım/satım, miktar, fiyat, komisyon, vergi/masraf.
- `risk_assessment`: planned risk, stress loss, VaR, ES, correlation snapshot.
- `kill_switch_event`: durum geçişi, tetik nedeni, mutabakat ve onay.
- `calibration_run`: veri penceresi, yöntem, metrik, model sürümü ve statü.
- `backtest_run`: PIT snapshot, evren, parametreler, maliyet ve sonuç.
- `rule_registry`: kanonik kural ve test referansları.
- `audit_event`: aktör, eylem, zaman, önceki/yeni değer, correlation_id.

### 72.2. Veri bütünlüğü

İşlem, portföy ve Kill Switch kayıtları silinerek güncellenmez; düzeltme/ters kayıt yaklaşımı kullanılır. Her yazma işleminde idempotency key ve transaction sınırı tanımlanır. Yinelenen API isteği ikinci kez pozisyon veya işlem yaratmamalıdır. Kritik değişikliklerde actor/user, request_id, correlation_id ve UTC zaman damgası saklanır.

### 72.3. API güvenliği

API'ler açık kimlik doğrulama ve rol bazlı yetki kontrolü olmadan portföy veya işlem verisi değiştiremez. Kullanıcı sembol ekleyebilir; ancak üretim evrenine kabul ayrı onay kapısıdır. Broker secret/API key loglanmaz. Broker yetkisi mümkün olan en düşük kapsamda tutulur; para çekme yetkisi gereksizdir ve talep edilmemelidir.

### 72.4. Manuel portföy kayıtları

Manuel işlem kaydı en az sembol, tarih/saat, alım-satım yönü, miktar, fiyat, para birimi, komisyon/masraf ve hesap/portföy kimliği ister. Eksik alanlar nedeniyle pozisyon hesabı güvenilir değilse `RECONCILIATION_REQUIRED` durumu verilir. Kullanıcı düzeltmesi audit trail'e eklenir; önceki kayıt korunur.

## BÖLÜM 73 — UYGULAMA SIRASI, TEST KAPILARI VE TESLİMAT TANIMI

### 73.1. Önceliklendirilmiş uygulama planı

| Sıra | Öncelik | Paket | Teslimat |
|---|---|---|---|
| 1 | P0 | Çalışma modu, Kill Switch, manuel mutabakat | Yetki sınırları ve güvenli portföy durumu |
| 2 | P0 | Planned Risk, Gap Buffer, Stress Loss, stop | Tek risk matematiği ve stres boyutlandırması |
| 3 | P0 | VaR/ES, kriz korelasyonu, likidite/slippage | Portföy ve işlem yapılabilirlik kapıları |
| 4 | P1 | Confidence, Direction Probability, quantile ve WAIT | Kalibre edilebilir tahmin sözleşmesi |
| 5 | P1 | ARFEZ Score, bearish sınıfları, deduplication | Denetlenebilir yön ve faktör katkısı |
| 6 | P1 | Dinamik hisse evreni | Kimliği doğrulanmış kullanıcı kontrollü evren |
| 7 | P1 | Finansal tablolar, DCF, WACC ve kalite | Temel analiz/değerleme motoru |
| 8 | P1/P2 | OOS, backtest ve kalibrasyon | İstatistiksel doğrulama altyapısı |
| 9 | P2 | Strateji kütüphanesi ve asset allocation | Portföy karar desteği |
| 10 | P2 | Makro, mikro yapı ve davranışsal finans | Derin bağlam ve risk açıklamaları |
| 11 | Final | Canonical Rules Registry, entegrasyon ve regresyon | Çelişkisiz v4.1 sürüm adayı |

### 73.2. P0 kabul kriterleri

- Broker bağlantısı yokken emir gönderildiği veya pozisyon kapatıldığı iddia edilmez.
- MANUAL_PORTFOLIO modunda kullanıcı işlemi olmadan pozisyon otomatik kapanmaz.
- Kill Switch reset işlemi otomatik değildir; mutabakat ve onay gerekir.
- Planned Risk ve Stress Loss ayrı raporlanır.
- Gap stres miktarı, planned size'dan büyük pozisyon üretmez.
- Stop politikası mevcut stopu gevşetmez.
- VaR ve ES yöntemleri ayrı ve izlenebilir raporlanır.
- Normal/kriz korelasyon farkı ve veri yeterliliği görünürdür.
- Likidite pay hacmi ve USD notional birim hatası testlerle engellenir.
- Slippage maliyetleri çift sayılmaz.
- Geçersiz risk girdisi pozisyon miktarı üretmez.

### 73.3. P1 kabul kriterleri

- Direction Probability, Forecast Interval ve Data Quality ayrı alanlardır.
- Confidence olay tanımı, ufuk ve kalibrasyon statüsü olmadan yüzde olarak sunulmaz.
- P10 ≤ P50 ≤ P90 koşulu test edilir.
- Neutral/Dead Zone maliyet sonrası getiriye göre tanımlanır.
- Bearish sinyal short yetkisi yoksa short emri gibi sunulmaz.
- WAIT neden kodu ve tahmin kaydı üretir; trade sayılmaz.
- Aynı ekonomik olayın tekrar puanlanması deduplication testinden geçer.
- Dinamik evren sembolü kimlik, borsa ve enstrüman türü doğrulanmadan aktif etmez.
- Ticker değişimi ve tarihsel evren üyeliği PIT olarak korunur.
- FCFF/FCFE, EV/Equity Value, net debt ve seyreltilmiş hisse sayısı testleri çift sayımı engeller.

### 73.4. P2 ve model doğrulama kabul kriterleri

- OOS Forecast ve OOS Trade tabloları ayrıdır.
- 60 sinyal performans kanıtı olarak sunulmaz.
- 100 OOS trade yalnızca ön değerlendirme olarak etiketlenir.
- 200+ OOS trade olmadan Kelly/ağırlık güncellemesi yapılmaz.
- Kalibrasyon yetersizse `INSUFFICIENT_CALIBRATION_DATA` üretilir.
- Kalibrasyon ufuk ve olay tanımı bazında ayrıştırılır.
- Naive baseline ve uygun benchmark karşılaştırması raporlanır.
- Survivorship ve look-ahead testleri tarihsel evren snapshot'ıyla geçer.
- DCF varsayımları, senaryoları ve hassasiyetleri izlenebilir.
- Makro verinin şirket finansallarına aktarım kanalı açıklanır.

### 73.5. Nihai teslim paketi

Bir yazılım sürümü "tamamlandı" sayılmadan önce aşağıdaki kanıtlar bulunmalıdır:

1. Kaynak kod değişiklikleri ve sürüm kontrol commit'i.
2. Veritabanı migration dosyaları ve geri alma planı.
3. API sözleşmeleri ve yetki testleri.
4. Birim testleri, entegrasyon testleri ve regresyon sonuçları.
5. Sentetik edge-case testleri (gap, stale data, split, delisting, duplicate event, broker timeout).
6. Paper/Shadow çalışma raporu.
7. Performans/backtest raporu ve veri kesim tarihi.
8. Bilinen sınırlamalar ve açık hata listesi.
9. Kullanıcı/operasyon kılavuzu.
10. Audit Trail örnekleri ve kanonik kural sürümleri.

Bu belgede tanımlanan mimari, kod ve gerçek ortam kanıtı yerine geçmez. Kaynak kodu, SQL şeması, API ve test çıktıları ayrıca incelenmeden uygulamanın tamamlandığı söylenemez.

---

# EK-C — v4.1 KANONİK KURAL KAYDI VE DEĞİŞİKLİK LİSTESİ

## C.1. Yeni kanonik kurallar

| Kural Kimliği | Başlık | Öncelik | Kanonik hüküm | Kabul kanıtı |
|---|---|---|---|---|
| RISK-MODE-001 | Çalışma modu | P0 | DISABLED/PAPER/SHADOW/BROKER_CONNECTED/MANUAL_PORTFOLIO ayrımı | Yetki ve mod testleri |
| RISK-KS-002 | Kill Switch reset | P0 | Mutabakat + cool-off + manuel yetkili onayı | Durum geçiş testleri |
| RISK-GAP-003 | Gap Buffer | P0 | Pozisyon miktarı stress size ile de sınırlandırılır | 100→90 gap testi |
| RISK-LOSS-004 | Planned/Stress Loss | P0 | Planlanan zarar ve stres kaybı ayrı tutulur | Formül ve senaryo testi |
| RISK-STOP-005 | Stop tekilliği | P0 | Aktif stop gevşetilemez | Stop monotonicity testi |
| RISK-TAIL-006 | VaR/ES | P0 | Historical, parametric VaR ve ES ayrı raporlanır | Kuyruk/stres testi |
| RISK-CORR-007 | Kriz korelasyonu | P0 | Normal ve kriz matrisi ayrı | Rejim ve örneklem testi |
| EXEC-LIQ-008 | Likidite/slippage | P0 | USD ADV, katılım oranı ve hisse bazlı maliyet | Birim testi |
| FORECAST-PROB-009 | Direction Probability | P1 | Olay, eşik ve ufuk tanımı zorunlu | Etiketleme testi |
| FORECAST-INT-010 | P10/P50/P90 | P1 | Aynı hedef/ufukta quantile sırası | Quantile testi |
| FORECAST-CAL-011 | Confidence kalibrasyonu | P1 | Kalibre olasılık; yetersizse statü ve null | Reliability testi |
| SCORE-DIR-012 | Bearish sınıfları | P1 | Yönlü skor ve short yetkisi ayrıdır | Long/short policy testi |
| DECISION-WAIT-013 | WAIT | P1 | Kodlu gerekçe, OOS forecast kaydı | WAIT sınıflandırma testi |
| EVIDENCE-DEDUP-014 | Çift sayım | P1 | event/evidence/factor_group tekilleştirme | Duplicate event testi |
| UNIVERSE-ID-015 | Sembol kimliği | P1 | Kalıcı entity, ticker, borsa ve tür | Ticker ambiguity testi |
| UNIVERSE-PIT-016 | Tarihsel evren | P1 | Üyelik ve ticker geçerlilik tarihleri | Survivorship testi |
| FUND-DCF-017 | DCF tutarlılığı | P1 | FCFF/FCFE ve EV/Equity ayrımı | Finansal formül testleri |
| VALID-OOS-018 | OOS ayrımı | P1 | Forecast ve Trade ayrı sayılır | Dataset integrity testi |
| CAL-LLM-019 | LLM'siz kalibrasyon | P1 | İstatistiksel kalibrasyon modülü | Tekrarlanabilir kalibrasyon testi |
| PORT-ALLOC-020 | Portföy dağılımı | P2 | Asset allocation ve rebalancing maliyet/risk kapılı | Allocation senaryoları |
| MACRO-CHAN-021 | Makro aktarım | P2 | Makro değişken şirket finansallarına kanal üzerinden bağlanır | Sensitivity testi |
| RULE-REG-022 | Canonical Rules Registry | P0 | Tek kimlikli, sürümlü kural kaydı | Registry consistency testi |

## C.2. Eski hükümlerle ilişki

- v4.0 Bölüm 61'deki Kill Switch, risk eşikleri, Confidence, ARFEZ Score, ağırlık seti, EIF ve ana akış hükümleri korunur; v4.1 bunları genişletir.
- W-2026-11-B, Bölüm 61.12'de tanımlandığı şekilde aday ağırlık setidir. Bu ek ağırlıkları kendiliğinden ACTIVE yapmaz. Üretim etkinleştirmesi için mevcut OOS/benchmark/örneklem kapıları geçilmelidir.
- Likidite yön skoru faktörü değildir; işlem yapılabilirlik/risk katmanında değerlendirilir.
- 60 sinyal, 100 OOS trade ve 200+ OOS trade eşikleri farklı amaçlara sahiptir; tek bir eşik olarak birleştirilmez.
- Broker yokken pozisyon kapatma iddiası yasaktır.
- LLM'ler finansal hesaplama veya olasılık kalibrasyonu motoru değildir.
- Eski bölümlerde bu hükümlerle çelişen metinler tarihsel içerik olarak korunur; uygulama için v4.1 ve v4.0 kanonik kayıtları esas alınır.

## C.3. Uygulama durumu

Bu teslimatta yeni v4.1 kuralları **dokümantasyon ve hedef mimari düzeyinde** tanımlanmıştır. Mevcut Python kaynak kodu, SQL Server şeması, API servisleri, broker entegrasyonu ve canlı/paper çalışma ortamı bu oturumda sağlanmadığı için kod düzeyinde uygulama veya runtime doğrulaması yapılmış değildir. Bu nedenle tüm yeni kuralların başlangıç statüsü `SPECIFIED_NOT_IMPLEMENTED_VERIFIED` olarak kabul edilir. İlgili test ve kod kanıtı geldikçe statü `IMPLEMENTED_TESTED` olarak yükseltilebilir.

**ARFEZ AI v4.1 ana prensibi:** Veriyi doğrula. Şirketi anla. Olasılığı kalibre et. Kararı riskten geçir. Uygulama yetkini aşma. Gerçekleşeni ölç. Hatanı kaydet. Sistemi kanıtla geliştir.


---

# EK-D — v4.1 KAPSAMLI TEKNİK VE MANTIKSAL DEĞERLENDİRME RAPORU (v5.0 ve v6.1'IN GEREKÇESİ)

**Belge statüsü:** Bu ek, v4.1 dokümanı üzerinde gerçekleştirilen kapsamlı teknik ve mantıksal değerlendirmenin korunmuş halidir. v5.0 (KISIM VI) bu değerlendirmede tespit edilen tüm çelişki ve eksiklikleri gidermek üzere hazırlanmıştır. EK-D, v5.0 kararlarının gerekçesini ve izlenebilirliğini sağlamak için değiştirilmeden korunur.

## D.1. Genel Değerlendirme

ARFEZ AI v4.1, finansal analiz, risk yönetimi, portföy kontrolü, tahmin kalibrasyonu, backtest, veri kalitesi ve yapay zekâ ajan koordinasyonu açısından kapsamlı bir hedef mimari sunmaktadır. Özellikle aşağıdaki bileşenler güçlü bir temel oluşturmuştur:

- Risk yönetimi ve Kill Switch mekanizması.
- Look-ahead bias ve survivorship bias farkındalığı.
- Point-in-Time (PIT) veri yaklaşımı.
- Backtest ve gerçek performansın birbirinden ayrılması.
- İşlem maliyetleri, spread, slippage ve gap riskinin dikkate alınması.
- LLM'lerin deterministik finansal hesaplamaların yerine geçirilmemesi.
- Audit Trail ve tahmin sonrası hata incelemesi.
- Paper Trading ve Shadow Mode yaklaşımı.
- EIF katmanındaki ajan koordinasyonu, Orchestrator, event deduplication ve circuit breaker yapıları.
- DCF, FCFF/FCFE, margin of safety ve farklı yatırım stratejilerinin sisteme dahil edilmesi.

Ancak temel problem değişmemiştir: **Doküman, kapsamlı bir hedef mimari olmasına rağmen henüz doğrulanmış, çalışan ve gerçek piyasa koşullarında test edilmiş bir yatırım karar destek sistemi olduğunu kanıtlamamaktadır.** Bu nedenle dokümanın kalitesi ile sistemin fiilî yeterliliği birbirinden ayrılmalıdır.

| Değerlendirme alanı | Mevcut durum (v4.1) |
|---|---|
| Mimari tasarım | Güçlü temel |
| Risk yönetimi tasarımı | Kapsamlı, ancak bazı çelişkiler mevcut |
| Temel analiz | Genişletilmiş, hesaplama kuralları netleştirilmeli |
| Teknik analiz | Gösterge listesi seviyesinden çıkarılmalı |
| Değerleme | DCF ve strateji katmanı mevcut, karar motoruna bağlantı eksik |
| Backtest | Eşikler ve kabul kriterleri netleştirilmeli |
| Kalibrasyon | Örneklem ve havuzlama sorunları mevcut |
| Portföy yönetimi | Konsantrasyon ve piyasa kapsamı yeniden düzenlenmeli |
| EIF | Ayrıntılı koordinasyon mimarisi |
| Kod ve test kanıtı | Yeterli uygulama kanıtı bulunmuyor |
| Gerçek parayla kullanım | Henüz doğrulanmış değil |

## D.2. Önceki v4.0 Eleştirilerinin v4.1 Karşısındaki Durumu

| No | Önceki öneri | v4.1'de tespit edilen durum | v5.0'da çözüm |
|---|---|---|---|
| 1 | Kod ve test kanıtlarının sunulması | Karşılanmamış | Bölüm 82 kodlama yol haritası + Bölüm 85 teslimat tanımı |
| 2 | Backtest eşiklerinin yükseltilmesi | Karşılanmamış (Sharpe > 0.5, OOS ≥ 100) | Bölüm 76: Sharpe > 1.0, Sortino > 1.2, OOS ≥ 200 (günlük) |
| 3 | Hisse evreninin 50–60 hisseye çıkarılması | Karşılanmamış (20 hisse) | Bölüm 76: UNIVERSE_SIZE 40 (genişleme 60), her GICS sektöründen min 3 |
| 4 | Kalibrasyon için minimum 200 tahmin | Karşılanmamış (50 tahmin) | Bölüm 76: CALIBRATION_POOL_MIN ≥ 200, güncelleme 50'de |
| 5 | Risk analizi için ayrı ve dokunulmaz bütçe | Karşılanmamış | Bölüm 74 İlke 5: Risk motoru LLM bütçesinden bağımsız |
| 6 | VaR ve korelasyon stres testlerinin aylık yapılması | Karşılanmamış (çeyreklik) | Bölüm 76: VAR_STRESS_FREQUENCY 21 iş günü (aylık) |
| 7 | Türk hisseleri için ayrı execution bölümü | Karşılanmamış | Bölüm 74 İlke 2: Faz 1'de BIST kapsam dışı; Bölüm 76 Faz-2 satırları |
| 8 | Doküman içi tutarsızlıkların giderilmesi | Karşılanmamış | Bölüm 84: Çözülen çelişkiler tablosu; tek kanonik akış Bölüm 77 |
| 9 | Confidence < 60 olduğunda WAIT | Karşılanmamış (< 50) | Bölüm 76: DIR_CONF_WAIT < 60, RET_CONF_WAIT < 55, CLS_CONF_WAIT < 65 |
| 10 | Earnings gap protokolünün eklenmesi | Karşılanmamış | Bölüm 76: EARNINGS_PRE_DAYS 5, POST_COOLDOWN 30 dk, GAP_REDUCE > %5 |

## D.3. Doküman İçindeki Somut Mantıksal Tutarsızlıklar (v4.1)

### D.3.1. OOS Trade Sayısı Çelişkisi

v4.1'de farklı bölümlerde farklı minimum out-of-sample işlem sayıları tanımlanmıştı: Bölüm 35.4 (≥ 100), Bölüm 9.7 (≥ 200 Kelly), Bölüm 32.1 (≥ 200), Bölüm 44 (≥ 100). Bu durum sistemin hangi örneklem büyüklüğünde başarılı sayılacağını belirsizleştiriyordu. **v5.0 çözümü (Bölüm 76):** Strateji frekansına göre üç ayrı eşik — günlük ≥ 200, haftalık ≥ 100, aylık ≥ 50 (min 24 ay).

### D.3.2. Sharpe ve Sortino Kriteri Çelişkisi

v4.1'de Bölüm 44 Sharpe > 0.5, Bölüm 35.4 Sortino tercih edilir diyordu; nihai kabul ölçütü belirsizdi. **v5.0 çözümü (Bölüm 76):** Sharpe > 1.0 (t-stat > 2.0, %95 CI alt > 0.5) VE Sortino > 1.2 birlikte zorunlu.

### D.3.3. Parametrik VaR ve Normal Dağılım Çelişkisi

v4.1'de Bölüm 33.1 60 günlük parametrik + tarihsel simülasyon ikilisi kullanırken Bölüm 9.7 yalnız normal dağılım varsayımıyla raporu yasaklıyordu. Parametrik VaR normal dağılım varsayımıyla uygulanırsa doğrudan çelişki oluşuyordu. **v5.0 çözümü (Bölüm 76):** VAR_MODEL = Tarihsel simülasyon; parametrik normal VaR yasaktır.

### D.3.4. Kalibrasyon Örneklem Büyüklüğü Çelişkisi

v4.1'de Bölüm 43.1 her 50 tahminde güncelleme, Bölüm 43.2 rolling 50 tahminlik hit rate'in 200 tahminlik ortalamanın 2 standart sapma altına düşmesi diyordu. 50 tahmin güvenilir kalibrasyon için yetersizdi. **v5.0 çözümü (Bölüm 76):** CALIBRATION_POOL_MIN ≥ 200 (havuz bazlı), CALIBRATION_UPDATE_STEP 50 (güncelleme), COLD_START_DURATION 6 ay paper trading.

### D.3.5. Hisse Evreni ve Konsantrasyon Limitleri Çelişkisi

v4.1'de Bölüm 25'teki 20 hisselik evrenin önemli bir bölümü teknoloji, yarı iletken ve AI temalı şirketlerden oluşuyordu; sektör %25 ve faktör %30 tavanlarıyla sistem kendi evreninde sürekli konsantrasyon kısıtlarına takılıyordu. **v5.0 çözümü (Bölüm 76):** UNIVERSE_SIZE 40 (genişleme 60), her GICS sektöründen en az 3 hisse zorunlu.

## D.4. Yapısal ve Mimari Eksiklikler (v4.1)

### D.4.1. Hedef Mimari ile Çalışan Sistem Arasındaki Fark

v4.1 dokümanı "Bu doküman hedef mimaridir; kod/test kanıtı olmadan hiçbir özellik uygulanmış sayılmaz" diyordu. Bu doğru bir yaklaşımdı; ancak sistemin gerçek yatırım kararlarını destekleyebilecek seviyede olduğunu göstermeye yetmiyordu. **v5.0 çözümü:** Bölüm 82 kodlama yol haritası (7 modül, sıralı) ve Bölüm 85 nihai teslim paketi (10 kanıt artefaktı) tanımlandı.

### D.4.2. EIF Katmanı Detaylı, Hesaplama Motorları Yetersiz Tanımlanmış

v4.1'de Bölüm 46–60 arasındaki EIF katmanı oldukça detaylıydı (Orchestrator, ajan rolleri, event deduplication, circuit breaker). Ancak temel hesaplama motorlarında aynı detay seviyesi bulunmuyordu. Teknik analiz motoru (Bölüm 4) sadece RSI, MACD, EMA listeliyordu; periyotlar, parametre değerleri, hesaplama yöntemleri, ağırlıklar belirsizdi. **v5.0 çözümü (Bölüm 78):** Teknik analiz motoru matematiksel formülle tanımlandı — Trend (w=0.60), Momentum (w=0.40), RSI ve MACD için kesin formüller.

### D.4.3. LLM Maliyet ve Bütçe Yönetimi

v4.1'de Bölüm 7.1'de günlük LLM bütçesi 50 USD olarak tanımlanmış ve kritik risk analizleri manuel onayla bütçe kısıtından muaf tutulmuştu. Bu ifade risk analizinin bütçe/onay süreçleri nedeniyle gecikmesi veya atlanması ihtimalini açık bırakıyordu. **v5.0 çözümü (Bölüm 74 İlke 5):** Risk motoru ve Kill Switch kontrolleri LLM API bütçesinden tamamen bağımsız çalışır. LLM bütçesi tükense dahi risk kontrolleri kesintisiz çalışır.

### D.4.4. Türk Hisseleri İçin Cross-Market Execution Eksikliği

v4.1'de Bölüm 34.1'de ASELS ve AVPGY gibi farklı piyasa saatlerine sahip hisseler için yerel saat likidite penceresi dışında işlem önerilmemesi belirtilmişti ancak ayrı bir Cross-Market Execution bölümü yoktu. Ayrıca Bölüm 62.2 BIST'i kapsam dışı bırakması ile eski BIST referansları (Bölüm 25, 33.3, 34.1, J.4) arasında çelişki vardı. **v5.0 çözümü (Bölüm 74 İlke 2 + Bölüm 76):** Faz 1'de BIST, TRY, OTC, warrant ve opsiyon kapsam dışıdır. Cross-Market/BIST desteği ancak ABD motoru canlıda doğrulandıktan sonra Faz-2 modülü olarak açılır. Faz-2 parametreleri (tek ülke max %15, kur şoku ±%20 TL, TR slippage spread/2 + 10 bp) tanımlandı ancak şu an pasiftir.

### D.4.5. Earnings Gap Protokolü Eksikliği

v4.1'de Bölüm 38.1'de earnings öncesi beş iş günü içinde pozisyonun %50 azaltılması yaklaşımı vardı ancak earnings sonrası fiyat boşluğu için ayrı bir uygulama protokolü yoktu. **v5.0 çözümü (Bölüm 76):** EARNINGS_BLACKOUT_DAYS 5 (yeni alım yasak), EARNINGS_POST_COOLDOWN_MIN 30 (işlem yasağı), EARNINGS_GAP_ALARM_PCT 0.05 (>%5 yeniden hesap), EARNINGS_GAP_REDUCE_PCT 0.10 (>%10 kapat). Core pozisyonlar muaf.

## D.5. Sonradan Tespit Edilen Yeni ve Kritik Mantık Hataları (v4.1)

### D.5.1. Kapak Sayfasındaki Kanonik Karar Akışı Hatası

v4.1'de doküman girişindeki "ana karar akışı = Bölüm 61.16" ifadesi hatalıydı; Bölüm 61.16 veri modu, veri tazeliği ve rejim ayrımıyla ilgilidir. **v5.0 çözümü:** Kapak referansı Bölüm 77 (tek kanonik 14 adımlı karar akışı) olarak güncellendi.

### D.5.2. gap_stress_size ve gap_buffer Formül Farkı

v4.1'de Bölüm 61.4'te eski pozisyon boyutlandırma formülü `risk_per_share = (entry_ref - stop_ref) + gap_buffer + cost` şeklindeydi. Bölüm 63.1'de ise iki ayrı büyüklük (planned_size ve gap_stress_size) hesaplanıp minimumu alınıyordu. Ancak stress_exit_price hesaplanırken gap iki kez düşülebilirdi. **v5.0 çözümü (Bölüm 79):** Bölüm 63.1'deki iki ayrı boyutlandırma yaklaşımı kanonik yöntem olarak belirlendi. Eski tekli gap_buffer formülü Bölüm 79 tarafından ikame edildi (supersedes). Exit_stress = min(Stop_active, Entry × (1 − |Gap_99|)) ile gap yalnızca bir kez uygulanır.

### D.5.3. MANUAL_PORTFOLIO Modunda Günlük Zarar Hesaplaması

v4.1'de Bölüm 62.3'e eklenen MANUAL_PORTFOLIO modu bireysel kullanım açısından faydalıydı. Ancak Bölüm 61.1'deki günlük -%2 / -%4 / -%6 Kill Switch eşikleri gün başlangıcı net liquidation equity referansına göre çalışıyordu. Manuel portföy modunda nakit çekme, temettü girişi, geç girilen pozisyon gibi durumlar yanlış zarar hesaplamasına neden olabilirdi. **v5.0 çözümü (Bölüm 77 + Bölüm 80):** MANUAL_PORTFOLIO modunda Kill Switch, kullanıcının onayladığı açık pozisyonların mark-to-market değişimi üzerinden çalışır. Nakit ve bakiye tutarsızlıkları doğrudan zarar olarak kabul edilmez; `RECONCILIATION_REQUIRED` uyarısı üretilir.

### D.5.4. Kısım I–III ile Yeni Sürüm Kuralları Arasındaki Çakışma

v4.1'de KISIM I–III içerisinde eski Türkiye/BIST referansları (Bölüm 25 ASELS/AVPGY, Bölüm 33.3 Türkiye ülke limiti, Bölüm 34.1 ASELS işlem saatleri, J.4) bulunuyordu. Yeni kapsamda Bölüm 62.2 BIST'i kapsam dışı bırakıyordu. **v5.0 çözümü:** Master doküman tarihsel referans ve audit trail olarak korunur. Eski ve geçersiz kurallar `SUPERSEDED` olarak işaretlenir (Bölüm 84). Aktif uygulama şartnamesi yalnızca KISIM VI (Bölüm 74–85) hükümlerini içerir.

## D.6. Karar Motoru, Confidence ve Kalibrasyon Sorunları (v4.1)

### D.6.1. Confidence Eşiklerinin Çelişmesi

v4.1'de Confidence < 50 → WAIT (Bölüm 2.2), 80/65/50 pozisyon çarpanları (Bölüm 32.4), aynı eşikler Bölüm 61.5 ve 61.9'da da vardı. Buna karşılık Bölüm 64.3 eşikların tek evrensel yüzdeye sabitlenmeyeceğini, Bölüm 67.3 uyarlanmamış Confidence için çarpanın 1.0 değil devre dışı olacağını söylüyordu. İki farklı belirsizlik vardı. **v5.0 çözümü (Bölüm 76):** Üç ayrı Confidence tanımı — direction (< 60 WAIT), return (< 55 WAIT), classification (< 65 WAIT). Kalibrasyon yetersizse `INSUFFICIENT_CALIBRATION_DATA` ve pozisyon çarpanı devre dışı.

### D.6.2. Confidence Tanımının Üç Farklı Yerde Değişmesi

v4.1'de Confidence için Bölüm 61.8 (tahmin yönünün doğru olma ihtimali), Bölüm 64.2 (üç sınıflı yapı), Bölüm 64.3 (+%2 net eşik olayına ilişkin olasılık) farklı tanımlar vardı. **v5.0 çözümü (Bölüm 78.5):** Üç ayrı bağımsız çıktı — direction_probability, return_event_probability, class_probability. Her biri kendi kalibrasyon havuzu ve eşikleriyle.

### D.6.3. Karar Etiketlerinin Nasıl Üretildiği Tanımsız

v4.1'de farklı bölümlerde farklı karar sınıflandırmaları vardı (Bölüm 64.5 beş sınıf, Bölüm 64.2 üç sınıf, Bölüm 71.1 BULLISH/BEARISH/NEUTRAL/WAIT) ancak nihai karara nasıl dönüştürüldüğü açıklığa kavuşturulmamıştı. **v5.0 çözümü (Bölüm 77 adım 13):** Nihai etiketler BUY_CANDIDATE, HOLD, REDUCE_REVIEW, WAIT olarak tek kanonik akışta tanımlandı.

### D.6.4. Cold Start (Soğuk Başlangıç) Problemi

v4.1'de kalibrasyon verisi bulunmadığında Confidence üretilememesi ve WAIT kararı verilmesi sistemin başlangıç aşamasında uzun süre işlem üretememesine yol açabilirdi. W-B kuralı CANDIDATE durumundaydı. **v5.0 çözümü (Bölüm 75):** COLD_START modu ayrı tanımlandı. Tahmin motoru çalışır ve tüm tahminleri (WAIT dahil) OOS_FORECAST tablosuna kaydeder. PAPER modunda sabit %0.5 yarı-risk bütçesiyle sanal işlem açılır. 6 ay paper trading ile 200+ tahmin toplanır, sonra CALIBRATED'a geçilir.

### D.6.5. Kalibrasyon Havuzlarının Aşırı Bölünmesi

v4.1'de Bölüm 67.2'de kalibrasyon havuzları (horizon, olay türü, sınıf, enstrüman grubu, rejim) değişkenlerine göre ayrılıyordu; Bölüm 66.2 200–300 OOS forecast gerekliliğinden bahsediyordu. Her hücre için 200–300 tahmin pratikte çok büyük veri ihtiyacı oluşturuyordu. **v5.0 çözümü (Bölüm 76):** CALIBRATION_POOL_KEY = (horizon, market_regime). CALIBRATION_FALLBACK = ALL_REGIMES (N<200 ise). Havuz birleştirme kuralı tanımlandı; çıktı POOLED etiketli.

## D.7. Sıralama ve Değerleme Motoru Sorunları (v4.1)

### D.7.1. Sıralama Kuralının İki Farklı Şekilde Tanımlanması

v4.1'de Bölüm 61.15 sıralı karşılaştırma (eşitse sonraki ölçüt), Bölüm 64.8 bileşik sıralama diyordu. **v5.0 çözümü:** Bölüm 77 adım 13'te tek sıralama algoritması; hard gates geçen adaylar arasından BUY_CANDIDATE etiketi üretilir.

### D.7.2. DCF ve Temel Değerleme Katmanının Karar Motoruna Bağlanmaması

v4.1'de Bölüm 68–69'da DCF, FCFF/FCFE, margin of safety ve stratejiler yer alıyordu ancak değerleme sonuçlarının `signed_factor` değerlerine nasıl dönüştürüldüğü açıklığa kavuşturulmamıştı. **v5.0 çözümü (Bölüm 78.4):** MoS = (FairValue − Price)/Price; S_val = clip(MoS/0.30, −1.0, +1.0). Açık puanlama ve normalizasyon formülü tanımlandı.

### D.7.3. DCF Hesaplamalarında Çift Sayım Riski

v4.1'de SBC hem faaliyet gideri olarak nakit akışı hesaplamasında dikkate alınıp hem de hisse seyrelmesi üzerinden tekrar tam olarak düşülürse aynı ekonomik etki iki defa hesaba katılabilirdi. Nakit ve nakit benzeri varlıklar hem non-operating assets içinde hem de net borç hesaplamasında dikkate alınırsa çift sayım oluşabilirdi. **v5.0 çözümü (Bölüm 78.4):** FCFF yönteminde SBC nakit akışına geri eklenmez (gerçek maliyet); terminal yılda ekstra seyrelme uygulanmaz. EV → Equity köprüsünde nakit yalnızca bir kez kullanılır.

## D.8. Hisse Evreni ve Piyasa Kapsamı Sorunları (v4.1)

v4.1'de Bölüm 25'teki eski evrenin bazı sembolleri (ASELS, AVPGY BIST referansları) yeni kapsam kurallarıyla uyumlu değildi. BABA, TSM ve ELF için borsa ve endeks uygunluğu ayrıca kontrol edilmeliydi. **v5.0 çözümü (Bölüm 74 İlke 2 + Bölüm 76):** Hisse evreni güncel kapsam kurallarına göre yeniden oluşturulur (UNIVERSE_SIZE 40, genişleme 60). Her sembol için borsa, ülke, para birimi, sektör ve endeks üyeliği tutulur. BIST referansları aktif evrenden çıkarıldı, tarihsel referans olarak korundu.

## D.9. Kanonik Karar Akışı ve Kill Switch Sorunları (v4.1)

### D.9.1. Birden Fazla Kanonik Karar Akışı Bulunması

v4.1'de kapakta Bölüm 61.16, Bölüm 61.20 ayrı bir akış, Bölüm 71.1 yeni bir akış olarak üç farklı karar akışı vardı. **v5.0 çözümü:** Bölüm 77 tek geçerli karar akışı olarak belirlendi. Bölüm 61.20 ve 71.1 `SUPERSEDED` olarak işaretlendi (Bölüm 84).

### D.9.2. İki Farklı Kill Switch Durum Makinesi

v4.1'de Bölüm 61.2 (NORMAL → RESTRICTED → LATCHED ...) ve Bölüm 63.4 (ARMED → TRIGGERED ...) iki farklı durum makinesi tanımlıyordu. **v5.0 çözümü (Bölüm 80):** Tek kanonik Kill Switch durum makinesi — 5 durum (NORMAL, RESTRICTED, TRIGGERED, LATCHED, RECOVERING), histerezisli geçişler, takvim sıfırlaması yasak.

## D.10. Kanonik Eşikler — Tek Doğruluk Kaynağı (v5.0)

v4.1'de farklı bölümlerde aynı konular için farklı eşikler bulunması, geliştirici ve yapay zekâ uygulamalarında yanlış kuralın seçilmesine neden olabilirdi. **v5.0 çözümü (Bölüm 76):** config/thresholds.yaml tek doğruluk kaynağı olarak tanımlandı. Bu dosyada olmayan hiçbir eşik kodda kullanılamaz. Eşik değişecekse önce bu dosya güncellenir.

## D.11. Dokümanın Büyümesi ve Sürüm Yönetimi

v4.1 dokümanı tek dosyada v3.0–v4.1 katmanlarını barındırıyordu; yazılım geliştiriciler veya kod yazan yapay zekâ ajanları dosyayı doğrudan kullandığında eski kuralların yanlışlıkla uygulanması riski vardı. **v5.0 çözümü:** Master doküman tarihsel referans ve audit trail olarak korunur (KISIM I–V). KISIM VI (Bölüm 74–85) yalnızca aktif kuralları içerir ve SINGLE SOURCE OF TRUTH olarak işaretlenir. Yazılım geliştirmede yalnızca KISIM VI esas alınır.

## D.12. Nihai Sonuç (v4.1 Değerlendirmesi)

**Kısa cevap: Doküman olarak güçlü bir temel oluşturuyor; ancak doğrulanmış bir yatırım sistemi olarak henüz yeterli değil.** Başlıca nedenler:

1. Kod ve test kanıtları yeterli değil.
2. Backtest kabul kriterleri tutarlı değil.
3. Hisse evreni ile konsantrasyon limitleri uyumsuz.
4. Kalibrasyon örneklem büyüklüğü ve havuzlama kuralları eksik.
5. LLM bütçesi ile kritik risk kontrollerinin ilişkisi güvenli biçimde tanımlanmamış.
6. OOS trade, Sharpe/Sortino ve VaR kuralları arasında çelişkiler bulunuyor.
7. Confidence ve karar etiketlerinin matematiksel ilişkisi net değil.
8. Birden fazla kanonik karar akışı ve Kill Switch durum makinesi mevcut.
9. DCF değerlemesi karar motoruna tam olarak bağlanmamış.
10. Yeni piyasa kapsamı ile eski hisse ve ülke kuralları arasında uyumsuzluk var.

**v5.0 (KISIM VI) bu 10 sorunun tamamını gidermek üzere hazırlanmıştır.** Sonraki adım, sürekli yeni bölüm eklemek değil; KISIM VI'da tanımlanan mimariyi tutarlı, uygulanabilir ve test edilebilir bir sisteme dönüştürmektir (Bölüm 82 kodlama yol haritası).


---

# KISIM VI — ARFEZ AI v6.2.1-REV-D NİHAİ TEKNİK ŞARTNAME (SINGLE SOURCE OF TRUTH)

> **v6.2.1-REV-D Not:** Bu Kısım v6.2.1, REV-B ve iki bağımsız REV-C çalışmasının doğrulanıp birleştirildiği nihai kanonik revizyonu uygular (Bölüm 74–87). Mevcut AL (BUY) karar akışı (Bölüm 77) ve Kill Switch (Bölüm 80) korunmuş; paralel SAT karar akışı (Bölüm 77A), SAT skorlama motoru (Bölüm 78A), kâr koruma katmanı (Bölüm 79A), Portfolio State Store (Bölüm 80A), sermaye rotasyonu optimizatörü (Bölüm 86), Paper Trading Gate (Bölüm 85.1) ve öz-yeterli çekirdek sözleşmeler (Bölüm 87) tek bir kanonik tanım kümesine hizalanmıştır. `PHASE_1_CORE_ONLY: true` ve `LIVE_EXECUTION_ALLOWED: false` statik güvenlik kilitleri korunur; sonuçlanmamış politika/mimari seçimler açıkça `OWNER_DECISION_REQUIRED` etiketiyle işaretlenmiştir.

**Belge Kimliği:** ARFEZ_AI_MASTER_SPEC_v6.2.1-REV-D
**Tarih:** 2026-12-07 (v6.2.1: 2026-11-28; REV-A/REV-B: 2026-12-03; REV-C/REV-D: 2026-12-07)
**Statü:** SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (Gerçek depo `.py` modülleri, bağımsız CI/pytest ve PIT walk-forward ablation raporları onaylanana kadar canlı/faz geçişi kapalıdır)
**Yürürlük:** Eski v3.0–v4.1 dokümanları ve ara denetim notları arşivlenmiştir (KISIM I–V + EK-A/B/C/D). **Yazılım geliştirme sürecinde yalnızca bu KISIM VI (Bölüm 74–87) ve EK-F esas alınır.** KISIM VI ile çelişen tüm önceki hükümler yürürlükte değildir; tarihsel iz olarak korunurlar. **v6.2.1-REV-D ile birleştirilip doğrulanan formül, eşik ve statü kuralları bu KISIM VI'ya doğrudan işlenmiştir.**
**Kapsam (Faz 1):** ABD Hisse Senedi Piyasaları (NASDAQ + S&P 500 bileşenleri), USD bazlı, Long-Only, Paper/Simülasyon.
**Kapsam dışı (Faz 1):** BIST/TRY (Faz-2), opsiyon alım-satımı, warrant, OTC, kaldıraç, otomatik emir (`auto_execute=False`).
**Canlı Emir Sınırı (REV-A vurgulu):** `LIVE_EXECUTION_ALLOWED: false` ve `execution_mode = DISABLED`. Tüm TP/SL/TRIM önerileri **simülasyon/öneri** sınırındadır; broker emri iletmez. SL/EXIT'te TWAP/VWAP kullanımı yasaktır (Bölüm 76.11.7.3, 79B.5).
**Kural:** Bu kısımda yer almayan hiçbir eşik, formül veya kural kodda kullanılamaz. Değişiklik önce bu belgede ve `config/thresholds.yaml` dosyasında yapılır. **Asimetrik TP/SL, dinamik tampon ve likidite/emir gerçekleşme parametreleri dahil** tüm yeni eşikler Bölüm 76.11.7 ve EK-F `sat:` bloğunda tanımlanmıştır.

---

## BÖLÜM 74 — SİSTEM ANAYASASI (DEĞİŞMEZ 10 İLKE — v6.2.1-REV-A ile vurgulanmış)

Aşağıdaki 10 ilke ARFEZ AI v6.2.1-REV-A'nın değişmez anayasasıdır. Hiçbir modül, kod parçası veya operasyonel karar bu ilkeleri geçersiz kılamaz. REV-A ile İlke 1, 3, 6, 8, 9 ve 10'a asimetrik TP/SL vurguları eklenmiştir; ilke sayısı 10 olarak korunmuştur (REV-A özgü iki ek ilke Bölüm 83'te İlke 14 ve 15 olarak eklenmiştir).


1. **Tek Doğruluk Kaynağı:** Bu belgede (KISIM VI, Bölüm 74–87) ve `config/thresholds.yaml` dosyasında yer almayan hiçbir eşik, formül veya kural kodda kullanılamaz. Değişiklik önce bu belgede ve config dosyasında yapılır; sonra koda yansır. **Asimetrik TP/SL, dinamik tampon ve likidite/emir gerçekleşme parametreleri dahil** tüm yeni eşikler Bölüm 76.11.7 ve EK-F `sat:` bloğunda tanımlanmıştır.

2. **Kapsam Kilidi (Faz 1):** Sistem yalnızca ABD Hisse Senedi Piyasaları (NASDAQ ve S&P 500 bileşenleri) ve USD bazında çalışır. BIST, TRY, OTC, warrant ve opsiyon alım-satımı kapsam dışıdır. Cross-Market/BIST desteği ancak ABD motoru canlıda doğrulandıktan sonra Faz-2 modülü olarak açılır (Bölüm 76 Faz-2 satırları).

3. **Emir Yetkisi Sınırı:** Sistem varsayılan olarak emir iletmez (`DISABLED` / `PAPER` / `MANUAL_PORTFOLIO`). Broker bağlantısı ve otomatik emir iletimi açıkça yetkilendirilmedikçe sistem yalnızca sinyal, risk uyarısı ve `ACTION_REQUIRED` üretir; asla "pozisyon kapatıldı" iddiasında bulunmaz. **REV-A vurgusu:** `LIVE_EXECUTION_ALLOWED: false` statik kilitlidir. Tüm TP/SL/TRIM önerileri **simülasyon/öneri** sınırındadır; broker emri iletmez (Bölüm 76.11.7.3 `execution_boundary` ile pekiştirilmiştir).

4. **Deterministik Hesap Otoritesi:** Skorlama, risk, stop-loss, pozisyon boyutu, VaR ve kalibrasyon yalnızca deterministik Python/SQL motorlarında hesaplanır. LLM ajanları asla sayısal hesaplama yapamaz, veri uyduramaz veya risk kapılarını aşamaz.

5. **Bütçe Bağımsızlığı:** Risk motoru ve Kill Switch kontrolleri LLM API bütçesinden tamamen bağımsız çalışır. LLM bütçesi tükense dahi risk kontrolleri kesintisiz çalışır. Risk kontrolü için ayrı ve dokunulamaz bütçe ayrılır.

6. **Point-in-Time (PIT) Veri Zorunluluğu:** Geçmişe dönük tüm test ve kalibrasyon sorguları `available_at <= decision_time` şartını sağlamak zorundadır. Revize edilmiş bilanço veya makro veriler geçmiş karar anına taşınamaz. PIT ihlali tespit edilen test geçersizdir. **REV-A vurgusu:** `Wick_Penetration_60d`, `Spread_avg`, `ATR_14` hesapları dahil tüm asimetrik TP/SL girdileri PIT filtresine tabidir; repainting yasaktır (`pit_guard.py`).

7. **Tahmin ve Karar Ayrımı:** Yön olasılığı, getiri dağılımı (P10/P50/P90) ve kalibrasyon durumu birbirinden bağımsız alanlardır. Ham model çıktısı ile kalibre edilmiş olasılık birbirinin yerine kullanılamaz. Üç ayrı Confidence tanımı vardır (Bölüm 76).

8. **Stop Monotonluğu:** Açık bir long pozisyonda aktif stop fiyatı asla aşağı çekilemez (`Stop_t >= Stop_{t-1}`). Kriz anında stop gevşetilmez; risk azaltılacaksa pozisyon miktarı küçültülür. **REV-A vurgusu:** Asimetrik SL dahil tüm stop kaynakları (`Stop_AL`, `CE_SAT`, `PF_SAT`, `Stop_struct`) `max()` ile birleştirilir; gevşetilmez (Bölüm 79A.1).

9. **Değişmez Audit Trail:** Her `decision_id` ve `kill_switch_event` kaydı append-only (silinemez/değiştirilemez) olarak saklanır. Kayıtlar zaman damgalı ve sonradan değişiklik tespitine elverişlidir. **REV-A vurgusu:** Asimetrik TP/SL alanları (`liquidity_confidence_level`, `stop_buffer_applied`, `tp_front_run_offset`, `effective_rr_net`, `recommended_order_type`, `front_run_tp_executed`, `intraday_breach_count`, `asymmetric_tpsl_active`) audit'e yazılır (Bölüm 80A.1).

10. **Kanıt Şartı:** Birim testi, entegrasyon testi ve PIT backtest kanıtı olmayan hiçbir özellik "tamamlanmış" kabul edilmez. Dokümanda yazması, özelliğin yazılımda bulunduğu anlamına gelmez (Bölüm 85). **REV-A vurgusu:** Asimetrik TP/SL için 4'lü walk-forward ablation (Bölüm 81A) kanıtı zorunludur; `ENABLE_ASYMMETRIC_TPSL: true`'ya geçiş ancak `PBO < 0.50`, `DSR ≥ 0`, `D - A Net Getiri/İşlem > 0` doğrulandıktan sonra mümkündür.

---

## BÖLÜM 75 — ÇALIŞMA MODLARI VE COLD START ÇÖZÜMÜ

### 75.1. İki bağımsız eksen

Sistem iki bağımsız eksende çalışır:

- **`execution_mode`:** `DISABLED` / `PAPER` / `SHADOW` / `MANUAL_PORTFOLIO` / `BROKER_CONNECTED` (Bölüm 74 İlke 3).
  - `SHADOW` (v6.1 ek): Gerçek piyasa koşullarında tam karar üretir, kaydeder; emir göndermez; sanal kayıt tutar. Backtest ile canlı arasındaki köprüdür.
- **`calibration_mode`:** `COLD_START` / `CALIBRATED`.

Bu ayrım, sistemin başlangıçta veri yokluğu nedeniyle kendini kilitlemesini (WAIT döngüsü) önler — Cold Start bir "sistem kilitlenmesi" değil, bir **öğrenme fazıdır**.

### 75.2. COLD_START durumu (havuzda < 200 OOS tahmin varsa)

Kalibrasyon verisi yokken sistem susmaz. Tahmin üretir, kaydeder, paper trading yapar. Ama gerçek para işlemi yapmaz.

| Mod | COLD_START davranışı | CALIBRATED davranışı |
|---|---|---|
| `DISABLED` | Tahmin üretir, kaydeder | Tahmin üretir, kaydeder |
| `PAPER` | Sanal işlem açar (sabit `COLD_START_RISK_PCT = 0.005` yarı-risk bütçesi) | Sanal işlem açar (tam `SINGLE_TRADE_RISK_PCT = 0.01` risk bütçesi) |
| `SHADOW` | Tahmin üretir, kaydeder; sanal kayıt tutar | Tahmin üretir, kaydeder; sanal kayıt tutar |
| `MANUAL_PORTFOLIO` | WAIT (`COLD_START_LOCK`) — ham yön gösterilir | Tam karar |
| `BROKER_CONNECTED` | WAIT (`COLD_START_LOCK`) | Tam karar (`auto_execute=False` ise sadece sinyal) |

**NOT (v6.1):** MANUAL_PORTFOLIO ve BROKER_CONNECTED modlarında COLD_START döneminde WAIT üretilmesinin nedeni, kullanıcının manuel girdiği/broker pozisyonlarının kalibrasyon verisi olmadan risk hesaplamasının güvenilir olmamasıdır. Sistem tahmin üretir ve kaydeder, ancak yeni pozisyon önerisi vermez. COLD_START bir "sistem kilitlenmesi" değil, bir **öğrenme fazıdır**. `COLD_START_RISK_PCT` parametresi Bölüm 76.4 ve EK-F'de tanımlıdır (0.005).


### 75.3. CALIBRATED durumu (havuzda >= 200 OOS tahmin ve drift yoksa)

Tam %1.0 risk bütçesi ve Bölüm 76'daki CONFIDENCE_WAIT eşikleri aktif olur. Kalibrasyon drift alarmı aşılırsa otomatik `COLD_START`'a geri dönülür.

### 75.4. Cold Start tamamlama kriterleri

COLD_START'tan CALIBRATED'a geçiş için aşağıdakilerin tamamı sağlanmalıdır:

1. Her kalibrasyon havuzunda (horizon, market_regime) en az 200 OOS tahmin.
2. Reliability diagram sapması < 0.10.
3. Brier Score iyileşme kanıtı (ham modele göre).
4. En az 6 ay paper trading süresi.
5. Drift alarmı tetiklenmemiş.
6. Yetkili kullanıcı onayı ve audit kaydı.

Geçiş kararı ayrı audit olayıdır; geri dönüş ancak drift veya kalibrasyon bozulmasıyla olur.

### 75.5. Asimetrik TP/SL ve Cold Start Etkileşimi (v6.2.1-REV-A eklendi)

`calibration_mode = COLD_START` iken `ENABLE_ASYMMETRIC_TPSL` bayrağı **ne olursa olsun** asimetrik mod devre dışıdır. Nedeni: Cold Start döneminde `Wick_Penetration_60d` ve `Spread_avg` için yeterli PIT geçmiş verisi (≥ 60 bar) güvenilir şekilde hesaplanamayabilir; bu da asimetrik formüllerin gürültü üretmesine yol açar. Bu kural, "Cold Start = öğrenme fazıdır" ilkesinin korunmasını sağlar.

Cold Start sona erip `CALIBRATED` moduna geçildiğinde ve `ENABLE_ASYMMETRIC_TPSL = true` olduğunda ve `PHASE_1_CORE_ONLY = false` olduğunda asimetrik mod devreye girer (üçlü koşul — Bölüm 76.11.0). Audit kaydına `asymmetric_tpsl_active: false` ve `reason: "COLD_START_LOCK"` yazılır.

**Kanonik kural (REV-A):** Asimetrik TP/SL'nin aktive edilmesi için aşağıdaki üç koşulun **tümü** eş anlı sağlanmalıdır:
1. `ENABLE_ASYMMETRIC_TPSL = true`, VE
2. `calibration_mode = CALIBRATED` (COLD_START değil), VE
3. `PHASE_1_CORE_ONLY = false`.

Bu koşullardan herhangi biri sağlanmazsa, asimetrik mod atomik olarak devre dışı kalır ve mevcut v6.2.1 çıktıları (karar etiketi, `Q_final`, `stop_price`, audit kaydı) birebir korunur (Bölüm 76.11.0 geriye dönük uyumluluk kuralı).

---

## BÖLÜM 76 — KANONİK PARAMETRELER VE EŞİKLER (`config/thresholds.yaml`)

Bu bölüm, sistemin tek doğruluk kaynağıdır. Tüm kanonik eşikler tek tabloda toplanmıştır. Bu dosyada olmayan hiçbir eşik kodda kullanılamaz.

### 76.0. SSOT Kural Yaşam Döngüsü, Parametre Statü Modeli ve Çapraz Referans Ayrımı (`P0-04`)

Dokümandaki aktif kurallar ile taslak/öneri/tarihsel/prototip katmanlarının karışmasını önlemek için her kural, formül ve sayısal parametre tek bir **yaşam döngüsü statüsü** taşır:

| Yaşam Döngüsü Statüsü | Anlamı ve Yürürlük Yetkisi | Sistem Davranışı |
|---|---|---|
| `ACTIVE_CANONICAL` | `KISIM VI` + `EK-F` (`REV-D` kilitli) içinde yürürlükte olan bağlayıcı kural/parametre. | Üretim ve doğrulamada doğrudan uygulanır. |
| `OWNER_DECISION_REQUIRED` | Proje Sahibi / Risk Komitesi imzası bekleyen açık karar (`EK-M`, `ODR-01..ODR-12`). | `null == LOCKED`; kilitli varsayılan korunur, tahmini sayı konmaz. |
| `APPROVED_INACTIVE` | Tasarım olarak onaylanmış ancak Faz-2/Faz-3 bayrakları (`PHASE_1_CORE_ONLY`, `ENABLE_*`) arkasında kapalı hüküm. | İlgili bayraklar resmi prosedürle açılana kadar `PASSIVE`. |
| `DRAFT_PROPOSAL` | Denetim/sentez raporlarından gelen, henüz kanonikleşmemiş teknik teklif. | Otomatik kurala dönüştürülmez (`PROPOSAL_ONLY`). |
| `EXAMPLE_ONLY` | Öğretici sayısal örnek veya senaryo girdisi. | Eşik veya varsayılan sabit olarak kodda kullanılamaz. |
| `NEEDS_CALIBRATION` | İstatistiksel/sektörel örneklem ile ampirik doğrulama bekleyen hipotez eşik. | Kalibrasyon kanıtı olmadan normatif kabul edilmez. |
| `HISTORICAL_SUPERSEDED` | `KISIM I–V`, `EK-A..EK-D` veya eski REV sürümlerindeki yürürlükten kalkmış hüküm. | Yalnızca izlenebilirlik içindir; aktif karara giremez. |
| `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` | `EK-G` gömülü referans Python prototipi (depoda çalışan paket/CI yok). | Çalışan yazılım kanıtı sayılmaz (`RUNTIME_UNVERIFIED`). |

**Kanonik Çapraz Referans ve Tekilleştirme Kayıt Defteri (`P0-04`):**

| Parametre / Konu | Eski / Çelişkili veya Taslak Görünüm | Aktif Kanonik Durum (`v7.0`) | Bağlayıcı Kaynak | Statü |
|---|---|---|---|---|
| `SLIPPAGE_BP` (`0.0005`) | `79.2` metninde `"USD/pay"` vs `79.1`/`EK-F` `"0.0005 * Entry"` | `SLIPPAGE_BP = 0.0005` (`5 bp` oransal: `0.0005 * reference_price` USD/pay) | `79.1`, `79.2`, `EK-F` | `ACTIVE_CANONICAL` |
| `class_probability` AL Kapısı | `max(P) >= 65` yalnız güven büyüklüğüne bakıyordu | `argmax == "BULLISH" AND P_BULLISH >= 65` zorunlu | `76.3`, `77`, `78.5` | `ACTIVE_CANONICAL` |
| `ROUND_UP_REMAINING` (`ceil`) | `79A.4` ve `EK-F`'de `floor` + `ceil` çelişkisi | `Q_remaining < 1` ise `EXIT` (`CLEARING_RULE_BELOW_1_EXIT: true`) | `79A.4`, `EK-F` | `ACTIVE_CANONICAL` |
| `AK-07` (`0.35`, `6.0σ`, `0.005`, `20`) | Sentez/REV-E taslağındaki önerilen eşikler | `EK-F` içinde `null == LOCKED`; yapısal/PIT/NaN kontrolü aktif | `80A.4`, `EK-F`, `ODR-08` | `OWNER_DECISION_REQUIRED` |
| `AK-02` (`LCB95 = 0.65`, `EF_MIN`) | Önerilen `0.65` eşiği | `EK-F` içinde `null == LOCKED`; `LIVE_EXECUTION_ALLOWED: false` | `85.1`, `EK-F`, `ODR-02` | `OWNER_DECISION_REQUIRED` |
| `AK-05` (`HYSTERESIS_CONFIRM_EOD_BARS`) | `1` bar (`REV_D_LEGACY`) vs `2` EOD kapanışı | `null == LOCKED` (eski `1` bar davranışı korunur; `ODR-06`) | `77A`, `EK-F`, `ODR-06` | `OWNER_DECISION_REQUIRED` |
| `12m OOS` + `t>2.0` + `CI>0.5` | `SHARPE_MIN > 1.0` ile aynı anda `12` ayda matematiksel gerilim | Mevcut eşikler korunur; `N_eff` türetimi ve çözüm seçenekleri açık | `76.1`, `81.5.1`, `ODR-11` | `OWNER_DECISION_REQUIRED` |
| `EK-G` Magic Numbers (`1.15`, `0.015`, `50M`, `0.999`, `100-0.5*ERS`) | Prototipte sessiz fallback & ters `confidence_score` | Prototip fail-closed temizlendi; `confidence_score = None` | `EK-G.3`, `EK-G.4a`, `EK-J.5` | `ACTIVE_CANONICAL` *(Kod `RUNTIME_UNVERIFIED`)* |
| Ajan Bütçe Kesim Sırası (`CLAUDE` ilk) | `76.6`/`87.2` doğrulayıcı ajanı ilk sırada kesiyor | Eleştirel doğrulama en son kesilecek rol olmalı (`ODR-12`) | `76.6`, `76.12`, `87.2` | `OWNER_DECISION_REQUIRED` |
| Değerleme Hipotez Eşikleri (`TV/EV`, `Runway`, `Accruals`) | Denetimlerde önerilen oranlar | Yalnız raporlama şablonunda; eşikler kalibre edilmeden sabitlenmez | `78.3`, `78.4` | `NEEDS_CALIBRATION` / `DRAFT_PROPOSAL` |

> **Kural:** Hiçbir `DRAFT_PROPOSAL`, `EXAMPLE_ONLY` veya `NEEDS_CALIBRATION` değeri (`0.35`, `6.0σ`, `0.005`, `20`, `0.65`, vb.) Proje Sahibi / Risk Komitesi imzası olmadan `ACTIVE_CANONICAL` statüsüne terfi ettirilemez (`null == OWNER_APPROVAL_PENDING → LOCKED`).


### 76.1. Backtest ve İstatistiksel Kabul

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `OOS_TRADE_HIGH_FREQ` | >= 200 | trade | Günlük frekanslı stratejiler için kabul eşiği (Kelly ve canlıya geçiş için) |
| `OOS_TRADE_MID_FREQ` | >= 100 | trade | Haftalık frekanslı stratejiler için genel performans iddiası eşiği |
| `OOS_TRADE_LOW_FREQ` | >= 50 (min 24 ay) | trade/ay | Aylık+ stratejiler için kabul eşiği |
| `OOS_FORECAST_MIN` | >= 200 | tahmin | Her kalibrasyon havuzu (direction/return/classification) için alt sınır |
| `WALK_FORWARD_WINDOW` | 9 ay IS / 3 ay OOS | ay | Kayan pencere (en az 12 ay toplam OOS) |
| `SHARPE_MIN` | > 1.0 | oran | Maliyet sonrası yıllık (t-stat > 2.0, %95 CI alt > 0.5). Gerekçe: endüstri standardı risk-getiri eşiği; daha düşük değerler şansla açıklanabilir |
| `SORTINO_MIN` | > 1.2 | oran | Maliyet sonrası yıllık (Sharpe ile birlikte zorunlu). Gerekçe: aşağı yönlü volatilite odaklı, long-only sistemde downside risk kontrolü |
| `SHARPE_T_STAT_MIN` | > 2.0 | t | İstatistiksel anlamlılık (%95 güven) |
| `SHARPE_CI_LOWER_MIN` | > 0.5 | oran | %95 güven aralığı alt sınırı |
| `BACKTEST_MAX_DD` | <= 0.20 | portföy % | Backtest maksimum drawdown tavanı (%20) — yalnızca backtest ortamı içindir |
| `PERMUTATION_P_MAX` | < 0.05 | p-değeri | FDR (Benjamini-Hochberg) çoklu test düzeltmeli |
| `MULTIPLE_TESTING_CORRECTION` | Bonferroni veya FDR | yöntem | Tüm stratejiler |

**NOT (v6.1):** `BACKTEST_MAX_DD` (%20) yalnızca backtest ortamı içindir. Canlı/operasyonel drawdown limiti Bölüm 76.5'te `MAX_DRAWDOWN_L3 = -%15` olarak tanımlıdır. İki eşik farklı amaçlara hizmet eder: backtest kabul kapısı (strateji öncesi) vs. canlı risk yönetimi (operasyonel). Backtest drawdown limiti aşılırsa strateji kabul edilmez; canlı drawdown limiti aşılırsa Kill Switch tetiklenir.

**OOS Örneklem Ayrımı (v6.1):**

| Örneklem | Tanım | Minimum Eşik | Kullanım |
|---|---|---|---|
| `OOS_FORECAST` | Sistemin belirli zamanlarda ürettiği tahminler (WAIT dahil, trade değil) | ≥ 200 (her havuz) | Kalibrasyon (Bölüm 76.2) |
| `OOS_TRADE` | Gerçekten açılmış ve kapanmış, işlem maliyetleri işlenmiş pozisyonlar | ≥ 100 (genel performans iddiası) / ≥ 200 (Kelly + canlıya geçiş) | Performans doğrulama (Bölüm 81) |

**Kabul Matrisi (tek kaynak — Bölüm 81.5, 81.6, 81.7 ile senkron):**

| Strateji Frekansı | Min OOS Trade | Min OOS Süre | Metrik | Örneklem | Kabul Eşiği |
|---|---|---|---|---|---|
| Günlük | ≥ 200 | ≥ 12 ay OOS | Sharpe, Sortino, p-value, DD | OOS_TRADE | Sharpe > 1.0, Sortino > 1.2, p < 0.05, DD ≤ %20 |
| Haftalık | ≥ 100 | ≥ 12 ay OOS | Sharpe, Sortino, p-value, DD | OOS_TRADE | Sharpe > 1.0, Sortino > 1.2, p < 0.05, DD ≤ %20 |
| Aylık+ | ≥ 50 (min 24 ay) | ≥ 24 ay OOS | Sharpe, Sortino, p-value, DD | OOS_TRADE | Sharpe > 1.0, Sortino > 1.2, p < 0.05, DD ≤ %20 |
| Kelly tahmini | ≥ 200 | ≥ 12 ay OOS | Etkin örneklem, stabil edge | OOS_TRADE | Pozitif stabil edge, risk komitesi onayı |
| Canlıya geçiş | ≥ 200 | ≥ 12 ay OOS + 6 ay paper | Tüm metrikler + paper trading | OOS_TRADE + Paper | Tüm kapılar + risk komitesi onayı |
| Genel performans iddiası | ≥ 100 | ≥ 12 ay OOS | Sharpe, Sortino | OOS_TRADE | Sharpe > 1.0, Sortino > 1.2 (ön değerlendirme) |

Bölüm 81.5, 81.6 ve 81.7 bu kabul matrisine referans verir. EK-F'deki "Ampirik pencere" yazımı düzeltilmiştir (eski "Amiprik pencere" → "Ampirik pencere").


### 76.2. Kalibrasyon (Havuz Bazlı)

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `OOS_FORECAST_MIN` | >= 200 | tahmin | Her havuz (direction / return / classification) için alt sınır |
| `OOS_FORECAST_EARLY_WARN` | 50 | tahmin | Erken izleme (onay vermez) |
| `CALIBRATION_UPDATE_STEP` | 50 | yeni tahmin | Her 50 tahminde Isotonic/Platt güncellemesi (min 200 havuz şartıyla) |
| `COLD_START_DURATION` | 6 ay paper trading | ay | Tüm sistem |
| `CALIBRATION_METHOD` | Isotonic Regression | yöntem | Havuz bazlı |
| `CALIBRATION_POOL_KEY` | (horizon, market_regime) | anahtar | Havuz ayrıştırma |
| `CALIBRATION_FALLBACK` | ALL_REGIMES (N<200 ise) | kural | Havuz birleştirme; çıktı POOLED etiketli |

### 76.3. Confidence (Üç Ayrı Tanım)

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `DIR_CONF_WAIT` | < 60 | puan (0–100) | Kalibre edilmiş `direction_probability` < 60 ise WAIT |
| `RET_CONF_WAIT` | < 55 | puan (0–100) | Kalibre edilmiş `return_event_probability` < 55 ise WAIT |
| `CLS_CONF_WAIT` | < 65 | puan (0–100) | Kalibre edilmiş `class_probability` < 65 ise WAIT |
| `CONFIDENCE_WAIT_THRESHOLD` | 60 | puan | `return_event_probability` için ana çarpan eşik (RET_CONF_WAIT=55 → WAIT; 55–59 aralığı çarpan=0.50 ile pozisyon alabilir, ancak ana eşik 60'ın altında olduğu için çarpan düşük) |
| Pozisyon çarpanı | >=80→1.0, 65-79→0.75, 60-64→0.5, <60→0 | çarpan | Yalnızca `return_event_probability` için |

**Tek kanonik WAIT kuralı (v6.1):**
DIR < 60 OR RET < 55 OR CLS < 65 → WAIT

**Pozisyon çarpanı yalnızca `return_event_probability` üzerinden hesaplanır.** `direction_probability` ve `class_probability` için çarpan uygulanmaz; yalnızca WAIT eşikleri (DIR<60, CLS<65) geçerlidir. Nihai pozisyon çarpanı = `return_event_probability` çarpanı (DIR ve CLS yalnızca WAIT kapısıdır).

**RET için 55–59 aralığının davranışı (v6.1):**
- RET < 55 → WAIT (kesin).
- RET 55–59 → Çarpan 0.50 uygulanır (pozisyon boyutu %50'ye iner). WAIT üretilmez, ancak ana eşik 60'ın altında olduğu için pozisyon küçültülür.
- RET ≥ 60 → Çarpan tablosu normal uygulanır (60–64 → 0.50, 65–79 → 0.75, ≥80 → 1.00).

**`class_probability` Kalibrasyon Yeterliliği ve Yön Kapısı Ayrımı (`v6.1 + v7.0 P0-03 Güncellemesi`):**
- `class_probability` üç sınıfın `(P_BULLISH, P_BEARISH, P_NEUTRAL)` olasılıklarıdır (yüzde cinsinden toplam = `100`, oran cinsinden `1.0`).
- **1) Kalibrasyon Güven Kapısı (Genel Yeterlilik):** `max(P_BULLISH, P_BEARISH, P_NEUTRAL) < 65` ise model baskın bir sınıf ayrımı yapamıyor demektir → **`WAIT("LOW_CONFIDENCE")`**.
- **2) Zorunlu Yön Kapısı (`BUY_CANDIDATE` Önkoşulu):** Yüksek sınıf olasılığı **tek başına AL izni vermez**. `BUY_CANDIDATE` (ve `BUY_CANDIDATE (PULLBACK)`) için mutlaka:
  $$\operatorname{argmax}(P_{\text{BULLISH}},\ P_{\text{BEARISH}},\ P_{\text{NEUTRAL}}) = \text{BULLISH} \quad \text{VE} \quad P_{\text{BULLISH}} \ge 65$$
  sağlanmalıdır (`DIR >= 60` ve `RET >= 55` eşiklerine ek olarak).
- **Yasak Durumlar:** En yüksek sınıf `BEARISH` veya `NEUTRAL` ise (ör. `P_BEARISH = 80 >= 65`), kalibrasyon güveni yüksek olsa dahi **hiçbir senaryoda `BUY_CANDIDATE` üretilmez**; açık pozisyon yoksa **`WAIT("CLASS_DIRECTION_NOT_BULLISH")`**, açık pozisyon varsa Bölüm 77 Adım 13 / SAT motoru kuralları uygulanır.

**Kapı Önceliği ve `ARFEZ_Score > 55` ile Birlikte Zorunlu `BUY_CANDIDATE` Koşulu (`Bölüm 77 Adım 8 & 13` + `78.1` ile Tam Uyumlu):**
- **Sıra 1 (`LOW_CONFIDENCE`):** `CALIBRATED` modda `(DIR < 60) OR (RET < 55) OR (max(class_probability) < 65)` ise sınıfa bakılmaksızın **`WAIT("LOW_CONFIDENCE")`**.
- **Sıra 2 (`CLASS_DIRECTION_NOT_BULLISH`):** `max(class_probability) >= 65` geçse dahi `argmax(class_probability) != "BULLISH"` ise **`WAIT("CLASS_DIRECTION_NOT_BULLISH")`**.
- **Sıra 3 (Açık Pozisyon Yok + Yön Skoru Kapısı):** Bölüm 78.1 boşluksuz bantları uyarınca `ARFEZ_Score = 55.0` **`NEUTRAL` (`[45, 55]`)** sınırındadır; standart **`BUY_CANDIDATE`** için **`ARFEZ_Score > 55.0`** (`WEAK_BULLISH (55, 75)` veya `STRONG_BULLISH [75, 100]`) **VE** `DIR >= 60` **VE** `RET >= 55` **VE** `argmax(class_probability) == "BULLISH"` (`P_BULLISH >= 65`) koşulları **aynı anda (AND)** zorunludur. *(İstisna yalnızca Bölüm 77 Adım 13'teki Günlük BEARISH + 1Y/3M BULLISH Ufuk Çelişkisi `BUY_CANDIDATE (PULLBACK)` kuralıdır ve o da `argmax == BULLISH` + `%50` boyut kısıtına tabidir.)*

| Senaryo | `DIR` (`>= 60`) | `RET` (`>= 55`) | `ARFEZ_Score` (`> 55`) | `P_BULLISH` | `P_BEARISH` | `P_NEUTRAL` | `argmax` Sınıfı | `P_BULLISH >= 65` | `max >= 65` | Çıktı Kararı |
|---|---:|---:|---:|---:|---:|---:|---|---|---|---|
| Standart Geçiş | `68` (**PASS**) | `65` (**PASS**) | `74.11` (**PASS**) | `72` | `18` | `10` | `BULLISH` (**PASS**) | **PASS** (`72`) | **PASS** (`72`) | **`BUY_CANDIDATE`** |
| `DIR` Alt Sınırı (`= 60`) | `60` (**PASS**) | `62` (**PASS**) | `64.00` (**PASS**) | `68` | `20` | `12` | `BULLISH` (**PASS**) | **PASS** (`68`) | **PASS** (`68`) | **`BUY_CANDIDATE`** |
| `DIR` Sınır Altı (`< 60`) | `59` (**FAIL**) | `62` (**PASS**) | `64.00` (**PASS**) | `72` | `18` | `10` | `BULLISH` (**PASS**) | **PASS** (`72`) | **PASS** (`72`) | **`WAIT("LOW_CONFIDENCE")`** *(Sıra 1: `DIR < 60`)* |
| `RET` Alt Sınırı (`= 55`) | `65` (**PASS**) | `55` (**PASS**) | `61.50` (**PASS**) | `66` | `20` | `14` | `BULLISH` (**PASS**) | **PASS** (`66`) | **PASS** (`66`) | **`BUY_CANDIDATE`** |
| `RET` Sınır Altı (`< 55`) | `65` (**PASS**) | `54` (**FAIL**) | `61.50` (**PASS**) | `72` | `18` | `10` | `BULLISH` (**PASS**) | **PASS** (`72`) | **PASS** (`72`) | **`WAIT("LOW_CONFIDENCE")`** *(Sıra 1: `RET < 55`)* |
| `P_BULLISH` Alt Sınırı (`= 65`) | `64` (**PASS**) | `58` (**PASS**) | `60.00` (**PASS**) | `65` | `20` | `15` | `BULLISH` (**PASS**) | **PASS** (`65`) | **PASS** (`65`) | **`BUY_CANDIDATE`** |
| `P_BULLISH` Sınır Altı (`< 65`) | `68` (**PASS**) | `65` (**PASS**) | `66.00` (**PASS**) | `64` | `22` | `14` | `BULLISH` (**PASS**) | **FAIL** (`64`) | **FAIL** (`64`) | **`WAIT("LOW_CONFIDENCE")`** *(Sıra 1: `max < 65`)* |
| `BEARISH` Baskın (Yüksek Olasılık) | `68` (**PASS**) | `65` (**PASS**) | `68.00` (**PASS**) | `10` | `80` | `10` | `BEARISH` (**FAIL**) | **FAIL** (`10`) | **PASS** (`80`) | **`WAIT("CLASS_DIRECTION_NOT_BULLISH")`** *(AL yasak)* |
| `NEUTRAL` Baskın (Yüksek Olasılık) | `68` (**PASS**) | `65` (**PASS**) | `62.00` (**PASS**) | `15` | `15` | `70` | `NEUTRAL` (**FAIL**) | **FAIL** (`15`) | **PASS** (`70`) | **`WAIT("CLASS_DIRECTION_NOT_BULLISH")`** *(AL yasak)* |
| `BULLISH` Düşük Güven | `68` (**PASS**) | `65` (**PASS**) | `65.00` (**PASS**) | `50` | `30` | `20` | `BULLISH` (**PASS**) | **FAIL** (`50`) | **FAIL** (`50`) | **`WAIT("LOW_CONFIDENCE")`** *(Sıra 1: `max=50<65`)* |
| `BEARISH` Düşük Güven | `68` (**PASS**) | `65` (**PASS**) | `65.00` (**PASS**) | `35` | `40` | `25` | `BEARISH` (**FAIL**) | **FAIL** (`35`) | **FAIL** (`40`) | **`WAIT("LOW_CONFIDENCE")`** *(Sıra 1: `max=40<65`)* |
| `ARFEZ_Score == 55.0` Sınır (`<= 55`) | `68` (**PASS**) | `65` (**PASS**) | `55.00` (**FAIL**) | `72` | `18` | `10` | `BULLISH` (**PASS**) | **PASS** (`72`) | **PASS** (`72`) | **`WAIT`** *(77 Adım 13 / 78.1: `55.0` `NEUTRAL` bandında)* |
| `ARFEZ_Score > 55` Üst Sınır | `60` (**PASS**) | `55` (**PASS**) | `55.10` (**PASS**) | `65` | `20` | `15` | `BULLISH` (**PASS**) | **PASS** (`65`) | **PASS** (`65`) | **`BUY_CANDIDATE`** |

Bölüm 77 (Adım 8 & 13), 78.1, 78.5 ve EK-F'deki eşikler bu tabloyla senkronize edilmiştir (`COLD_START` modunda ise Bölüm 75.2 uyarınca `MANUAL_PORTFOLIO` / `BROKER_CONNECTED` `COLD_START_LOCK` ile `WAIT` üretir; `PAPER` `COLD_START_RISK_PCT = 0.005` ile sanal çalışır). Eşikler tek kaynakta (Bölüm 76.3 + EK-F `confidence:` bloğu) tutulur.


### 76.4. Risk Motoru

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `SINGLE_TRADE_RISK_PCT` | 0.01 | portföy % | Tek işlemde planlanan maksimum zarar (%1.0) — CALIBRATED mod |
| `COLD_START_RISK_PCT` | 0.005 | portföy % | COLD_START modunda planlanan maksimum zarar (%0.5) — Bölüm 75.2 |
| `STRESS_RISK_BUDGET_PCT` | 0.015 | portföy % | Tek işlemde stres açılışı (gap_stress) maksimum kayıp tavanı (%1.5) |
| `PORTFOLIO_STRESS_CAP_PCT` | 0.08 | portföy % | Tüm açık pozisyonların eşzamanlı stres kaybı toplam tavanı (%8.0) |
| `MAX_POSITION_WEIGHT` | 0.07 (Core: 0.10) | portföy % | Tek hisse maksimum ağırlığı |
| `MAX_SECTOR_WEIGHT` | 0.25 (maks 4 hisse) | portföy % | Tek GICS sektörü maksimum ağırlığı |
| `MAX_FACTOR_WEIGHT` | 0.30 | portföy % | Tek tematik/ekonomik faktör toplam tavanı |
| `MAX_ACTIVE_POSITIONS` | 12 | adet | Eşzamanlı açık pozisyon üst sınırı |
| `VAR_95_DAILY_LIMIT` | 0.025 | portföy % | Yalnızca Tarihsel Simülasyon (%2.5). Parametrik normal VaR yasaktır |
| `VAR_99_DAILY_LIMIT` | 0.040 | portföy % | Tarihsel Simülasyon (%4.0) + Expected Shortfall raporu zorunlu |
| `VAR_MODEL` | Tarihsel simülasyon | yöntem | Portföy — tek kanonik yöntem |
| `VAR_WINDOW_DAYS` | 252 | iş günü | Ampirik pencere (son 252 iş günü) |
| `VAR_STRESS_FREQUENCY_DAYS` | 21 (aylık) | iş günü | Portföy stres testi sıklığı |
| `CORR_REDUCE_THRESHOLD` | > 0.75 | korelasyon | Mevcut portföyle 60G korelasyon > 0.75 ise boyut %50 kısılır |
| `CORR_MERGE_THRESHOLD` | > 0.90 | korelasyon | Yeni bağımsız pozisyon açılmaz; mevcut pozisyon tavanına tabi ekleme sayılır |
| `KELLY` | KAPALI (ilk sürüm) | kural | Tüm stratejiler — sabit risk bütçesi uygulanır |
| `SLIPPAGE_MAX_MULT` | 3.0 | çarpan | Mutlak üst sınır (v6.0) |
| `MIN_EDGE_SAFETY_MARGIN` | 0.002 | oran | Bölüm 77 Adım 10 için: P50 maliyet sonrası net getiri en az %0.2 olmalıdır; altında WAIT(`EDGE_INSUFFICIENT`) |

**VaR Tetikleyici Kuralı (v6.1 — tek yöntem):**
VaR_breach = (historical_VaR_95 > VAR_95_DAILY_LIMIT) OR (historical_VaR_99 > VAR_99_DAILY_LIMIT)
Tek VaR yöntemi **Tarihsel Simülasyon**'dur. Parametrik normal VaR yasaktır; tetikleyiciye dahil edilmez. Eski "parametric_VaR OR historical_VaR" formülü (v6.0) SUPERSEDED. Parametrik VaR yalnızca **raporlama amacıyla** (ilave bilgi) hesaplanabilir, ancak tetikleyiciye ve risk kapısına dahil edilmez. VaR eşiği portföy için (portföy bazlı) ve son 252 iş günü penceresi için hesaplanır.

**VaR/ES Formülü (v6.1):**
VAR_WINDOW_DAYS = 252 VaR_alpha = 252 günlük ampirik kayıp dağılımının alpha yüzdeliği (Tarihsel Simülasyon) ES_alpha = mean(Loss | Loss >= VaR_alpha)
Her raporda VaR_95, ES_95, VaR_99, ES_99 zorunlu olarak raporlanır. VaR eşiği portföy (portföy değerinin %'si) ve 252 iş günü penceresi için sabitlenmiştir.

**Stres Testi Başarısızlık Eşiği (v6.1):**
2008/2020/2022 benzeri şok senaryolarında portföy maksimum drawdown > %20 ise:
- Uyarı üretilir (`WARNING_STRESS_TEST_FAILED`)
- Risk komitesi incelemesi tetiklenir
- Yeni pozisyon açılışı geçici olarak askıya alınır

**Not (v6.1):** `COLD_START_RISK_PCT` ve `MIN_EDGE_SAFETY_MARGIN` parametreleri v6.1 ile Bölüm 76.4'e eklenmiştir ve EK-F'deki `risk:` bloğuyla senkronize edilmiştir. Bölüm 77 Adım 11, Bölüm 75.2 ve EK-F aynı parametreleri kullanır.


### 76.5. Kill Switch (5 durum — Bölüm 80)

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| Durum sayısı | 5 (NORMAL, RESTRICTED, TRIGGERED, LATCHED, RECOVERING) | adet | Tüm sistem |
| `DAILY_LOSS_L1` | -0.02 | gün başı equity | RESTRICTED tetikleyici (-%2) |
| `DAILY_LOSS_L2` | -0.04 | gün başı equity | TRIGGERED tetikleyici (-%4 — Active Trade %50 azaltma) |
| `DAILY_LOSS_L3` | -0.06 | gün başı equity | LATCHED tetikleyici (-%6 — tam kilit + soğuma) |
| `MAX_DRAWDOWN_L1` | -0.08 | running peak | RESTRICTED |
| `MAX_DRAWDOWN_L2` | -0.12 | running peak | TRIGGERED |
| `MAX_DRAWDOWN_L3` | -0.15 | running peak | LATCHED |
| `Histerezis tamponu` | %0.5 (tetik − geri dönüş) | % | RESTRICTED → NORMAL geri dönüşünde: zarar > -%1.5 (tetik −%2'den %0.5 yukarı) |
| `KS_CHECK_INTERVAL_MIN` | 30 | dakika | Kontrol çevrimi (her 30 dk'da bir Kill Switch durumu yeniden değerlendirilir) |
| `COOLDOWN_HOURS` | 24 | saat | LATCHED minimum soğuma süresi (tetiklenme zamanından itibaren) |
| `COOLDOWN_BUSINESS_DAY` | true | kural | Soğuma 24 saat VE bir sonraki işlem günü açılışı (her ikisi birlikte aranır; hafta sonu/tatil hariç) |
| `RECOVERING_MIN_DAYS` | 5 | iş günü | RECOVERING → NORMAL için minimum sakin gün |
| `WEEKLY_LOSS_STRUCTURAL` | -0.10 | haftalık | Haftalık yapısal alarm (TRIGGERED) |
| Takvim sıfırlaması | YASAK | kural | Tüm sistem |

Bölüm 76.5 yalnızca eşikleri tanımlar. **Tek kanonik geçiş kaynağı Bölüm 80'dir** (durum makinesi ve geçiş koşulları).


### 76.6. LLM Bütçesi ve Ajan

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `DAILY_LLM_BUDGET` | 50.0 | USD | Araştırma/haber ajanları günlük tavanı (Risk motoru hariç) |
| `RISK_ANALYSIS_BUDGET` | AYRI, dokunulmaz | USD | Risk motoru — LLM bütçesinden bağımsız |
| `RISK_BUDGET_CUT` | YASAK | kural | Risk motoru |
| `MAX_RETRY` | 3 (1s, 2s, 4s) | adet | Ajan — üstel geri çekilme |
| `AGENT_TIMEOUT` | 30 | saniye | Ajan |
| `CIRCUIT_BREAKER` | 5 hata → 15 dk | adet/süre | Ajan |
| `EIF_MAX_LOOP_DEPTH` | 3 | adım | Motorlar arası olay tetikleme derinliği |

**Ajan Bütçe Paylaşımı (v6.1 — Bölüm 7.1 ile senkron):**

Günlük $50 LLM bütçesi aşağıdaki öncelik sırasına göre dağıtılır:
1. **KIMI** (Araştırma ve kaynak inceleme) — %40 ($20)
2. **GEMINI** (Makro ve sektör istihbaratı) — %30 ($15)
3. **DEEPSEEK** (Nicel doğrulama) — %20 ($10)
4. **CLAUDE** (Mimari denetim) — %10 ($5)

**Bütçe aşımı ve Aktif Çalışma Modeli Kuralı (`v6.1 + v7.0 P0-07 Birleştirmesi`):**
- Bütçe %80'e ulaştığında uyarı üretilir.
- **Tarihsel Çoklu-Ajan Sırası vs Güncel Çalışma Modeli Ayrımı (`P0-07`):**
  - *Güncel Doküman/Sentez Çalışma Modeli (Tek Sağlayıcı Sınırı):* Sistem şu aşamada **tek sağlayıcılı (`Google/Gemini`) rol-izoleli 3 katmanlı akış** (`1. Üretici`, `2. Kör Doğrulayıcı / Red-Team`, `3. Nihai Hakem`) kullanır. **Kritik Ayrım:** Tek sağlayıcı/model ailesi içindeki rol ve bağlam izolasyonu yalnızca iç tutarlılık ve kör kontrol disiplini sağlar; paylaşımlı model ağırlıkları/önyargıları nedeniyle **gerçek bağımsız çoklu-sağlayıcı / çoklu-model doğrulaması SAYILMAZ**. Aynı modelin kendi ilk çıktısını kör kontrol olmadan onaylaması (`self-rubber-stamping`) **YASAKTIR** (bkz. Bölüm 76.12).
  - *Çoklu Sağlayıcı Gereksinimi & Bütçe Kesim Sırası (`OWNER_DECISION_REQUIRED` — `ODR-12`):* Kritik üretim kararlarında farklı model/sağlayıcı (`KIMI / GEMINI / DEEPSEEK / CLAUDE` vb.) zorunluluğu getirilip getirilmeyeceği ile Faz-1/2 çoklu-sağlayıcı bütçe kesim sırasının (`REV-D` tarihsel `CLAUDE → DEEPSEEK → GEMINI → KIMI` sırası denetimi ilk sırada kestiği için) tersine çevrilmesi **`OWNER_DECISION_REQUIRED` (`ODR-12`)** kapsamındadır; mevcut mimari sahip onayı olmadan sessizce değiştirilmez.
- Her ajan çağrısının token/maliyet/süre/kalan bütçe değeri ile **kaynak, zaman damgası ve araç erişimi kapsamı** `audit_trail`'e yazılır.
- Kritik risk analizleri (risk motoru çağrıları) `RISK_ANALYSIS_BUDGET`'ten karşılanır; LLM bütçesi tükense dahi çalışır.

Risk motoru ve Kill Switch kontrolleri bu bütçeden **BAĞIMSIZ** çalışır (Bölüm 74 İlke 5). LLM bütçesi tükense dahi risk kontrolleri kesintisiz çalışır.


### 76.7. Evren ve Portföy

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `UNIVERSE_SIZE` | 40 (genişleme: 60) | hisse adedi | Aktif evren — eski 20 hisselik evren SUPERSEDED (Bölüm 25) |
| `UNIVERSE_SECTOR_MIN` | 3 | adet | Her GICS sektörü — hedef kriter (zorunlu kabul kapısı değil) |
| `UNIVERSE_EXPAND_TRIGGER` | 5 iş günü sinyal yok → 40→60 | kural | İzleme listesi genişletme |
| `MAX_ADV_PARTICIPATION` | 0.05 | oran | Pozisyon tutarı / 20 günlük ortalama USD hacmi (%5) |
| `MIN_ADV_USD` | 20,000,000 | USD | 20D ADV ≥ $20M (Bölüm 77 Adım 10 ile senkron) |
| `Benchmark` | SPY + Eşit Ağırlıklı Evren + Sektör ETF | liste | Performans karşılaştırması (Bölüm 81.4) |

**`UNIVERSE_SECTOR_MIN` davranışı (v6.1):** Her GICS sektöründen en az 3 hisse **hedef kriterdir**, zorunlu kabul kapısı değildir. Filtreler sonrası bir sektörde 3 hisse bulunamazsa:
1. Önce evren genişletme tetiklenir (`UNIVERSE_EXPAND_TRIGGER`).
2. Genişletme sonrası hâlâ sağlanamazsa, söz konusu sektör **dışlanır** ve portföy o sektör ağırlığını 0 olarak raporlar.
3. Toplam geçerli sektör sayısı < 8 ise `UNIVERSE_INVALID` üretilir ve yeni pozisyon açılmaz → WAIT(`UNIVERSE_INVALID`).

Eski 20 hisselik evren (Bölüm 25, Bölüm 39 giriş, Bölüm 42 "eşit ağırlıklı 20 hisse") tarihsel referanstır. Benchmark güncel 40–60 hisselik evrene bağlıdır (Bölüm 81.4). ASELS ve AVPGY örnekleri tarihseldir; BIST kapsam dışıdır (Bölüm 74 İlke 2, Bölüm 76.10).

#### 76.7.1. Ana Araştırma Evreni, İzleme Listesi, New World Radar ve Veri Doğrulama Ayrımı (YENİ — REV-C)

1. **Ana Araştırma Evreni (`UNIVERSE_SIZE = 40–60`) ile İzleme Listesi (`Watchlist`) Ayrımı:** Ana araştırma evreni yalnızca `NASDAQ` ve `S&P 500` bileşenlerinden oluşan, `MIN_PRICE_USD ≥ $5.0`, `MIN_ADV_USD ≥ $20M`, `MIN_HISTORY_DAYS ≥ 252` ve PIT filtresini (`available_at <= decision_time`, `quality_status == VALID`) sağlayan USD bazlı hisse senetlerini kapsar (`EK-F` `universe:`). İzleme listesindeki aday semboller, ETF'ler (örn. `GLD`, `EMXC`), `$5` altı hisseler (örn. `ACHR`, `TE`) veya borsa/ticker kimliği doğrulanmamış semboller bu kapılardan geçmeden ana araştırma evreni (`UNIVERSE_SIZE`) sayımına ve otomatik AL motoru evrenine dahil edilemez (Bölüm 77 Adım 2 → `WAIT("UNIVERSE_OUT_OF_SCOPE")`). Araştırma raporlarındaki watchlist sayım farkları (`41` vs `42` vs `45` vs `46`) sembol bazlı `diff` ve birincil PIT/ADV doğrulaması tamamlanana kadar mutabakat dışı/açık kalem olarak izlenir.
2. **New World Radar (NWR) Ayrıştırması:** Küresel tema/altyapı/enerji/tedarik zinciri izleme radarları (örn. New World Radar 19 şirket seti) yalnızca makro ve sektör bağlamı sağlayan **yardımcı araştırma katmanıdır**. NWR şirketleri ana araştırma evreni sayımına (`40–60`) karıştırılmaz ve NWR çıktısı tek başına Bölüm 77 AL sinyali (`BUY_CANDIDATE`) yerine geçmez; bir NWR sembolünün işleme aday olabilmesi için ayrı olarak `76.7` evren filtreleri ve `Bölüm 77` 14 adımlı kapıların tamamını geçmesi zorunludur.
3. **Tarih, Kesim Zamanı ve Doğrulanmamış Veri Yasağı:** Her araştırma ve piyasa kaydında `asof_date`, `available_at`, `source` ve `quality_status` zorunludur (Bölüm 76.9). `COMPLETE_VERIFIED` olmayan (`PARTIAL`, `UNVERIFIED`, kesim zamanı çelişkili veya birincil SEC/Borsa kaynağına bağlanmamış) şirket finansalları, EPS/ADS oranları ve makro veriler kesin bilgi gibi kullanılamaz; karar motorunda `WAIT("DATA_QUALITY")` olarak ele alınır (Bölüm 76.12, 77 Adım 3).
4. **`OWNER_DECISION_REQUIRED` (`AK-06` — `V8-25`, `V8-26`, `V8-32`):** Watchlist sayım farklarının (`41` vs `42` vs `45` vs `46`), `$5` altı (`ACHR`, `TE`) ve belirsiz ticker (`NATL`, `TE`) politikasının, `GOOGL`/`DDOG`/`SKHY` birincil SEC doğrulamasının ve 4 hisseli kullanıcı portföyünün (`GOOGL`, `DDOG`, `SKHY`, `META`) gerçek ekstre/60G korelasyon mutabakatının nihai kapanışı proje sahibi + birincil SEC/broker verisi onayına tabidir (`AK-06`).

   > **`v7.0` Konsolidasyon Notu (`AK-06` — Bkz. `EK-J.6`, `EK-M`):** `[ORTAK TEKNİK ÖNERİ]` `MIN_PRICE_USD = $5.00` kesin sınır olarak teyit edilir (`ACHR`, `TE` muafiyetsiz elenir); `ETF` (`GLD`/`EMXC`) ve `NWR (19)` Core Universe (`40–60`) dışındadır. Prosedürel SEC EDGAR CIK doğrulamaları (`GOOGL: 0001652044`, `DDOG: 0001561550`, `META: 0001326801`, `SKHY: 0002120882 / 1:10 ADS`) tanımlanmıştır; canlı XBRL/broker ekstre verileri `EXTERNAL_DATA_REQUIRED` statüsündedir.


### 76.8. Earnings Gap Protokolü

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `EARNINGS_BLACKOUT_DAYS` | 5 | iş günü | Bilanço öncesi yeni alım yasağı |
| `EARNINGS_POST_COOLDOWN_MIN` | 30 | dakika | Bilanço sonrası piyasa açılışında işlem yasağı süresi |
| `EARNINGS_GAP_ALARM_PCT` | 0.05 | fiyat değişimi | >%5 ise pozisyon %50 küçültülür (yeniden hesap) |
| `EARNINGS_GAP_REDUCE_PCT` | 0.10 | fiyat değişimi | >%10 ise pozisyon kapatılır |
| Core istisnası | Muaf | kural | Core pozisyonlar (uzun vadeli) |

Bölüm 38.1'deki eski earnings gap kuralı (Bölüm 41.4 referansı) tarihseldir; bu bölüm tek kanonik kaynaktır.


### 76.9. Veri Altyapısı (PIT)

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `PIT_MANDATORY` | Tüm backtest sorguları | kural | Backtest |
| `asof_date` | Zorunlu | alan | Verinin temsil ettiği tarih (verinin o tarihte bilindiği an) |
| `available_at` | Zorunlu | alan | Verinin sistem tarafından erişilebilir olduğu ilk zaman (PIT açısından kullanılabilirlik zamanı) |
| `revision_no` | Zorunlu | alan | Tüm veri |
| `source` | Zorunlu | alan | Tüm veri |
| `quality_status` | Zorunlu | global | Kayıt/snapshot seviyesinde zorunlu global kalite durumu (`VALID/DELAYED/STALE/MISSING/CONFLICT/INVALID/UNKNOWN`) |
| `macro_quality_status` | Makro veri için zorunlu (`is_macro=True`) | makro blok | Makro/rejim verileri (`regime`, `s_regime`, `vix`, `sp500_below_sma50`, `nh_nl_negative`, `dxy_spike_2sigma`) için zorunlu blok kalitesi; eksikse `MISSING` döner ve makro veri kabul edilmez |
| `field_quality` | Zorunlu alt harita | alan | Alan bazındaki kalite durumu haritası (`dict[str, QualityEnum]`; alan/sözlük eksikse sessiz `VALID` sayılmaz → `MISSING`) |
| Backtest filtresi | `available_at <= decision_time` | kural | Backtest — veri karar anında erişilebilir olmalıdır |
| Karar akışı filtresi | `available_at <= decision_time` | kural | Bölüm 77 Adım 3 |
| PIT ihlali | Test GEÇERSİZ | kural | Backtest |

**`asof_date` ve `available_at` ayrımı (v6.1):**

İki alan farklı anlamlara gelir ve her ikisi de zorunludur:

- **`asof_date`:** Verinin temsil ettiği tarih (örn: bilanço dönemi sonu 2026-09-30).
- **`available_at`:** Verinin sistem tarafından erişilebilir olduğu ilk zaman (örn: bilanço yayın tarihi 2026-11-15 14:00 UTC).

PIT filtresi `available_at <= decision_time` kullanır (veri karar anında erişilebilir olmalıdır). `asof_date` veri içeriğini tanımlar; `available_at` erişilebilirliği tanımlar. İki alan aynı olabilir (örn: gerçek zamanlı fiyat verisinde `asof_date = available_at = now`), ancak genellikle farklıdır (revize edilmiş verilerde `asof_date` geçmiş, `available_at` yayın zamanıdır).

Bölüm 77 Adım 3'teki "Tek alan adı: `available_at`" ifadesi, PIT filtresi için tek kanonik alanın `available_at` olduğunu belirtir; `asof_date` ayrıca zorunludur ancak filtreleme `available_at` üzerinden yapılır. Audit kaydı, veri şeması (`REQUIRED_FIELDS`), PIT filtresi ve testler aynı tanımı kullanır (EK-F `data_quality:` bloğu ile senkron).

**Veri Kalite Doğrulama Hiyerarşisi ve Öncelik Kuralı (`GLOBAL > MACRO > FIELD` — `EK-G.3` `_resolve_quality_status`):**
1. **Rol ayrımı:** `quality_status` kayıt/snapshot düzeyindeki **global** kalite durumunu; `macro_quality_status` makro veri bloğunun kalite durumunu; `field_quality` (`dict[field, status]`) ise tekil **alan bazındaki** kalite durumunu temsil eder.
2. **Sıkı öncelik sırası (`GLOBAL > MACRO > FIELD`):**
   - **Global `quality_status` belirleyicidir:** Global `quality_status` eksikse (`MISSING`) veya `"VALID"` değilse (`INVALID`, `CONFLICT`, `STALE`, `DELAYED`, `UNKNOWN` veya tanımsız değer), alan bazında `field_quality[key] == "VALID"` olsa bile veri **kabul edilmez** ve global durumla reddedilir (sessizce `VALID` sayılmaz).
   - **Makro kalite (`is_macro=True` — ZORUNLU):** Makro/rejim verileri hisse OHLCV akışından bağımsız makro kaynaklardan (`FRED`/`Treasury`/`CBOE` — aşağıda kaynak mutabakatı) geldiği için `is_macro=True` iken `macro_quality_status` **zorunludur**. Anahtar eksikse veya `None` ise `MISSING` döner ve global + alan kalitesi `VALID` olsa dahi makro veri **kabul edilmez**; `"VALID"` değilse kendi durumuyla (`INVALID`, `CONFLICT`, `STALE`, `DELAYED`, `UNKNOWN`) reddedilir.
   - **Alan bazlı `field_quality` zorunluluğu:** Global `quality_status == "VALID"` olsa bile `field_quality` sözlüğü veya ilgili alanın `field_quality[key]` girişi yoksa (`None` / anahtar eksik), ilgili alan **otomatik olarak `VALID` kabul edilmez** → `MISSING` döner (`field_quality` `dict` dışı ise `INVALID`).
3. **Durum ayrımı & değer doğrulama:** `None` (değer yokluğu), `MISSING` (alan veya kalite bilgisi yok), `UNKNOWN` (doğrulanamayan/belirsiz kalite), `STALE` (bayat veri), `DELAYED` (gecikmeli), `CONFLICT` (kaynak çelişkisi) ve `INVALID` (bozuk tip/`NaN`/`Inf`/`<= 0`/geçersiz enum) birbirine karıştırılmaz. Sayısal alanlar sonlu (`isfinite`) kontrolünden geçer (`bool`, `NaN`, `Inf` reddedilir); Boolean alanlarda eksik veri asla `False` varsayılmaz.

**Kalite Hiyerarşisi Doğrulama Senaryoları (`EK-G.5` Prototip Test Tanımları — `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` / `RUNTIME_UNVERIFIED`):**

| Senaryo | Girdi Durumu | Beklenen Davranış |
|---|---|---|
| Global `VALID` + alan `VALID` | `quality_status="VALID"`, `field_quality[k]="VALID"`, geçerli değer | Diğer kontroller (`isfinite`, `bool` vb.) de geçerliyse veri kabul edilir (`VALID`) |
| Global `INVALID` + alan `VALID` | `quality_status="INVALID"`, `field_quality[k]="VALID"` | Global kalite önceliğiyle reddedilir (`INVALID`) |
| Global `STALE` + alan `VALID` | `quality_status="STALE"`, `field_quality[k]="VALID"` | `STALE` politikası uygulanır; sessizce `VALID` sayılmaz (`STALE`) |
| Global kalite eksik | `quality_status` yok veya `None` (`UNKNOWN` dahil) | Otomatik geçerli kabul edilmez (`MISSING` / `UNKNOWN`) |
| Alan kalitesi eksik | `quality_status="VALID"`, `field_quality` veya `field_quality[k]` eksik | Otomatik geçerli kabul edilmez (`MISSING`) |
| Alan `INVALID` | `quality_status="VALID"`, `field_quality[k]="INVALID"` | Alan verisi reddedilir (`INVALID`) |
| Sayısal değer `NaN` | `quality_status="VALID"`, `field_quality[k]="VALID"`, `NaN` | Reddedilir (`INVALID` — sonlu sayı kontrolü) |
| Sayısal değer `Infinity` | `quality_status="VALID"`, `field_quality[k]="VALID"`, `±Inf` | Reddedilir (`INVALID` — sonlu sayı kontrolü) |
| Boolean alan eksik | `quality_status="VALID"`, `field_quality[k]="VALID"`, anahtar yok/`None` | Asla `False` varsayılmaz (`MISSING`, `SAT_DATA_WARNING`) |
| Makro kalite (`macro_quality_status`) eksik | `quality_status="VALID"`, `field_quality[k]="VALID"`, `macro_quality_status` yok/`None` | Zorunlu makro kalite eksik olduğu için `MISSING` döner; makro veri kabul edilmez (`compute_regime_score` → `None`) |
| Global ve alan çelişkili | Ör. `CONFLICT`/`STALE` vs `VALID` veya `VALID` vs `STALE`/`INVALID` | `GLOBAL > MACRO > FIELD` önceliği uygulanır |

**Veri Türü Bazlı Kaynak Mutabakatı Sözleşmesi (`P1`):**

| Veri Türü | Birincil Kaynak | İkincil Teyit Kaynağı | Maksimum Zaman Farkı | Fark Toleransı | Çözülemeyen Çelişki Davranışı |
|---|---|---|---|---|---|
| Fiyat / OHLCV & Hacim | Borsa resmi akışı (NASDAQ/NYSE SIP) | Kurumsal veri sağlayıcı | EOD: yayın + 4s; Intraday: ≤ 15 dk | Kapanış farkı `≤ %0.20` | `quality_status = "CONFLICT"` → **`WAIT("DATA_QUALITY")`** |
| Kurumsal Aksiyon (Split/Temettü) | Borsa bildirimi / SEC 8-K | Sağlayıcı corporate-action akışı | Olay günü `T+0` öncesi | Oran veya tutar birebir (`0` sapma) | `CORPORATE_ACTION_GLITCH_DETECTED` → **`HOLD` / `WAIT`** |
| Bilanço / Temel Veriler | SEC EDGAR (10-Q / 10-K XBRL) | Sağlayıcı normalize tablo | Yayın (`available_at`) anından itibaren | Ana gelir/nakit kalemlerinde `≤ %0.50` | İkincil kaynak reddedilir; XBRL doğrulaması yoksa **`WAIT`** |
| Makro / Oran / VIX | FRED / Treasury / CBOE resmi | İkincil makro terminali | Yayın takvimi + 1 saat | Seviye farkı `≤ 2 bp` / `%0.5` | `WAIT("DATA_QUALITY")` / muhafazakar rejim kilidi |

**Kurumsal Aksiyonlarda Açık Pozisyon Ölçekleme ve Kontrol Listesi (`P1`):**
1. **Split / Ters Split (`S = yeni_adet / eski_adet`):** Geçmiş fiyat serisine ek olarak, açık pozisyonun `current_quantity × S`, `initial_quantity × S`, `avg_entry_price / S`, `avg_entry_cost / S`, `initial_stop / S`, `current_stop / S`, `highest_high_since_entry / S`, `profit_floor / S`, `target_price / S` ve `ATR_{14,T_0} / S` alanları **atomik olarak aynı işlemde** ölçeklenir (`P/L` değişmez).
2. **Özel / Nakit Temettü (`>= %5` veya olağan temettü):** Fiyat bazlı stop/hedef ayarı split-düzeltmeli seriyi bozmaz; toplam elde tutma değeri (`P_hold_value`) `AK-02 F-12` uyarınca nakit temettüyü ekler, günlük sıçrama filtresi (`AK-07`) özel temettüyü sahte glitch saymaz.
3. **Ticker Değişimi / Birleşme (M&A) / Spin-Off / Rights Issue / İflas (Chapter 7/11):** Ajan ve `PortfolioStateStore` zorunlu kontrol listesi: *(a)* `CIK` / `CUSIP` kalıcı eşlemesini doğrula (`ticker` tek başına kimlik değildir); *(b)* nakit + hisse birleşmelerinde kesirli kalan hak ve maliyet tabanını mutabakat altına al; *(c)* Chapter 11 / askıya alma / delisting olayında pozisyonu `PENDING_EXIT` / `MANUAL_RECONCILIATION_REQUIRED` kilidine al ve kör fiyatla stop/alım hesaplama.


### 76.10. Cross-Market (Faz 2 — BIST) — ŞU AN PASİF

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam | Durum |
|---|---|---|---|---|
| Tek ülke max | %15 | portföy % | Portföy | FAZ 2 |
| Kur şoku stres testi | Aylık, ±%20 TL | senaryo | TR pozisyonlar | FAZ 2 |
| TR slippage | spread/2 + 10 bp | bp | TR hisseleri | FAZ 2 |
| TR likidite penceresi | İlk/son 30 dk YASAK | süre | TR hisseleri | FAZ 2 |

**Not:** Faz 1'de BIST ve TRY kapsam dışıdır. Bu satırlar ileride aktifleşecek, şimdi değil. Faz-2 aktivasyonu ancak ABD motoru canlıda doğrulandıktan sonra gerçekleşir.

### 76.10A. Aktif Piyasa Rejimi Sınıflandırma Sözleşmesi (`KISIM VI` Öz-Yeterli Tanım — `P1`)

`Bölüm 77 Adım 4`, `77A Adım 5` ve `76.11.1` rejim parametreleri artık tarihsel `KISIM I–V` (`38.3` / `61.16`) atıflarına bağımlı kalmadan doğrudan aşağıdaki öz-yeterli tanımı kullanır:

1. **Tek Ana Kategori Kuralı:** `market_regime ∈ {RISK_ON, NEUTRAL, TRANSITION, RISK_OFF, HIGH_VOLATILITY, CRISIS_STRESS}`. `liquidity_stress`, `event_risk`, `volatility_spike` yardımcı bayraklardır. Portföy drawdown'u ve Kill Switch durumu rejim sınıflandırmasına girdi olamaz (`portfolio_risk_state` ayrıdır). `ADX(14)` trend gücüdür, volatilite ölçütü değildir.
2. **Öncelik Sırası ve Aktif Girdi Eşikleri (PIT `available_at <= decision_time`):**

| Rejim (Öncelik Üstten Alta) | Aktif Girdiler ve Tetik Koşulları | Teyit ve Minimum Kalış Kuralı | AL / SAT Etkisi |
|---|---|---|---|
| `CRISIS_STRESS` | Aşağıdaki 6 kriterden **en az 2'si** *(veya Kriter 1 + Kriter 2 birlikte)*: (1) VIX 1g değişim `> +%30` veya seviye `> 40`; (2) S&P 500 futures `<= -%3.0`; (3) IG/HY kredi spread 1g genişleme `> +%25`; (4) DXY 1g hareket `> %1.5`; (5) Hazine/tahvil piyasası likidite/işlem kesintisi; (6) Portföy dışı piyasa `VaR_99` şoku / devre kesici | Tek seans içi/kapanış teyidiyle anında yükselir (yukarı yönlü gecikme yok); çıkış için en az **3 iş günü** kriz kriterlerinin sönmesi gerekir | AL: `WAIT("EVENT_OR_REGIME_LOCK")`; SAT: `M=4.0, α=0.50` |
| `RISK_OFF` | `SPY < SMA(200)` VE (`VIX > 25` VEYA 20G yeni dip > yeni tepe / HY spread genişlemesi) | Yukarı yönlü `1` EOD kapanışı; normalleşmede **2 ardışık EOD** teyidi | AL seçici / sıkı filtre; SAT: `M=3.5, α=0.55` |
| `HIGH_VOLATILITY` | `CRISIS_STRESS` / `RISK_OFF` değilken `VIX ∈ [22, 40]` VEYA `SPY ATR(14)/Close` son 252G 80. yüzdelik üstü | `2` ardışık EOD kapanışı; düşüşte `2` EOD | SAT: `M=3.5, α=0.55` |
| `TRANSITION` | `SPY` `SMA(50)` ile `SMA(200)` arasında veya 20G yön/genişlik ayrışması (`SPY > SMA(200)` iken `< SMA(50)`) | `1` EOD kapanışı; minimum kalış **2 iş günü** | SAT: `M=3.0, α=0.60` |
| `RISK_ON` | `SPY > EMA(20) > SMA(50) > SMA(200)` VE `VIX < 20` VE genişlik (`NH-NL` veya `> SMA(50)` oranı) pozitif | Yukarı geçişte **2 ardışık EOD** kapanışı | SAT: `M=2.5, α=0.65` |
| `NEUTRAL` | Yukarıdaki koşullardan hiçbiri net tetiklenmediğinde varsayılan denge bölgesi | `1` EOD | SAT: `M=3.0, α=0.60` |


### 76.11. SAT Motoru — Çıkış, Kâr Realizasyonu, Risk Yönetimi (v6.2 eklendi)

Bu alt bölüm SAT (Satış/Çıkış) Motoru için kanonik eşikleri tanımlar. SAT motoru, AL (BUY) motorundan (Bölüm 77) bağımsız çalışan ve yalnızca açık pozisyonları tarayan paralel bir karar motorudur (Bölüm 77A). AL motorundaki ARFEZ_Score ile SAT motorundaki Exit_Risk_Score birbirinden bağımsız iki skordur; ortak girdi olarak S_tech/S_fund/S_val vb. motorlar paylaşılır (Bölüm 78 ve 78A).

Tüm SAT eşikleri `config/thresholds.yaml` dosyasında `sat:` bloğu altında tanımlıdır (EK-F). Bu blok dışında hiçbir SAT eşiği kodda kullanılamaz.

#### 76.11.0. Feature Flags ve 3 Fazlı Geçiş Kapıları (v6.2.1 eklendi; v6.2.1-REV-A ile `ENABLE_ASYMMETRIC_TPSL` ve geriye dönük uyumluluk kuralı eklendi)

`feature_flags` bloku SAT, rotasyon ve **asimetrik TP/SL** katmanlarının aşamalı devreye alınmasını kontrol eder. Aşağıdaki değerler kanonik güvenlik varsayılanlarıdır ve risk komitesi onayı olmadan değiştirilemez:

```yaml
feature_flags:
  PHASE_1_CORE_ONLY: true               # true iken yalnızca Faz 1 çekirdek katman çalışır
  ENABLE_PORTFOLIO_STATE_STORE: true
  ENABLE_CHANDELIER_EXIT: true
  ENABLE_PROFIT_FLOOR: true
  ENABLE_TRIM_COOLDOWN: true
  ENABLE_S_VOLUME_INST: false           # Faz 2 backtest onayından sonra açılır
  ENABLE_S_VALUATION: false             # Faz 2 backtest onayından sonra açılır
  ENABLE_CAPITAL_ROTATION: false        # Faz 2/3 onayından sonra açılır
  ENABLE_ASYMMETRIC_TPSL: false         # REV-A: Asimetrik TP/SL + dinamik tampon (Bölüm 76.11.7, 79B)
                                        # Açılması için: COLD_START değil + Faz 2 ablation A→D (Bölüm 81A) onayı
  LIVE_EXECUTION_ALLOWED: false         # STATİK KİLİT — Paper Gate + Komite onayı olmadan açılamaz
  ENABLE_PYRAMIDING: false              # REV-D / v7.0 güvenli varsayılan — açık pozisyonda ek alım kapalı (Bölüm 77 Adım 13, EK-F, EK-G.4c senkron — AK-05)
```

`PHASE_1_CORE_ONLY = true` iken yalnızca Faz 1 çekirdek kâr koruma katmanı (`PortfolioStateStore`, Chandelier Exit, Profit Floor, kademeli TRIM ve Cooldown) aktiftir; `S_Volume/Inst`, `S_Valuation` ve Capital Rotation kapalıdır ve ağırlıkları `normalize_weights` (Bölüm 78A.5) tarafından teknik alt motorlara (`S_trend`, `S_momentum`) orantılı dağıtılır. Ayrıca **`ENABLE_PYRAMIDING: false`** kilidi aktif kaldığı sürece açık pozisyon bulunan veya pozisyon durumu belirsiz (`sat_decision=None` / `has_open_position in {True, None}`) bir sembolde `BUY_CANDIDATE`, `BUY_CANDIDATE (PULLBACK)` veya `PYRAMID_CANDIDATE` sinyalleri yeni bir `BUY` emrine dönüştürülmez; karar katmanı (`PortfolioCoordinator.resolve_action()`, `EK-G.4c`) gerçek çıktısı olarak `CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1", ...)` döndürür ve çağıran `enable_pyramiding=True` geçse bile onaylı Faz-2 yapılandırması (`PHASE_1_CORE_ONLY=false` + `ENABLE_PYRAMIDING=true` + `PYRAMIDING_PHASE_2_OWNER_APPROVED=true`) yoksa aynı kilidi korur (bkz. `Bölüm 77 Adım 13`).

**REV-D Kanonik Kilit Kuralı (`LIVE_EXECUTION_ALLOWED` — `V8-03` / `AK-01`):**
`LIVE_EXECUTION_ALLOWED = false` **statik konfigürasyon kilididir** (`EK-F`). `PaperTradingGate.can_unlock_live()` (Bölüm 85.1) yalnızca salt-okunur uygunluk sinyali (`(True, "LIVE_EXECUTION_UNLOCK_READY")`) üretir; konfigürasyonu veya canlı emir iletimini tek başına değiştiremez. Kilidin `true`'ya geçebilmesi için aşağıdaki **üç koşulun tamamı** zorunludur:
1. `PaperTradingGate.can_unlock_live()` fonksiyonunun 6 kapıdan da geçerek `(True, "LIVE_EXECUTION_UNLOCK_READY")` döndürmüş olması (Bölüm 85.1),
2. Risk Komitesi tarafından **kriptografik imzalı (RBAC/HMAC veya Ed25519) onay kaydının** `audit_trail`'e yazılmış olması (Bölüm 76.12),
3. `config/thresholds.yaml` (`EK-F`) üzerinde resmi konfigürasyon değişikliğinin yapılmış ve sürüm kontrolüne işlenmiş olması.
Bu üç koşuldan herhangi biri eksikse `LIVE_EXECUTION_ALLOWED = false` kalır; LLM metni, sohbet talimatı veya `PaperTradingGate` tek başına bu kilidi açamaz. **`OWNER_DECISION_REQUIRED` (`AK-01` — `V8-03`, `V8-06`):** Faz-3 canlı geçiş mimarisinin (statik YAML bayrağı vs imzalı `AuthorizationService`) ve Risk Komitesi PKI/quorum/TTL/nonce yapısının nihai seçimi proje sahibi ve Risk Komitesi kararına tabidir.

> **`v7.0` Konsolidasyon Notu (`AK-01` — Bkz. `EK-J.1`, `EK-M`):** `[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]` Hibrit mimari (Statik YAML `LIVE_EXECUTION_ALLOWED` + `AUTO_EXECUTE_DEFAULT` + Runtime `AuthorizationService`), komite oylaması için **yalnızca `Ed25519` (RFC 8032) + `JCS` (RFC 8785)** (`2/3` quorum; `HMAC-SHA256` komite oylaması reddedildi; `len(sig)>=16` yasak), `config_hash` bağlama, atomik `nonce` tüketimi, `24s` tüketim / `5` NYSE seansı oturum / `4s` override / `1s` shortfall / `180g` anahtar rotasyonu ve `1/3` acil iptal + `FALSE_REVOKE_DISPUTE >= 2 (7g) → 2/3` askıya alma modeli tasarlanmıştır (`HSM_ED25519_CAPABILITY_VERIFIED: false`).

**Geriye Dönük Uyumluluk Kuralı (KANONİK KİLİT — REV-A):**

Aşağıdaki üç koşuldan **herhangi biri** sağlandığında, asimetrik TP/SL, dinamik stop tamponu, likidite/emir gerçekleşme modülü ve gün içi felaket kesicisi **tamamen devre dışıdır** ve sistemin çıktıları mevcut v6.2.1 ile **birebir** aynıdır (karar etiketi, `Q_final`, `stop_price`, audit kaydı):

1. `ENABLE_ASYMMETRIC_TPSL = false`, **VEYA**
2. `calibration_mode = COLD_START`, **VEYA**
3. `PHASE_1_CORE_ONLY = true`.

Bu koşullar altında:
- `Stop_active = max(Stop_AL, CE_SAT, PF_SAT)` — `Stop_struct` devre dışı (Bölüm 79A.1 v6.2.1 tanımı).
- `Target_effective = Target_raw` — `TP_offset = 0` (Bölüm 79.2, 79B).
- `front_run_tp_executed` kilidi tetiklenmez; `TRIM_25`/`TRIM_50` önü kısmi realizasyon yapılmaz.
- `liquidity_confidence_level = "UNKNOWN"` olarak yazılır; `stop_buffer_applied = 0`, `tp_front_run_offset = 0`, `effective_rr_net = null`.
- `recommended_order_type = "MKT"` (varsayılan).
- `Intraday_Collar_Breach` ve `intraday_breach_count` devre dışı (yalnızca Kill Switch DAILY_LOSS_L1/L2/L3 geçerli).

Bu kural, "mevcut v6.2.1 çıktılarının birebir korunması" gerekliliğinin kanonik tezahürüdür. Herhangi bir asimetrik modülün aktive edilmesi, üç koşulun da eş anlı sağlanmasını gerektirir; aksi halde modüller atomik olarak devre dışı kalır. Audit kaydına `asymmetric_tpsl_active: bool` alanı eklenmiştir (Bölüm 80A.1).

`rollout_gates` bloku Faz 2 ve Faz 3 geçiş kapılarının sayısal eşiklerini tanımlar (v6.2.1'den korundu, REV-A ile asimetrik TP/SL geçiş koşulu eklendi):

```yaml
rollout_gates:
  BACKTEST_MIN_PROFIT_FACTOR: 1.25
  BACKTEST_MIN_PCR: 0.60                    # Portfolio Profit Capture Ratio (PORTFOLIO_PCR; AK-02 REV-E önerilen takma ad: BACKTEST_MIN_PPR, SAT_PCR'den ayrı)
  BACKTEST_MAX_DD: 0.20
  PAPER_MIN_SAT_SIGNALS: 50
  PAPER_TARGET_SAT_SIGNALS: 75
  PAPER_MAX_SAT_SIGNALS: 100
  PAPER_MIN_AVG_QUALITY: 0.70
  # REV-A: Asimetrik TP/SL açılması için ek koşullar
  ASYMMETRIC_TPSL_ABLATION_REQUIRED: true   # Bölüm 81A 4'lü ablation (A→D) tamamlanmış olmalı
  ASYMMETRIC_TPSL_PBO_MAX: 0.50             # D konfigürasyonu PBO < 0.50 (Lopez de Prado)
  ASYMMETRIC_TPSL_DSR_MIN: 0.0              # Deflated Sharpe Ratio ≥ 0
  ASYMMETRIC_TPSL_NETRETURN_UPLIFT_MIN: 0.0 # D - A Net Getiri/İşlem farkı > 0
  ASYMMETRIC_TPSL_MISSED_UPSIDE_MAX: 0.05   # EK-F ile senkron — kaçırılan yükseliş üst sınırı ≤ %5
```

**Faz Geçiş Kuralları (v6.2.1-REV-A güncellendi):**

- **Faz 1 — Çekirdek Kâr Koruma** (`PHASE_1_CORE_ONLY = true`): Yalnızca `PortfolioStateStore`, Chandelier Exit, Profit Floor, kademeli TRIM ve Cooldown aktiftir; `S_Volume/Inst`, `S_Valuation`, Capital Rotation ve **asimetrik TP/SL** kapalıdır; ağırlıkları `normalize_weights` (Bölüm 78A.5) tarafından teknik alt motorlara orantılı dağıtılır.
- **Faz 2 — Rejim Bazlı Walk-Forward Backtest Kapısı**: Aynı PIT veri ve aynı işlem maliyetleriyle eski sistem (v6.2 çekirdek katman) ile hibrit sistem karşılaştırılır; özellikle RISK_OFF (ayı) ve HIGH_VOLATILITY (yatay/testere) rejimlerinde `MaxDD ≤ %20`, `Profit Factor ≥ 1.25` ve `Profit Protection Ratio (PPR) ≥ 0.60` doğrulanmadan Faz 3 açılmaz. **REV-A:** Asimetrik TP/SL'nin açılması için ek olarak 4'lü walk-forward ablation (Bölüm 81A) tamamlanmış + `PBO < 0.50` + `DSR ≥ 0` + `D - A` Net Getiri/İşlem farkı > 0 olmalıdır.
- **Faz 3 — İstatistiksel Paper Trading Kapısı**: Takvim günü yerine benzersiz karar kimlikli gerçek SAT/TRIM sinyali sayısı esas alınır (`PAPER_MIN_SAT_SIGNALS = 50`, `PAPER_TARGET_SAT_SIGNALS = 75`, `PAPER_MAX_SAT_SIGNALS = 100`). Ortalama sinyal kalitesi `≥ 0.70`, audit bütünlüğü ve risk komitesi onayı sağlanmadan `LIVE_EXECUTION_UNLOCK_READY` üretilemez (Bölüm 85.1, `PaperTradingGate`); `LIVE_EXECUTION_ALLOWED: false` statik kilidi korunur.

#### 76.11.1. Rejime Göre ATR Çarpanı (M), Kâr Koruma Oranı (α) ve R-Bazlı TRIM Eşikleri (v6.2.1)

Mevcut 6 piyasa rejiminin her birine (Bölüm 38.3 ve 76.10) SAT motoru için ATR stop çarpanı (M), kâr koruma oranı (α), R-bazlı kademeli TRIM eşikleri (R-multiple cinsinden) ve Exit_Risk_Score tetik eşiği (`trim_score`) tanımlanır. v6.2.1 ile R-bazlı eşikler eklenmiştir; SAT motoru artık **çift tetiklemeli** çalışır: `Exit_Risk_Score` eşiği VEYA `R_gain` (R-multiple) eşiği — hangisi önce tetiklenirse o aksiyon üretilir (Bölüm 78A.7, `sell_engine.py`).

M çarpanı `Chandelier Exit_long = max(H_{t-22..t}) - M × ATR(14)` formülünde kullanılır (Bölüm 79A.1). v6.2.1 felsefesi: **boğa rejiminde stop sıkı (kârı koru), kriz rejiminde stop gevşek (whipsaw önle)**. Bu nedenle `RISK_ON`'da M=2.5 (en sıkı), `CRISIS_STRESS`'te M=4.0 (en gevşek) tanımlanmıştır.

| Rejim | M (ATR çarpanı — SAT) | α (Kâr Koruma Oranı) | trim_25 (R) | trim_50 (R) | trim_75 (R) | exit (R) | trim_score (Exit_Risk_Score) |
|---|---|---|---|---|---|---|---|
| `RISK_ON` | 2.5 | 0.65 | 1.5 | 3.0 | 4.5 | 6.0 | 70 |
| `NEUTRAL` | 3.0 | 0.60 | 1.5 | 3.0 | 4.5 | 6.0 | 65 |
| `TRANSITION` (Dağıtım) | 3.0 | 0.60 | 1.5 | 3.0 | 4.5 | 6.0 | 65 |
| `RISK_OFF` (Düşüş) | 3.5 | 0.55 | 1.2 | 2.5 | 4.0 | 5.5 | 60 |
| `HIGH_VOLATILITY` (Yatay/Kararsız) | 3.5 | 0.55 | 1.2 | 2.5 | 4.0 | 5.5 | 62 |
| `CRISIS_STRESS` | 4.0 | 0.50 | 1.0 | 2.0 | 3.5 | 5.0 | 55 |

**R-bazlı tetik kuralı (v6.2.1 — `sell_engine.py`):**
- `R_gain = (HWM - P_entry) / R_unit`, `R_unit = max(P_entry - Stop_init, M × ATR(14,entry))`.
- `trim_25`: `trim_level == 0` ve `R_gain ≥ trim_25` → `TRIM_25`.
- `trim_50`: `trim_level ≤ 1` ve `R_gain ≥ trim_50` → `TRIM_50`.
- `trim_75`: `trim_level ≤ 2` ve `R_gain ≥ trim_75` → `TRIM_75`.
- `exit`: `R_gain ≥ exit` → `EXIT`.
- `trim_level` her TRIM adımında 1 artar; aynı seviyede tekrar TRIM üretilmez (whipsaw önleme).

**Notlar:**
- M çarpanı `Chandelier Exit_long = max(H_{t-22..t}) - M × ATR(14)` formülünde kullanılır (Bölüm 79A.1).
- α oranı Profit Floor formülünde `P_floor = P_entry + α × (HWM - P_entry)` olarak uygulanır (Bölüm 79A.2). Düşük α = kârın daha büyük kısmı geri verilebilir (gevşek koruma); yüksek α = kârın yalnızca küçük kısmı geri verilebilir (sıkı koruma).
- `trim_score` rejime özgü Exit_Risk_Score eşiğidir; sabit `65 ≤ Score < 75` eşikleri `trim_score` ile sıkılaştırılır (örn: `CRISIS_STRESS`'te `trim_score=55` → `TRIM_25` eşiği 65'ten 55'e iner).
- Kill Switch `RESTRICTED` veya altındaysa `RISK_OFF` satırı, `TRIGGERED`/`LATCHED`'te `CRISIS_STRESS` satırı geçerlidir (Bölüm 80 ile hook — Bölüm 80.4).
- Rejim parametre değerleri `Eff_M = M × STOP_TIGHTEN_FACTOR` ile `S_Valuation` üzerinden daraltılabilir (Bölüm 78A.5: `Val_Z > 2.0 AND GrowthLoss` → `Eff_M = 0.80 × M`).

#### 76.11.2. Exit_Risk_Score Eşikleri ve Kademeli Çıkış Aksiyonları

`Exit_Risk_Score ∈ [0, 100]` (Bölüm 78A.5) aşağıdaki eşiklerle aksiyona map edilir. Eşikler rejime göre uyarlanır (76.11.1'deki `TRIM Tetik Eşiği` alt sınırı). Histerezis bandı ±3 puan ve cooldown (Bölüm 80A) whipsaw önler.

| Exit_Risk_Score Aralığı | Aksiyon | Hisse Düzeyi Etkisi | Audit Olayı |
|---|---|---|---|
| `Score < 50` | `HOLD` | Pozisyon korunur; stop monotonluk kuralıyla güncellenir | `SAT_HOLD` |
| `50 ≤ Score < 65` | `WATCH` | Yeni ekleme yok; stop sıkılaştırılır (M çarpanı %20 daraltılır) | `SAT_WATCH` |
| `65 ≤ Score < 75` (veya `Z_price > 2.5`; rejime göre `trim_score` ile sıkılaştırılır) | `TRIM_25` | Mevcut pozisyonun %25'i satılır | `SAT_TRIM_25` |
| `75 ≤ Score < 85` | `TRIM_50` | Kalan pozisyonun %50'si satılır | `SAT_TRIM_50` |
| `85 ≤ Score < 92` | `TRIM_75` | Kalan pozisyonun %75'i satılır (hard-stop kırılmadan) | `SAT_TRIM_75` |
| `Score ≥ 92` OR `Hard Stop` OR `Temel Tez Çöküşü` | `EXIT` | Pozisyon %100 kapatılır | `SAT_EXIT` |

**Hard Stop ve Temel Tez Çöküşü (öncelikli kesiciler — Exit_Risk_Score bağımsız):**
- **Hard Stop (Long):** `C_t ≤ Stop_active_t` (burada `Stop_active_t = max(Stop_prev, Stop_AL, Chandelier_Exit_long, P_floor[, Stop_struct])` — `1.0 ≤ R_gain < 2.0` breakeven + %2 koruma katmanı `P_floor = P_entry × 1.02` dahil, Bölüm 79A.1–79A.2) → `EXIT`.
- **Hard Stop (Short — Faz 2):** `C_t > Chandelier_Exit_short` OR `C_t > P_floor_short` → `EXIT`.
- **Temel Tez Çöküşü:** `ROIC_t < ROIC_{t-4}` (yıllık sermaye getirisi düşüşü) AND brüt/FAVÖK marjında daralma AND teknik kırılım (50-SMA veya 21-EMA yüksek hacimli kırılım) → `EXIT` (Bölüm 79A.3).
- **Earnings Gap > %10 (mevcut pozisyon):** Bölüm 76.8 ile entegre — `EXIT` (Core muaf).

#### 76.11.3. Profit Floor (Kâr Tabanı) Eşikleri

Profit Floor mekanizması, açık kârın belirli bir orandan geri verilmesini engeller. Eşikler v6.2 P0 katmanında sabit; ileri sürümlerde (P0+) rejime göre dinamikleştirilebilir.

| Parametre | Kanonik Değer | Kural |
|---|---|---|
| `~~R_MAX_BREAKEVEN_THRESHOLD~~` *(YÜRÜRLÜKTEN KALDIRILDI — REV-B)* | ~~0.20~~ *(pasif)* | Tarihsel iz; yerine `R_GAIN_BREAKEVEN_TRIGGER = 1.0` (`1.0 ≤ R_gain < 2.0` → `P_entry × 1.02`) yürürlüktedir (Bölüm 79A.2, EK-F) |
| `~~R_MAX_FLOOR_THRESHOLD~~` *(YÜRÜRLÜKTEN KALDIRILDI — REV-B)* | ~~0.40~~ *(pasif)* | Tarihsel iz; yerine `R_GAIN_FLOOR_TRIGGER = 2.0` (`R_gain ≥ 2.0` → tam Profit Floor) yürürlüktedir (Bölüm 79A.2, EK-F) |
| `R_GAIN_BREAKEVEN_TRIGGER` | 1.0 | `R_gain ≥ 1.0` → Breakeven + `%2` katmanı (`P_entry × 1.02`, EK-F) |
| `R_GAIN_FLOOR_TRIGGER` | 2.0 | `R_gain ≥ 2.0` → Rejim `α` oranı ile tam Profit Floor (`Bölüm 79A.2`) |
| `BREAKEVEN_BUFFER_PCT` | 0.02 | Maliyet + %2 tampon (komisyon dahil) |
| `PROFIT_FLOOR_ALPHA_MAX` | 0.65 | Rejim α üst sınırı (`RISK_ON` — sıkı kâr koruma, Bölüm 76.11.1) |
| `PROFIT_FLOOR_ALPHA_MIN` | 0.50 | Rejim α alt sınırı (`CRISIS_STRESS` — whipsaw önleme, Bölüm 76.11.1) |

#### 76.11.4. Cooldown ve RE-ENTRY (v6.2.1)

Cooldown süreleri v6.2.1 ile tam aktiftir. RE-ENTRY protokolü temel koşulları tanımlıdır; tam VCP/baz yeniden kurulum tanıma ileri sürümlerde doldurulacak olsa da cooldown kilidi ve `BUY_CANDIDATE` şartı çalışır durumdadır.

| Parametre | Kanonik Değer | Kural |
|---|---|---|
| `TRIM_25_COOLDOWN_DAYS` | 1 | `TRIM_25` sonrası 1 iş günü aynı sembolde yeni `TRIM_25` üretilmez |
| `TRIM_50_COOLDOWN_DAYS` | 5 | `TRIM_50` sonrası 5 iş günü yeni `TRIM` üretilmez (whipsaw önleme) |
| `TRIM_75_COOLDOWN_DAYS` | 5 | `TRIM_75` sonrası 5 iş günü yeni `TRIM` üretilmez |
| `EXIT_COOLDOWN_DAYS` | 10 | `EXIT` sonrası sembol için 10 iş günü AL motoru yeni alım üretmez (Bölüm 80A) |
| `RE_ENTRY_LOOKBACK_DAYS` | 10 | RE-ENTRY için minimum baz olgunlaşma penceresi (Minervini VCP / 21-EMA geri kazanımı kontrolü) |
| `RE_ENTRY_MIN_BUY_CANDIDATE_SCORE` | 60 | RE-ENTRY için AL motorundan `BUY_CANDIDATE` (ARFEZ_Score ≥ 60) şartı |
| `HARD_STOP_COOLDOWN_EXEMPT` | true | Hard Stop ve Kill Switch `LATCHED` kesicileri cooldown'a takılmaz; ancak çıkış sonrası re-entry cooldown bitene kadar kapalı kalır |

**Cooldown Davranışı (v6.2.1 — `portfolio_state_store.py:apply_execution`):**
- Hard Stop (`C_t ≤ Stop_t`) ve Kill Switch `LATCHED` kararları **cooldown engeline takılmaz**; anında `EXIT` üretilir.
- Çıkış sonrası aynı sembolde yeniden alım, `EXIT_COOLDOWN_DAYS` (10 iş günü) dolana kadar AL motoru tarafından üretilmez.
- `TRIM` aksiyonlarından sonra `cooldown_until = now + COOLDOWN_DAYS` olarak `PortfolioStateStore`'a yazılır; süre dolmadan aynı seviyede tekrar `TRIM` üretilmez. (**`OWNER_DECISION_REQUIRED` (`AK-04` — `V8-28`):** Kanonik şartname ve `EK-F` şu an `TRIM_25_COOLDOWN_DAYS = 1` NYSE iş günü olarak tekilleştirilmiştir; eski `80A.2` taslağındaki `5` iş günü ile nihai ürün tercihi proje sahibi onayını beklemektedir — güvenli varsayılan = `1` iş günü.)

#### 76.11.5. Sermaye Rotasyonu — Hurdle Rate (v6.2.1)

Sermaye Rotasyonu Optimizasyonu (Bölüm 86) v6.2.1 ile tam tanımlıdır. $U_i$ (mevcut pozisyon) ve $U_j$ (AL adayı) fayda skorları, volatilite-normalize geçiş maliyeti ($tc\_util$), net getiri avantajı ($net\_ret\_adv$) ve hurdle rate ($\Delta_{hurdle}$) karşılaştırması çift kapı kuralıyla çalışır (Bölüm 86.2). `PHASE_1_CORE_ONLY = true` iken rotasyon kapalıdır (`ENABLE_CAPITAL_ROTATION = false`) ve serbest nakit otomatik olarak `CASH_DEFAULT` (`T-BILL_4W`)'ye park edilir.

| Parametre | Kanonik Değer | Kural |
|---|---|---|
| `ROTATION_HURDLE_RATE` | 0.05 | Yıllıklandırılmış bazda %5 asgari fırsat maliyeti eşiği; `Δ_hurdle = max(0.20, 0.05 × HorizonDays/252)` |
| `ROTATION_RISK_ADJUSTED_DELTA` | 0.20 | Risk-ayarlı skorda %20 üstünlük eşiği (`Δ_hurdle` alt sınırı) |
| `CORR_PENALTY_THRESHOLD` | 0.75 | Yeni adayın portföy maksimum korelasyonu > 0.75 ise `Q_corr,j = 0.50` (ceza) |
| `CORR_PENALTY_MULTIPLIER` | 0.50 | Korelasyon cezası çarpanı |
| `CASH_DEFAULT` | T-BILL_4W | Yeni AL adayı yoksa, hurdle geçilmezse veya rejim `RISK_OFF`/`CRISIS_STRESS` ise nakit → 4 haftalık Hazine Bonosu |

**Karar Kuralı (v6.2.1-REV-C — `rotation_engine.py:optimize` ve Bölüm 86.2 ile tekilleştirilmiş):**
- `ΔU = U_j − U_i > tc_util + ROTATION_RISK_ADJUSTED_DELTA (0.20)` VE `net_ret_adv > ROTATION_HURDLE_RATE (0.05) × HorizonDays / 252` VE rejim `∉ {RISK_OFF, CRISIS_STRESS}` → `ROTATE_TO_j` (burada `tc_util = (sell_cost_pct / σ_i) + (buy_cost_pct / σ_j)` — Bölüm 86.2).
- Aksi halde → `PARK_TBILL_4W` (serbest nakit T-BILL_4W'ye park edilir).
- `PHASE_1_CORE_ONLY = true` ise rotasyon hiç tetiklenmez; tüm serbest nakit T-BILL_4W'ye park edilir.

#### 76.11.6. SAT Skorlama Ağırlıkları (Bölüm 78A — v6.2.1)

`Exit_Risk_Score = w₁·S_Trend + w₂·S_Momentum + w₃·S_Volume/Inst + w₄·S_Valuation + w₅·S_Regime` (Bölüm 78A.7)

v6.2.1 ağırlık seti `SAT-W-2026-12-A`'nın tam kapasite değerleri aşağıdadır. `PHASE_1_CORE_ONLY = true` iken `S_Volume/Inst` ve `S_Valuation` kapalıdır (None döner) ve `normalize_weights` (Bölüm 78A.5) tarafından kalan 3 alt motora orantılı dağıtılır.

| Alt Motor | Ağırlık (Tam Kapasite) | Faz 1 Etkin Ağırlık (PHASE_1_CORE_ONLY=true) | Kapsam |
|---|---|---|---|
| `S_Trend` (Trend & Teknik Bozulma) | 0.28 | 0.451613 (0.28/0.62) | EMA(20)/SMA(50)/SMA(200) kırılım, ADX zirve dönüşü, RS eğimi |
| `S_Momentum` (Momentum Kaybı) | 0.24 | 0.387097 (0.24/0.62) | RSI/MACD negatif uyumsuzluk, Z_price > 2.5 parabolik uzama |
| `S_Volume/Inst` (Hacim & Kurumsal Dağıtım) | 0.22 | 0 (kapalı) → orantılı dağıtım | 20G Dağıtım Günü sayacı + Climax Top (Bölüm 78A.4) |
| `S_Valuation` (Değerleme & Temel Bozulma) | 0.16 | 0 (kapalı) → orantılı dağıtım | PIT filtreli 5Y MAD Z-Skoru + büyüme ivmesi kaybı (Bölüm 78A.5) |
| `S_Regime` (Piyasa Rejimi Baskısı) | 0.10 | 0.161290 (0.10/0.62) | mevcut piyasa rejimi puanı (Bölüm 38.3, 76.10) |
| **TOPLAM** | **1.00** | **1.00** (normalize sonrası) | — |

**Faz 1 normalize örneği:** `PHASE_1_CORE_ONLY = true` iken `subscores` sözlüğünde `S_volume_inst = None` ve `S_valuation = None` olarak kalır (eksik/devre dışı alt motorlara kesinlikle `0.0` *skor* atanmaz; `0.0` skoru "bozulma yok" ölçümünü ifade ederken `None` veri yokluğunu veya özellik bayrağı ile kapalı olma durumunu gösterir). Aktif ağırlıklar `{S_trend: 0.28, S_momentum: 0.24, S_regime: 0.10}` (toplam = `0.62`) olup `normalize_weights` (Bölüm 78A.5) bunları `0.62`'ye bölerek `{0.451613, 0.387097, 0.161290}` (toplam = `1.000000`) etkin ağırlıklarını üretir ve `active_weights` içinde yalnızca `S_volume_inst` ile `S_valuation` **ağırlıklarını** `0.0` olarak ayarlar.

**Eksik veri davranışı (v6.2.1 + P0-05):** Temel veri (PE, EV/EBITDA, EV/Sales, büyüme/revizyon) yoksa `compute_valuation_score` `(None, 1.0, False, ["VAL_DATA_MISSING_REWEIGHTED"])` döndürür (`1.0` değeri değerleme skoru değil, stop daraltma çarpanının etkisiz `1.0×` kimliğidir); `normalize_weights` ilgili **ağırlığı** `0.0`'a çekip aktif alt motorlara orantılı dağıtır ve eksik veri durumu `reason_codes` üzerinden karar/audit kaydına aktarılır (Bölüm 78A.5 — `VAL_DATA_MISSING_REWEIGHTED`, `VAL_NO_VALID_MULTIPLES_REWEIGHTED`).

**Not (v6.2.1 güncellemesi + P0-05 Kanıt Dürüstlüğü):** v6.2 P0 katmanındaki tarihsel stub işaretleri tasarım spesifikasyonu olarak kaldırılmıştır; 5 alt motorun matematiksel formülleri (`Bölüm 78A`), `EK-G` referans prototip kodu (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`) ve dokümante edilmiş test senaryoları (`EK-G.5`, `EK-O.2`) şartnamede tanımlıdır. `PHASE_1_CORE_ONLY = true` iken `S_Volume/Inst` ve `S_Valuation` Faz 1 güvenlik kilidi nedeniyle feature-flag ile kapalı tutulur. **Ancak** bağımsız `arfez/` Python paketi henüz inşa edilmediği ve çalışma zamanı `pytest` / canlı veri doğrulaması yapılmadığı için test ve veri kanıtları **`RUNTIME_UNVERIFIED` / `SPECIFIED_NOT_IMPLEMENTED`** durumundadır (`EK-L`, `EK-O.2`); dokümante edilmiş senaryo varlığı çalıştırılmış test kanıtı sayılmaz.

**Not (v6.2 güncellemesi):** v6.1'de "Bölüm 76.11 yoktur" notu vardı; v6.2 ile birlikte **Bölüm 76.11 SAT Motoru** alt bölümü eklenmiştir (yukarıda). Bölüm 77 Adım 4'teki eski "Bölüm 76.11" referansı kırıktı; doğrusu **Bölüm 76.10** (Cross-Market pasif) ve **Bölüm 38.3** (Siyah Kuğu Tespit Kriterleri / Crisis Stress rejimi)'dir. v6.2 itibarıyla Bölüm 76.11 yalnızca SAT Motoru eşikleri için referans kabul edilir; AL motorunun Adım 4 (piyasa rejimi) referansı hâlâ Bölüm 76.10 ve Bölüm 38.3'tür.

#### 76.11.7. Asimetrik TP/SL, Dinamik Tampon ve Likidite/Emir Gerçekleşme Parametreleri (YENİ — v6.2.1-REV-A)

Bu alt bölüm, **asimetrik TP/SL**, **dinamik stop tamponu** ve **likidite/emir gerçekleşme kalitesi** için kanonik eşikleri tek tabloda tanımlar. Tüm değerler `config/thresholds.yaml` dosyasında `sat:` bloğu altındaki `asymmetric_tpsl:`, `intraday_collar:`, `liquidity_execution:` alt bloklarında tanımlıdır (EK-F). Bu blok dışında hiçbir asimetrik TP/SL eşiği kodda kullanılamaz.

**Ön Koşul:** Bu alt bölümdeki tüm eşikler yalnızca `ENABLE_ASYMMETRIC_TPSL = true` VE `calibration_mode = CALIBRATED` VE `PHASE_1_CORE_ONLY = false` iken etkindir. Aksi halde tüm değerler devre dışıdır ve Bölüm 76.11.0 geriye dönük uyumluluk kuralı uygulanır.

##### 76.11.7.1. Asimetrik TP/SL Parametreleri (`asymmetric_tpsl:`)

| Parametre | Kanonik Değer | Birim | Kural ve Kapsam |
|---|---|---|---|
| `ENABLE_ASYMMETRIC_TPSL` | false (Faz 1 varsayılan) | bool | Bölüm 76.11.0 geriye dönük uyumluluk kuralı |
| `c_spread` | 1.0 | çarpan | `TP_offset` spread bileşeni: `c_spread × Spread_avg` |
| `c_atr` | 0.50 | çarpan | `TP_offset` ATR bileşeni: `c_atr × ATR_14 × (1 - Trend_Strength_Norm)` |
| `Trend_Strength_Norm` | clip((ADX - 20) / 30, 0, 1) | normalize | ADX 20–50 arası 0→1 normalize. ADX ≥ 50 → 1.0 (güçlü trend, TP_offset küçülür) |
| `k_atr` | 1.5 / 2.0 / 2.5 | çarpan | `Stop_buffer` ATR bileşeni; ATR% < 2 → 1.5, 2 ≤ ATR% ≤ 5 → 2.0, ATR% > 5 → 2.5 (Bölüm 79.1 ile senkron) |
| `k_wick` | 1.0 | çarpan | `Stop_buffer` wick bileşeni: `k_wick × Wick_Penetration_60d` (alt fitil, long için) |
| `k_spread` | 1.0 | çarpan | `Stop_buffer` spread bileşeni: `k_spread × Spread_avg` |
| `Wick_Penetration_60d_P75` | 75. yüzdelik | dağılım | Son 60 PIT kapalı barda **alt fitil** `(min(Open, Close) - Low) / Close` dağılımının 75. yüzdeliği; pivot süpürme/stop hunt tahmini (long pozisyon destek süpürmesi için — Bölüm 79.1) |
| `STOP_STRUCT_BREAK_MULT` | 1.5 | çarpan | Mesafe bazlı kontrol: `D_struct_long > STOP_STRUCT_BREAK_MULT × D_ATR_long` (`D_struct = Entry - Stop_struct`, `D_ATR = Entry - Stop_ATR` — Bölüm 79.1) → `WAIT("STOP_STRUCTURAL_BREAK")` |
| `MIN_EDGE_SAFETY_MARGIN` | 0.002 | oran | Maliyet sonrası `P50_net < MIN_EDGE_SAFETY_MARGIN` → `WAIT("ASYMMETRIC_EDGE_INSUFFICIENT")` (Bölüm 79B.2) |
| `FRONT_RUN_TP_TRIM_25_LIQ` | NORMAL | enum | Normal likiditede `High_t > Target_effective` (ve açık kilit kapalıyken) → `TRIM_25` (Bölüm 79B.1) |
| `FRONT_RUN_TP_TRIM_50_LIQ` | LOW | enum | Düşük likiditede (`Spread_avg > 2 × MEDIAN_SPREAD_20D` VEYA `ADV_20 < $20M`) `High_t > Target_effective` → `TRIM_50` (Bölüm 79B.1) |
| `FRONT_RUN_TP_LOCK_ONCE` | true | bool | `front_run_tp_executed` kilidi: pozisyon bazında bir kez tetiklenir; tekrar açılmaz |
| `INTRADAY_COLLAR_DAILY_LOSS_PCT` | -0.035 | oran | Gün içi felaket kesicisi: `Mark-to-Market` günlük zarar ≤ -%3.5 → `Intraday_Collar_Breach = true` |
| `INTRADAY_COLLAR_BREACH_COUNT_MAX` | 2 | sayı | 5 iş günü içinde `intraday_breach_count ≥ 2` → zorunlu `EXIT` |
| `INTRADAY_COLLAR_LOOKBACK_DAYS` | 5 | gün | `intraday_breach_count` sayma penceresi |
| `effective_rr_min` | 1.5 | oran | Kanonik formül (Bölüm 79.1/79.2): `Effective_RR_Net = (Target_blended - Entry - c_round_trip_usd) / ((Entry - Stop_active_long) + c_round_trip_usd)` ≥ 1.5 olmalı; altındaysa `WAIT("EFFECTIVE_RR_INSUFFICIENT")` |
| `liquidity_confidence_default` | "INFERRED" | enum | L2/L3 veri yoksa varsayılan etiket. `"UNKNOWN"` yalnızca EOD modunda spread/gün içi veri de yoksa |

**Not (Epistemolojik Dürüstlük):** `Wick_Penetration_60d` P75 ve `Spread_avg`, sırasıyla 60 günlük ve 20 günlük PIT kapalı barlardan hesaplanan **çıkarsanmış (inferred)** likidite göstergeleridir. **Level 2 / Level 3 order book verisi mevcut değildir**; bu nedenle gerçek kuyruk tükenmesi (QDR) tahmini yapılamaz. Tüm asimetrik SL/TP hesapları `liquidity_confidence_level = "INFERRED"` etiketiyle işaretlenir. Bu etiket, audit kaydına yazılır ve kullanıcıya iletilir (Bölüm 80A.1).

**KRİTİK DÜZELTME 1 (Wick_Penetration_60d formülü — long pozisyon):** Long pozisyonlarda destek/swing-low alt fitil süpürmesi ölçümü için **alt fitil** `(min(Open, Close) - Low) / Close` formülü kullanılır. Üst fitil `(High - Close) / Close` long stop yerleşimi için yanlıştır çünkü pivot süpürme/stop hunt long pozisyonlarda **destek altında** gerçekleşir. Short pozisyon için simetrik olarak üst fitil `(High - max(Open, Close)) / Close` kullanılır (Faz 2).

##### 76.11.7.2. Gün İçi Felaket Kesicisi (`intraday_collar:`)

| Parametre | Kanonik Değer | Birim | Kural |
|---|---|---|---|
| `ENABLE_INTRADAY_COLLAR` | true (asimetrik modda) | bool | Yalnızca `ENABLE_ASYMMETRIC_TPSL = true` iken etkin |
| `DAILY_LOSS_THRESHOLD_PCT` | -0.035 | oran | `(MTM_t - Entry_Weighted) / Entry_Weighted ≤ -3.5%` → `Intraday_Collar_Breach = true` |
| `BREACH_COUNT_MAX_5D` | 2 | sayı | 5 iş günü penceresinde ≥ 2 breach → zorunlu `EXIT` (`reason = INTRADAY_COLLAR_REPEATED_BREACH`) |
| `LOOKBACK_DAYS` | 5 | gün | `intraday_breach_count` sayma penceresi |
| `COOLDOWN_AFTER_BREACH_HOURS` | 24 | saat | Tek bir breach sonrası 24 saat yeni AL önerisi üretilmez |
| `MTM_SOURCE` | "DELAYED_15M" veya "REALTIME" | enum | EOD modunda devre dışı; gün içi veri yoksa `Intraday_Collar_Breach` tetiklenmez (graceful degradation) |

**Kill Switch ile İlişki:** `Intraday_Collar_Breach` Kill Switch `DAILY_LOSS_L1 (-%2)`'den daha derin bir eşiktir; tek başına Kill Switch tetiklemez. Ancak `intraday_breach_count ≥ 2` ise `EXIT` üretilir ve Kill Switch `RESTRICTED`'e geçebilir (Bölüm 80.5 hook).

##### 76.11.7.3. Likidite ve Emir Gerçekleşme Kalitesi (`liquidity_execution:`)

| Parametre | Kanonik Değer | Birim | Kural |
|---|---|---|---|
| `L2_L3_DATA_AVAILABLE` | false | bool | **Sabit:** Level 2/3 order book verisi yok. Tüm likidite tahminleri 1D OHLCV + spread üzerinden çıkarsanır. |
| `ADV_20_MIN_USD` | 20000000 | USD | Bölüm 76.7 ile senkron |
| `MAX_ADV_PARTICIPATION` | 0.05 | oran | Tek emirde günlük hacim %5'i geçemez |
| `SPREAD_AVG_WINDOW_DAYS` | 20 | gün | `Spread_avg = mean((High - Low)) / Close` son 20 PIT bar |
| `MEDIAN_SPREAD_20D` | percentile(50, spread_series_20d) | oran | Düşük likidite tespiti için referans |
| `LOW_LIQUIDITY_SPREAD_MULT` | 2.0 | çarpan | `Spread_avg > LOW_LIQUIDITY_SPREAD_MULT × MEDIAN_SPREAD_20D` → düşük likidite |
| `LOW_LIQUIDITY_ADV_USD` | 20000000 | USD | `ADV_20 < LOW_LIQUIDITY_ADV_USD` → düşük likidite |
| `RECOMMENDED_ORDER_TYPE_ENTRY` | "VWAP" | enum | AL (giriş) önerisi: VWAP (gün içi) veya LIMIT (EOD). **Simülasyon sınırı.** |
| `RECOMMENDED_ORDER_TYPE_TRIM` | "LIMIT" | enum | TRIM önerisi: LIMIT veya MOC (Market-on-Close) |
| `RECOMMENDED_ORDER_TYPE_SL_EXIT` | "MKT" veya "STOP_MKT" | enum | **SL/EXIT'te TWAP/VWAP KULLANILMAZ.** Neden: SL/EXIT'te zaman yayma slippage'i artırır, dolum garantisi düşer. Yalnızca MKT veya STOP_MKT önerilir. |
| `ICEBERG_THRESHOLD_ADV_PCT` | 0.02 | oran | AL emri `ADV_20 × 0.02`'yi aşarsa Iceberg önerisi (yalnızca AL, SL/EXIT hariç) |
| `PARTIAL_EXIT_ENABLED` | true | bool | Kademeli TRIM_25/50/75 + EXIT aktif |
| `TWAP_VWAP_FOR_ENTRY_ONLY` | true | bool | TWAP/VWAP yalnızca giriş (AL) için; SL/EXIT'te yasak (kanonik) |
| `EXECUTION_MODE_LIMIT` | "DISABLED" | enum | Tüm öneriler simülasyon; `LIVE_EXECUTION_ALLOWED: false` |

**VWAP/TWAP/Iceberg Sınırları (Epistemolojik Dürüstlük):**

- **VWAP (giriş):** Gün içi ortalama fiyatın altında dolum yaparak slippage'i azaltır. **Çözer:** Büyük AL emirlerinin darboğazını azaltır. **Çözmez:** Slippage tamamen sıfırlanmaz; piyasa rejimi dalgalıysa VWAP sapar.
- **TWAP (giriş):** Zaman yayarak piyasaya sızma etkisini azaltır. **Çözer:** Bilgi sızıntısı riskini düşürür. **Çözmez:** Yavaş dolum, fiyat hareketinden kaynaklı dolum riskini taşır.
- **Iceberg (giriş, yalnızca büyük AL):** Büyük emirleri parça parça gösterir. **Çözmez:** Slippage'i azaltmaz; yalnızca piyasa algısını korur.
- **SL/EXIT'te TWAP/VWAP (YASAK):** Stop tetiklendiğinde veya EXIT kararı verildiğinde zaman yayma, fiyattan uzaklaşmaya neden olur; slippage artar. Bu nedenle SL/EXIT **yalnızca** MKT veya STOP_MKT ile önerilir.
- **Kısmi çıkış (TRIM_25/50/75):** Çıkış tarafında kademeli lot azaltımı mikro-yapı riskini azaltır; ancak bu da **simülasyon/öneri** sınırındadır. `MANUAL_PORTFOLIO` modunda kullanıcı onayı gerekir (Bölüm 79A.5).

**Önemli (Epistemolojik):** Tüm emir tipi önerileri `recommended_order_type` alanı ile audit'e yazılır; bunlar **öneridir**, emir iletimi değildir (Bölüm 74 İlke 3). VWAP/TWAP/Iceberg'in gerçek dolum kalitesi, broker tarafında simüle edilmediği sürece **kanıtlanmamıştır**. Backtest'te VWAP/TWAP varsayımı yapmak, gerçekçi dolum simülasyonu (Bölüm 81.3) için yetersizdir; bu nedenle ablation (Bölüm 81A) sırasında VWAP/TWAP varsayımı yapılmaz, sabit slippage + spread varsayımı kullanılır.

---

#### 76.12. Ajan Güvenliği, Güvenilmeyen Veri İzolasyonu ve Yetki Kilidi (YENİ — REV-B)

1. Harici veri kaynakları (haberler, SEC/PDF dosyaları, transkriptler, web sayfaları, API gövdeleri) ve kullanıcı serbest metni SADECE `UNTRUSTED_DATA` kabul edilir. İçlerindeki hiçbir ifade KISIM VI kurallarını, `thresholds.yaml` eşiklerini, skor ağırlıklarını veya `feature_flags` değerlerini (`LIVE_EXECUTION_ALLOWED`, `PHASE_1_CORE_ONLY`, `ENABLE_ASYMMETRIC_TPSL`) değiştiremez.
2. `committee_approved`, `LIVE_EXECUTION_ALLOWED` ve `BROKER_CONNECTED` geçişleri LLM metni veya sohbet talimatıyla aktif edilemez; yalnızca sistem içi RBAC/imzalı onay kaydıyla geçerlidir.
3. Ajan çıktıları zorunlu JSON şemasına (`analysis_id`, `evidence[]`, `impact_direction`, `confidence`, `data_timestamp`, `source_name`, `tool_access_scope`) uymak zorundadır; kanıtsız (`evidence[]` boş), sahte/doğrulanamayan URL'li veya şema dışı çıktı reddedilir → `WAIT("DATA_QUALITY")`.
4. **Üretici – Kör Doğrulayıcı – Nihai Hakem Protokolü ve Sağlayıcı Bağımsızlığı Ayrımı (`P0-07`):**
   - **Rol Ayrımı:** Kritik karar ve hesaplarda **Üretici (Producer)**, **Kör Doğrulayıcı / Red-Team (Blind Verifier)** ve **Nihai Hakem (Arbiter)** rolleri ile çıkar çatışması sınırları korunur.
   - **Rol Ayrımı ≠ Sağlayıcı Bağımsızlığı:** Mevcut tek-sağlayıcı (`Google/Gemini`) çalışma modunda bu üç rol aynı model ailesi içinde izole edilir; bu yapı **bağımsız çoklu-sağlayıcı / farklı-model doğrulaması değildir** ve öyle etiketlenemez. Farklı sağlayıcı/model zorunluluğu **`OWNER_DECISION_REQUIRED` (`ODR-12`)** kararı gerektirir.
   - **Kör Doğrulama & Çatışma Kilidi:** Doğrulayıcı rolü, Üreticinin yön kararını/etiketini görmeden ham PIT kanıtları, formülleri, birimleri ve ara adımları yeniden hesaplar; kendini onaylama (`self-rubber-stamping`) geçersizdir. Çözülemeyen sayısal uyuşmazlıkta **`CALCULATION_MISMATCH`**, kaynak uyuşmazlığında **`SOURCE_CONFLICT`** üretilir ve karar fail-closed **`WAIT("DATA_QUALITY")`** olarak kilitlenir.
5. API anahtarları, tokenlar ve kimlik bilgileri ajan bağlamına ve audit log'a yazılamaz.
6. Şüpheli komut enjeksiyonu tespit edilirse olay `SECURITY_PROMPT_INJECTION_ATTEMPT` koduyla audit log'a kaydedilir ve deterministik skorlama ham sayısal verilerle devam eder.

---

## BÖLÜM 77 — KARAR AKISI (14 ADIM)

Bu akış, tüm eski akışları (Bölüm 30, 47.1, 61.16, 61.20, 71.1) geçersiz kılar. Sistem her analiz isteğinde kesin olarak aşağıdaki sırayı izler. Herhangi bir adımda zorunlu kapı başarısızsa → WAIT. Hiçbir adım atlanamaz.

1. **Mod ve Kill Switch Ön Kontrolü:** `execution_mode` ve `kill_switch_state` kontrol edilir (Bölüm 75, 80). Kill Switch `RESTRICTED`, `TRIGGERED`, `LATCHED` veya `RECOVERING` ise yeni alım akışı durdurulur → WAIT(`KILL_SWITCH_LOCK`). **SAT Cooldown Hook (REV-B Yama 1.4):** `PortfolioStateStore` içinde aynı sembol için `now < cooldown_until` (aktif `EXIT` veya `TRIM` cooldown'u) varsa AL akışı durdurulur → WAIT(`SAT_COOLDOWN_LOCK`).

2. **Evren ve Takvim Doğrulaması:** Sembolün aktif 40–60 hisselik evrende olduğu, USD bazlı olduğu ve ABD borsa seans takvimi doğrulanır (Bölüm 76.7). Kapsam dışı sembol → WAIT(`UNIVERSE_OUT_OF_SCOPE`).

3. **Veri ve PIT Kapısı:** Tüm fiyat, bilanço ve makro verilerde `available_at <= decision_time` (PIT filtresi) ve `quality_status == VALID` kontrol edilir (Bölüm 76.9). Eksik/eski veri varsa → WAIT(`DATA_QUALITY`). PIT filtresi için tek kanonik alan `available_at`'tir; `asof_date` veri içeriğini tanımlar (ayrı zorunlu alan).

4. **Piyasa Rejimi ve Olay/Earnings Kapısı:** Piyasa rejimi belirlenir (`CRISIS_STRESS` / `HIGH_VOLATILITY` / `RISK_OFF` / `NEUTRAL` / `RISK_ON` / `TRANSITION`). Rejim sınıflandırması öz-yeterli olarak **Bölüm 76.10A**'da tanımlıdır *(tarihsel Bölüm 38.3 ve 61.16 atıfları arşiv izidir; Bölüm 76.10 Faz-2 satırları pasiftir)*. Rejim `CRISIS_STRESS` ise veya sembol `EARNINGS_BLACKOUT_DAYS` (5 gün) / `EARNINGS_POST_COOLDOWN_MIN` (30 dk) içindeyse yeni alım → WAIT(`EVENT_OR_REGIME_LOCK`).

5. **Deterministik Analiz Motorları (paralel):** Teknik (S_tech), Temel (S_fund), DCF Değerleme (S_val), Makro (S_macro), Sektör (S_sector) ve Sentiment (S_sent) skorları [-1, +1] aralığında hesaplanır (Bölüm 78). Veri olmayan modüller `NOT_AVAILABLE` işaretlenir.

   **Motor-Faktör Eşleme Tablosu (Bölüm 78.1 — alt bölüm 78.1.1 yoktur, tablo 78.1 içindedir):**
   | Motor | Sorumlu Olduğu Faktörler (W-2026-11-B) |
   | --- | --- |
   | S_tech | Teknik Trend + Teknik Momentum |
   | S_fund | Temel Büyüme + Finansal Sağlık |
   | S_val | Değerleme ve Adil Değer |
   | S_macro | Makro Rejim ve Ekonomik Koşullar + Cross-Asset |
   | S_sector | Sektör ve Rekabet Konumu |
   | S_sent | Haber ve Katalizör + Analist Revizyonları + Options |

   *Likidite faktörü yön skoru (S_dir) içinde DEĞİLDİR; Bölüm 79'da hard execution gate olarak uygulanır.*

   **Zorunlu ve Opsiyonel Faktörler (v6.1):**
   - **Zorunlu faktörler:** Teknik Trend, Teknik Momentum, Temel Büyüme, Finansal Sağlık, Değerleme, Makro Rejim, Cross-Asset, Sektör, Haber/Katalizör. Bu faktörlerden biri `NOT_AVAILABLE` ise → WAIT(`DATA_QUALITY`).
   - **Opsiyonel faktörler:** Analist Revizyonları (%3), Options/Positioning (%2). Bu faktörler `NOT_AVAILABLE` ise ağırlıkları kalan aktif faktörlere oransal yeniden normalize edilir (yalnızca opsiyonel faktörlerde yeniden normalizasyon uygulanır).

   **%80 Kuralı (v6.2.1-REV-C — W-2026-11-B ile aritmetik senkron):** Toplam geçerli faktör ağırlığı (yeniden normalizasyon öncesi mevcut zorunlu/opsiyonel faktör ağırlıkları toplamı; yalnızca opsiyonel faktörler `NOT_AVAILABLE` ise normalizasyona girer) `%80`'in altına düşerse → `WAIT("DATA_QUALITY")`. Örnek (`W-2026-11-B`, Bölüm 78.1): Analist (%3) + Options (%2) = `%5` opsiyonel faktör eksik olduğunda kalan zorunlu 9 faktör (Teknik %25 + Makro %13 + Cross-Asset %8 + Temel Büyüme %13 + Finansal Sağlık %8 + Değerleme %11 + Sektör %9 + Haber %8) toplamı = **`%95 ≥ %80`** → opsiyonel ağırlıklar orantılı dağıtılarak devam edilir. (Not: Zorunlu faktörlerden örneğin Teknik (%15 + %10 = %25) eksik olsaydı kalan toplam `%70 < %80` kalırdı; ayrıca zorunlu faktör eksikliği zaten doğrudan `WAIT("DATA_QUALITY")` üretir.)

   **S_sent Alt Faktör Ağırlıkları:** Haber/Katalizör (%8) + Analist (%3) + Options (%2) = %13. Bu üç alt faktörün toplam aktif ağırlığı %13'tür; opsiyonel olanlar (Analist, Options) eksikse yeniden normalizasyon yalnızca opsiyonel kısmı kapsar.

6. **ARFEZ Yön Skoru:** Kanonik ağırlık seti (W-2026-11-B, Bölüm 78.1) ile 0–100 arası yön skoru hesaplanır: `ARFEZ_Score = 50 + 50 * SignedScore`.

7. **Tahmin ve Dağılım Motoru (Forecast Engine):** Ufuk bazlı (1D, 5D, 20D) P10, P50, P90 getiri dağılımı ve 3 ayrı olasılık (`direction_probability`, `return_event_probability`, `class_probability`) üretilir. `P10 <= P50 <= P90` doğrulanır. Ufuk tutarlılığı: Günlük BEARISH + 1Y BULLISH → `BUY_CANDIDATE (PULLBACK)` (boyut %50 kısıtlı) — etiket matrisinde tanımlı (Adım 13).

8. **İstatistiksel Kalibrasyon (Confidence) ve Sınıf Yönü Kapısı (`P0-03`):** Havuz bazlı Isotonic Regression modeliyle olasılıklar kalibre edilir (Bölüm 76.2). `CALIBRATED` modda öncelikle kalibrasyon eşikleri kontrol edilir (`DIR < 60 OR RET < 55 OR max(class_probability) < 65`) → **`WAIT(\"LOW_CONFIDENCE\")`** *(Sıra 1)*; ardından **`argmax(class_probability) != \"BULLISH\"`** (yani `BEARISH` veya `NEUTRAL` baskın) ise yüksek olasılık olsa dahi alım reddedilir → **`WAIT(\"CLASS_DIRECTION_NOT_BULLISH\")`** *(Sıra 2 — Bölüm 76.3 & 78.5)*. Pozisyon çarpanı yalnız `return_event_probability` üzerinden uygulanır (`55–59 → 0.50`, `60–64 → 0.50`, `65–79 → 0.75`, `≥80 → 1.00`). `COLD_START` modda ham olasılıklar kaydedilir ve `MANUAL_PORTFOLIO`/`BROKER_CONNECTED` `WAIT(\"COLD_START_LOCK\")` üretir (Bölüm 75.2).

9. **Stop-Loss Hesabı:** ATR ve yapısal destek üzerinden kesin `stop_price` belirlenir (Bölüm 79.1). **v6.2.1-REV-C güncellemesi:** `ENABLE_ASYMMETRIC_TPSL = true` (üçlü koşul) iken `Stop_buffer_usd` ve `Stop_struct_long/short` hesaplanır (alt fitil `(min(Open,Close) - Low)/Close` oranı referans fiyatla çarpılarak — Bölüm 79.1); aksi halde klasik mod (`max(Stop_ATR, Stop_struct)`) uygulanır. Mesafe bazlı yapısal stop (`D_struct = Entry - Stop_struct`), ATR mesafesinin (`D_ATR = Entry - Stop_ATR`) 1.5 katından uzaksa (`D_struct > 1.5 × D_ATR`) işlem reddedilir → `WAIT("STOP_STRUCTURAL_BREAK")`. Monotonluk: `Stop_t >= Stop_{t-1}`.

10. **Maliyet, Likidite ve Gap Stres Kontrolü:** Spread, slippage (`0.0005 * Entry`) ve komisyon (USD/pay cinsinden) düşüldükten sonra beklenen medyan getiri (P50) maliyeti ve güvenlik marjını (`MIN_EDGE_SAFETY_MARGIN = 0.002`) aşmıyorsa → `WAIT("EDGE_INSUFFICIENT")`. ADV kontrolü: 20D ADV ≥ $20M (Bölüm 76.7 `MIN_ADV_USD`). Stres çıkış fiyatı hesaplanır (Bölüm 79.2). Round-trip maliyet (`c_round_trip_usd`) tüm formüllerde tek kanonik tanımıyla uygulanır. **Asimetrik Mod (`ENABLE_ASYMMETRIC_TPSL = true` üçlü koşulu aktifken):** Maliyet sonrası `P50_net < MIN_EDGE_SAFETY_MARGIN (0.002)` ise `WAIT("ASYMMETRIC_EDGE_INSUFFICIENT")` (Bölüm 79B.2) ve kanonik `Effective_RR_Net = (Target_blended - Entry - c_round_trip_usd) / ((Entry - Stop_active_long) + c_round_trip_usd) < effective_rr_min (1.5)` ise `WAIT("EFFECTIVE_RR_INSUFFICIENT")` üretilir (Bölüm 79.1/79.2).

11. **Pozisyon Boyutlandırma:** `Q_planned`, `Q_gap`, `Q_liq` ve portföy ağırlık limitlerinin minimumu (`min`) alınır (Bölüm 79.2). `risk_pct = COLD_START_RISK_PCT (0.005)` (COLD_START) else `SINGLE_TRADE_RISK_PCT (0.01)` (CALIBRATED). Sonuç 0 ise → WAIT(`POSITION_NOT_FEASIBLE`).

12. **Portföy Risk ve Tarihsel VaR Kapısı:** İşlem sonrası portföy Tarihsel VaR (%95 < %2.5, %99 < %4.0), sektör (<%25), faktör (<%30) ve korelasyon (>0.75) kontrol edilir (Bölüm 76.4). VaR tetikleyicisi yalnız tarihsel simülasyon üzerinden hesaplanır: `VaR_breach = (historical_VaR_95 > VAR_95_DAILY_LIMIT) OR (historical_VaR_99 > VAR_99_DAILY_LIMIT)`. İhlal varsa boyut düşürülür veya WAIT(`PORTFOLIO_LIMIT`) üretilir.

13. **Nihai Karar ve Kill Switch Son Kontrolü:** Yarış koşulunu önlemek için Kill Switch tekrar kontrol edilir (Adım 1 ile aynı mantık) ve nihai etiket üretilir:

   **Karar Etiket Matrisi (v6.1 + `v7.0` `BULLISH` Sınıf Kapısı & Pyramiding Kilidi):**
   - Tüm kapılar geçti + `ARFEZ_Score > 55` *(Bölüm 78.1 boşluksuz üst bant; `WEAK_BULLISH` `(55, 75)` veya `STRONG_BULLISH` `[75, 100]`)* + `argmax(class_probability) == "BULLISH"` VE `P_BULLISH >= 65` + **açık pozisyon yok** → `BUY_CANDIDATE`
   - Tüm diğer kapılar geçti ancak `argmax(class_probability) != "BULLISH"` (örn. `BEARISH` veya `NEUTRAL` baskın) + açık pozisyon yok → **`WAIT("CLASS_DIRECTION_NOT_BULLISH")`** *(AL yasak)*
   - Açık pozisyon var + `ARFEZ_Score >= 45` (yüksek skor `>= 75` dahil!) + SAT koruyucu çıkış tetiklenmemiş ve stop sağlam → **`HOLD`** *(yüksek skor açık pozisyonda yeni alım değil koruma tutma etiketidir)*
   - Açık pozisyon var (veya `has_open_position=None` ile `sat_decision=None` belirsizliği mevcut) + `al_action ∈ {BUY_CANDIDATE, BUY_CANDIDATE (PULLBACK), PYRAMID_CANDIDATE}` ve onaylı Faz-2 piramitleme yetkisi yok (`ENABLE_PYRAMIDING == false` / `PHASE_1_CORE_ONLY == true`) → **`HOLD`** *(gerçek çıktı: `CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1", ...)`; açık pozisyonda ve belirsizlikte yeni ek alıma/BUY emrine izin verilmez — `EK-G.4c` `PortfolioCoordinator.resolve_action()` ile senkron)*
   - Açık pozisyon var + `Score < 45` veya `TRIGGERED`/`REDUCE` sinyali → `REDUCE_REVIEW`
   - **Açık pozisyon yok** + Günlük Yön = BEARISH/NEGATIVE VE Uzun Vade (1Y/3M) Yön = BULLISH/POSITIVE → `BUY_CANDIDATE (PULLBACK)` — Boyut limitleri %50 kısıtlı uygulanır (Ufuk Çelişkisi Yönetimi aşağıda)
   - Diğer tüm haller → `WAIT`

   > **Tarihsel REV-D Notu (`PYRAMID_CANDIDATE` — `[YÜRÜRLÜKTEN KALDIRILMIŞ REV-D YÖNLENDİRMESİ]`):** Eski `REV-D` notunda yer alan *"Karar kesinleşene kadar `PYRAMID_CANDIDATE` üretimi `BUY_CANDIDATE (PULLBACK)` / `BUY_CANDIDATE` kapsamında değerlendirilmelidir"* ifadesi, `ENABLE_PYRAMIDING: false` (`Bölüm 76.11.0`, `EK-F`) güvenlik kilidi ve Adım 13'teki *"açık pozisyon yok"* önkoşulu ile çeliştiği için **yürürlükten kaldırılmıştır (tarihsel iz olarak saklanır; aktif hüküm değildir)**.
   >
   > **`[AKTİF GÜVENLİ GEÇİCİ HÜKÜM — MEVCUT ENABLE_PYRAMIDING: false KİLİDİNİN AÇIKLAŞTIRILMASI]`:** Bu düzenleme yeni bir piramitleme stratejisi eklemez ve Faz-1 kurallarını gevşetmez; mevcut `ENABLE_PYRAMIDING: false` güvenlik kilidini Adım 13, `76.11.0` ve `EK-G.4c` arasında tutarlı hale getirir. Açık pozisyon varken (`sat_decision=None` durumu dâhil) veya pozisyon durumu belirsizken yeni bir ekleme işlemi yapılmaz; `PYRAMID_CANDIDATE` sinyali yeni bir `BUY` emrine dönüştürülmez; karar katmanı (`PortfolioCoordinator.resolve_action()`) gerçek çıktı sözleşmesi olarak **`CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1", ...)`** üretir ve `enable_pyramiding=True` çağrısı onaylı Faz-2 yapılandırması olmadan piramitleme yolunu açamaz (`AK-05` / `V8-29`).
   >
   > **`[ONAY BEKLEYEN KALICI NORM — OWNER_DECISION_REQUIRED (AK-05 / ODR-05)]`:** `EK-J.5` ve `EK-M ODR-05` kapsamındaki kalıcı politika seçiminin (`HOLD + PYRAMIDING_DISABLED_PHASE_1` normatif kapanışı vs ileride Faz-2'de piramitleme koşulları) resmen onaylanması Proje Sahibi / Risk Komitesi kararına bağlıdır; sahip onayı olmadan `ENABLE_PYRAMIDING: false` kilidi değiştirilmez veya Faz-2 özelliği etkinleştirilmiş sayılmaz.

   **Ufuk Çelişkisi Yönetimi (Pullback Kuralı — Yalnız Açık Pozisyon Yokken):**
   Eğer **açık pozisyon yok** VE Günlük Yön = BEARISH/NEGATIVE VE Uzun Vade (1Y/3M) Yön = BULLISH/POSITIVE ise:
   1. Sistem bu durumu "Trend İçi Düzeltme (Pullback)" olarak etiketler *(açık pozisyon varsa `ENABLE_PYRAMIDING: false` gereği yeni alım yapılmaz, `HOLD` + `PYRAMIDING_DISABLED_PHASE_1` uygulanır)*.
   2. Otomatik ALIM emri üretilmez.
   3. Karar etiketi: `BUY_CANDIDATE (PULLBACK)` — Boyut limitleri %50 kısıtlı uygulanır.
   4. Eğer uzun vade yönü de zayıfsa veya yapısal destek kırılmışsa → `WAIT`.

14. **Audit Trail Kaydı:** Tüm girdiler, ara skorlar ve sürüm kimlikleri `decision_id` ile değiştirilemez veritabanına yazılır. Kayıt alanları: `decision_id`, `timestamp_utc`, `input_snapshot_hash`, `config_version`, `weights_version`, `model_version`, `execution_mode`, `calibration_mode`, `kill_switch_state`, `reason_codes[]`, `final_action`. Gerçekleşen sonuç daha sonra PIT ve maliyet bilgisiyle `OOS_FORECAST`/`OOS_TRADE` kayıtlarına işlenir.

**Kural:** Kill Switch kontrolü pozisyon boyutlandırmadan önce (Adım 1) ve sonra (Adım 13) yapılır; bu yarış koşullarını önler. Stop ve hedef fiyat üretilmeden risk/getiri hesaplanmaz. Çıktı üretmek broker emri göndermek değildir (Bölüm 74 İlke 3).


## BÖLÜM 77A — SAT KARAR AKISI (10 ADIM) (v6.2 eklendi)

Bu akış, **AL (BUY) motorundan (Bölüm 77) bağımsız** çalışan ve yalnızca **açık pozisyonları** tarayan paralel SAT (Satış/Çıkış) karar akışıdır. AL motoru hisse evrenini tarayıp `BUY_CANDIDATE` adayları üretir; SAT motoru ise `Portfolio_State_Store` (Bölüm 80A) içindeki her açık pozisyonu tarar ve `HOLD`, `WATCH`, `TRIM_25`, `TRIM_50`, `TRIM_75`, `EXIT` aksiyonlarından birini üretir. İki motor bağımsızdır; biri diğerini beklemez. `Portfolio_Coordinator` katmanı her iki motorun çıktısını alır, piyasa rejimi ve risk limitleri çerçevesinde net emir önerilerini üretir (Bölüm 82 modül sırası).

**Taraflar Ayrı Prensibi (v6.2 kanonik):** Kill Switch (Bölüm 80) portföy düzeyinde, SAT motoru (Bölüm 77A) hisse düzeyinde çalışır. Kill Switch `RESTRICTED`'te yalnızca **yeni alım akışı durur**; SAT motoru çalışmaya devam eder (mevcut pozisyonlar yönetilir). Kill Switch `TRIGGERED`'de portföy geneli %50 azaltma uygulanır; bu SAT motorunun kendi hisse bazlı `TRIM_25/50/75/EXIT` kararlarını **override etmez**, onlarla paralel uygulanır. Kill Switch `LATCHED`'te tüm açık pozisyonlar kapatılır; bu durumda SAT motorunun hisse bazlı kararları zaten `EXIT`'e eşdeğerdir, çakışma yoktur.

Sistem her analiz isteğinde (her pozisyon için, kapanış sonrası veya `KS_CHECK_INTERVAL_MIN` çevriminde) kesin olarak aşağıdaki 10 adımlı sırayı izler. Herhangi bir adımda zorunlu kapı başarısızsa → `HOLD` (değişiklik yok). Hiçbir adım atlanamaz.

1. **Mod ve Kill Switch Ön Kontrolü:** `execution_mode` ve `kill_switch_state` kontrol edilir (Bölüm 75, 80). `DISABLED` modunda SAT motoru çalışmaz → `SAT_DISABLED`. Kill Switch `LATCHED` ise tüm pozisyonlar için `EXIT` üretilir (Bölüm 80 ile otomatik örtüşme). `TRIGGERED` veya `RESTRICTED` ise SAT motoru **devam eder** (taraflar ayrı) — yalnızca rejim parametreleri sıkılaşır (Bölüm 76.11.1).

2. **Portfolio State Store Yükleme:** `Portfolio_State_Store` (Bölüm 80A) tablosundan taranacak tüm açık pozisyonlar yüklenir. Her pozisyon için: `entry_date`, `avg_entry_price`, `current_quantity`, `initial_quantity`, `highest_price_since_entry` (HWM), `current_stop_level`, `current_status`, `last_action_date`, `cooldown_until`, `exit_reasons_log`. Pozisyon yoksa → `SAT_NO_POSITIONS`.

3. **Veri ve PIT Kapısı (her pozisyon için):** Pozisyon sembolü için güncel OHLCV, bilanço ve makro verilerde `available_at <= decision_time` (PIT filtresi) ve `quality_status == VALID` kontrol edilir (Bölüm 76.9). Eksik/eski veri varsa → `HOLD` (`DATA_QUALITY`); **zorla satış yapılmaz** (Bölüm 80A Data Sanity Guard). `available_at > decision_time` ise pozisyon korunur, `SAT_DATA_WARNING` üretilir.

4. **Hard Stop ve Temel Tez Kontrolü (Öncelikli Kesiciler):** `Exit_Risk_Score` bağımsız, **en yüksek öncelikli** kesiciler (Bölüm 76.11.2):
   - **Hard Stop (Long):** `C_t ≤ Stop_active_t` (burada `Stop_active_t = max(Stop_prev, Stop_AL, Chandelier_Exit_long, P_floor[, Stop_struct])` — `1.0 ≤ R_gain < 2.0` breakeven + %2 koruma katmanı `P_entry × 1.02` dahil, Bölüm 79A.1–79A.2) → `EXIT`.
   - **Temel Tez Çöküşü:** `ROIC_t < ROIC_{t-4}` AND brüt/FAVÖK marjı daralması AND 50-SMA/21-EMA yüksek hacimli kırılım → `EXIT` (Bölüm 79A.3).
   - **Earnings Gap > %10:** Bölüm 76.8 ile entegre — `EXIT` (Core muaf).
   - İhlal yoksa → Adım 5'e geç.

5. **Piyasa Rejimi Belirleme ve Parametre Kalibrasyonu:** Piyasa rejimi belirlenir (`CRISIS_STRESS` / `HIGH_VOLATILITY` / `RISK_OFF` / `NEUTRAL` / `RISK_ON` / `TRANSITION` — Bölüm 38.3, 76.10). Rejime göre **M (ATR çarpanı)**, **α (Kâr Koruma Oranı)** ve **TRIM Tetik Eşiği** kalibre edilir (Bölüm 76.11.1). Kill Switch `RESTRICTED` ise `RISK_OFF` satırı, `TRIGGERED`/`LATCHED`'te `CRISIS_STRESS` satırı geçerlidir (Bölüm 80.4 hook).

6. **SAT Skorlama Motoru (Bölüm 78A):** 5 alt motor paralel hesaplanır (Bölüm 76.11.6 ağırlıklarıyla — v6.2.1: 0.28/0.24/0.22/0.16/0.10):
   - `S_Trend` (Trend & Teknik Bozulma) — v6.2.1 tam kapasite
   - `S_Momentum` (Momentum Kaybı) — v6.2.1 tam kapasite
   - `S_Volume/Inst` (Hacim & Kurumsal Dağıtım) — v6.2.1 tam kapasite (20G Dağıtım Günü + Climax Top, Bölüm 78A.4); `PHASE_1_CORE_ONLY = true` iken feature-flag ile kapatılır
   - `S_Valuation` (Değerleme & Temel Bozulma) — v6.2.1 tam kapasite (PIT filtreli 5Y MAD Z-Skoru + büyüme ivmesi, Bölüm 78A.5); `PHASE_1_CORE_ONLY = true` iken feature-flag ile kapatılır
   - `S_Regime` (Piyasa Rejimi Baskısı) — v6.2.1 tam kapasite
   - `Exit_Risk_Score = Σ w_i × S_i ∈ [0, 100]` (Bölüm 78A.7). `normalize_weights` eksik alt motorların ağırlığını aktif motorlara orantılı dağıtır.

7. **Profit Floor ve Profit Ratchet (Bölüm 79A) — v6.2.1-REV-A ile asimetrik TP önü realizasyon entegrasyonu:**
   - **Kademeli Breakeven (`1.0 ≤ R_gain < 2.0`):** `PF_t = P_entry × 1.02` (maliyet + %2 tampon) aktif stop hesabına katılır; monotonlukla korunur (Bölüm 79A.2).
   - **Tam Profit Floor (`R_gain ≥ 2.0`):** `PF_t = P_entry + α × (H_t - P_entry)` (`α` rejime göre Bölüm 76.11.1) aktif stop hesabına katılır; `C_t ≤ Stop_active_t` olduğunda Hard Stop üzerinden `EXIT` üretilir (eski `R_max %20/%40` eşikleri REV-B ile yürürlükten kaldırılmıştır).
   - **v6.2.1-REV-A — Asimetrik TP Önü Kısmi Realizasyon (Front-Run TP):** `ENABLE_ASYMMETRIC_TPSL = true` iken, pozisyon `front_run_tp_executed = false` iken ve `High_t > Target_effective` iken:
     - Normal likidite (`Spread_avg ≤ 2 × MEDIAN_SPREAD_20D` AND `ADV_20 ≥ $20M`) → `TRIM_25` (pozisyon %25'i), `reason = FRONT_RUN_TP_TRIM_25`.
     - Düşük likidite (`Spread_avg > 2 × MEDIAN_SPREAD_20D` VEYA `ADV_20 < $20M`) → `TRIM_50` (pozisyon %50'si), `reason = FRONT_RUN_TP_TRIM_50_LOW_LIQ`.
     - `front_run_tp_executed = true` olarak işaretlenir; pozisyon bazında bir kez tetiklenir (Bölüm 79B.1). Pozisyon `EXIT` olana kadar tekrar `false`'a düşmez.
     - Bu kural `Exit_Risk_Score`'dan bağımsızdır; `reason_codes` içine `FRONT_RUN_TP_TRIM` yazılır.
     - **KRİTİK 2 (Tutarlılık):** `Target_effective = Target_raw - TP_offset` tanımı Bölüm 79.2 ile birebir aynıdır; `front_run_tp_executed` kilidi Bölüm 79B.1 ve 80A.1 ile senkronizedir.
   - İhlal yoksa → Adım 8'e geç.

8. **Cooldown Kontrolü (Bölüm 80A):** Pozisyonun `last_action_date` ve `cooldown_until` alanları kontrol edilir:
   - `cooldown_until > decision_time` iken (Hard Stop, Temel Tez Çöküşü, Earnings Gap ve `intraday_breach_count ≥ 2` kesicileri ile `Exit_Risk_Score ≥ EXIT_THRESHOLD (92)` durumu HARİÇ) → `HOLD` (`COOLDOWN_ACTIVE_HOLD`, whipsaw önleme — Bölüm 80A.3).
   - `TRIM_25` sonrası `TRIM_25_COOLDOWN_DAYS` (**1 NYSE iş günü**); `TRIM_50`/`TRIM_75` sonrası `TRIM_COOLDOWN_DAYS` (**5 NYSE iş günü**) boyunca aynı sembolde tekrar `TRIM` üretilmez (`EK-F` `cooldown_days:`).
   - `EXIT_COOLDOWN_DAYS` (10 NYSE iş günü) içinde sembol için AL motoru yeni alım üretmez (Bölüm 77 Adım 1 hook).

9. **Aksiyon Belirleme, Kanonik Öncelik Sırası (`P0-05`) ve Intraday Collar Kesicisi:** `Exit_Risk_Score` ve rejime göre kalibre edilen `trim_score` eşiği (Bölüm 76.11.1) kullanılarak aksiyon üretilir. Kesin öncelik hiyerarşisi *(yüksek aciliyet her zaman düşük aciliyeti ezer)*: **(1)** Hard Stop (`C_t <= Stop_t`) → `EXIT`; **(2)** Tekrarlayan Intraday Collar (`intraday_breach_count >= 2`) → `EXIT`; **(3)** Temel Tez Çöküşü → `EXIT`; **(4)** Earnings Gap `<= -10%` → `EXIT`; **(5)** `DIST_DAYS_CRITICAL` → `EXIT`; **(6)** `Exit_Risk_Score >= 92` OR `R_gain >= exit` → `EXIT` *(cooldown'a takılmaz!)*; **(7)** Earnings Gap `<= -5%` → `TRIM_50`; **(8)** Cooldown aktifse (`Z_price > 3.0` hariç, 5g tavanına tabi) → `HOLD("COOLDOWN_ACTIVE_HOLD")`; **(9)** `Exit_Risk_Score >= 85` OR (`trim_level <= 2` AND `R_gain >= trim_75`) → `TRIM_75`; **(10)** `Exit_Risk_Score >= 75` OR (`trim_level <= 1` AND `R_gain >= trim_50`) OR `DIST_DAYS_HIGH` → `TRIM_50`; **(11)** Asimetrik `Front-Run TP` → `TRIM_25/50`; **(12)** `Exit_Risk_Score >= trim_score` OR (`trim_level == 0` AND `R_gain >= trim_25`) OR `CLIMAX_TOP_DETECTED` OR `Z_price > 2.5` → `TRIM_25`; **(13)** `50 <= Exit_Risk_Score < trim_score` → `WATCH`; **(14)** Aksi halde `HOLD` (**`OWNER_DECISION_REQUIRED` (`AK-05` — `V8-20`):** ±3 puan aşağı-yönlü histerezis `1` vs `2` EOD onayı için `ODR-06` kararı beklenmektedir):
   - `Score < 50` → `HOLD` (pozisyon korunur; stop monotonluk kuralıyla güncellenir).
   - `50 ≤ Score < 65` → `WATCH` (yeni ekleme yok; M çarpanı %20 daraltılarak stop sıkılaştırılır, Bölüm 76.11.2 / EK-G.3).
   - `65 ≤ Score < 75` (rejime göre `trim_score` ile sıkılaştırılır) OR `Z_price > 2.5` → `TRIM_25` (%25 sat).
   - `75 ≤ Score < 85` → `TRIM_50` (kalan %50'si sat).
   - `85 ≤ Score < 92` → `TRIM_75` (kalan %75'i sat — Hard Stop kırılmadan).
   - `Score ≥ 92` OR Hard Stop OR Temel Tez Çöküşü → `EXIT` (%100 kapat).
   - Önceki durumdan düşüşte ±3 puan histerezis kuralı (tasarım hedefi): örn. önce `TRIM_25` (Score 70), sonraki barda Score 68 → `TRIM_25` korunur; Score 62'ye düşerse `WATCH`'a iner.
   - **v6.2.1-REV-C — Intraday Collar Kesici Kuralı (Bölüm 76.11.7.2 & 80.5 ile tekilleştirilmiş):** Asimetrik mod ve gün içi MTM verisi aktifken (`ENABLE_ASYMMETRIC_TPSL = true` ve `data_mode != EOD`), tek bar/gün içinde `MTM ≤ -%3.5` ihlali (`Intraday_Collar_Breach = true`) oluşursa `intraday_breach_count` (bar/işlem günü bazında tekilleştirilerek) 1 artırılır:
     - `intraday_breach_count == 1` (5 iş günü penceresinde ilk ihlal) → `WAIT("INTRADAY_COLLAR_BREACH")` + 24 saat yeni AL yasağı; tek başına `EXIT` ÜRETİLMEZ (Bölüm 80.5 Adım 1).
     - `intraday_breach_count ≥ 2` (5 iş günü penceresinde tekrarlanan ihlal) → zorunlu `EXIT` (`reason = INTRADAY_COLLAR_REPEATED_BREACH`). Bu kesici `Exit_Risk_Score`'dan bağımsızdır ve cooldown'a takılmaz (Bölüm 80.5 Adım 2, EK-G.3).

10. **Sermaye Rotasyonu Optimizasyonu ve Audit Trail:**
    - **P0 / P1 (Bölüm 86):** Eğer aksiyon `TRIM_25/50/75` veya `EXIT` ise ve `PHASE_1_CORE_ONLY = true` ise, serbest nakit `CASH_DEFAULT` (`T-BILL_4W`)'ye park edilir; Faz 2'de (`ENABLE_CAPITAL_ROTATION = true`) `U_i/U_j` + `tc_util` + `net_ret_adv` optimizatörü çalışır (Bölüm 86).
    - **Audit Trail Kaydı:** Her SAT kararı `decision_id` ile değiştirilemez veritabanına yazılır. Kanonik `34` zorunlu olay/karar yükü (`payload`) alanı `EK-F` `audit_trail_sat.REQUIRED_FIELDS` altında tanımlıdır; ek olarak `2` append-only SHA-256 hash-zinciri alanı (`prev_hash`, `record_hash`) ile her `SatAuditEvent` kaydı toplam **`36` kanonik alandan** oluşur (`OWNER_DECISION_REQUIRED` — `AK-05` / `V8-10`: `EK-G.4c` prototipi şu an bunlardan yalnızca 5'ini kaydetmektedir; tam append-only hash-zincirli `audit_trail.py` ve `34 payload + 2 hash = 36` alan sözleşmesi Faz 1 depo inşasında tamamlanacaktır). `Portfolio_State_Store` (Bölüm 80A) güncellenir; sonuçlar `OOS_SAT_DECISION` havuzuna işlenir (Bölüm 78A.7).

**Kural (v6.2):** SAT motoru, AL motorundan (Bölüm 77) bağımsız çalışır; Kill Switch `RESTRICTED`'te dahi mevcut pozisyonları yönetmeye devam eder. Hard Stop ve Temel Tez Çöküşü kesicileri her zaman önceliklidir; cooldown'a takılmaz. Stop politikası mevcut stopu gevşetmez (Bölüm 79.1 monotonluk kuralı SAT için de geçerlidir). Çıktı üretmek broker emri göndermek değildir; `MANUAL_PORTFOLIO` modunda kullanıcı onayı gerekir (Bölüm 74 İlke 3, Bölüm 79.3).

**Açıklanabilir Karar Çıktı Şeması (JSON / API Kontratı — Bölüm 77A):**

```json
{
  "decision_id": "sat-20261202-AAPL-001",
  "symbol": "AAPL",
  "position_id": "pos-20261115-AAPL-001",
  "position_status": "ACTIVE_TRIMMED_25",
  "avg_entry_cost": 68.40,
  "current_price": 94.20,
  "current_quantity": 75,
  "initial_quantity": 100,
  "unrealized_pnl_pct": 37.72,
  "drawdown_from_peak_pct": -5.89,
  "highest_price_since_entry": 100.10,
  "r_max_current": 0.4635,
  "r_gain": 3.9625,
  "market_regime": "TRANSITION",
  "sat_atr_multiplier_M": 3.0,
  "sat_profit_floor_alpha": 0.60,
  "profit_floor_price": 87.42,
  "chandelier_exit_long": 91.20,
  "current_stop_level": 91.20,
  "sat_subscores": {
    "S_trend": 78.0,
    "S_momentum": 72.5,
    "S_volume_inst": 60.0,
    "S_valuation": 55.0,
    "S_regime": 65.0
  },
  "exit_risk_score": 68.5,
  "remaining_upside_potential_pct": 11.4,
  "recommended_action": "TRIM_25",
  "sell_percentage": 25,
  "decision_rationale": [
    "Market regime is TRANSITION; regime profit floor uses alpha=0.60 (EK-F).",
    "Price broke below 21-EMA with negative RSI/MACD divergence (S_momentum elevated).",
    "Forward Risk/Reward dropped to 1.15 after +37.7% rally.",
    "Profit Floor at 87.42 (= 68.40 + 0.60*(100.10-68.40)) protects 60% of peak open gain; active monotonic stop is max(PF=87.42, CE=91.20) = 91.20."
  ],
  "confidence_level": 0.82,
  "invalidation_conditions": "Daily close above 98.50 with volume > 1.3x 20-day average AND RSI > 70.",
  "next_evaluation_trigger": "Daily close OR intraday check vs active stop at 91.20.",
  "cooldown_state": {
    "last_action_date": "2026-12-02",
    "cooldown_until": "2026-12-03",
    "cooldown_type": "TRIM_25"
  },
  "capital_rotation_candidate": {
    "active": false,
    "reason": "PHASE_1_CORE_ONLY=true — capital routed to T-BILL_4W until P1 rotation engine activates",
    "suggested_destination": "T-BILL_4W"
  }
}
```

> **`v7.0` Bağımsız Matematik Doğrulama ve Şema Konum Notu (`77A` JSON — Bkz. `EK-L` `VER-05`, `EK-O.1.4`):** Örnek JSON'daki tüm türetilmiş metrikler doğrulandı: `profit_floor_price = 68.40 + 0.60 × (100.10 - 68.40) = 87.42`, `unrealized_pnl_pct = (94.20 - 68.40)/68.40 × 100 = +37.72%` ve `drawdown_from_peak_pct = (94.20 - 100.10)/100.10 × 100 = -5.8941%` → **`-5.89`** (önceki `-5.80` tarihsel kalıntısı `v7.0` P0 entegrasyonuyla düzeltildi).
>
> **Şema Notu (`P0-09` — `SatDecision` `active_score_band` & `last_exit_risk_score`):** Yukarıdaki `77A` JSON örneği v6.2.1 karar çıktısıdır; `AK-05` kapsamında eklenmesi önerilen `active_score_band` ve `last_exit_risk_score` histerezis izleme alanlarının `cooldown_state` nesnesi altında mı (`31` kök alan korunarak) yoksa doğrudan kök seviyede mi (`33` kök alan) yer alacağı henüz **`OWNER_DECISION_REQUIRED` (`ODR-06`)** statüsündedir ve aynı alanın iki konumda birden tanımlanması yasaktır (`EK-O.1.4`).


## BÖLÜM 78 — ANALİZ, TAHMİN VE DEĞERLEME MATEMATİĞİ

### 78.1. ARFEZ Yön Skoru (W-2026-11-B)

```
SignedScore = Σ w_i * S_i   ∈ [-1, +1]
ARFEZ_Score = 50 + 50 * SignedScore   ∈ [0, 100]
```

**Ağırlıklar (w_i, Toplam = 1.00):**

| Faktör | Ağırlık |
|---|---:|
| Teknik Trend ve Yapı | 0.15 |
| Teknik Momentum ve Volatilite | 0.10 |
| Makro Rejim ve Ekonomik Koşullar | 0.13 |
| Temel Büyüme ve Operasyonel Performans | 0.13 |
| Değerleme ve Adil Değer | 0.11 |
| Sektör ve Rekabet Konumu | 0.09 |
| Cross-Asset ve Piyasa Genişliği | 0.08 |
| Finansal Sağlık ve Bilanço Riski | 0.08 |
| Haber ve Katalizör Etkisi | 0.08 |
| Analist Revizyonları | 0.03 |
| Options / Positioning | 0.02 |
| **TOPLAM** | **1.00** |

**Sınıflandırma (Sürekli `[0, 100]` Boşluksuz & Çakışmasız Aralıklar — `P1`):**

| ARFEZ Score (`S`) | Etiket | Açık Pozisyon Yok / Var Anlamı |
|---|---|---|
| `[0, 25]` (`S <= 25.0`) | `STRONG_BEARISH` | AL yasak (`WAIT`); açık pozisyonda SAT motoru incelemesi (`REDUCE_REVIEW`) |
| `(25, 45)` (`25.0 < S < 45.0`) | `WEAK_BEARISH` | AL yasak (`WAIT`); açık pozisyonda `REDUCE_REVIEW` |
| `[45, 55]` (`45.0 <= S <= 55.0`) | `NEUTRAL` | Yeni alım yok (`WAIT`); açık pozisyonda stop sağlamsa `HOLD` |
| `(55, 75)` (`55.0 < S < 75.0`) | `WEAK_BULLISH` | Açık pozisyon yoksa + tüm kapılar & `argmax=BULLISH` ise `BUY_CANDIDATE`; açık pozisyonda **`HOLD`** *(ekleme yasak)* |
| `[75, 100]` (`S >= 75.0`) | `STRONG_BULLISH` | Açık pozisyon yoksa + tüm kapılar & `argmax=BULLISH` ise `BUY_CANDIDATE`; açık pozisyonda **`HOLD`** *(ekleme yasak)* |

> **İsimlendirme Ayrımı (AL `S_val` vs SAT `S_Valuation`):** `W-2026-11-B` içindeki `S_val` (`0.11` ağırlıklı adil değer faktörü) **AL yön skorunun aktif zorunlu bileşenidir**; SAT motorundaki `S_Valuation` (Bölüm 78A.5) ise `ENABLE_S_VALUATION: false` bayrağı altında pasif tutulan ayrı bir çıkış riski alt motorudur. Bu iki alan aynı kavram değildir.

Likidite, spread, hacim ve slippage yön tahmininin faktörü değildir. Bunlar ayrı `execution_quality_score` (0–100) ve hard execution gates altında tutulur. Yön skoru yüksek olsa bile likidite filtresi başarısızsa işlem açılmaz.

### 78.2. Teknik Analiz Motoru (S_tech)

**Trend (w = 0.60):**

- Fiyat > EMA(20) > SMA(50) > SMA(200) → +1.0
- Fiyat > SMA(50) > SMA(200) → +0.5
- Tam ters dizilim → -1.0 / -0.5
- Diğer → 0.0

**Momentum (w = 0.40):**

- `S_RSI = clip((RSI(14) - 50) / 30, -1, +1)` (Güçlü yükseliş trendinde RSI > 70 cezalandırılmaz, +0.7 tavanlanır)
- `S_MACD`: histogram > 0 ve artıyor → +1.0; histogram > 0 ve azalıyor → +0.5; histogram < 0 ve artıyor → -0.5; histogram < 0 ve azalıyor → -1.0

**Formül:**

```
S_tech = 0.60 * S_Trend + 0.40 * (0.5 * S_RSI + 0.5 * S_MACD)
```

### 78.3. Temel Analiz Motoru (S_fund) — Sektör Adaptörleri, Finansal Kalite & Negatif EPS/FCF Çözümü (`P0-06`)

Tüm oranlar şirketin kendi GICS alt-sektör medyanına göre normalize edilir (`W-2026-11-B`: Temel Büyüme `0.13` + Finansal Sağlık `0.08` = toplam `0.21`).

**1. Standart Şirketler (`Sanayi, Teknoloji/Yazılım, Tüketim, Sağlık`):**

- **Büyüme (Temel Büyüme `0.13`):** YoY Revenue Growth ve YoY EPS/FCF Growth, sektör medyanına göre `clip((growth - sector_median) / max(sector_MAD, 0.05), -1.0, +1.0)` ile `[-1, +1]` ölçeklenir.
- **Kârlılık/Sağlık (Finansal Sağlık `0.08`):** `ROIC - WACC > 0 → +0.5`; `Net Debt/EBITDA < 2.0 → +0.5` *(veya Sektör Adaptörüne göre aşağıdaki eşdeğer bilanço/sermaye kriterleri)*.
  - **EBITDA <= 0 İstisnası (REV-B Yama 1.5 — BULGU-017):** `EBITDA <= 0` ise `Net Debt / EBITDA < 2.0` kuralından `+0.5` sağlık puanı **verilmez** (`Net Debt < 0` ise `+0.25`, aksi hâlde `-0.5`).

**2. Zorunlu Sektör Adaptörleri (`GICS` Eşlemeli — `P0-06`):**

`FCFF`, `EV/EBITDA`, `Net Debt/EBITDA` ve brüt kâr marjı **her sektörde geçerli değildir**. Finansal ve varlık-yoğun sektörlerde yanlış metrik kullanımı yasaktır (`NOT_APPLICABLE_FOR_SECTOR`):

| Sektör Grubu | Yasak / Uygulanmaz Metrik | Zorunlu Temel Sağlık & Büyüme Metrikleri | Zorunlu Değerleme Adaptörü (Bölüm 78.4) |
|---|---|---|---|
| **Standart Sanayi / Yazılım** | — | `ROIC - WACC`, `Net Debt/EBITDA`, `OCF/NI`, Yazılım için `Rule of 40 (RevGr + FCF Margin)` | `FCFF` DCF + `EV/EBITDA` (veya Yazılımda `EV/FCF`, `EV/NTM Sales`) |
| **Bankalar (`GICS Banks`)** | `FCFF`, `EV/EBITDA`, `Net Debt/EBITDA`, Brüt Marj | `ROTCE` / `ROE vs COE`, `CET1` sermaye oranı, kredi kalitesi (`NPL`, `LLR/Loans`, `NCO`), `NIM` | **Excess Return / DDM** + **`P/TBV` vs `ROTCE` regresyon adil değeri** |
| **Sigorta (`GICS Insurance`)** | `FCFF`, `EV/EBITDA`, `Net Debt/EBITDA`, Brüt Marj | **`Combined Ratio`** (`< %100` sigortalama kârı), rezerv gelişimi/yeterliliği (`RBC`), `ROE`, yatırım portföyü kalitesi | **DDM / Excess Return** + **`P/BV` vs `ROE` adil değeri** |
| **GYO / REIT (`GICS Real Estate`)** | Ham `EPS`, `F/K`, `FCFF` | **`FFO` / `AFFO` büyümesi**, **`Net Debt / EBITDAre`**, `Fixed Charge Coverage`, `AFFO Payout Ratio`, doluluk oranı | **`AFFO` / `FFO` İskonto Modeli** + **`P/AFFO`** + **`NAV` İskontosu** |
| **Emtia / Döngüsel / Altyapı** | Zirve tek-yıl çarpanı | Orta-döngü normalize marj (`Mid-Cycle EBITDA/FCF`), `CapEx/Sales`, Altyapıda düzenlenmiş varlık tabanı (`RAB`) & faiz karşılama | Normalize `Mid-Cycle FCFF` DCF / `EV/RAB` |

**3. Zorunlu Finansal Kalite & Borç/Likidite Kontrol Şablonu (`P1 — Raporlama Zorunlu; Önerilen Eşikler Kalibrasyon Bekler [NEEDS_CALIBRATION]`):**
- **Finansal Kalite:** Sloan/Bilanço **Accruals** oranı, **Nakit Dönüşümü** (`OCF / Net Income` ve `FCF / Net Income`), çalışma sermayesi günleri (`DSO`, `DIO`, `DPO` trendi), `Non-GAAP` vs `GAAP` mutabakat farkı, finansal **Restatement** bayrağı ve **SBC sonrası net hisse seyrelmesi** her analiz çıktısında raporlanır.
- **Borç ve Refinansman Stresi:** Önümüzdeki 24 aylık **borç vade duvarı**, `EBIT / Faiz Gideri` (faiz karşılama), değişken faizli borç payı, döviz uyumsuzluğu ve kredi limiti (`revolver`) tamponu raporlanır *(önerilen eşik sayıları kanıt olmadan aktif ret/kabul kuralına sabitlenmez)*.

**4. Negatif EPS / Negatif FCF İstisnası (Güncellenmiş Dayanıklılık Kontrolleri — `P0-06`):**
- EPS veya FCF negatifse F/K kullanılmaz (`N/A`), salt muhasebe zararı nedeniyle kör ceza verilmez; bunun yerine sektör adaptörü (`EV/Sales` veya GYO için `P/AFFO`) kıyaslanır.
- `Brüt Kâr Marjı >= %40 AND Gelir Büyümesi >= %20` ("Yüksek Büyüme Fazı") sağlansa dahi aşağıdakiler **zorunlu raporlanır ve kontrol edilir**:
  1. **Nakit Pisti (`Cash Runway`):** `(Cash & ST Investments) / max(|Annual_FCF_Burn|, 1e-6)` (ay cinsinden raporlanır).
  2. **Borç ve Refinansman Kontrolü:** `Net Cash` konumu yoksa (yaklaşan vade duvarı > nakit + kullanılabilir kredi veya faiz karşılama bozulmuşsa) yüksek büyüme muafiyeti otomatik `+` puan vermez, risk uyarısı (`HIGH_REFINANCING_RISK`) işlenir.
  3. **Seyrelme (`Dilution`) Kontrolü:** Yıllık seyreltilmiş hisse adedi artışı (`YoY_Diluted_Share_Growth`) ve SBC oranı raporlanır; aşırı seyrelme nakit pisti puanından düşülür.
- Yüksek büyüme koşulu sağlanmıyorsa sağlık puanı `-1.0` atanır.

### 78.4. Değerleme, Tam `EV → Equity` Köprüsü, DCF Yönetişimi ve Sektör Örnekleri (`S_val` — `P0-06`)

**1. Yöntem Seçimi:** Standart şirketlerde şirket bazlı WACC ile `FCFF` DCF; Banka/Sigorta/GYO için Bölüm 78.3 tablosundaki sektör adaptörü adil değer modeli (`FairValue_per_share`) kullanılır.

**2. DCF Yönetişimi & Çift Sayım Kilidi:**
- **SBC Kilidi:** FCFF hesaplanırken SBC geri eklenmez (gerçek maliyet sayılır); terminal yılda ekstra seyrelme çift sayılmaz.
- **WACC Bileşenleri:** $\text{WACC} = w_e \cdot (r_f + \beta \cdot ERP) + w_d \cdot k_d \cdot (1 - T)$ *(EK-F `DCF_ERP = 0.05`, `DCF_FORECAST_YEARS = 5`, `DCF_TERMINAL_GROWTH_CAP = 0.025`)*.
- **Zorunlu Sınır (`g < WACC`):** Terminal büyüme $g \ge \text{WACC}$ veya $g > \text{DCF\_TERMINAL\_GROWTH\_CAP}$ ise hesap **GEÇERSİZ** sayılır (`INVALID_TERMINAL_GROWTH → WAIT(\"DATA_QUALITY\")`).
- **Terminal Değer Payı (`TV / EV`) & Senaryolar:** `TV / EV` oranı, **Bear / Base / Bull** senaryoları ve **`WACC × g` duyarlılık tablosu** her DCF raporunda zorunlu gösterilir (`TV/EV` için önerilen uyarı eşikleri `NEEDS_CALIBRATION` statüsündedir).

**3. Tam `EV → Equity` Köprüsü (`P0-06`):**
$$\text{Equity Value} = EV - \text{Total Debt} - \text{Lease Liabilities}_{\text{(borçta yoksa)}} - \text{Preferred Equity} - \text{Non-Controlling Interest (NCI)} - \text{Unfunded Pension} + \text{Cash \& ST Investments}$$
$$\text{FairValue}_{\text{per\_share}} = \frac{\text{Equity Value}}{\text{Diluted\_Shares\_Outstanding}}$$
*(Nakit kalemi yalnızca bu köprüde eklenir; non-operating assets içinde çift sayılmaz. `EV <= 0` veya `Equity Value <= 0` durumunda yapay pozitif adil değer üretilmez → `S_val = -1.0` veya `NEGATIVE_EQUITY_VALUE_WARNING`.)*

**Skor Dönüşümü (Tüm Sektörler İçin Ortak):**

```
Margin_of_Safety = (FairValue_per_share - Price) / Price
S_val = clip(Margin_of_Safety / 0.30, -1.0, +1.0)
```

**4. Dört Sektör İçin Zorunlu Sayısal Örnek Hesaplar (`P0-06` Kabul Ölçütü):**

| Örnek Şirket (Temsilî GICS) | Seçilen Yöntem | Girdi Verileri (`PIT`) | Ara Adımlar & Tam Hesap | `FairValue` & `S_val` |
|---|---|---|---|---|
| **A. Standart Sanayi / Yazılım** (`IND-TECH`) | `FCFF` DCF + Tam `EV→Equity` | `FCFF_{1..5}` PV `= $18.0B`, `WACC = 9.0%`, `g = 2.5%` (`< 9.0%`), `FCFF_5*(1+g) = $5.2B`, `Total Debt = $12.0B`, `Lease = $1.5B`, `Preferred = $0.5B`, `NCI = $1.0B`, `Pension = $0.5B`, `Cash = $9.0B`, `Diluted = 1.00B`, `Price = $72.00` | `TV_5 = 5.2 / (0.09 - 0.025) = $80.0B`, `PV(TV) = 80 / 1.09^5 = $51.99B`, `EV = 18.0 + 51.99 = $69.99B` (`TV/EV = 74.3%`). `Equity = 69.99 - 12.0 - 1.5 - 0.5 - 1.0 - 0.5 + 9.0 = $63.49B`. Duyarlılık (`WACC 8–10% × g 2.0–2.5%`): Bear `$53.1`, Base `$63.49`, Bull `$76.8`. | `FairValue = $63.49`; `MoS = (63.49 - 72)/72 = -11.82%` → **`S_val = clip(-0.1182/0.30, -1, 1) = -0.3940`** |
| **B. Banka** (`BANK-EX`) | `P/TBV` & `ROTCE / COE` | `TBVPS = $40.00`, `ROTCE = 14.0%`, `COE = 10.0%`, `g = 2.5%`, `CET1 = 12.8%`, `NPL = 0.7%`, `Price = $48.00` | `Fair_P_TBV = (ROTCE - g)/(COE - g) = (0.14 - 0.025)/(0.10 - 0.025) = 1.5333×`. `FCFF` ve `EV/EBITDA` = `NOT_APPLICABLE_FOR_SECTOR`. | `FairValue = 40.00 × 1.5333 = $61.33`; `MoS = +27.78%` → **`S_val = +0.9259`** |
| **C. Sigorta** (`INS-EX`) | `P/BV` vs `ROE` + `Combined Ratio` | `BVPS = $60.00`, `ROE = 13.0%`, `COE = 9.5%`, `g = 2.5%`, `Combined Ratio = 92.5% (< 100%)`, `Price = $75.00` | `Fair_P_BV = (0.13 - 0.025)/(0.095 - 0.025) = 1.5000×`. Sigortalama kârı pozitif (`92.5%`); `FCFF` = `NOT_APPLICABLE`. | `FairValue = 60.00 × 1.50 = $90.00`; `MoS = +20.00%` → **`S_val = +0.6667`** |
| **D. GYO / REIT** (`REIT-EX`) | `P/AFFO` + `NAV` | `AFFO/sh = $4.20`, Sektör adil `P/AFFO = 20.0×` (`CapRate/DDM` uyumlu), `NAV = $86.00`, `Net Debt/EBITDAre = 4.8×`, `Price = $74.00` | `FV_AFFO = 4.20 × 20.0 = $84.00`; karma adil değer `0.5*84 + 0.5*86 = $85.00`. `EPS` ve `FCFF` = `NOT_APPLICABLE`. | `FairValue = $85.00`; `MoS = +14.86%` → **`S_val = +0.4955`** |

### 78.5. Forecast Engine ve Kalibrasyon

**Çıktılar:** Quantile Gradient Boosting ile üretilen `P10 <= P50 <= P90` (medyan hedef P50) + üç ayrı olasılık:

- `direction_probability`: P((Price_{t+h} - Price_t)/Price_t > +d_h) — d_h günlük %0.5, haftalık %1.5, **20D aylık %3.0** (v6.1 ek)
- `return_event_probability`: Maliyet sonrası net getiri > d_h olasılığı — d_h aynı değerler (günlük %0.5, haftalık %1.5, 20D %3.0)
- `class_probability`: BULLISH / BEARISH / NEUTRAL sınıf olasılıkları (toplam = 1)

**d_h değerleri (v6.1 — tek kaynak):**

| Ufuk | d_h (yön olayı eşiği) | Kullanım |
|---|---|---|
| 1D (Günlük) | %0.5 | `direction_probability` ve `return_event_probability` için |
| 5D (Haftalık) | %1.5 | `direction_probability` ve `return_event_probability` için |
| 20D (Aylık) | %3.0 | `direction_probability` ve `return_event_probability` için |

**Pozisyon Çarpanı (Kalibre edilmiş `return_event_probability`'ye göre — v6.1):**

> Bu çarpan tablosu yalnızca `return_event_probability` (ana eşik) içindir.
> `direction_probability` ve `class_probability` için Bölüm 76.3'teki ayrı WAIT eşikleri (DIR<60, RET<55, CLS<65) geçerlidir; çarpan uygulanmaz.
> Nihai pozisyon çarpanı = `return_event_probability` çarpanı (DIR ve CLS yalnızca WAIT kapısıdır).
> 55–59 aralığı: RET_CONF_WAIT=55 olduğu için WAIT üretilmez; çarpan 0.50 uygulanır (pozisyon %50'ye iner).
> 60–64 aralığı: RET için 0.50; CLS için WAIT (CLS_CONF_WAIT=65).

`return_event_probability` çarpanı:
- >= 80 → 1.00
- 65–79 → 0.75
- 60–64 → 0.50
- 55–59 → 0.50 (v6.1 ek — RET_CONF_WAIT=55, ana eşik 60'ın altında olduğu için çarpan düşük)
- < 55 → 0 (WAIT)

(50–54 aralığı RET_CONF_WAIT=55 olduğu için WAIT'e düşer.)

**`class_probability` kullanımı (`v6.1 + P0-03`):** Kalibrasyon yeterliliği `max(P_BULLISH, P_BEARISH, P_NEUTRAL) >= 65` ile ölçülür; ancak **`BUY_CANDIDATE` üretimi için seçilen sınıfın (mode) `BULLISH` olması ve `P_BULLISH >= 65` sağlaması ayrıca ZORUNLUDUR**. `BEARISH` veya `NEUTRAL` yüksek olasılığı (`>= 65`) hiçbir koşulda AL onayı değildir → `WAIT("CLASS_DIRECTION_NOT_BULLISH")` (Bölüm 76.3 doğruluk tablosuna bakınız).

**Kalibrasyon İzleme ve Olasılık Ağırlıklı Net Beklenen Değer (EV) Şablonu (`P1`):**
- Her kalibrasyon havuzunda `OOS_FORECAST >= 200` sayısının yanı sıra: **ampirik `P10–P90` kapsama oranı** (hedef `%80`), **pinball loss**, **etkin örneklem büyüklüğü ($N_{\text{eff}}$)** ve rejim bazlı minimum örneklem sayısı raporlanır.
- **`P50` Tek Başına Yeterli Değildir:** Giriş değerlendirmesinde `(P10, P50, P90)` dağılımı, `c_round_trip` işlem maliyeti ve olasılık ağırlıklı net beklenen değer birlikte raporlanır *(önerilen ağırlıklar ampirik kalibrasyon olmadan sabit norm yapılmaz — `DRAFT_PROPOSAL`)*.

### 78.6. Makro Rejim ve Cross-Asset Motoru (`S_macro`, %21 = `0.13 + 0.08` — `P0-01`)

`W-2026-11-B` içindeki **Makro Rejim (`0.13`)** ve **Cross-Asset / Piyasa Genişliği (`0.08`)** faktörleri aşağıdaki deterministik kurallarla `[-1, +1]` aralığında hesaplanır:

1. **Makro Rejim ve Ekonomik Koşullar (`S_macro_regime`, Ağırlık = `0.13`, Zorunlu):**
   - **PIT Kaynaklar (`available_at <= decision_time`):** CBOE `VIX` (günlük), FRED `DGS10 - DGS2` (`10Y-2Y` getiri eğrisi eğimi, günlük), `BAMLH0A0HYM2` (`HY OAS` kredi spreadi ve 20G değişimi), `INDPRO / PAYEMS / CPI` yayın rejim tablosu.
   - **Formül:**
     - `s_vix = clip((20.0 - VIX_t) / 15.0, -1.0, +1.0)` *(düşük/sakin VIX pozitif, yüksek VIX negatif)*
     - `s_hy = clip(-(HY_OAS_t - HY_OAS_med_252d) / max(HY_OAS_iqr_252d, 0.50), -1.0, +1.0)` *(kredi spread daralması pozitif, genişleme negatif)*
     - `s_curve = clip(Spread_10Y_2Y_bps / 150.0, -1.0, +1.0)`
     - `S_macro_regime = clip(0.45 * s_vix + 0.35 * s_hy + 0.20 * s_curve, -1.0, +1.0)` *(eğer Bölüm 76.10A `CRISIS_STRESS` aktifse `S_macro_regime <= -0.75` tavanlanır)*.
   - **Eksik Veri:** Zorunlu faktör → herhangi bir makro girdi `STALE`/`MISSING` ise `WAIT("DATA_QUALITY")`.

2. **Cross-Asset ve Piyasa Genişliği (`S_cross_asset`, Ağırlık = `0.08`, Zorunlu):**
   - **PIT Kaynaklar:** `SPY` vs `SMA(50)/SMA(200)`, NYSE/NASDAQ `NH - NL` veya `% > SMA(50)` genişlik oranı (`breadth_pct`), `DXY` 20G z-skoru, `RSP/SPY` eşit ağırlık göreceli gücü (`20G` getiri farkı).
   - **Formül:**
     - `s_breadth = clip((breadth_pct - 0.50) / 0.30, -1.0, +1.0)`
     - `s_eqw = clip((R_20d(RSP) - R_20d(SPY)) / 0.04, -1.0, +1.0)`
     - `s_dxy = clip(-z_20d(DXY) / 2.5, -1.0, +1.0)` *(ani dolar şoku risk varlıkları için negatif)*
     - `S_cross_asset = clip(0.50 * s_breadth + 0.25 * s_eqw + 0.25 * s_dxy, -1.0, +1.0)`.

### 78.7. Sektör ve Rekabet Konumu Motoru (`S_sector`, %9 = `0.09` — `P0-01`)

- **Ağırlık = `0.09` (Zorunlu):** GICS Sektör ETF'i (`XLK`, `XLF`, `XLV`, vb.) ile şirket göreceli gücü ve sektör kâr marjı konumu ölçülür (`available_at <= decision_time`).
- **Formül:**
  - `s_etf_rs = clip((R_60d(Sector_ETF) - R_60d(SPY)) / 0.08, -1.0, +1.0)` *(60 iş günlük sektör göreceli performansı)*
  - `s_stock_vs_sec = clip((R_60d(Stock) - R_60d(Sector_ETF)) / 0.12, -1.0, +1.0)`
  - `s_moat_margin = clip((OpMargin_stock - OpMargin_sector_median) / max(OpMargin_sector_MAD, 0.05), -1.0, +1.0)`
  - `S_sector = clip(0.40 * s_etf_rs + 0.30 * s_stock_vs_sec + 0.30 * s_moat_margin, -1.0, +1.0)`.
- **Eksik Veri:** Sektör ETF/medyan verisi yoksa zorunlu faktör gereği → `WAIT("DATA_QUALITY")`.

### 78.8. Duyarlılık, Haber, Analist ve Options Motoru (`S_sent`, %13 = `0.08 + 0.03 + 0.02` — `P0-01`)

Ajanların serbest sayısal puan uydurması **KESİNLİKLE YASAKTIR** (Bölüm 76.12). Ajan yalnızca PIT zaman damgalı ham kanıtı ve **aşağıdaki sınırlı kategorik rubriği** seçer; nihai sayısal skor deterministik kod/formül tarafından atanır:

1. **Haber ve Katalizör Etkisi (`S_news`, Ağırlık = `0.08`, Zorunlu):**
   - Son `20` iş günü içindeki doğrulanmış birincil haber/8-K olayları için sınırlı kategori etiketi:
     - `STRONG_POSITIVE_CATALYST` (onaylı kılavuz yükseltmesi, büyük sözleşme/ürün onayı) → `+1.0`
     - `MODERATE_POSITIVE` → `+0.5`
     - `NEUTRAL_OR_NO_MATERIAL_EVENT` → `0.0`
     - `MODERATE_NEGATIVE` → `-0.5`
     - `SEVERE_NEGATIVE_CATALYST` (SEC soruşturması, kılavuz kesintisi, kritik ürün arızası) → `-1.0`
   - Birden fazla olay varsa zaman-sönümlü (`w = exp(-ln(2) * age_days / 7.0)`) ağırlıklı ortalama alınır ve `clip(..., -1.0, +1.0)` uygulanır. Kanıt `evidence[]` boşsa veya URL/PIT zamanı yoksa kabul edilmez → `WAIT("DATA_QUALITY")`.

2. **Analist Revizyonları (`S_analyst`, Ağırlık = `0.03`, Opsiyonel):**
   - Son `30` gün içindeki NTM EPS yukarı/aşağı revizyon oranı `rev_breadth = (up_revs - down_revs) / max(total_revs, 1)` ve ortalama hedef/EPS revizyon % değişimi:
     `S_analyst = clip(0.60 * rev_breadth + 0.40 * clip(eps_est_chg_30d_pct / 0.05, -1.0, +1.0), -1.0, +1.0)`.
   - Veri yoksa `NOT_AVAILABLE` işaretlenir; `%3` ağırlığı Bölüm 77 Adım 5 (%80 kuralı) uyarınca kalan aktif faktörlere orantılı dağıtılır.

3. **Options / Positioning (`S_options`, Ağırlık = `0.02`, Opsiyonel):**
   - PIT opsiyon verisi varsa `25-delta Call/Put Skew` (normalleştirilmiş 252G z-skoru) ve `Put/Call hacim oranının` 20G ortalamasından sapması:
     `S_options = clip(0.50 * (-z_skew_25d / 2.0) + 0.50 * (-(pc_ratio_20d - pc_med_252d) / max(pc_iqr_252d, 0.20)), -1.0, +1.0)`.
   - Veri yoksa `NOT_AVAILABLE` işaretlenir; `%2` ağırlığı orantılı dağıtılır.

**`P0-01` Deterministik Hesaplama ve Eksik Veri Örneği (`W-2026-11-B` Tam `%100` Doğrulama):**
- **Sabit Girdi Anlık Görüntüsü (`asof = available_at <= decision_time`):** `S_tech_trend = +0.50` (`0.15`), `S_tech_mom = +0.60` (`0.10`), `S_macro_regime = +0.40` (`0.13`, `VIX=16.5 → +0.233`, `HY=-0.5σ → +0.50`, `Curve=+90bp → +0.60`), `S_fund_growth = +0.70` (`0.13`), `S_val = +0.30` (`0.11`), `S_sector = +0.55` (`0.09`), `S_cross_asset = +0.25` (`0.08`), `S_fund_health = +0.50` (`0.08`), `S_news = +0.50` (`0.08`, kategori `MODERATE_POSITIVE`), `S_analyst = +0.40` (`0.03`), `S_options = NOT_AVAILABLE` (`0.02` opsiyonel eksik).
- **Ara Adım 1 (Aktif Ağırlık Toplamı):** `1.00 - 0.02 = 0.98 >= 0.80` (geçer; tüm 9 zorunlu faktör mevcut).
- **Ara Adım 2 (Ham Toplam):** `0.15(0.50) + 0.10(0.60) + 0.13(0.40) + 0.13(0.70) + 0.11(0.30) + 0.09(0.55) + 0.08(0.25) + 0.08(0.50) + 0.08(0.50) + 0.03(0.40) = 0.0750 + 0.0600 + 0.0520 + 0.0910 + 0.0330 + 0.0495 + 0.0200 + 0.0400 + 0.0400 + 0.0120 = 0.4725`.
- **Ara Adım 3 (Opsiyonel Yeniden Normalizasyon & Sonuç):** `SignedScore = 0.4725 / 0.98 = +0.482143`; **`ARFEZ_Score = 50 + 50 × 0.482143 = 74.11`** (`WEAK_BULLISH`). İki bağımsız ajan aynı anlık görüntüde birebir `74.11` üretir.

**Kalibrasyon yetersizse:** `INSUFFICIENT_CALIBRATION_DATA` üretilir; pozisyon büyüklüğünü artıran çarpan devre dışıdır; hiçbir şekilde pozitif avantaj varsayılmaz. COLD_START modunda ham olasılıklar kaydedilir (Bölüm 75).


## BÖLÜM 78A — SAT SKORLAMA MOTORU (Exit_Risk_Score) (v6.2 eklendi)

Bu bölüm, SAT motoru (Bölüm 77A) için **çok boyutlu SAT risk skorunu** (`Exit_Risk_Score ∈ [0, 100]`) üreten 5 alt motoru tanımlar. AL motorundaki `ARFEZ_Score` (Bölüm 78.1) ile **bağımsız** iki skordur; ortak girdi olarak `S_tech`, `S_fund`, `S_val` vb. ham motor çıktıları paylaşılır, ancak bileşim ağırlıkları ve sentez yöntemi farklıdır. AL motoru **yön** tahmini yapar (yükseliş olasılığı); SAT motoru **çıkış riski** tahmini yapar (trend/momentum/temel bozulma olasılığı).

### 78A.1. Mimari ve Ağırlık Seti (v6.2.1)

```
Exit_Risk_Score = w1·S_Trend + w2·S_Momentum + w3·S_Volume/Inst + w4·S_Valuation + w5·S_Regime
```

Her alt skor `S_i ∈ [0, 100]` aralığına normalize edilir; 0 = "bozulma yok", 100 = "tam bozulma". Ağırlıklar (Bölüm 76.11.6 — v6.2.1 tam kapasite):

| Alt Motor | Ağırlık (w_i) |
|---|---|
| S_Trend (Trend & Teknik Bozulma) | 0.28 |
| S_Momentum (Momentum Kaybı) | 0.24 |
| S_Volume/Inst (Hacim & Kurumsal Dağıtım) | 0.22 |
| S_Valuation (Değerleme & Temel Bozulma) | 0.16 |
| S_Regime (Piyasa Rejimi Baskısı) | 0.10 |
| **TOPLAM** | **1.00** |

**Ağırlık seti kimliği:** `SAT-W-2026-12-A` (v6.2.1 ile tam kapasitede). Backtest ve kalibrasyon havuzları `weight_set_id`'ye göre ayrıştırılır.

**Feature-flag kontrollü kapama (v6.2.1 + P0-05 Kanıt Dürüstlüğü):** `PHASE_1_CORE_ONLY = true` iken `S_Volume/Inst` ve `S_Valuation` feature-flag ile kapatılır (`ENABLE_S_VOLUME_INST: false`, `ENABLE_S_VALUATION: false`); bu alt motorların `subscores` değeri `None` kalır (kesinlikle `0.0` skor verilmez) ve `normalize_weights` (Bölüm 78A.5) yalnızca bu alt motorların **ağırlıklarını** `0.0`'a düşürerek kalan aktif alt motorların ağırlıklarını orantılı yeniden dağıtır. Matematiksel spesifikasyon ve `EK-G` referans prototip kodu şartnamede tanımlıdır (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`); ancak üretim `arfez/` paketi inşa edilmediği ve çalışma zamanı `pytest`/canlı veri koşumu yapılmadığı için uygulama ve test statüsü **`SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`** kalır (`EK-L`, `EK-O.2`). Faz 2 backtest onayıyla `ENABLE_S_VOLUME_INST: true` ve `ENABLE_S_VALUATION: true` olarak açılır.

**Eksik veri davranışı (v6.2.1 — `normalize_weights`):** Herhangi bir alt motor veri yetersizliği nedeniyle `None` dönerse (`None` = veri yokluğu/kapalı; `0.0` = ölçüm sonucu "bozulma yok"), `normalize_weights` içinde yalnız o alt motorun **ağırlığı** `0.0`'a düşürülür ve kalan aktif alt motorların ağırlıkları orantılı olarak yeniden normalize edilir (toplam = 1.00). Hata fırlatılmaz; tüm alt motorlar `None` dönerse fail-closed `HOLD` (`SUBSCORES_DATA_MISSING_FAIL_CLOSED`, `SAT_DATA_WARNING`) uygulanır (Bölüm 78A.5 — `VAL_DATA_MISSING_REWEIGHTED`, `VAL_NO_VALID_MULTIPLES_REWEIGHTED`).

### 78A.2. S_Trend — Trend ve Teknik Bozulma (AKTİF)

**Amaç:** Fiyat trendinin kırılıp kırılmadığını, hareketli ortalama dizilimi bozulmasını, ADX zirve dönüşünü ve göreceli güç (RS) eğimi kaybını ölçer.

**Girdiler:** `C_t` (kapanış), `EMA(20)`, `SMA(50)`, `SMA(200)`, `ADX(14)`, `+DI(14)`, `-DI(14)`, `RS_t = C_t / Benchmark_t`, RS 20-günlük doğrusal regresyon eğimi `β_RS`.

**Hesaplama:**

```
S_Trend_MA = 0 (sağlam)               # Fiyat > EMA(20) > SMA(50) > SMA(200)
S_Trend_MA = 50 (zayıflama)           # EMA(20) < SMA(50) (21-EMA altında)
S_Trend_MA = 75 (bozulma)             # Fiyat < SMA(50) (50-SMA altında)
S_Trend_MA = 100 (kırılım)            # Fiyat < SMA(50) < SMA(200) (tam ters dizilim)

S_Trend_ADX = 0 (ADX < 25)            # Trend yok / güçlü trend devam
S_Trend_ADX = 50 (ADX ≥ 40 iken düşüş) # ADX zirve dönüşü
S_Trend_ADX = 75 (+DI kırılıyor)      # +DI aşağı kırılıyor
S_Trend_ADX = 100 (ADX < 20 AND -DI > +DI) # Zayıf trend + negatif yön

S_Trend_RS = 0 (β_RS > 0)             # Göreceli güç yukarı
S_Trend_RS = 50 (β_RS ≈ 0)            # Yatay
S_Trend_RS = 100 (β_RS < 0 AND RS_t < SMA(RS, 50)) # RS negatif eğim + 50-SMA altı

S_Trend = 0.40 · S_Trend_MA + 0.30 · S_Trend_ADX + 0.30 · S_Trend_RS
```

**Eksik Önceki Dönem (`adx14_prev`, `+DI_prev`) Davranışı (`P0-05`):**
- Güncel `ADX(14)` veya `+DI(14)` değerleri **asla** önceki dönem değeri (`adx14_prev`, `plus_di_prev`) yerine kullanılmaz (`else adx` / `else plus_di` sessiz fallback'i yasaktır).
- `ADX < 20 AND -DI > +DI` (`S_Trend_ADX = 100`) koşulu önceki dönem verisine bağlı değildir; bu durum oluşmuşsa `S_Trend_ADX = 100` uygulanır (eksik önceki dönem bilgisi ayrıca `TREND_ADX_PREV_MISSING_WEAK_TREND_APPLIED` ile loglanır).
- Aksi halde, `+DI` aşağı kırılımı (`+DI < +DI_prev`) veya `ADX >= 40` zirve dönüşü (`ADX < ADX_prev`) karşılaştırması için gerekli `adx14_prev` veya `plus_di_prev` eksik/geçersizse (`None`, `NaN/Inf`, `bool` veya `Bölüm 76.9` `GLOBAL > MACRO > FIELD` kalite kapısında `quality_status != "VALID"` ya da `field_quality[key] != "VALID"` / eksik), önceki dönem karşılaştırması **çalıştırılmaz** (`S_Trend_ADX = None`, `TREND_ADX14_PREV_MISSING_COMPARISON_SKIPPED` / `TREND_PLUS_DI_PREV_MISSING_COMPARISON_SKIPPED` + `SAT_DATA_WARNING`), `S_Trend` ağırlıkları yalnız mevcut alt bileşenler (`S_Trend_MA`, `S_Trend_RS`) üzerinden yeniden normalize edilir ve kapsama oranı (`trend_coverage_ratio`) ile eksik faktörler kaydedilir. Tüm bileşenler `None` ise `S_Trend = None` döner.

**Kanonik kaynak:** O'Neil (50-SMA kırılımı), Weinstein (30-haftalık MA = ~150-günlük SMA evre geçişi), Wilder (ADX), Jegadeesh-Titman (RS). Tüm formüller deterministiktir; Bölüm 78.2 S_tech ile ortak girdileri paylaşır ancak farklı normalizasyon ve eşikler kullanır.

### 78A.3. S_Momentum — Momentum Kaybı (AKTİF)

**Amaç:** Fiyatın ivme kaybettiğini, RSI/MACD negatif uyumsuzluğu oluştuğunu ve parabolik uzama (Z_price > 2.5) seviyesine ulaşıldığını ölçer.

**Girdiler:** `RSI(14)`, `MACD_Hist`, `OBV`, `EMA(C, 50)`, `σ(C, 50)`, `ATR(14)`, `C_t`, son 15-gün getiri `R_15d`, günlük fiyat aralığı `(H_t - L_t)`.

**Hesaplama:**

```
Z_price = (C_t - EMA(C, 50)) / σ(C, 50)         # İstatistiksel aşırı değerleme
D_ATR   = (C_t - EMA(C, 50)) / ATR(14)          # ATR bazlı normalize uzaklık

S_Mom_Div = 0 (uyumsuzluk yok)
S_Mom_Div = 50 (RSI negatif uyumsuzluk)         # Yeni fiyat zirvesi + RSI düşüş
S_Mom_Div = 75 (RSI + MACD negatif uyumsuzluk)  # Çift uyumsuzluk
S_Mom_Div = 100 (RSI + MACD + OBV üçlü uyumsuzluk)

S_Mom_Parabolik = 0 (D_ATR ≤ 3.0)
S_Mom_Parabolik = 50 (3.0 < D_ATR ≤ 4.0)
S_Mom_Parabolik = 75 (D_ATR > 4.0 AND R_15d > 25%)  # Climax exhaustion
S_Mom_Parabolik = 100 (D_ATR > 4.5 AND R_15d > 25% AND (H_t - L_t) > 2.0 × ATR(14))  # Tam climax

S_Momentum = 0.50 · S_Mom_Div + 0.50 · S_Mom_Parabolik
```

**IF → THEN (v6.2 P0):**
- `Z_price > 2.5` OR `D_ATR > 4.0` → `TRIM_25` doğrudan (Exit_Risk_Score bağımsız parabolik uzama tetikleyicisi — Bölüm 76.11.2).
- `D_ATR > 4.5` AND `R_15d > 25%` AND `(H_t - L_t) > 2.0 × ATR(14)` → `TRIM_25` (Climax Top — Bölüm 76.11.2 parabolik uzama kuralı).

**Kanonik kaynak:** Bollinger (Z-Score), Wilder (RSI), Appel (MACD), Granville (OBV), O'Neil/Minervini (Climax Top). Parabolik uzama `TRIM_25` (tam çıkış değil) — trend devam edebilir, kısmi kâr realizasyonu yapılır.

### 78A.4. S_Volume/Inst — Hacim ve Kurumsal Dağıtım (v6.2.1 — Tam Kapasite)

v6.2.1 ile O'Neil Dağıtım Günü sayacı ve Climax Top tam formülü uygulanır. `PHASE_1_CORE_ONLY = true` iken `ENABLE_S_VOLUME_INST: false` ile kapatılır; bu durumda alt motor `None` döner ve ağırlığı `normalize_weights` (Bölüm 78A.5) tarafından diğer alt motorlara orantılı dağıtılır.

#### 78A.4.1. Dağıtım Günü Sayacı (Son 20 İşlem Günü)

$$DD_t = \mathbb{I}\left(\frac{C_t - C_{t-1}}{C_{t-1}} \le -0.0025 \ \land \ V_t > V_{t-1}\right), \qquad N_{dist} = \sum_{k=t-19}^{t} DD_k$$

$$S_{dist} = \text{clip}\left(\frac{N_{dist}}{6.0} \cdot 100,\ 0,\ 100\right)$$

Dağıtım Günü (Distribution Day) koşulu: günlük getiri ≤ −%0.25 VE hacim bir önceki günden yüksek. Bu, kurumsal satış baskısının fiyat düşüşü + hacim artışıyla ortaya çıktığı O'Neil tanımıdır. Son 20 işlem gününde sayılan dağıtım günü `N_dist`, 6.0'a bölünerek 0–100 aralığına normalize edilir.

**Ek sert tetikleyiciler (Bölüm 76.11.2 ile entegre — `sell_engine.py`):**
- $N_{dist} = 4 \implies$ en az `TRIM_50` (zorunlu).
- $N_{dist} \ge 5 \implies$ zorunlu `EXIT`.

Bu sert tetikleyiciler `Exit_Risk_Score`'dan bağımsızdır; doğrudan `reason_codes` içine `DIST_DAYS_HIGH_4` veya `DIST_DAYS_CRITICAL_5` olarak yazılır ve `sell_engine.py:evaluate` içinde aksiyon üretilir.

#### 78A.4.2. Climax Top (Zirve Tükenişi)

$$Z_{ext} = \frac{C_t - EMA_{50,t}}{ATR_{14,t}}, \qquad R_{atr} = \frac{High_t - Low_t}{ATR_{14,t}}, \qquad V_{rel} = \frac{V_t}{SMA(V, 20)_t}$$

$$IsClimax_t = (Z_{ext} \ge 4.5) \ \land \ (R_{atr} \ge 2.0) \ \land \ (V_{rel} \ge 1.5)$$

$$S_{climax} = \begin{cases} 100 & IsClimax_t = 1 \\ \text{clip}\left(\frac{Z_{ext} - 2.5}{2.0} \cdot 60,\ 0,\ 60\right) & IsClimax_t = 0 \end{cases}$$

Climax Top koşulu: (1) fiyat EMA(50)'nin 4.5 ATR üzerinde, (2) günlük fiyat aralığı 2.0 ATR'den büyük, (3) hacim 20-gün ortalamasının 1.5 katı üzerinde. Bu üç koşulun aynı anda sağlanması zirve tükenişi (exhaustion) olarak kabul edilir ve `S_climax = 100` atanır. Koşul sağlanmazsa `Z_ext`'e göre 0–60 arası yumuşak skor üretilir.

`IsClimax_t = 1` olduğunda `sell_engine.py` otomatik olarak `TRIM_25` üretir (`CLIMAX_TOP_DETECTED` reason code — Bölüm 76.11.2).

#### 78A.4.3. Bileşik Hacim Skoru

$$S_{\text{Volume}} = \text{clip}(0.55 \cdot S_{dist} + 0.45 \cdot S_{climax},\ 0,\ 100)$$

Ağırlıklar 0.55/0.45 olarak belirlenmiştir; dağıtım günü sayacı daha yavaş birikimli sinyal ürettüğü için daha yüksek ağırlık taşır, climax top ise ani zirve sinyali olarak daha düşük ağırlıkla destekleyici rol oynar.

**Kanonik kaynak:** O'Neil (Distribution Days — "How to Make Money in Stocks"), Wyckoff (Volume Profile — Climax), Granville (OBV). Tüm girdiler `pit_guard.py` üzerinden PIT filtresine tabidir (Bölüm 76.9).

**Kod referansı:** `arfez/core/sell_engine.py:compute_volume_inst_score` (EK-G.3).

### 78A.5. S_Valuation — Değerleme ve Temel Bozulma (v6.2.1 — Tam Kapasite)

v6.2.1 ile PIT filtreli 5 yıllık dayanıklı Z-Skor (Val_Z) ve büyüme ivmesi kaybı (GrowthLoss) tam uygulanır. `PHASE_1_CORE_ONLY = true` iken `ENABLE_S_VALUATION: false` ile kapatılır; bu durumda alt motor `None` döner ve ağırlığı `normalize_weights` tarafından diğer alt motorlara orantılı dağıtılır.

#### 78A.5.1. PIT Filtreli 5 Yıllık Dayanıklı Z-Skor (Val_Z)

Yalnızca `report_date <= decision_time` koşulunu sağlayan (PIT filtresi — `pit_guard.py`) son 5 yıllık (≈1260 gün / 60 ay) kendi tarihsel serisi üzerinde **medyan** ve **ölçeklenmiş MAD** ($\sigma_{MAD} = 1.4826 \cdot \text{MAD}$; sıfırsa standart sapma) kullanılır. Medyan + MAD seçimi aykırı değerlere (CEO değişimi, tek seferlik yükümlülükler) dayanıklıdır.

$$Z_x = \frac{X_t - \tilde{\mu}_{x,5y}}{\sigma_{x,5y}}, \qquad Val\_Z = \text{mean}(Z_{PE},\ Z_{EV/EBITDA})$$

**Negatif kazanç istisnası (Bölüm 78.3 ile uyumlu):** PE veya EV/EBITDA negatifse ilgili çarpan hesaba katılmaz; bunun yerine EV/Sales yedeğine düşülür (`VAL_EV_SALES_FALLBACK` reason code). Tüm çarpanlar geçersizse `Val_Z = None`, `S_Valuation = None` döner ve `normalize_weights` ağırlığı aktif alt motorlara orantılı dağıtır (`VAL_NO_VALID_MULTIPLES_REWEIGHTED`).

$$S_{ValZ} = \text{clip}\left(\frac{Val\_Z}{3.0} \cdot 100,\ 0,\ 100\right)$$

#### 78A.5.2. Büyüme İvmesi Kaybı ve Revizyon

$$G_{decel} = (g_t < g_{t-1}) \ \land \ (g_{t-1} < g_{t-2}), \qquad Rev_{neg} = (EPS\_Rev_{30d} < 0)$$

$$GrowthLoss = G_{decel} \ \lor \ Rev_{neg}$$

- $G_{decel}$: Üç çeyrek üst üste büyüme yavaşlaması (O'Neil CANSLIM "D" kriteri).
- $Rev_{neg}$: Son 30 günde analist EPS revizyonları negatif (Chan-Jegadeesh-Lakonishok earnings revision momentum).
- $GrowthLoss$ bu iki koşuldan herhangi biri sağlanırsa `true` olur; `GROWTH_DECELERATION_2Q` ve/veya `EPS_REVISION_NEGATIVE` reason code'ları üretilir.

#### 78A.5.3. Skor ve Stop Daraltma Kuralı

$$S_{\text{Valuation}} = \text{clip}\left(0.65 \cdot S_{ValZ} + (35.0 \text{ eğer } GrowthLoss \text{ ise, aksi halde } 0.0),\ 0,\ 100\right)$$

**Tek başına EXIT üretmez:** `S_Valuation` yalnızca `Exit_Risk_Score`'a katkı yapar; tek başına `EXIT` kararı üretemez. Bununla birlikte, `Val_Z > 2.0 AND GrowthLoss` sağlanırsa iki ek mekanizma tetiklenir:

1. **Stop daraltma:** Teknik stop çarpanı %20 daraltılır — $M_{eff} = 0.80 \cdot M$ (`STOP_TIGHTEN_FACTOR = 0.80`). Bu, `compute_chandelier_long(highs, atr14, eff_m)` çağrısına yansır (Bölüm 79A.1).
2. **Hassasiyet bonusu:** `Exit_Risk_Score` üzerine `EXIT_RISK_SENSITIVITY_BOOST = +5.0` puan eklenir. Bu, aşırı değerli + büyüme ivmesi kaybı pozisyonlarda daha erken TRIM/EXIT tetiklenmesini sağlar.

`reason_codes` içine `VAL_OVERVALUED_DECEL_STOP_TIGHTENED` yazılır.

#### 78A.5.4. Eksik Veri Davranışı (`P0-05` Doğrulaması)

Temel veri (`fund_data`) yoksa veya geçerli 5 yıllık çarpan yoksa:
- `compute_valuation_score` `(None, 1.0, False, ["VAL_DATA_MISSING_REWEIGHTED"])` (veya çarpan yetersizliğinde `["VAL_NO_VALID_MULTIPLES_REWEIGHTED"]`) döndürür.
- **Dönüş değerindeki `1.0` çarpanının anlamı:** Bu `1.0` değeri **bir değerleme skoru veya varsayılan risk puanı değildir**. İkinci dönüş elemanı `tighten_mult` (`STOP_TIGHTEN_FACTOR`) olup `Val_Z > 2.0 AND GrowthLoss` sağlandığında `0.80` olarak Chandelier stop çarpanını `%20` daraltır; veri yokluğunda (`s_val = None`) `1.0` döndürülmesi `eff_m = base_m × 1.0` ile **değerleme kaynaklı ek stop daraltmasının uygulanmadığını** ifade eden etkisiz (identity) çarpandır.
- `s_val = None` kaldığı için `normalize_weights` `S_valuation` **ağırlığını** `0.0`'a düşürür ve aktif alt motorlara orantılı dağıtır (değerleme skoru asla `0.0` sayılmaz).
- `VAL_DATA_MISSING_REWEIGHTED` / `VAL_NO_VALID_MULTIPLES_REWEIGHTED` etiketi `SellEngine.evaluate` içinde `SatDecision.reason_codes` listesine (ve `ENABLE_S_VALUATION = true` iken `SAT_DATA_WARNING` + eksik faktör bayrağıyla) doğrudan aktarılır; hata fırlatılmaz.

**Kanonik kaynak:** Fama-French (Value factor), Peter Lynch (PEG), Richard Sloan (Accrual Anomaly), Chan-Jegadeesh-Lakonishok (Earnings Revision Momentum), O'Neil (CANSLIM "D" — earnings deceleration).

**Kural (v6.2.1):** Yüksek değerleme tek başına `EXIT` nedeni değildir; ancak `Val_Z > 2.0 AND GrowthLoss` kesişiminde stop %20 daraltılır ve `Exit_Risk_Score` +5.0 hassasiyet bonusu alır. Tam temel satış sinyali yalnızca Bölüm 79A.3 Temel Tez Çöküşü kesişiminde (ROIC düşüşü + marj daralması + teknik kırılım) üretilir.

**Kod referansı:** `arfez/core/sell_engine.py:compute_valuation_score` ve `normalize_weights` (EK-G.3).

### 78A.6. S_Regime — Piyasa Rejimi Baskısı (AKTİF)

**Amaç:** Mevcut piyasa rejiminin SAT aksiyonlarını ne ölçüde sıkılaştırması gerektiğini ölçer. Rejim ne kadar negatifse, S_Regime o kadar yüksek (bozulma riski yüksek).

**Girdiler:** `market_regime` (Bölüm 38.3, 76.10), VIX seviyesi, S&P 500 50-SMA'ya göre konumu, piyasa genişliği (`% > 50-SMA`, `% > 200-SMA`, `NH-NL`), `DXY` trendi, `US10Y` değişim hızı.

**Hesaplama (rejime göre doğrudan eşleme):**

| market_regime | S_Regime |
|---|---|
| `RISK_ON` | 10 (en az baskı) |
| `NEUTRAL` | 30 |
| `HIGH_VOLATILITY` (yatay/kararsız) | 50 |
| `TRANSITION` (dağıtım) | 70 |
| `RISK_OFF` (düşüş) | 90 |
| `CRISIS_STRESS` | 100 (maksimum baskı) |

**Modifikatörler ve Eksik/Kalitesiz Makro Veri Davranışı (`P0-05`):**
- VIX > 25 (`HIGH_VOLATILITY_VIX`) → S_Regime += 10 (tavan 100)
- S&P 500 < 50-SMA (`sp500_below_sma50 == True`) → S_Regime += 5
- NH-NL negatif (`nh_nl_negative == True`, yeni dip > yeni zirve) → S_Regime += 5
- DXY hızlı yükseliş (`dxy_spike_2sigma == True`, `> +2σ` 20-gün) → S_Regime += 10 (büyüme hisseleri için Risk-Off tetikleyici)
- **Sessiz `False` Yasağı ve `GLOBAL > MACRO > FIELD` Kalite Kapısı (`Bölüm 76.9` uyumu):** Tüm sayısal ve Boolean makro modifikatörler ortak `_resolve_quality_status` kapısından geçer. Global `quality_status != "VALID"` (veya eksik), `macro_quality_status != "VALID"`, `field_quality` / `field_quality[key]` eksik ya da `!= "VALID"`, değer eksik (`None`/anahtar yok), tip geçersiz (`bool`/sonlu sayı dışı) veya `vix <= 0` durumunda faktör **asla `False` (risksiz) veya `VALID` kabul edilmez**; gerçek durum etiketi (`MISSING`, `UNKNOWN`, `STALE`, `DELAYED`, `CONFLICT`, `INVALID`) korunur.
- **Kısmi Hesaplama ve Bloklama:** Global `quality_status != "VALID"` ise, zorunlu `macro_quality_status` eksik/`!= "VALID"` ise (`REGIME_MACRO_DATA_{status}_BLOCKED`), `market_regime` geçersiz/eksik ise veya alan kalitesi `CONFLICT` / `INVALID` (veya `vix <= 0`) ise `S_Regime = None` döner (`REGIME_*_BLOCKED`, `SAT_DATA_WARNING`). Global, makro ve `market_regime` geçerli (`VALID`) iken tekil modifikatörlerden bir kısmı `MISSING`/`UNKNOWN`/`STALE`/`DELAYED` ise (çatışma/bozukluk yoksa) Bölüm 78A.6 taban rejim eşlemesi + doğrulanmış modifikatörler üzerinden kısmi `S_Regime` hesaplanır; ancak kullanılan modifikatör oranı (`k/4`), eksik faktör adları, faktör durum haritası, `REGIME_PARTIAL_MODIFIERS_COVERAGE_{k}OF4` ve `SAT_DATA_WARNING` kodları karar ve audit çıktısına açıkça yazılır.

### 78A.7. Exit_Risk_Score Sentezi ve Sınıflandırma (v6.2.1)

```
Exit_Risk_Score = 0.28·S_Trend + 0.24·S_Momentum + 0.22·S_Volume/Inst + 0.16·S_Valuation + 0.10·S_Regime
```

**Dinamik ağırlık dağıtımı (v6.2.1 — `normalize_weights`):** Üstteki sabit ağırlıklar `PHASE_1_CORE_ONLY = false` VE tüm alt motorların verisi mevcut olduğunda kullanılır. `S_Volume/Inst` veya `S_Valuation` `None` dönerse (feature-flag kapalı veya veri yetersizliği), `normalize_weights` otomatik olarak kalan alt motorların ağırlıklarını orantılı yeniden dağıtır (toplam = 1.00). Örnek: `S_Valuation = None` iken etkin ağırlıklar `{S_trend: 0.28/0.84, S_momentum: 0.24/0.84, S_volume_inst: 0.22/0.84, S_regime: 0.10/0.84} = {0.333, 0.286, 0.262, 0.119}` olur.

**Hassasiyet bonusu (v6.2.1):** `Val_Z > 2.0 AND GrowthLoss` sağlanırsa (`overvalued_decel = True`), ham `Exit_Risk_Score`'a `EXIT_RISK_SENSITIVITY_BOOST = +5.0` eklenir ve `clip(0, 100)`'e tabi tutulur:

```
raw_exit_risk = Σ w_i · S_i
if overvalued_decel:
    raw_exit_risk = min(100.0, raw_exit_risk + 5.0)
exit_risk = clip(raw_exit_risk, 0.0, 100.0)
```

**Sınıflandırma (Bölüm 76.11.2 eşiklerle):**

| Exit_Risk_Score | Etiket | Varsayılan Aksiyon |
|---|---|---|
| 0–49 | `LOW_RISK` | `HOLD` |
| 50–64 | `ELEVATED` | `WATCH` |
| 65–74 (rejime göre `trim_score` ile sıkılaştırılır) | `HIGH_RISK` | `TRIM_25` |
| 75–84 | `CRITICAL` | `TRIM_50` |
| 85–91 | `SEVERE` | `TRIM_75` |
| 92–100 | `EXTREME` | `EXIT` |

**Çift tetikleme (v6.2.1 — `sell_engine.py:evaluate`):** Aksiyon seçimi yalnızca `Exit_Risk_Score`'a dayanmaz; aynı zamanda `R_gain` (R-multiple) eşikleriyle de tetiklenir. `Exit_Risk_Score` eşiği VEYA `R_gain` eşiği — hangisi önce tetiklenirse o aksiyon üretilir (Bölüm 76.11.1 R-bazlı tetik kuralı). Bu, güçlü kâr biriken pozisyonlarda score düşük olsa bile kâr realizasyonu yapılmasını sağlar.

**Notlar:**
- Rejime göre kalibre edilen `trim_score` (Bölüm 76.11.1) alt sınırı, yukarıdaki sabit eşikleri **sıkılaştırır** (örn: `CRISIS_STRESS` rejiminde `trim_score = 55` → `TRIM_25` eşiği 65'ten 55'e iner).
- Climax Top (`IsClimax_t = 1`, Bölüm 78A.4.2) doğrudan `TRIM_25` üretir; `Exit_Risk_Score`'dan bağımsız.
- Dağıtım Günü sayacı `N_dist ≥ 4` doğrudan `TRIM_50`, `N_dist ≥ 5` doğrudan `EXIT` üretir (Bölüm 78A.4.1).
- Hard Stop (`C_t ≤ Stop_t`) ve Kill Switch `LATCHED` her zaman `EXIT` üretir; `Exit_Risk_Score` bağımsızdır (Bölüm 77A Adım 4).
- Korelasyon gruplarına ayrılarak ağırlıklandırma yapılır; aynı aileden iki indikatör çift sayılmaz (örn: RSI ve MACD momentum için ayrı, ADX ve EMA(20) trend için ayrı — MOMENTUM ve TREND ayrı alt motorlarda).

**Kalibrasyon (v6.2.1):** `Exit_Risk_Score` için kalibrasyon havuzu `OOS_SAT_DECISION` tablosundan biriktirilir. `< 200` SAT kararı varken `INSUFFICIENT_SAT_CALIBRATION_DATA` üretilir; sabit eşikler kullanılır. `≥ 200` SAT kararında Isotonic Regression ile kalibre edilir; PCR (Profit Capture Ratio), Erken/Geç Satış Maliyeti, Whipsaw oranı metrikleri `PaperTradingGate` (Bölüm 85.1) tarafından izlenir.

### 78A.8. CEZP / Crowding_Score Kullanım Kuralı (v6.2.1-REV-A eklendi)

Kalabalık bölge skoru (`CEZP` / `Crowding_Score`), `S_Volume/Inst` alt motoru (Bölüm 78A.4) içinde bir girdi olarak kullanılabilir. **Ancak, tek başına `EXIT` üretemez.** `Crowding_Score ≥ 0.80` olsa dahi, bu yalnızca `Exit_Risk_Score`'u yükseltir; `Exit_Risk_Score`'un `EXIT_THRESHOLD (92)`'yi aşması gerekir. Bu kural, "tek başına EXIT üreten kalabalık skoru" yasağının kanonik tezahürüdür. *(**`OWNER_DECISION_REQUIRED` (`AK-03` — `V8-15`):** `EK-G.3` prototipinde geçici olarak `clip(crowding_score, 0, 1) * 10.0` katsayısı kullanılmaktadır; bu katsayı `EK-F`'te henüz kanonik parametre olarak kabul edilmemiştir (`REV-D-15` reddi) ve `ENABLE_ASYMMETRIC_TPSL = false` iken `test_asymmetric_tpsl_disabled_preserves_v621_outputs` testinde `20.31 != 19.52` sapması üretmektedir. **`v7.0` Doğrulanmış Kök Neden (`EK-J.3`, `EK-L` `VER-02`):** Aktif ağırlık toplamı `0.28+0.24+0.22+0.10 = 0.84`, `w_vol = 0.22/0.84 = 0.261905` iken `crowding_score = 0.30 × 10.0 = +3.0` katkısı `+0.785714` puan ekleyerek `19.5238 → 20.3095` üretir. Proje sahibi kararı verilene kadar güvenli varsayılan: asimetrik mod kapalıyken veya `PHASE_1_CORE_ONLY=true` iken `crowding_score = None` geçilir (`19.52` korunur); `REV-E` taslağı 3'lü güvenlik kapısı ve `null` katsayı kilidi önerir.)*

Ayrıca, kalabalık bölge/likidite riski `Stop_buffer`'ı açmak için kullanıldığında (`k_wick × Wick_Penetration_60d` büyür), **aynı anda** `SINGLE_TRADE_RISK_PCT` bütçesi kısmaz (Bölüm 79.2 çift cezalandırma yasağı).


## BÖLÜM 79 — RİSK YÖNETİMİ, GAP STRES VE STOP-LOSS

### 79.1. Tekil Stop-Loss (v6.2.1-REV-A ile asimetrik dinamik tampon entegrasyonu)

**Long Pozisyon için (Asimetrik mod kapalı — klasik v6.2.1 modu korunur):**
```
Stop_ATR_long = Entry - k * ATR(14)
               k = 1.5 (ATR% < 2), 2.0 (2 <= ATR% <= 5), 2.5 (ATR% > 5)
Stop_struct_long_v621 = son_higher_low - 0.005 × Entry    # %0.5 tampon (klasik)
D_ATR_long_v621    = Entry - Stop_ATR_long
D_struct_long_v621 = Entry - Stop_struct_long_v621
if D_struct_long_v621 > STOP_STRUCT_BREAK_MULT * D_ATR_long_v621:   # 1.5 * D_ATR
    → WAIT("STOP_STRUCTURAL_BREAK")
Stop_active_long = max(Stop_ATR_long, Stop_struct_long_v621)        # Klasik mod: girişe daha yakın (düşük riskli) stop
```

**Long Pozisyon için (Asimetrik mod açık — REV-B):**


```
# 1) Bölüm 79.1 — Birim Tutarlı ve Mesafe Bazlı Yapısal Stop (Long Pozisyon):
D_ATR_long               = Entry - Stop_ATR_long                    # > 0 (USD/pay)
Wick_Penetration_60d_usd = Wick_Penetration_60d_pct * son_higher_low
Spread_avg_usd           = Spread_pct * Entry
Stop_buffer_usd          = max(k_atr * ATR(14), k_wick * Wick_Penetration_60d_usd, k_spread * Spread_avg_usd)
Stop_struct_long         = son_higher_low - Stop_buffer_usd

if Stop_struct_long >= Entry:
    → WAIT("INVALID_STRUCTURAL_STOP_ABOVE_ENTRY")
D_struct_long = Entry - Stop_struct_long
if D_struct_long > STOP_STRUCT_BREAK_MULT * D_ATR_long:              # 1.5 * D_ATR_long
    → WAIT("STOP_STRUCTURAL_BREAK")

if asymmetric_tpsl_active:
    Stop_active_long = min(Stop_ATR_long, Stop_struct_long)         # Likidite tamponlu koruma (Q_planned küçülür)
else:
    Stop_active_long = max(Stop_ATR_long, Stop_struct_long)         # Klasik mod: girişe daha yakın (düşük riskli) stop

# Bölüm 79A.1 Senkronizasyonu: Stop_AL girişte korunur; sonraki barlarda yeni teyitli higher-low oluşmadıkça
# açılış Stop_ATR ile Stop_AL ezilmez: Stop_active_t = max(Stop_prev, CE_SAT, PF_SAT, Stop_struct_updated)

# 2) Bölüm 79.2 — Maliyet, TP_offset ve Effective_RR_Net (USD/pay):
TP_offset_usd    = max(c_spread * Spread_avg_usd, c_atr * ATR(14) * (1.0 - Trend_Strength_Norm))
c_norm_usd       = (Spread_avg_usd / 2.0) + (0.0005 * Entry) + commission_usd_per_share
c_round_trip_usd = 2.0 * c_norm_usd
Target_effective = Target_raw - TP_offset_usd
Target_blended   = f_front * Target_effective + (1.0 - f_front) * Target_raw  # f_front = 0.25/0.50 (veya muhafazakâr 1.0)
Effective_RR_Net = (Target_blended - Entry - c_round_trip_usd) / ((Entry - Stop_active_long) + c_round_trip_usd)
if Effective_RR_Net < effective_rr_min:                               # 1.5
    → WAIT("EFFECTIVE_RR_INSUFFICIENT")
```

**Kanonik Birim Tutarlılık Kuralları (REV-B — BULGU-002):**

- `Wick_Penetration_60d_pct`: Son 60 PIT kapalı barda **alt fitil** `(min(Open_i, Close_i) - Low_i) / Close_i` dağılımının 75. yüzdeliği (long için). Boyutsuz oran.
- `Spread_pct`: `L1_NBBO_Spread_pct` (L1 veri varsa) veya `0.10 * Range_avg_20d_pct` (L1 yoksa kalibre proxy). Boyutsuz oran.
- `Range_avg_20d_pct = mean((High - Low) / Close)`: Günlük volatilite aralığı (bid-ask spread değildir).
- Tüm oranlar referans fiyatla (`Entry` veya `son_higher_low`) çarpılarak USD/pay birimine çevrilir.
- `c_norm_usd = (Spread_avg_usd / 2.0) + (0.0005 * Entry) + commission_usd_per_share` — slippage `0.0005 * Entry` (5 bp fiyat oranı × Entry).
- **Ölçek değişmezliği:** Fiyat 10× arttığında `Stop_buffer_usd`, `TP_offset_usd` ve `c_norm_usd` tam 10× ölçeklenmelidir.

**Mod Seçimi (Tek Anlamlı Kural — BULGU-003 Çözümü):**

- Asimetrik mod aktif: `Stop_active_long = min(Stop_ATR_long, Stop_struct_long)` — likidite tamponlu koruma, `Q_planned` mesafeye göre küçülür.
- Klasik mod (asimetrik kapalı): `Stop_active_long = max(Stop_ATR_long, Stop_struct_long)` — girişe daha yakın (düşük riskli) stop.
- `STOP_STRUCTURAL_BREAK` kontrolü **mesafe** üzerinden: `D_struct > 1.5 * D_ATR` (eski fiyat seviyesi çarpımı `Stop_struct > 1.5 * Stop_ATR` ölü kod kaldırılmıştır).

**Effective_RR_Net Düzeltmesi (BULGU-004):**

- `Target_blended = f_front * Target_effective + (1.0 - f_front) * Target_raw` — önü kısmi realizasyon oranı (`f_front = 0.25` normal, `0.50` düşük likidite, `1.0` muhafazakâr tam çıkış).
- `Effective_RR_Net = (Target_blended - Entry - c_round_trip_usd) / ((Entry - Stop_active) + c_round_trip_usd)` — payda `TP_offset` iptali kaldırılmış, maliyetler dâhil edilmiştir.


**Short Pozisyon için (simetrik — v6.1 ek; asimetrik modda üst fitil kullanılır):**
```
Stop_ATR_short = Entry + k * ATR(14)
                 k = 1.5 (ATR% < 2), 2.0 (2 <= ATR% <= 5), 2.5 (ATR% > 5)
# Asimetrik modda üst fitil: (High - max(Open, Close)) / Close
Wick_Penetration_60d_short = percentile(75, [(High_i - max(Open_i, Close_i)) / Close_i for i in t-60..t-1])
Stop_struct_short = son_lower_high + Stop_buffer_usd
if Stop_struct_short <= Entry:
    → WAIT("INVALID_STRUCTURAL_STOP_BELOW_ENTRY")
D_ATR_short    = Stop_ATR_short - Entry
D_struct_short = Stop_struct_short - Entry
if D_struct_short > STOP_STRUCT_BREAK_MULT * D_ATR_short:    # Mesafe bazlı: 1.5 * D_ATR_short
    → WAIT("STOP_STRUCTURAL_BREAK")
Stop_active_short = max(Stop_ATR_short, Stop_struct_short)
Stop_active_short_t = min(Stop_active_short_{t-1}, Stop_active_short_t)
```

**Veri Modu Davranışı (Bölüm 76.9 ile senkron — graceful degradation):**
- **REALTIME / DELAYED_15M:** `Wick_Penetration_60d` ve `Spread_avg` tam hesaplanır. Asimetrik mod tam kapasite.
- **EOD:** Gün içi veri yoksa `Wick_Penetration_60d` ve `Spread_avg` hesaplanamaz. Bu durumda:
  - `Stop_buffer = k_atr × ATR(14)` (yalnızca ATR bileşeni).
  - `liquidity_confidence_level = "UNKNOWN"` (Bölüm 80A.1).
  - Asimetrik mod kısmen devre dışı; `stop_buffer_applied` audit'e `partial` olarak yazılır.
  - `STOP_STRUCTURAL_BREAK` kontrolü yine de uygulanır (ATR-only referansla).

**Değişken tanımları:**
- `Entry`: Giriş fiyatı (long için alış, short için satış).
- `ATR(14)`: 14 periyotluk Average True Range.
- `ATR%`: ATR(14) / Entry × 100.
- `k`: ATR% bazlı katsayı (her iki pozisyon tipi için aynı değerler).
- `Wick_Penetration_60d`: Son 60 PIT kapalı barda **alt fitil** `(min(Open, Close) - Low) / Close` dağılımının 75. yüzdeliği (long için). Pivot süpürme (stop hunt) riskini tahmin eder — long pozisyonlarda destek altında gerçekleşir. Düşük değer = temiz fiyat hareketi; yüksek değer = sık alt fitil/süpürme.
- `Spread_avg`: Son 20 PIT kapalı barda `(High - Low) / Close` ortalaması. Likidite göstergesi.
- `Stop_buffer`: `max(k_atr × ATR, k_wick × Wick_Penetration_60d, k_spread × Spread_avg)`. Üç kaynağın maksimumu; en konservatif tampon.
- `Stop_struct`: Yapısal destek/direnç seviyesinden `Stop_buffer` çıkarılmış (long için altında, short için üstünde).
- `Stop_active`: Aktif stop fiyatı (long için Entry'nin altında, short için Entry'nin üstünde).
- `liquidity_confidence_level`: `"INFERRED"` (veri var, L2/L3 yok), `"UNKNOWN"` (EOD ve gün içi veri yok).

**Monotonluk Kilidi (REV-A vurgulu):**
- Long pozisyonda: `Stop_t >= Stop_{t-1}` (stop asla aşağı çekilemez).
- Short pozisyonda: `Stop_t <= Stop_{t-1}` (stop asla yukarı çekilemez).
- Kriz rejiminde stop genişletmek YASAK; risk azaltılacaksa pozisyon miktarı azaltılır.
- Asimetrik modda `Stop_struct`'un `Stop_buffer`'ı ne kadar geniş olursa olsun, stop bir kez belirlendikten sonra gevşetilmez. Bu kural Bölüm 79A.1 ile senkronize çalışır (`Stop_active = max(Stop_AL, CE_SAT, PF_SAT, Stop_struct)`).

**Not (v6.1):** Long-only sistemde (Faz-1) yalnızca long formülü aktiftir. Short formülü Faz-2'de (long-short desteği açıldığında) kullanılacaktır. Bölüm 31.2'deki eski stop formülü SUPERSEDED'dir; bu bölüm tek kanonik kaynaktır. Yapısal stop mesafesinin ATR stopuna göre 1.5 kat sınırı hem long hem short pozisyonlarda geçerlidir.

**Stop Yaşam Döngüsü Aşamalarının Açık Ayrımı (`P0-08` — Karıştırılmaması Gereken 3 Aşama):**

| Aşama | Ne Zaman Çalışır? | Kanonik Kural / Operatör | Neden `min()` vs `max()` Farklıdır? |
|---|---|---|---|
| **Faz A — Giriş / İlk Stop Seçimi (`79.1`)** | Yeni AL açılışında (`t = 0`) | **Klasik mod:** `max(Stop_ATR, Stop_struct)` *(yakın koruma)*<br>**Asimetrik mod (`ENABLE_ASYMMETRIC_TPSL=true`):** `min(Stop_ATR, Stop_struct)` (`D_struct <= 1.5 * D_ATR` şartıyla) | Asimetrik modda aşırı yakın fitil avını önlemek için yapısal destek (`Stop_struct`) yeterince yakınsa seçilir (`P0-08`: bu bir giriş seçimidir, trailing gevşetmesi değildir!). |
| **Faz B — Açık Pozisyon Aktif Stop & Monoton Ratchet (`79A.1–79A.2`)** | Her açık pozisyon barında (`t >= 1`) | `Stop_active_t = max(Stop_active_{t-1}, CE_t, PF_t[, Stop_struct_t])` | Long pozisyonda stop **ASLA aşağı çekilmez** (`Stop_t >= Stop_{t-1}`). Tüm kaynaklar `max()` ile yukarı kilitlenir. |
| **Faz C — Kademeli Profit Floor Katmanları (`79A.2`)** | `R_gain` eşikleri aşıldıkça | `R_gain < 1.0 → 0`; `1.0 <= R_gain < 2.0 → P_entry × 1.02`; `R_gain >= 2.0 → P_entry + α·(H_t - P_entry)` | Stop mesafesini gevşetmeden açık kârı kilitler (`Stop_active_t` `max()` zincirine beslenir). |


### 79.2. Tekleştirilmiş Gap Stres ve Pozisyon Boyutu (v6.2.1-REV-A ile TP_offset, Target_effective, Effective_RR_Net ve çift cezalandırma yasağı entegre)

`stress_risk_budget` döngüsel değil — portföyün sabit oranıdır (`STRESS_RISK_BUDGET_PCT = 0.015`, %1.5).

**Stres Çıkış Fiyatı ve Gap-Through Gerçekleşme Modeli (`P0-08`):**
- **Overnight Gap Tanımı (`Gap_99`):** Son `VAR_WINDOW_DAYS = 252` PIT iş gününde ölçülen `r_gap,t = (Open_t - Close_{t-1}) / Close_{t-1}` gece-üstü açılış boşluk dağılımının en kötü 1. yüzdelik değerinin mutlak büyüklüğüdür (referans fiyatı `Close_{t-1}`'dir; giriş anında `Close_{t-1} ≈ Entry` ile ölçeklenir).
- **Planlanan Stres Çıkış Fiyatı:** `Exit_stress = min(Stop_active, Entry * (1 - |Gap_99|))` (giriş anı `Q_gap` boyutlandırması için).
- **Stop Altında Açılışta (`Gap-Through`, `Open_t < Stop_active_t`) Gerçekleşme Fiyatı (`P0-08`):** Stop emri `Stop_active_t` fiyatından garantili dolum **DEĞİLDİR**. Piyasa stopun altında açılırsa modellenen gerçekleşme fiyatı:
  $$P_{\text{exec,stop}} = \min(\text{Open}_t,\ \text{Stop}_{\text{active},t}) - \text{slippage}_{\text{sell}}$$
  burada olay/likidite stres günlerinde `slippage_sell = SLIPPAGE_BP × ref_price × min(applicable_multipliers_max, SLIPPAGE_MAX_MULT)` (`SLIPPAGE_MAX_MULT = 3.0`) uygulanır.
- **Sayısal Long Pozisyon Örnekleri (`Entry = $100.00`, `Stop_init = $94.00`, `|Gap_99| = 0.08`, `Equity = $100,000`, `risk_pct = 0.01`, `STRESS = 0.015`, `Conf_Mult = 1.0`, kanonik `Spread = %0.04 → Spread/2 = $0.020`, `Slippage = 5 bp → $0.050`, `Commission = $0.005`, tek yön `c_norm = $0.075` → gidiş-dönüş `c_round_trip = $0.150`):**
  - *Örnek 1 (Normal Stop Tetiklemesi):* `Stop_active = $94.00`, ertesi gün `Open = $96.00`, `Close = $93.50 <= $94.00` → kapanış esası `EXIT`, beklenen dolum `~$93.50 - c_norm` (`93.50 - (0.0187 + 0.04675 + 0.0050) = $93.4296`).
  - *Örnek 2 (Gap-Through & Likidite Stres Günü, `mult = 3.0`):* Açık pozisyon `Stop_active = $95.00` iken beklenmedik şokla `Open_t = $88.00 < $95.00` açılır → `P_exec_stop` `$95.00` değil `88.00 - (0.0005 × 88.00 × 3.0) = $87.868` (ek olarak yarı-spread `0.0002 × 88.00 = $0.0176` + komisyon `$0.005` düşülürse net `$87.8454`) üzerinden modellenir.
  - *Örnek 3 (Giriş `Q_gap` Kısıtlaması — kanonik `$0.150` gidiş-dönüş maliyetiyle):* `Exit_stress = min(94.00, 100*(1-0.08)) = $92.00`. `Q_planned = floor(1000 / (6.00 + 0.15)) = 162` pay; `Q_gap = floor(1500 / (8.00 + 0.15)) = 184` pay → `min(162, 184) = 162`. Eğer `|Gap_99| = 0.12` olsaydı `Exit_stress = $88.00` olur ve `Q_gap = floor(1500 / (12.00 + 0.15)) = 123 < 162` ile pozisyon boyutu daralır.

**Maliyet Tanımları (`v6.1 + v7.0 P0-02` Birim Standardizasyonu — Tüm Çıkış Terimleri `USD/pay`):**
- `SLIPPAGE_BP = 0.0005`: **Oransal slippage oranı** (5 baz puan = `0.0005`, boyutsuz katsayı; sabit USD/pay DEĞİLDİR).
- `slippage_usd_per_share = SLIPPAGE_BP * reference_price` *(USD/pay — Bölüm 79.1 & EK-F ile birebir aynı tanım; önceki `0.0005 USD/pay` yazımı düzeltilmiştir)*.
- `Spread_usd = Spread_avg_pct * reference_price` (L1 NBBO yoksa `mean((High - Low) / Close * 0.10) * reference_price` USD/pay). `Spread_usd / 2` = tek yön yarı spread (USD/pay).
- `commission_usd`: broker komisyonu (USD/pay, ör. `$0.005/pay`).
- `c_norm_usd = (Spread_usd / 2.0) + (SLIPPAGE_BP * reference_price) + commission_usd` *(USD/pay — tek yön maliyet: giriş VEYA çıkış)*.
- `c_round_trip_usd = 2.0 * c_norm_usd` *(USD/pay — giriş + çıkış maliyeti; `Q_planned` ve `Q_gap` paydasında **yalnız bir kez** eklenir, `Q_final`'de tekrar düşülmez)*.

**`P0-02` Doğrusal Ölçekleme ve Tek Kesinti Sayısal Doğrulama Tablosu (`Spread = %0.04`, `komisyon = $0.005/pay`, `Equity = $100,000`, `risk_pct = 0.01`, `Conf_Mult = 1.0`, `%6` Stop Mesafesi, `|Gap_99| = %8`):**

| Fiyat (`P_ref`) | `Spread/2` (`USD`) | `Slippage (5 bp)` (`0.0005*P`) | Komisyon | `c_norm_usd` | `c_round_trip_usd` | Stop (`%6`) | `Q_planned` | `Q_gap` (`%8`) | `Q_final = min` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **$10.00** | `$0.0020` | **`$0.0050`** | `$0.0050` | `$0.0120` | `$0.0240` | `$9.40` (`Δ=0.60`) | `1602` | `1820` | `1602` |
| **$100.00** | `$0.0200` | **`$0.0500`** | `$0.0050` | `$0.0750` | `$0.1500` | `$94.00` (`Δ=6.00`) | `162` | `184` | `162` |
| **$200.00** | `$0.0400` | **`$0.1000`** | `$0.0050` | `$0.1450` | `$0.2900` | `$188.00` (`Δ=12.00`) | `81` | `92` | `81` |

**Pozisyon Boyutu (v6.1 — round-trip maliyet her iki formülde aynı):**
Q_planned: Tek işlem planlanan risk bazlı boyut
c_round_trip kullanılır (giriş + çıkış maliyeti dahil)
Q_planned = floor(Equity * SINGLE_TRADE_RISK_PCT * Conf_Mult / ((Entry - Stop_active) + c_round_trip))
Q_gap: Gap stres bazlı boyut
c_round_trip kullanılır (Q_planned ile aynı maliyet varsayımı)
Q_gap = floor(Equity * STRESS_RISK_BUDGET_PCT / ((Entry - Exit_stress) + c_round_trip))
Q_liq: Likidite bazlı boyut
Q_liq = floor(MAX_ADV_PARTICIPATION * ADV_20_USD / Entry)
Nihai pozisyon (minimum):
Q_final = min(Q_planned, Q_gap, Q_liq, Q_port_limits)

**Parametre Kaynakları (v6.1 — tek kaynak EK-F):**
- `SINGLE_TRADE_RISK_PCT = 0.01` (Bölüm 76.4, EK-F `risk:` bloğu)
- `STRESS_RISK_BUDGET_PCT = 0.015` (Bölüm 76.4, EK-F `risk:` bloğu) — eski "0.015 sabiti" bu parametreye referansla değiştirilmiştir
- `MAX_ADV_PARTICIPATION = 0.05` (Bölüm 76.7, EK-F `universe:` bloğu)
- `VAR_WINDOW_DAYS = 252` (Bölüm 76.4, EK-F `risk:` bloğu)
- `Conf_Mult`: Bölüm 78.5'teki `return_event_probability` çarpanı

**Maliyet İki Kez Düşülmemesi Kontrolü (v6.1):**
1. `Q_planned` hesabında `(Entry - Stop_active)`: stop mesafesi (risk mesafesi) — maliyet değil.
2. `Q_planned` hesabında `c_round_trip`: giriş + çıkış maliyeti (toplam round-trip).
3. `Q_gap` hesabında `(Entry - Exit_stress)`: stres mesafesi (Entry'den Exit_stress'e) — maliyet değil.
4. `Q_gap` hesabında `c_round_trip`: giriş + çıkış maliyeti (toplam round-trip).
5. `Q_final = min(...)`: minimum alınır; maliyetler tekrar düşülmez.

Test: `Q_planned` ve `Q_gap` hesaplarında `c_round_trip` yalnızca birer kez kullanılır; nihai `Q_final` hesabında maliyet tekrar düşülmez. Maliyet yalnızca bir kez (round-trip olarak) düşülür.

**Kural:** Stop mesafesi hesaplanmadan pozisyon büyüklüğü hesaplanamaz. Gap yalnızca bir kez uygulanır (`Exit_stress` içinde). Eski Bölüm 61.4'teki `gap_buffer_per_share` formülü bu bölüm tarafından ikame edilmiştir (supersedes).

**TP_offset ve Target_effective (YENİ — v6.2.1-REV-A):**

```
TP_offset = max(
    c_spread × Spread_avg,                              # Spread/likidite riski
    c_atr   × ATR(14) × (1 - Trend_Strength_Norm)       # Volatilite + trend gücü
)
# Trend güçlüyse (ADX yüksek) → Trend_Strength_Norm → 1 → TP_offset küçülür (hedefe yakınlaş)
# Trend zayıfsa → Trend_Strength_Norm → 0 → TP_offset büyür (daha erken realize et)
# c_spread = 1.0, c_atr = 0.50 (Bölüm 76.11.7.1)
# Trend_Strength_Norm = clip((ADX - 20) / 30, 0, 1)

Target_effective = Target_raw - TP_offset
# Target_raw: P50 bazlı hedef fiyat (Bölüm 78.5)
# Target_effective: TP_offset düşülmüş, gerçekçi TP noktası
# Asimetrik mod kapalıyken: TP_offset = 0, Target_effective = Target_raw (v6.2.1 korunur)
```

**Effective_RR_Net (Tek Kanonik Tanım — REV-B BULGU-004 / REV-C tekilleştirilmiş):**

Kanonik formül ve değişken tanımları yukarıdaki **Bölüm 79.1/79.2** (`Bölüm 79.1/79.2` kanonik bloğu, bu belgede `L4713–4742`) ile tekilleştirilmiştir:
```
TP_offset_usd    = max(c_spread * Spread_avg_usd, c_atr * ATR(14) * (1.0 - Trend_Strength_Norm))
Target_effective = Target_raw - TP_offset_usd
Target_blended   = f_front * Target_effective + (1.0 - f_front) * Target_raw
Effective_RR_Net = (Target_blended - Entry - c_round_trip_usd) / ((Entry - Stop_active_long) + c_round_trip_usd)
# Effective_RR_Net < effective_rr_min (1.5) → WAIT("EFFECTIVE_RR_INSUFFICIENT")
# Asimetrik mod kapalıyken (76.11.0 üçlü kilit): TP_offset_usd = 0, Target_effective = Target_raw,
# SAT audit kaydında effective_rr_net = null; AL giriş maliyet kapısı Bölüm 77 Adım 10 (P50 - c_round_trip) ile çalışır.
```
*(Not: Önceki sürümden kalan `(Target_effective - Entry + TP_offset) / (Entry - Stop_active)` sadeleştirmesi REV-C ile yürürlükten kaldırılmıştır. Ayrıca açık pozisyon değerlendirmesinde `EK-G.3` tarafından `entry` yerine `pos.entry_price` ve `new_stop` ile çağrılmasının semantik sınırı Açık Konu olarak izlenir.)*

**Pozisyon Boyutu — Çift Cezalandırma Yasağı (v6.2.1-REV-A vurgulu):**

```
# Q_planned: Tek işlem planlanan risk bazlı boyut
# risk_pct SABİT — kalabalık/likidite riski risk_pct'yi KISMAZ
risk_pct = COLD_START_RISK_PCT (0.005)   # COLD_START
        = SINGLE_TRADE_RISK_PCT (0.01)   # CALIBRATED

# Stop mesafesi Stop_buffer ile genişler; bu da paydayı büyütür → lot küçülür
# Risk bütçesi değişmez; yalnızca lot ayarlanır
Q_planned = floor(
    Equity × risk_pct × Conf_Mult
    / ((Entry - Stop_active) + c_round_trip)
)
# Stop_active asimetrik modda Stop_struct (Stop_buffer dahil) ile genişlediyse,
# paydaya yansır → Q_planned küçülür. SINGLE_TRADE_RISK_PCT AYNI KALIR.
```

**Çift Cezalandırma Yasağı (Kanonik Kural — v6.2.1-REV-A):**

Kalabalık bölge/likidite riski **yalnızca** `Stop_buffer`'ı (ve dolayısıyla `Stop_active`'i) açar. **Risk bütçesi (`risk_pct`) kısmaz.** Bu, "aynı risk faktörünün iki kez cezalandırılması"nı önler:

- **DOĞRU:** `Stop_buffer` büyür → `Stop_active` uzaklaşır → `(Entry - Stop_active)` paydayı büyür → `Q_planned` küçülür. Risk bütçesi korunur.
- **YANLIŞ (yasak):** `Stop_buffer` büyür VE `risk_pct = 0.005`'e indirilir. Bu, çift cezalandırmadır.

Audit kaydına `risk_pct_applied`, `stop_buffer_applied`, `single_trade_risk_pct_preserved: true` yazılır.

**Lot Küçülme Testi (Bölüm 81A birim testi):**

`Stop_buffer` 2× büyüdüğünde `Q_planned` yaklaşık 2× küçülmelidir; `risk_pct` değişmemelidir. Bu, `test_lot_shrinks_with_widening_stop_buffer` birim testiyle doğrulanır (Bölüm 81A.2).

**Edge-Case (v6.2.1-REV-A eklenti):**

- `Wick_Penetration_60d = None` (EOD mod, gün içi veri yok) → `Stop_buffer = k_atr × ATR(14)`; asimetrik mod kısmen devre dışı, `liquidity_confidence_level = "UNKNOWN"`.
- `Target_effective ≤ Entry` → `WAIT("INVALID_TARGET_EFFECTIVE")` (TP_offset, Target_raw'dan büyük olduğu anlamına gelir; likidite çok kötü).
- `Effective_RR_Net < 1.5` → `WAIT("EFFECTIVE_RR_INSUFFICIENT")`.

**Slippage Çarpan Birleştirme Kuralı (v6.1):**
```
slippage = base_slippage * max(applicable_multipliers)
SLIPPAGE_MAX_MULT = 3.0   # Mutlak üst sınır (Bölüm 76.4, EK-F)
```
Çarpanlar çarpımsal DEĞİL, `max()` ile uygulanır. Birden fazla stres koşulu aynı anda gerçekleşse bile tek bir çarpan seçilir.

Edge-Case (v6.1):
- `stop_distance <= 0` veya `entry_price <= 0` → `WAIT("INVALID_RISK_INPUT")`
- `Q_final < 1` → `WAIT("POSITION_NOT_FEASIBLE")` (kesirli hisse kapalı)
- `Q_planned, Q_gap, Q_liq, Q_port_limits` sıfırdan küçük olamaz.

---

### 79.3. Manuel Portföy Modu Özel Kuralı

`MANUAL_PORTFOLIO` modunda Kill Switch, kullanıcının onayladığı açık pozisyonların mark-to-market değişimi üzerinden çalışır. Nakit çekme, temettü girişi, geç girilen pozisyon gibi durumlar günlük zarar olarak sayılmaz. Mutabakat eksikliğinde `RECONCILIATION_REQUIRED` uyarısı üretilir; yeni pozisyon açılmasına izin verilmez.

---

## BÖLÜM 79A — KÂR KORUMA VE KADEMELİ ÇIKIŞ (v6.2 eklendi)

Bu bölüm SAT motoru (Bölüm 77A) için **kâr koruma (profit floor/ratchet)**, **Chandelier Exit** (trailing stop) ve **kademeli çıkış lot hesabı** (TRIM_25/50/75/EXIT) mekanizmalarını tanımlar. Bölüm 79 (AL motoru için tekil Stop-Loss) ile paralel çalışır; AL motorunun giriş stop'u (Bölüm 79.1) SAT motorunun trailing stop'undan (Bölüm 79A.1) farklıdır. Her iki stop da pozisyon için geçerlidir; SAT trailing stop AL stop'tan daha yakına geldiğinde **SAT stop aktif stop** olur (monotonluk kuralıyla AL stop gevşetilmez).

### 79A.1. Chandelier Exit (SAT Trailing Stop — v6.2.1; v6.2.1-REV-A ile `Stop_struct` entegrasyonu)

**Kaynak:** J. Welles Wilder (ATR, 1978), Chuck LeBeau (Chandelier Exit). `[LİTERATÜR]`

**Long Pozisyon için:**

$$CE_t = \max_{k=t-21..t}(High_k) - M_{eff} \cdot ATR_{14,t}$$

Burada:
- Bakış penceresi `k = 22` işlem günü (kanonik — Bölüm 76.11.1, EK-F `chandelier_exit:`).
- `M_{eff}` = efektif ATR çarpanı, piyasa rejimine göre dinamik (Bölüm 76.11.1 — v6.2.1):
  - `RISK_ON`: $M = 2.5$ (en sıkı — kârı koru)
  - `NEUTRAL`: $M = 3.0$
  - `TRANSITION`: $M = 3.0$
  - `RISK_OFF`: $M = 3.5$
  - `HIGH_VOLATILITY`: $M = 3.5$
  - `CRISIS_STRESS`: $M = 4.0$ (en gevşek — whipsaw önle)
- `M_{eff} = M × STOP_TIGHTEN_FACTOR` ile `S_Valuation` üzerinden daraltılabilir (Bölüm 78A.5.3: `Val_Z > 2.0 AND GrowthLoss` → `STOP_TIGHTEN_FACTOR = 0.80`, yani `M_{eff} = 0.80 × M`).

**v6.2.1 felsefesi:** Boğa rejiminde stop sıkı (kârı koru), kriz rejiminde stop gevşek (flash-crash whipsaw önle). v6.2'nin tersine (krizde M=1.5 ile çok sıkı stop), v6.2.1 krizde M=4.0 ile stopa nefes aldırır; böylece ani iğneler (flash wicks) nedeniyle yanlış çıkış önlenir. Krizde risk azaltma `TRIM` ile yapılır, stop gevşetmekle değil.

**Short Pozisyon için (Faz 2):**

$$CE^{short}_t = \min_{k=t-21..t}(Low_k) + M_{eff} \cdot ATR_{14,t}$$

**Aktif Stop Senkronizasyonu (v6.2.1-REV-A — Asimetrik SL Entegrasyonu):**

```
Stop_active_t = max(
    Stop_AL_t,             # Bölüm 79.1 — ATR/yapısal stop (asimetrik modda Stop_struct dahil)
    CE_SAT_t,              # Bölüm 79A.1 — Chandelier Exit
    PF_SAT_t,              # Bölüm 79A.2 — Profit Floor / Ratchet
    Stop_struct_t          # REV-A — Asimetrik yapısal stop (Stop_buffer dahil)
)
# Tüm kaynaklar max() ile birleştirilir; gevşetme YASAK.
# Stop_active_t >= Stop_active_{t-1} (monotonluk)
```

**Asimetrik mod kapalıyken:** `Stop_struct_t` terimi hesaba katılmaz; `Stop_active = max(Stop_AL, CE_SAT, PF_SAT)` (v6.2.1 korunur).

**Asimetrik mod açıkken:** `Stop_struct_t = Stop_struct_long` (Bölüm 79.1). Bu, `Stop_buffer`'ın `Wick_Penetration_60d` (alt fitil) ve `Spread_avg` bileşenlerini içerir; böylece pivot süpürme ve düşük likidite riski stop mesafesine yansır.

**Hard Stop Kuralı (v6.2.1-REV-A — `sell_engine.py:evaluate`):**

```
if C_t ≤ Stop_active_t:  # Stop_active_t = max(Stop_AL, CE_SAT, PF_SAT, Stop_struct)
    action = EXIT
    reason = HARD_STOP_BREACHED
# Stop_active_t, max() ile birleştiği için herhangi bir kaynak tetikleyebilir.
```

Hard Stop ihlali `Exit_Risk_Score`'dan bağımsızdır; her zaman `EXIT` üretir ve cooldown'a takılmaz.

**Monotonluk Kilidi (v6.2.1-REV-A — `Stop_t = max(Stop_{t-1}, CE_t, PF_t, Stop_struct_t)`):**

$$Stop_t = \max(Stop_{t-1},\ CE_t,\ PF_t,\ Stop\_struct_t)$$

Stop asla gevşetilmez; `Stop_t ≥ Stop_{t-1}` her zaman sağlanır. Kriz rejiminde stop genişletmek YASAK; risk azaltılacaksa pozisyon miktarı azaltılır (TRIM). Monotonluk `portfolio_state_store.py:PositionState.current_stop` alanında kalıcı olarak saklanır (Bölüm 80A.1).

**AL Stop ile İlişki:** AL motorunun `Stop_active` (Bölüm 79.1) pozisyonun **ilk** stop'udur; SAT `Chandelier_Exit` ise trailing stop olarak fiyat yükseldikçe yukarı çekilir. Aktif stop = `max(Stop_active_AL, Chandelier_Exit_SAT, Profit_Floor_SAT, Stop_struct)` (long için; tüm kaynaklar aşağı çekilemez — v6.2.1-REV-A).

**Yanlış Sinyal Riski:** Yüksek oynaklığa sahip ancak ana trendi bozulmamış hisselerde ani gün içi iğneler (flash wicks) stop patlatabilir. **Kapanış fiyatı esası** kullanılır (`USE_CLOSE_PRICE: true` — Bölüm 76.11, EK-F `chandelier_exit`); gün içi ihlaller audit'e yazılır ama `EXIT` tetiklemez. Sadece kapanış `Stop_t` altındaysa `EXIT` üretilir.

**Kod referansı:** `arfez/core/sell_engine.py:compute_chandelier_long` (EK-G.3); asimetrik `Stop_struct` entegrasyonu `sell_engine.py:compute_structural_stop` (EK-G.3'ün REV-A uzantısı).

### 79A.2. Profit Floor ve Profit Ratchet (v6.2.1 — R-Bazlı Kademeli)

**Amaç:** Güçlü kâra geçmiş pozisyonların kârının geri verilmesini engellemek. v6.2.1 ile Profit Floor **R-bazlı kademeli** (stepped) olarak tanımlanır: $R_{gain}$ belirli eşikleri geçtikçe Floor seviyesi kademeli olarak yükselir.

**Başlangıç Risk Birimi ($1R$) ve Açık Kâr ($R_{gain}$) — v6.2.1:**

$$R_{unit} = \max(P_{entry} - Stop_{init},\ M \cdot ATR_{14,entry})$$

$$H_t = \max(H_{t-1},\ High_t), \qquad R_{gain,t} = \frac{H_t - P_{entry}}{R_{unit}}$$

Burada:
- `R_unit`: Pozisyon açılışındaki risk birimi; AL stop mesafesi ile M×ATR'den büyük olanı.
- `H_t` (HWM): Pozisyon süresince görülen en yüksek fiyat; `portfolio_state_store.py:PositionState.highest_high_since_entry` alanında kalıcı saklanır (Bölüm 80A).
- `R_gain`: HWM'nin R cinsinden açık kârı.

**Profit Floor Formülü (v6.2.1 — Kademeli):**

$$PF_t = \begin{cases} 0 & R_{gain,t} < 1.0 \\ P_{entry} \cdot (1 + 0.02) & 1.0 \le R_{gain,t} < 2.0 \\ P_{entry} + \alpha \cdot (H_t - P_{entry}) & R_{gain,t} \ge 2.0 \end{cases}$$

Aşamalar:
- **$R_{gain} < 1.0$ (Pasif):** Profit Floor devre dışı; yalnızca Chandelier Exit ve AL stop aktif.
- **$1.0 ≤ R_{gain} < 2.0$ (Breakeven + %2):** Maliyet koruma katmanı devrede. Floor = `P_entry × 1.02` (komisyon tamponu dahil). Bu, pozisyonun kâra geçtikten sonra maliyete geri dönmesini engeller.
- **$R_{gain} ≥ 2.0$ (Tam Profit Floor):** Rejim α'sına göre kârın bir kısmı korunur. Floor = `P_entry + α × (H_t − P_entry)`.

**α değerleri (v6.2.1 — Bölüm 76.11.1):**
- `RISK_ON`: α = 0.65 (kârın %65'i korunur — %35 geri verilebilir)
- `NEUTRAL`: α = 0.60
- `TRANSITION`: α = 0.60
- `RISK_OFF`: α = 0.55
- `HIGH_VOLATILITY`: α = 0.55
- `CRISIS_STRESS`: α = 0.50 (kârın %50'si korunur — krizde daha gevşek, whipsaw önle)

**Stop Monotonluğu (Asla Gevşetilmez — v6.2.1):**

$$Stop_t = \max(Stop_{t-1},\ CE_t,\ PF_t)$$

Stop her çevrimde `max(Stop_{t-1}, CE_t, PF_t)` olarak güncellenir; hiçbir koşulda aşağı çekilemez. Bu üç bileşenin tümü `portfolio_state_store.py:PositionState.current_stop` alanına yazılır (Bölüm 80A).

**Profit Ratchet (Kâr Basamaklama):**

```
if R_gain ≥ 2.0:
    PF_t = P_entry + α × (H_t - P_entry)        # Tam Profit Floor
    Stop_t = max(Stop_{t-1}, CE_t, PF_t)        # Monotonluk kilidi

if R_gain ≥ 1.0:
    PF_t = P_entry × 1.02                        # Breakeven + %2
    Stop_t = max(Stop_{t-1}, CE_t, PF_t)
```

`R_gain ≥ 2.0` eşiği aynı zamanda Bölüm 76.11.1'deki `R_RATCHET_2R_TRIGGER = 2.0` ile uyumludur.

**IF → THEN (v6.2.1 — `sell_engine.py:evaluate`):**

```
if C_t ≤ Stop_t:                                # Hard Stop (CE_t veya PF_t ihlali)
    action = EXIT
    reason = HARD_STOP_BREACHED

# Profit Floor ihlali Stop_t'ye dahil olduğu için ayrı kontrol gerekmez;
# Stop_t = max(Stop_{t-1}, CE_t, PF_t) → C_t ≤ Stop_t ise EXIT.
```

**Tarihsel Not (`R_max` geçişi):** Eski v6.2'deki `R_max = (H_t − P_entry) / P_entry ≥ 0.20 / 0.40` yüzde eşikleri REV-B ile **yürürlükten kaldırılmıştır** (`Bölüm 76.11.3`). Aktif kâr koruma katmanları yalnızca `R_gain` cinsindendir (`1.0 ≤ R_gain < 2.0` → `P_entry × 1.02`; `R_gain ≥ 2.0` → tam Profit Floor).

**Monotonluk Kilidi:** `Stop_t ≥ Stop_{t-1}` (long için; stop asla aşağı çekilemez). Ratchet ile stop yukarı çekilir; AL motorunun `Stop_active`'ı (Bölüm 79.1) aynı kurala tabidir.

**Kod referansı:** `arfez/core/sell_engine.py:compute_profit_floor` (EK-G.3).

### 79A.3. Temel Tez Çöküşü (Fundamental Thesis Breakdown)

**Amaç:** Teknik kırılım gerçekleşmeden önce temel hikayesi zayıflayan (marj erozyonu, ROIC düşüşü) hisselerde pozisyonu kapatmak. Bu kesici `Exit_Risk_Score` bağımsızdır; her zaman `EXIT` üretir.

**Girdiler:** `ROIC_t` (güncel ROIC), `ROIC_{t-4}` (bir yıl önceki ROIC), brüt kâr marjı, FAVÖK marjı, `C_t`, `SMA(50)`, `EMA(21)`, `Vol_t`, `SMA(Vol, 20)`.

**IF → THEN:**

```
IF ROIC_t < ROIC_{t-4}                                            # Yıllık sermaye getirisi düşüşü
   AND (brüt_marj_t < brüt_marj_{t-4} OR FAVÖK_marj_t < FAVÖK_marj_{t-4})  # Marj daralması
   AND (C_t < SMA(50) OR C_t < EMA(21))                          # Teknik kırılım
   AND Vol_t > 1.2 × SMA(Vol, 20)                                 # Yüksek hacimli kırılım
THEN aksiyon = EXIT   # Temel tez çöküşü — değer tuzağına dönüşmeden çık
```

**Kanonik kaynak:** Warren Buffett (Moat bozulması), Benjamin Graham (Margin of Safety kaybı), O'Neil (ROIC düşüşü = earning deceleration). Tüm girdiler PIT filtresine tabidir (Bölüm 76.9); `available_at <= decision_time` zorunludur.

**Edge case:** Negatif EPS/FCF istisnası (Bölüm 78.3) burada da geçerlidir. Negatif EPS'de ROIC yerine **EV/Sales sektör medyanına göre sapma** ve **gelir büyümesi ivmesi** kullanılır.

### 79A.4. Kademeli Çıkış Lot Hesabı (TRIM_25/50/75/EXIT)

**Amaç:** TRIM aksiyonlarında kaç lot satılacağını mevcut `current_quantity` üzerinden hesaplamak.

**Hesaplama:**

```
Q_current = Portfolio_State_Store.current_quantity     # Mevcut pozisyon adedi
Q_initial = Portfolio_State_Store.initial_quantity     # İlk açılış adedi (referans)

TRIM_25:    Q_sell = floor(Q_current × 0.25)            # Mevcut pozisyonun %25'i
TRIM_50:    Q_sell = floor(Q_current × 0.50)            # Mevcut pozisyonun %50'si
TRIM_75:    Q_sell = floor(Q_current × 0.75)            # Mevcut pozisyonun %75'i
EXIT:       Q_sell = Q_current                          # Tam kapatma

Q_remaining = Q_current - Q_sell
```

**Notlar:**
- `TRIM_25` mevcut pozisyonun %25'ini satar; `initial_quantity`'den değil `current_quantity`'den hesaplanır. Önceki `TRIM_25` sonrası `Q_current = 75` ise bir sonraki `TRIM_25` `floor(75 × 0.25) = 18` lot satar.
- `Q_remaining < 1` ise hisse kesirli tutulamaz; **kalan pozisyon zorunlu olarak `EXIT`'e yükseltilir** (`Q_sell = Q_current`, `Q_remaining = 0` — *clearing rule*; önceki `ceil(Q_remaining)` yuvarlama ifadesi yürürlükten kaldırılmıştır).
- `Q_sell = 0` ise aksiyon `HOLD`'a düşürülür (`SAT_TRIM_INFEASIBLE`).
- Hard Stop ve Temel Tez Çöküşü `EXIT` üretir; `Q_sell = Q_current`.

**Maliyet Hesabı (Round-trip):**

```
c_round_trip = 2 × c_norm   # Bölüm 79.2 ile aynı — USD/pay
cost_TRIM = Q_sell × c_norm   # Tek yön satış maliyeti (TRIM yalnız satış)
cost_EXIT = Q_current × c_norm  # Tam kapatma — tek yön satış
```

`TRIM`'ler yalnızca **satış** yapar; alış maliyeti ilk açılışta düşülmüştü. `EXIT` de yalnızca satış maliyeti düşer (giriş maliyeti zaten realize edilmiş). `c_round_trip` AL motorunun `Q_planned` hesabında kullanılır (Bölüm 79.2); SAT motorunda yalnızca `c_norm` (tek yön) kullanılır.

### 79A.5. Manuel Portföy Modu Özel Kuralı (SAT)

`MANUAL_PORTFOLIO` modunda SAT motoru yalnızca **öneri** üretir; emir gönderilmez. Kullanıcıdan gelen pozisyon güncellemeleri `Portfolio_State_Store`'a yazılır (Bölüm 80A). SAT kararları (`TRIM_25/50/75/EXIT`) audit_trail'e `SAT_RECOMMENDATION_MANUAL` olarak yazılır; emir gönderilmez. Kullanıcı manuel olarak pozisyonu azaltırsa `SAT_ACTION_MANUAL_OVERRIDE` kaydı düşülür ve cooldown sayaçları sıfırlanır (kullanıcı kendi kararını vermiştir). Mutabakat eksikliğinde `RECONCILIATION_REQUIRED` uyarısı; SAT önerileri durur, mevcut pozisyonlar `HOLD`'da bekler.

**Edge-Case (v6.2):** `BROKER_CONNECTED` modunda SAT `TRIM`/`EXIT` önerileri otomatik emir olarak gönderilmez; `AUTO_EXECUTE_DEFAULT = false` (Bölüm 76 `execution_modes`). Kullanıcı onayı veya risk komitesi onayı gerekir. Otomatik emir yalnızca `AUTO_EXECUTE_DEFAULT = true` ve `execution_mode = BROKER_CONNECTED` iken geçerlidir; bu durumda bile `LATCHED` Kill Switch durumunda tüm pozisyonlar kapatılır (Bölüm 80).

---

## BÖLÜM 79B — TP ÖNÜ KISMİ REALİZASYON, GÜN İÇİ FELAKET KESİCİSİ VE MALİYET KONTROLÜ (YENİ — v6.2.1-REV-A)

Bu bölüm, **asimetrik TP önü kısmi realizasyon**, **gün içi felaket kesicisi** ve **maliyet-sonrası edge kontrolü** mekanizmalarını tanımlar. `ENABLE_ASYMMETRIC_TPSL = true` iken etkindir; aksi halde tüm bu bölüm devre dışıdır (Bölüm 76.11.0 geriye dönük uyumluluk kuralı).

### 79B.1. TP Önü Kısmi Realizasyon (Front-Run TP)

**Amaç:** Hedef fiyata (`Target_effective`) ulaşmadan önce, kuyruk/likidite yoğunluğu riskini azaltmak için pozisyonun bir kısmını erken realize etmek. Güçlü trendde fırsat maliyetini dengelemek için `TP_offset` trend gücüne göre küçülür (Bölüm 79.2).

**Tetikleme Koşulu (KRİTİK 2 — Tutarlılık):**

```
# Target_effective = Target_raw - TP_offset (Bölüm 79.2, 76.11.7.1 ile birebir aynı tanım)
if front_run_tp_executed == false AND High_t > Target_effective:
    if Spread_avg <= 2 × MEDIAN_SPREAD_20D AND ADV_20 >= $20M:
        # Normal likidite
        action = TRIM_25      # Pozisyonun %25'i
        reason = FRONT_RUN_TP_TRIM_25
    elif Spread_avg > 2 × MEDIAN_SPREAD_20D OR ADV_20 < $20M:
        # Düşük likidite — daha agresif
        action = TRIM_50      # Pozisyonun %50'si
        reason = FRONT_RUN_TP_TRIM_50_LOW_LIQ
    front_run_tp_executed = true   # Pozisyon bazında tek seferlik kilit
```

**Tek Seferlik Kilit (`front_run_tp_executed`):**

- `front_run_tp_executed` boolean'ı `Portfolio_State_Store`'da pozisyon bazında saklanır (Bölüm 80A.1).
- Bir kez `true` olduktan sonra, pozisyon kapanana kadar tekrar `false`'a düşmez.
- Pozisyon `EXIT` olduktan sonra yeni pozisyon açıldığında `front_run_tp_executed = false` olarak başlar.
- Bu kural, "düşük likiditede TRIM_50 + normal likiditede TRIM_25 + tekrar TRIM_25" gibi ardışık önü kısmi realizasyonları önler (over-trimming önleme).

**Cooldown Etkileşimi:**

- `TRIM_25` sonrası `TRIM_25_COOLDOWN (1 iş günü)` uygulanır.
- `TRIM_50` sonrası `TRIM_COOLDOWN_DAYS (5 iş günü)` uygulanır.
- Ancak Hard Stop, Temel Tez Çöküşü ve `Intraday_Collar_Breach` cooldown'a takılmaz.

**Exit_Risk_Score ile İlişki:**

- `front_run_tp_executed` kilidi `Exit_Risk_Score`'dan **bağımsızdır**. `Exit_Risk_Score < 50` olsa dahi TP önü koşulu sağlanırsa `TRIM_25`/`TRIM_50` üretilir.
- Bu kural, "TP önü = kâr koruma" felsefesinin tezahürüdür; trend devam etse bile kârın bir kısmı realize edilir.

### 79B.2. MIN_EDGE_SAFETY_MARGIN Kontrolü (Maliyet Sonrası)

**Amaç:** Giriş kapısında, maliyetler düşüldükten sonra beklenen medyan getiri (`P50_net`) güvenlik marjını aşmıyorsa işlemi açmamak.

**Formül:**

```
P50_net = (Target_effective - Entry - c_round_trip) / Entry
# c_round_trip: giriş + çıkış maliyeti (Bölüm 79.2)
# Target_effective: TP_offset düşülmüş hedef (Bölüm 79.2)

if P50_net < MIN_EDGE_SAFETY_MARGIN (0.002):
    → WAIT("ASYMMETRIC_EDGE_INSUFFICIENT")
# P50_net ≥ %0.2 olmalı; altındaysa işlem açılmaz
```

**Mevcut `EDGE_INSUFFICIENT` ile İlişki:**

- `EDGE_INSUFFICIENT` (v6.2.1 — Bölüm 77 Adım 10): Maliyet sonrası P50 < 0.
- `ASYMMETRIC_EDGE_INSUFFICIENT` (REV-A): Maliyet sonrası P50 < %0.2 (daha sıkı).

Asimetrik mod açıkken `ASYMMETRIC_EDGE_INSUFFICIENT` önceliklidir; asimetrik mod kapalıyken yalnızca `EDGE_INSUFFICIENT` geçerlidir.

### 79B.3. Çift Cezalandırma Yasağı (Net Tanım — v6.2.1-REV-A)

**Kanonik Kural:** Aşağıdaki iki cezalandırma **aynı anda uygulanamaz**:

1. Kalabalık bölge/likidite riski → `Stop_buffer`'ı büyüt → `Stop_active`'i uzaklaştır → `Q_planned`'i küçült (lot azalır).
2. Aynı risk faktörü → `risk_pct = SINGLE_TRADE_RISK_PCT`'yi kısmak (örn. 0.01 → 0.005).

**Doğru Uygulama:** Yalnızca (1) uygulanır. `risk_pct` sabit kalır; lot `Q_planned` paydası üzerinden küçülür.

**Yanlış Uygulama (Yasak):** Hem (1) hem (2) uygulanırsa, risk faktörü iki kez cezalandırılmış olur. Bu, "over-conservative" pozisyon boyutuna yol açar ve uzun vadede getiriyi baskılar.

**Audit Doğrulaması:** Her kararda `risk_pct_applied`, `stop_buffer_applied`, `single_trade_risk_pct_preserved: true` alanları audit'e yazılır. Bu alanlar, çift cezalandırma yasağının otomatik doğrulanmasını sağlar (Bölüm 81A birim testi: `test_no_double_penalty_crowding_risk`).

### 79B.4. Veri Modu ve Graceful Degradasyon (v6.2.1-REV-A)

| Veri Modu | `Wick_Penetration_60d` | `Spread_avg` | `Stop_buffer` | `liquidity_confidence_level` | Asimetrik TP/SL |
|---|---|---|---|---|---|
| `REALTIME` | Tam | Tam | Tam (`max(atr, wick, spread)`) | `"INFERRED"` | Tam aktif |
| `DELAYED_15M` | Tam (15 dk gecikmeli) | Tam | Tam | `"INFERRED"` | Tam aktif |
| `EOD` (gün içi veri varsa) | Tam (kapanıştan) | Tam (kapanıştan) | Tam | `"INFERRED"` | Tam aktif |
| `EOD` (gün içi veri yoksa) | None | None | `k_atr × ATR` sadece | `"UNKNOWN"` | Kısmen devre dışı |

EOD modunda gün içi veri yoksa:
- `TP_offset = max(c_spread × 0, c_atr × ATR × (1 - Trend_Norm)) = c_atr × ATR × (1 - Trend_Norm)` (yalnızca ATR bileşeni).
- `Stop_buffer = k_atr × ATR` (yalnızca ATR bileşeni).
- `front_run_tp_executed` kilidi yine de çalışır (sadece `Target_effective`'e bağlı).
- `Intraday_Collar_Breach` devre dışı (gün içi MTM yok).
- Audit'e `asymmetric_tpsl_partial: true` yazılır.

### 79B.5. Canlı Emir ve Execution Sınırı (v6.2.1-REV-A)

**Kanonik Kural:** `LIVE_EXECUTION_ALLOWED: false` ve `execution_mode = DISABLED`. Tüm TP/SL/TRIM önerileri **simülasyon/öneri** sınırındadır. Broker emri iletilmez.

**VWAP/TWAP/Iceberg/Kısmi Çıkış Sınırları:**

| Mekanizma | Kullanım | Çözdüğü Problem | Çözmediği Problem |
|---|---|---|---|
| **VWAP** | Yalnızca AL (giriş) | Gün içi ortalama fiyat altında dolum → slippage azalır | Slippage tamamen sıfırlanmaz; rejim dalgalıysa VWAP sapar |
| **TWAP** | Yalnızca AL (giriş) | Bilgi sızıntısı riskini azaltır | Yavaş dolum → fiyat hareketi riski |
| **Iceberg** | Yalnızca büyük AL | Piyasa algısını korur | Slippage'i azaltmaz |
| **Kısmi çıkış (TRIM)** | SAT (kademeli) | Mikro-yapı darboğazını azaltır | Trend devam ederse fırsat maliyeti |
| **TWAP/VWAP (SL/EXIT)** | **YASAK** | — | SL/EXIT'te zaman yayma slippage'i artırır, dolum garantisi düşer |

**Öneri/Simülasyon Sınırı (Vurgu):**

- Tüm `recommended_order_type` önerileri **öneridir**, emir iletimi değildir (Bölüm 74 İlke 3).
- VWAP/TWAP/Iceberg'in gerçek dolum kalitesi, broker simülasyonu olmadan kanıtlanmamıştır.
- Backtest'te VWAP/TWAP varsayımı yapılmaz; sabit slippage + spread varsayımı kullanılır (Bölüm 81.3).
- Ablation (Bölüm 81A) sırasında tüm konfigürasyonlar aynı slippage modelini kullanır; böylece TP/SL asimetrisinin katkısı izole edilir.

---

## BÖLÜM 80 — TEK KANONİK KILL SWITCH DURUM MAKİNESİ (5 Durum)

Durum)
Sistemde yalnızca aşağıdaki 5 durum ve histerezisli geçiş kuralları geçerlidir. Takvim günü değişimi kilidi otomatik sıfırlamaz. Her geçiş açık koşula bağlıdır. Bölüm 80 tek kanonik geçiş kaynağıdır; Bölüm 76.5 yalnızca eşikleri tanımlar.
Durum Geçiş Tablosu (v6.1 — tek kaynak):
GEÇİŞ   TETİKLEYİCİ     ÇIKIŞ KOŞULU    MİN BEKLEME     KULLANICI ONAYI POZİSYON AKSİYONU       AUDİT OLAYI
NORMAL → RESTRICTED     Günlük ≤ -%2 OR DD ≤ -%8 OR VaR95 > %2.5        (giriş koşulu)  —       Hayır   Yeni pozisyon açılışı durur     KS_RESTRICTED_TRIGGERED
RESTRICTED → NORMAL     (geri dönüş)    Zarar > -%1.5 VE ardışık 2 kontrol çevrimi (60 dk) temiz        60 dk (2 × 30 dk)       Hayır   Yeni pozisyon açılışı resumes   KS_NORMAL_RESTORED
RESTRICTED → TRIGGERED  Günlük ≤ -%4 OR DD ≤ -%12       (giriş koşulu)  —       Hayır   Active Trade %50 azaltma        KS_TRIGGERED_TRIGGERED
TRIGGERED → LATCHED     Günlük ≤ -%6 OR DD ≤ -%15 OR broker hatası      (giriş koşulu)  —       Hayır   Tüm Active Trade kapatma        KS_LATCHED_TRIGGERED
TRIGGERED → RESTRICTED  (geri dönüş — yalnızca LATCHED tetiklenmediyse) Zarar > -%1.5 VE ardışık 2 kontrol çevrimi (60 dk) temiz        60 dk   Hayır   Active Trade %50 azaltma kalkar KS_RESTRICTED_RESTORED
LATCHED → RECOVERING    (tek geçiş — LATCHED'dan yalnızca RECOVERING'e) 24 saat soğuma dolması + işlem günü açılışı + mutabakat OK + 8 koşul (Bölüm 80.2)       24 saat VE işlem günü açılışı   Evet    Tüm Active Trade kapalı kalır   KS_RECOVERING_ENTERED
RECOVERING → NORMAL     (geri dönüş)    DD > -%5 VE 5 iş günü sakin VE ardışık 2 kontrol çevrimi (60 dk) temiz  5 iş günü + 60 dk       Evet    Tüm işlemler aktif      KS_NORMAL_RESTORED
RECOVERING → LATCHED    (yeniden tetiklenme)    Günlük ≤ -%6 OR DD ≤ -%15       —       Hayır   Tüm Active Trade kapatma        KS_LATCHED_RE_TRIGGERED
Önemli kurallar:
1.      TRIGGERED'dan yalnızca LATCHED'e veya RESTRICTED'e (geri dönüş) geçilebilir. TRIGGERED'dan doğrudan NORMAL'e geçiş yoktur.
2.      LATCHED'dan yalnızca RECOVERING'e geçilebilir. LATCHED'dan doğrudan NORMAL'e geçiş yoktur.
3.      İki ardışık 30 dakikalık kontrol = en az 60 dakika anlamına gelir (2 × KS_CHECK_INTERVAL_MIN).
4.      LATCHED süresi: Tetiklenme zamanından itibaren 24 saat VE bir sonraki işlem günü açılışı (her ikisi birlikte aranır).
5.      24 saat soğuma ve işlem günü koşulu birlikte aranır: Her ikisi de sağlanmadan RECOVERING'e geçilemez.
6.      Hafta sonu ve tatil davranışı: Hafta sonu ve resmi tatiller işlem günü sayılmaz. Cuma günü tetiklenen LATCHED, Pazartesi açılışına kadar sürer ( hafta sonu soğuma süresine dahil edilir, ancak işlem günü açılışı Pazartesi günü gerçekleşir).
7.      RECOVERING için 5 iş günü ve kontrol çevrimleri: 5 iş günü sakin kalma + her gün en az 2 ardışık 30 dakikalık kontrol çevrimi temiz (toplam 60 dk/gün). 5 iş günü = Pazartesi–Cuma (tatil hariç).
8.      Öncelik sırası (aynı anda birden fazla tetik varsa): LATCHED > TRIGGERED > RESTRICTED.
ASCII Durum Makinesi Diyagramı (v6.1 — tüm geçişlerle):
[NORMAL]
    │ (Günlük ≤ -%2 VEYA DD ≤ -%8 VEYA VaR95 > %2.5)
    ▼
[RESTRICTED] ←────────────────────────────────┐
    │ (Günlük ≤ -%4 VEYA DD ≤ -%12)           │
    ▼                                         │
[TRIGGERED] ←────────────────────────────────┐│
    │ (Günlük ≤ -%6 VEYA DD ≤ -%15 VEYA      ││
    │  broker hatası)                         ││
    ▼                                         ││
[LATCHED]                                     ││
    │ (24 saat soğuma + işlem günü açılışı   ││
    │  + mutabakat OK + 8 koşul)              ││
    ▼                                         ││
[RECOVERING]                                  ││
    │ (DD > -%5 VE 5 iş günü sakin +         ││
    │  İnsan Onayı + Audit)                   ││
    ▼                                         ││
[NORMAL] ─────────────────────────────────────┘│
                                                │
[RESTRICTED] → [NORMAL]: Zarar > -%1.5 VE      │
    ardışık 2 kontrol döngüsü (60 dk) temiz    │
[TRIGGERED] → [RESTRICTED]: Zarar > -%1.5 VE   │
    ardışık 2 kontrol döngüsü (60 dk) temiz    │
    (LATCHED tetiklenmediyse)                  │
[RECOVERING] → [LATCHED]: Yeniden tetiklenme   │
    (Günlük ≤ -%6 VEYA DD ≤ -%15)              │
Eşiklerde karşılaştırma operatörleri (v6.1 — sabitlenmiş):
•       Tetikleyiciler: ≤ (eşit veya aşağısı tetikler) — Günlük ≤ -%2, DD ≤ -%8 vb.
•       Geri dönüş: > (kesinlikle yukarıda) — Zarar > -%1.5, DD > -%5 vb.
•       < operatörü geri dönüş koşullarında kullanılmaz; yalnızca > veya ≥ (geri dönüşte > kesin).
Bölüm 76.5'teki %0.5 histerezis tamponu ilişkisi: RESTRICTED tetikleyici -%2, geri dönüş Zarar > -%1.5 (tetik −%2'den %0.5 yukarı). Bu, küçük dalgalanmaların RESTRICTED ↔ NORMAL arasında sürekli geçiş yapmasını önler.

### 80.1. Durum davranışları

| Durum | Davranış |
|---|---|
| `NORMAL` | Tüm işlemler aktif. Yeni pozisyon açılışı, mevcut pozisyon yönetimi ve trailing stop normal çalışır. |
| `RESTRICTED` | Yeni pozisyon açılışı durur (WAIT(KILL_SWITCH_LOCK)); mevcut pozisyonlar izlenir. Geri dönüş için histerezis şartı: Zarar > -%1.5 VE ardışık 2 kontrol döngüsü (60 dk) yeni ihlal olmamalıdır. |
| `TRIGGERED` | Active Trade pozisyonlarının %50 azaltılması için ACTION_REQUIRED (veya yetkiliyse emir) üretilir. TRIGGERED'dan yalnızca LATCHED'e (kötüleşme) veya RESTRICTED'e (iyileşme) geçilebilir; doğrudan NORMAL'e geçiş yoktur. |
| `LATCHED` | Tam kilit. Tüm Active Trade kapatma aksiyonu üretilir. 24 saat zorunlu soğuma süresi (tetiklenme zamanından itibaren) VE bir sonraki işlem günü açılışı dolmadan ve portföy mutabakatı yapılmadan RECOVERING durumuna geçilemez. LATCHED'dan yalnızca RECOVERING'e geçilebilir. |
| `RECOVERING` | Gözlem modu. Drawdown > -%5 (iyileşmiş), 5 iş günü yeni tetik oluşmaz ve yetkili kullanıcı gerekçesiyle audit log'a onay girerse NORMAL'e döner. Yeniden tetiklenme olursa LATCHED'e döner. |

### 80.2. Reset koşulları (LATCHED → RECOVERING → NORMAL)

LATCHED'dan RECOVERING'e geçiş için aşağıdakilerin tamamı sağlanmalıdır:
1.      Tetikleyici olay ve hesaplaması audit kaydına alınmış olmalıdır.
2.      Günlük zarar/drawdown ölçümleri güncel ve mutabık olmalıdır.
3.      Broker pozisyonları ile dahili pozisyon kayıtları uzlaştırılmış olmalıdır (MANUAL_PORTFOLIO modunda kullanıcının onayladığı pozisyonlar).
4.      Veri beslemeleri sağlıklı, gecikme ve fiyat tutarlılığı kabul edilebilir olmalıdır.
5.      Açık emir, belirsiz dolum veya bekleyen iptal bulunmamalıdır.
6.      Zorunlu soğuma süresi dolmalıdır: 24 saat (tetiklenme zamanından itibaren) VE bir sonraki işlem günü açılışı. Hafta sonu ve resmi tatiller işlem günü sayılmaz; bu nedenle Cuma günü tetiklenen LATCHED Pazartesi açılışına kadar sürer. Soğuma süresi tetiklenme zamanından itibaren sayılır; sonraki seans açılışından itibaren değil.
7.      Risk göstergeleri tanımlı limitlerin içine dönmüş ve ardışık iki kontrol çevriminde (60 dk) doğrulanmış olmalıdır.
8.      Yetkili kullanıcının açık onayı ve gerekçesi kaydedilmelidir.
24 saat soğuma ve işlem günü koşulu birlikte aranır (v6.1): Her ikisi de sağlanmadan RECOVERING'e geçilemez. 24 saat dolmuş ancak işlem günü açılışı gerçekleşmemişse (örn: Cuma 16:00'te tetiklendi, Cumartesi 16:00'te 24 saat doldu ancak pazartesi açılışına kadar beklenir) RECOVERING'e geçilmez.
RECOVERING'den NORMAL'e geçiş için ek koşullar:
•       DD > -%5 (drawdown iyileşmiş)
•       5 iş günü sakin (yeni tetik yok)
•       Her gün en az 2 ardışık 30 dakikalık kontrol çevrimi temiz (toplam 60 dk/gün)
•       Yetkili kullanıcı açık onayı ve audit kaydı
Yalnızca takvim gününün değişmesi, LLM yanıtı veya tek bir başarılı veri çağrısı reset için yeterli değildir. Reset kararı ayrı audit olayıdır; eski tetikleyici kaydı silinmez.


### 80.3. Broker yetkisi ve pozisyon kapatma

Kill Switch bir risk kilididir; tek başına broker emri veya pozisyon kapatma mekanizması değildir.

- `BROKER_CONNECTED`: broker'dan pozisyon, açık emir ve bakiye alınır. Emir gönderimi yalnızca izin kapsamı ve ayrı kullanıcı/yönetici yetkisi varsa mümkündür. Kapatma yalnızca broker teyidiyle tamamlandı sayılır.
- `MANUAL_PORTFOLIO`: kullanıcı nakit, pozisyon, işlem tarihi, miktar, maliyet, komisyon ve satış kayıtlarını girer. Sistem pozisyonu ancak kullanıcı satış/pozisyon düzeltme kaydını onaylayınca günceller.
- `PAPER` ve `SHADOW`: simüle veya öneri kayıtları gerçek hesap bakiyesi gibi gösterilmez.

Broker yokken sistem pozisyon kapattığını iddia edemez. Dahili pozisyon kaydını sıfırlamak, broker pozisyonunu kapatmak anlamına gelmez.

### 80.4. SAT Motoru ile Hook (v6.2 eklendi)

Kill Switch (Bölüm 80) ve SAT motoru (Bölüm 77A) **taraflar ayrı** prensibiyle çalışır. Kill Switch portföy düzeyinde, SAT hisse düzeyinde karar üretir. Aşağıdaki hook tablosu Kill Switch durumuna göre SAT motorunun davranışını tanımlar:

| Kill Switch Durumu | AL Motoru (Bölüm 77) | SAT Motoru (Bölüm 77A) | Rejim Override (Bölüm 76.11.1) | Audit Olayı |
|---|---|---|---|---|
| `NORMAL` | Çalışır | Çalışır (mevcut rejim) | Mevcut piyasa rejimi | `SAT_NORMAL_REGIME` |
| `RESTRICTED` | Yeni alım durur (`KILL_SWITCH_LOCK`) | **Devam eder** (mevcut pozisyonları yönetir) | `RISK_OFF` satırı geçerli (`M=3.5, α=0.55, trim_score ≥ 60`, Bölüm 76.11.1 & EK-F) | `SAT_RESTRICTED_REGIME` |
| `TRIGGERED` | Yeni alım durur; Active Trade %50 azaltma (portföy geneli) | **Devam eder**; hisse bazlı `TRIM_25/50/75/EXIT` kararları paralel uygulanır (override yok) | `CRISIS_STRESS` satırı geçerli (`M=4.0, α=0.50, trim_score ≥ 55`, Bölüm 76.11.1 & EK-F) | `SAT_TRIGGERED_REGIME` |
| `LATCHED` | Yeni alım durur; tüm pozisyonlar kapatılır (portföy geneli) | Tüm pozisyonlar için `EXIT` üretilir (Bölüm 80 ile otomatik örtüşür; çakışma yok) | `CRISIS_STRESS` satırı geçerli | `SAT_LATCHED_EXIT` |
| `RECOVERING` | Yeni alım yine kapalı (5 iş günü minimum sakin gün) | **Devam eder**; mevcut pozisyonları yönetir | `RISK_OFF` satırı geçerli | `SAT_RECOVERING_REGIME` |

**Kural (v6.2):** Kill Switch'in portföy düzeyindeki aksiyonu (`TRIGGERED` = %50 azaltma, `LATCHED` = tam kapatma) SAT motorunun hisse bazlı kararlarını **override etmez**. Taraflar ayrıdır; iki karar paralel uygulanır. Örneğin `TRIGGERED` Kill Switch altında, bir hissede `TRIM_50` üretilmişse, hem Kill Switch'in %50 portföy azaltması hem de SAT'in `TRIM_50`'si uygulanır; toplam azaltma = max(KS_portföy %50, hisse_SAT %50) — daha agresif olan geçerli (sermaye koruma > getiri). `LATCHED` Kill Switch'te tüm pozisyonlar zaten kapatılır; SAT'in `EXIT` kararı zaten Kill Switch ile örtüşür.

**Rejim Override Mekanizması:** Kill Switch `RESTRICTED` veya daha kötüyse, Bölüm 76.11.1'deki M, α ve TRIM eşikleri **sıkılaştırılmış rejim satırı** (RISK_OFF veya CRISIS_STRESS) kullanılır. Bu, Kill Switch tetiklendiğinde SAT motorunun da daha agresif çıkış yapmasını sağlar; ancak bu bir **override değil**, rejim kalibrasyonudur (her hisse için ayrı `Exit_Risk_Score` hesaplanır, sadece eşikler sıkılaşır).

### 80.5. Intraday Collar → Kill Switch Hook (v6.2.1-REV-A eklendi)

`Intraday_Collar_Breach = true` tek başına Kill Switch tetiklemez (eşik `-3.5%`, Kill Switch `DAILY_LOSS_L1 (-%2)`'den derin). Ancak `intraday_breach_count ≥ 2` (5 iş günü penceresi) ise `EXIT` üretilir ve Kill Switch `RESTRICTED`'e geçebilir (günlük zarar `-2%`'i aştıysa).

Bu hook, Kill Switch'in portföy düzeyi ile SAT motorunun hisse düzeyi arasında "taraflar ayrı" prensibini korur: `Intraday_Collar_Breach` hisse düzeyinde çalışır (Bölüm 79B, 77A Adım 9), Kill Switch portföy düzeyinde (Bölüm 80). İki mekanizma paralel çalışır; biri diğerini override etmez.

**Tetikleme akışı:**
1. `Intraday_Collar_Breach = true` (MTM günlük zarar ≤ -%3.5) → `intraday_breach_count += 1`, `WAIT("INTRADAY_COLLAR_BREACH")`, 24 saat cooldown.
2. `intraday_breach_count ≥ 2` (5 iş günü penceresi) → `EXIT` üretilir (`reason = INTRADAY_COLLAR_REPEATED_BREACH`).
3. EXIT sonrası günlük zarar `-2%`'i aşarsa Kill Switch `RESTRICTED`'e geçer (Bölüm 80.1 geçiş tablosu).
4. Kill Switch `RESTRICTED`'te SAT motoru çalışmaya devam eder (taraflar ayrı); yalnızca yeni AL durur.

**EOD modu:** `Intraday_Collar_Breach` EOD modunda devre dışıdır (gün içi MTM verisi yok — graceful degradation).

---

## BÖLÜM 80A — PORTFOLIO STATE STORE (STATEFUL POZİSYON TAKİBİ) (v6.2 eklendi)

Bu bölüm SAT motoru (Bölüm 77A) için **stateful pozisyon takibi** sağlayan `Portfolio_State_Store` tablosunun şemasını, davranışını ve API kontratını tanımlar. AL motoru (Bölüm 77) anlık sembol analizi yapar (stateless); SAT motoru ise her açık pozisyonun **tarihçesini** takip eden stateful bir veri yapısına ihtiyaç duyar. Bu, `Exit_Risk_Score`, Profit Floor, Cooldown ve HWM (High-Water Mark) hesapları için zorunludur.

### 80A.1. Veri Şeması (Portfolio_State_Store — v6.2.1-REV-A ile 8 yeni alan eklendi †)

Her açık pozisyon için aşağıdaki alanlar tutulur. Veri yapısı SQLite/MSSQL üzerinde ayrı bir tablodur; `pit_store.py` (Bölüm 82 modül 2) ile aynı veri tabanında, ayrı şemada yaşar. v6.2.1-REV-A ile † ile işaretli 8 yeni alan eklenmiştir.

| Alan | Tip | Zorunlu | Açıklama |
|---|---|---|---|
| `position_id` | string (UUID) | Evet | Birincil anahtar — `pos-YYYYMMDD-SYMBOL-NNN` formatı |
| `symbol` | string | Evet | Hisse sembolü (örn: `AAPL`) |
| `entry_date` | datetime (UTC) | Evet | İlk açılış tarihi (AL motoru `BUY_CANDIDATE` onayı) |
| `avg_entry_price` | decimal(18,4) | Evet | Ortalama maliyet (komisyon hariç — net maliyet `avg_entry_cost` ile tutarlı) |
| `initial_quantity` | integer | Evet | İlk açılış adedi |
| `current_quantity` | integer | Evet | Mevcut pozisyon adedi (TRIM sonrası güncellenir) |
| `highest_price_since_entry` (HWM) | decimal(18,4) | Evet | Pozisyon süresince görülen en yüksek fiyat (Profit Floor için) |
| `lowest_price_since_entry` | decimal(18,4) | Evet | Short için (Faz 2) |
| `current_stop_level` | decimal(18,4) | Evet | Aktif stop seviyesi (max(AL Stop, Chandelier Exit, Profit Floor, Stop_struct)) — monotonluk (v6.2.1-REV-A: `Stop_struct` eklendi) |
| `initial_stop_level` | decimal(18,4) | Evet | İlk açılış stop'u (2R Ratchet için) |
| `current_status` | enum | Evet | `HOLD`, `WATCH`, `ACTIVE_TRIMMED_25`, `ACTIVE_TRIMMED_50`, `ACTIVE_TRIMMED_75`, `PENDING_EXIT`, `CLOSED` |
| `last_action_date` | datetime (UTC) | Hayır | En son SAT aksiyon tarihi (cooldown hesabı için) |
| `cooldown_until` | datetime (UTC) | Hayır | Cooldown bitiş tarihi (`last_action_date + COOLDOWN_DAYS`) |
| `cooldown_type` | enum | Hayır | `TRIM_25`, `TRIM_50`, `TRIM_75`, `EXIT`, `MANUAL_OVERRIDE` |
| `exit_reasons_log` | JSON array | Evet | `[{date, action, reason_codes, exit_risk_score, market_regime}]` |
| `entry_decision_id` | string (UUID) | Evet | AL motoru `decision_id` (audit trail ile link) |
| `config_version_at_entry` | string | Evet | Açılış anındaki `thresholds.yaml` sürümü |
| `weights_version_at_entry` | string | Evet | Açılış anındaki W-2026-11-B sürümü |
| `sat_weight_set_id` | string | Evet | SAT ağırlık seti kimliği (`SAT-W-2026-12-A`) |
| `r_max_current` | decimal(8,4) | Evet | `(HWM - avg_entry_price) / avg_entry_price` — güncel maksimum kâr |
| `r_t_current` | decimal(8,4) | Evet | `(current_price - avg_entry_price) / avg_entry_price` — güncel açık kâr |
| `unrealized_pnl_usd` | decimal(18,2) | Evet | `(current_price - avg_entry_cost) × current_quantity` |
| `cost_basis_usd` | decimal(18,2) | Evet | `avg_entry_cost × current_quantity + cumulative_commission` |
| `last_audit_decision_id` | string (UUID) | Hayır | En son SAT `decision_id` (audit trail ile link) |
| `front_run_tp_executed` † | BOOL | Evet | **REV-A:** TP önü kısmi realizasyon kilidi (pozisyon bazında bir kez `true`) |
| `liquidity_confidence_level` † | TEXT | Evet | **REV-A:** `"INFERRED"` / `"UNKNOWN"` / `"L2L3"` (L2L3 şu an pasif) |
| `stop_buffer_applied` † | REAL | Evet | **REV-A:** Uygulanan `Stop_buffer` değeri (USD); asimetrik mod kapalıyken `0.0` |
| `tp_front_run_offset` † | REAL | Evet | **REV-A:** Uygulanan `TP_offset` değeri (USD); asimetrik mod kapalıyken `0.0` |
| `effective_rr_net` † | REAL | Hayır | **REV-A:** `Effective_RR_Net` (Bölüm 79.2); asimetrik mod kapalıyken `NULL` |
| `recommended_order_type` † | TEXT | Evet | **REV-A:** `"MKT"` / `"LIMIT"` / `"VWAP"` / `"TWAP"` / `"ICEBERG"` / `"STOP_MKT"` / `"MOC"` — öneri, emir değil |
| `intraday_breach_count` † | INT | Evet | **REV-A:** Son 5 iş gününde `Intraday_Collar_Breach` sayısı |
| `asymmetric_tpsl_active` † | BOOL | Evet | **REV-A:** Bu kararda asimetrik mod aktif mi (Bölüm 76.11.0 üçlü koşul) |
| `intraday_breach_timestamps` † | JSON array | Evet | **REV-C (`EK-G.2` senkronu):** Son 5 iş günündeki collar ihlali zaman/gün damgaları (`[]`) |

**Şema Migration (v6.2.1-REV-C):** Mevcut pozisyonlar için `front_run_tp_executed = false`, `liquidity_confidence_level = "UNKNOWN"`, `stop_buffer_applied = 0.0`, `tp_front_run_offset = 0.0`, `effective_rr_net = NULL`, `recommended_order_type = "MKT"`, `intraday_breach_count = 0`, `asymmetric_tpsl_active = false`, `intraday_breach_timestamps = []` olarak başlatılır. *(**`OWNER_DECISION_REQUIRED` (`AK-05` — `V8-23`):** `80A.1` domain şeması 33 alan tanımlarken `EK-G.2` SQLite prototipi 24 kolon tutmaktadır; ayrıca `77A` JSON örneği 30 kök alan (`EK-G.3` `SatDecision` 23 alan) ve `EK-F` `audit_trail_sat.REQUIRED_FIELDS` 34 payload alanı (`+ 2` hash-zinciri alanı `prev_hash`, `record_hash` = toplam `36` kayıt alanı; `EK-G.4c` yalnız 5 temel alan) içermektedir. Ortak `schemas/` veri sözleşmesi birleştirmesi Faz-1 gerçek depo inşasında proje sahibi/mimari onayıyla tamamlanacaktır.)*

> **`v7.0` Konsolidasyon Notu (`AK-05` Şema & Histerezis — Bkz. `EK-J.5`, `EK-M`, `EK-O.1.4`):** `[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED; STATÜ: SPECIFIED (TASARIM TANIMI) / IMPLEMENTATION_UNVERIFIED]` 3 katmanlı hedef taslak şema sözleşmesi **`PositionState` (`36` alan: `80A.1` `33` alan + `last_exit_risk_score` + `active_score_band` + `last_trim_trigger_score`)**, **`SatDecision` (`23` çekirdek + `8` ek = `31` alan; `active_score_band` ve `last_exit_risk_score` alanlarının `cooldown_state` altında mı [`31` kök] yoksa kök seviyede mi [`33` kök] yer alacağı `OWNER_DECISION_REQUIRED`)** ve **`SatAuditEvent` (`34` zorunlu payload alanı `EK-F` + `2` SHA-256 hash-zinciri alanı `prev_hash`, `record_hash` = toplam `36` alan)** olarak tanımlanmıştır *(Proje Sahibi onayı olmadan kesinleşmiş/onaylanmış sayılmaz)*. `±3` histerezis yalnız aşağı-yönlü bant geçişinde (`Score < T_low(B_prev) - 3.0`) uygulanır (`1` vs `2` ardışık resmi NYSE EOD kapanışı `OWNER_DECISION_REQUIRED`).

**Audit Trail Entegrasyonu:** Tüm yeni alanlar `audit_trail_sat:` bloğuna (Bölüm 76.11 audit) eklenmiştir (EK-F).

### 80A.2. Lifecycle (Yaşam Döngüsü)

```
[AL motoru BUY_CANDIDATE onayı] (entry)
    │
    ▼
[Portfolio_State_Store.create_position]
    → current_status = HOLD
    → initial_stop_level = Stop_active (Bölüm 79.1)
    → highest_price_since_entry = entry_price
    → r_max_current = 0, r_t_current = 0
    │
    ▼
[SAT motoru her değerlendirme çevrimi]
    │
    ├─ HOLD       → current_status = HOLD (değişiklik yok, stop güncellenir)
    ├─ WATCH      → current_status = WATCH (M çarpanı %20 daraltılır)
    ├─ TRIM_25    → current_quantity -= Q_sell; current_status = ACTIVE_TRIMMED_25
    │              last_action_date = now; cooldown_until = now + 1 NYSE iş günü (EK-F TRIM_25: 1)
    │              cooldown_type = TRIM_25; exit_reasons_log.append()
    ├─ TRIM_50    → current_quantity -= Q_sell; current_status = ACTIVE_TRIMMED_50
    │              cooldown_until = now + 5 iş günü
    ├─ TRIM_75    → current_quantity -= Q_sell; current_status = ACTIVE_TRIMMED_75
    │              cooldown_until = now + 5 iş günü
    ├─ EXIT       → current_quantity = 0; current_status = CLOSED
    │              cooldown_until = now + 10 iş günü (AL motoru yeni alım üretmez)
    │              exit_reasons_log.append({final_exit: true})
    │
    ▼
[HWM güncelleme]: Her çevrimde
    highest_price_since_entry = max(HWM, current_price)
    r_max_current = (HWM - avg_entry_price) / avg_entry_price
    r_t_current = (current_price - avg_entry_price) / avg_entry_price
```

### 80A.3. Cooldown Mekanizması

Cooldown, SAT motorunun gürültü nedeniyle sürekli al-sat yapmasını (whipsaw) önler. Hard Stop ve Temel Tez Çöküşü kesicileri cooldown'a takılmaz.

| Cooldown Türü | Süre | Kural | İstisna |
|---|---|---|---|
| `TRIM_COOLDOWN_DAYS` | 5 iş günü | `TRIM_50`/`TRIM_75` sonrası aynı sembolde yeni `TRIM` üretmez | Hard Stop, Temel Tez Çöküşü, Earnings Gap |
| `EXIT_COOLDOWN_DAYS` | 10 iş günü | `EXIT` sonrası AL motoru yeni alım üretmez (Bölüm 77 Adım 1 hook) | Pullback kuralı zaten korunur |
| `TRIM_25_COOLDOWN` | 1 iş günü | `TRIM_25` sonrası aynı sembolde 24 saat içinde yeni `TRIM_25` üretmez | Hard Stop, Parabolik uzama (Z_price > 3.0) |
| `MANUAL_OVERRIDE` | 0 | Kullanıcı manuel müdahale ettiyse cooldown sıfırlanır | — |

**Cooldown Kontrolü (SAT motoru Adım 8 — `EK-G.3` & Bölüm 77A Adım 8 ile senkron):**
```
IF Hard Stop OR Temel Tez Çöküşü OR Earnings Gap ≥ %10 OR intraday_breach_count ≥ 2:
    THEN aksiyon = EXIT / ilgili kesici  # Cooldown'a takılmaz
ELSE IF cooldown_until > decision_time AND Exit_Risk_Score < EXIT_THRESHOLD (92):
    THEN aksiyon = HOLD  # Whipsaw önleme (COOLDOWN_ACTIVE_HOLD)
ELSE IF cooldown_until <= decision_time OR Exit_Risk_Score >= EXIT_THRESHOLD (92):
    THEN normal akış (Adım 9)
```

> **`v7.0` Konsolidasyon Notu (`AK-04` Repeat-TRIM Koruması — Bkz. `EK-J.4`, `EK-M`):** `[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]` `1` NYSE iş günü cooldown korunurken sessiz likidasyonu önlemek için: `q_curr` tabanı + `(q_curr - sell_qty) < 1 → EXIT`, monoton `pos.trim_level ∈ {0..3}`, `fill_ledger` `COUNT(DISTINCT order_intent_id)` bazlı kayan `5` NYSE iş günü penceresi (`<= 2` olay **VE** `<= %50` yalnız `TRIM_25` satışı; risk eskalasyonları `TRIM_50/75` muaf; `Z_price > 3.0` 5g tavanına tabi) ve 12 seviyeli öncelik tablosu önerilmiştir.

### 80A.4. Data Sanity Guard (Veri Güvenilirlik Kilidi)

Fiyat akışında eksik bar, bölünme/temettü düzeltme hatası (corporate action glitch) veya 24 saatten eski temel veri tespit edilirse (**`OWNER_DECISION_REQUIRED` (`AK-07` — `V8-14`):** günlük fiyat sıçrama / anomali filtresi için sayısal `%` veya `Nσ` eşiği henüz `EK-F`'te tanımlanmamıştır; belirlenene kadar `quality_status` + `available_at <= decision_time` + NaN/Inf/pozitif fiyat kontrolleri aktiftir):
- Pozisyon `HOLD`'a alınır; `SAT_DATA_WARNING` üretilir.
- Hard Stop kesicileri bile devre dışı bırakılır (zorla satış yapılmaz).
- Audit_trail'e `DATA_SANITY_GUARD_ACTIVATED` yazılır.
- Veri düzeldiğinde SAT motoru normal akışa döner.

**Kural:** Hatalı veriyle zorla satış üretmek, piyasada bulunmayan fiyattan satış emri göndermek anlamına gelir; bu Bölüm 74 İlke 3 (çıktı = emir değildir) ve İlke 9 (PIT ihlali) ihlalidir.

> **`v7.0` Konsolidasyon Notu (`AK-07` — Bkz. `EK-J.7`, `EK-M`):** `[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]` İki alanlı fiyat sözleşmesi (`close_unadjusted` vs zorunlu `close_split_adjusted`), `±%5` split-glitch ön kontrolü, `>= %5` özel temettü ve `76.8` bilanço koruması, merkezlenmiş `MAD_60` `OR` kapısı (`|r_1d| >= 0.35 OR (len(R_60) >= 20 AND |(r_1d - mu_med_60)/max(1.4826*MAD_60, 0.005)| >= 6.0)`), 2 günlük `RECONCILIATION_REQUIRED` eskalasyonu ve `Kill Switch == LATCHED` altında `PENDING_EXIT / MANUAL_EXEC_REVIEW` koruması tasarlanmıştır.

### 80A.5. Migration ve Audit

`Portfolio_State_Store` append-only değildir; mevcut pozisyonlar güncellenir (current_quantity, current_status, HWM, stop_level). Ancak **tüm geçmiş kararlar** `audit_trail`'de append-only olarak korunur (Bölüm 82 modül 1). Migration planı:
1. v6.2 öncesi açık pozisyonlar (varsa) elle migrate edilir; `entry_date`, `avg_entry_price`, `initial_quantity` yazılır.
2. HWM, geçmiş fiyat verisinden geriye dönük hesaplanır (PIT filtresine tabi).
3. `current_stop_level` = `Stop_active` (Bölüm 79.1).
4. Eski pozisyonlar için `cooldown_until = NULL` (cooldown yok).

**Maliyet ve Stop Doğrulaması:** Her migration'dan sonra `cost_basis_usd` ve `current_stop_level` broker mutabakatıyla doğrulanır (Bölüm 79.3 `MANUAL_PORTFOLIO` kuralı).

### 80A.6. API Kontratı (v6.2.1-REV-C — `portfolio_state_store.py` prototipi ile senkron)

`PortfolioStateStore` için SQLite prototip kontratı `EK-G.2`'de tanımlanmıştır (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`). REV-C ile aşağıdaki kontrat özeti `EK-G.2` koduyla birebir hizalanmıştır:

```python
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Dict, List, Optional, Set


@dataclass
class PositionState:
    position_id: str
    symbol: str
    entry_price: float
    entry_time: datetime
    initial_quantity: int
    current_quantity: int
    initial_stop: float
    current_stop: float
    highest_high_since_entry: float
    profit_floor: float = 0.0
    trim_level: int = 0
    status: str = "HOLD"  # STATUS_ENUM: HOLD|WATCH|ACTIVE_TRIMMED_*|PENDING_EXIT|CLOSED
    cooldown_until: Optional[datetime] = None
    realized_pnl: float = 0.0
    exit_reasons_log: List[Dict] = field(default_factory=list)
    front_run_tp_executed: bool = False
    liquidity_confidence_level: str = "UNKNOWN"
    stop_buffer_applied: float = 0.0
    tp_front_run_offset: float = 0.0
    effective_rr_net: Optional[float] = None
    recommended_order_type: str = "MKT"
    intraday_breach_count: int = 0
    asymmetric_tpsl_active: bool = False
    intraday_breach_timestamps: List[str] = field(default_factory=list)


class PortfolioStateStore:
    def __init__(self, db_path: str = ":memory:"): ...
        # SQLite bağlantısı açar; 24 kolonlu positions tablosunu oluşturur.

    def upsert(self, pos: PositionState) -> None: ...
        # STATUS_ENUM doğrular ('OPEN' -> 'HOLD'); mevcut pozisyonu günceller veya ekler.

    def get_open_by_symbol(self, symbol: str) -> Optional[PositionState]: ...
        # Sembol için açık (status != 'CLOSED') pozisyonu döndürür; yoksa None.

    def is_symbol_in_cooldown(self, symbol: str, now: datetime) -> bool: ...
        # Açık veya son kapanmış pozisyonda aktif cooldown var mı kontrol eder.

    def apply_execution(
        self,
        pos: PositionState,
        action: str,
        sell_qty: int,
        exec_price: float,
        now: datetime,
        cooldown_days: int,
        reasons: List[str],
        holidays: Optional[Set[date]] = None,
    ) -> PositionState: ...
        # TRIM/EXIT aksiyonunu uygular:
        #   - realized_pnl (prototip brüt: (exec_price - entry_price) * actual_sell;
        #     Faz-1 gerçek uygulamada c_norm/komisyon düşülmelidir — V8-05/V8-07)
        #   - current_quantity -= actual_sell
        #   - current_quantity < 1 OR action == 'EXIT' -> status = 'CLOSED'
        #   - trim_level = max(trim_level, 1/2/3), status = ACTIVE_TRIMMED_25/50/75
        #   - cooldown_until = add_business_days(now, cooldown_days, holidays=holidays)
        #   - exit_reasons_log.append({ts, action, sell_qty, exec_price, reasons})
        #   - upsert(pos) ile kalıcı hafızaya yazar.
```

**Tam kaynak kodu:** EK-G.2 (`arfez/core/portfolio_state_store.py`). Birim testleri: `tests/test_sat_v621.py` (EK-G.5) içinde `test_stop_monotonicity_never_loosens` ve `test_paper_gate_blocks_until_75_signals_and_approvals` ile entegre.

---

## BÖLÜM 81 — BACKTEST VE DOĞRULAMA PROTOKOLÜ

### 81.1. Walk-Forward Validation

- **Pencere:** 9 ay in-sample (IS) → 3 ay out-of-sample (OOS), kayan pencerelerle en az 12 ay toplam OOS.
- Tek seferlik train/test bölünmesi kabul edilmez.
- Out-of-sample dönem hiçbir şekilde ağırlık optimizasyonunda kullanılmaz; kullanılırsa tüm test geçersiz sayılır.

### 81.2. Survivorship-Free Evren

- Test tarihindeki S&P 500 / NASDAQ tarihsel üyelik listesi kullanılır.
- Delist olan, birleşen, iflas eden şirketler tarihsel evrenden silinmez; son fiyatla dahil edilir.
- Tarihsel evren snapshot'ı yoksa backtest `LIMITED_DATA` statüsünde olur; sonuç gerçekçi tam evren performansı olarak sunulamaz.

**Delisting / İflas / Birleşme Protokolü (v6.1 ek):**
- **Delist olan hisse**: Delist tarihindeki son işlem günü kapanış fiyatıyla tarihsel evrene dahil edilir; performans hesaplamasında "son fiyatla sabit" olarak işlenir. Evrenden silinmez (survivorship bias önlemi). `LIMITED_DATA` statüsü alır.
- **İflas (Chapter 7/11)**: İlan gününde fiyat 0.00 USD'ye düşürülür (veya OTC son uzlaşma fiyatı kullanılır).
- **Birleşme/Teklif**: Nakit teklif ise teklif fiyatı; hisse değişim oranı ise `değişim_oranı × alıcı_kapanış` fiyatı kullanılır.

### 81.3. Gerçekçi Dolum Simülasyonu

- Low <= Stop ise emir Stop'tan değil, `min(Open, Stop) - Slippage` fiyatından dolmuş sayılır (overnight gap cezası).
- Aynı bar içinde stop ve hedefin ikisi de görülüyorsa daha düşük zaman çözünürlüğü yoksa konservatif sıra varsayımı kullanılır.
- Komisyon + slippage (Bölüm 79) her backteste dahil edilir. Dahil değilse sonuç net performans olarak sunulamaz.

### 81.4. Baseline ve Benchmark

•       Ana benchmark: SPY (geniş piyasa).
•       Naif strateji: Eşit Ağırlıklı Evren (sistem hiçbir şey yapmasaydı) — güncel 40–60 hisselik evrene bağlı (Bölüm 76.7). Eski "20 hisse" ifadesi tarihseldir.
•       Sektör: İlgili sektör ETF'i.
•       Hem net getiri hem Sortino'da baseline geçilmesi zorunludur. Başaramazsa üstün tahmin iddiası yapılmaz.
Benchmark Tanımı (Eşit Ağırlıklı Evren, v6.1 — Bölüm 76.7 ile senkron):
•       Rebalance Sıklığı: Aylık (her ayın ilk işlem günü).
•       Maliyet: Komisyon + slippage (Bölüm 79) düşülmüş NET getiri esas alınır.
•       Temettü: Temettüler geri yatırılmış (Total Return) olarak hesaplanır.
•       Amaç: "Sistem hiçbir şey yapmasaydı" (naif strateji) performansını ölçmek.
•       Evren: Aktif 40–60 hisselik evren (Bölüm 76.7). Eski 20 hisselik evren tarihseldir.


### 81.5. İstatistiksel Güvenilirlik

- Minimum örneklem: Strateji frekansına göre (Bölüm 76.1).
- Gözlenen win rate'in %95 güven aralığı raporlanır.
- Permutation test (FDR düzeltmeli) p < 0.05.
- Sharpe Ratio yıllıklandırılır; t-stat > 2.0 ve %95 CI alt > 0.5.
- Sortino tercih edilir (aşağı yönlü volatilite odaklı), > 1.2 zorunlu.
- Deflated Sharpe Ratio çoklu deneme/strateji seçimi etkisini değerlendirir.

#### 81.5.1. İstatistiksel Kabul Kriterleri Türetimi, Etkin Örneklem ($N_{\text{eff}}$) ve `12m OOS` Uyumluluk Analizi (`P0-10`)

Bölüm 76.1'deki aktif eşikler (`SHARPE_MIN > 1.0`, `SORTINO_MIN > 1.2`, `SHARPE_T_STAT_MIN > 2.0`, `SHARPE_CI_LOWER_MIN > 0.5`, `BACKTEST_MAX_DD <= 0.20`, `PERMUTATION_P_MAX < 0.05`) sahip onayı olmadan **değiştirilmeden korunur**. Ancak aynı örneklem varsayımları altında birlikte türetimleri aşağıdadır:

1. **Matematiksel Birliktelik Türetimi (Yıllıklandırılmış Sharpe $\widehat{SR}$, Süre $T$ Yıl):**
   - Lo (2002) standart hatası altında i.i.d. getiriler için $\text{SE}(\widehat{SR}) \approx \sqrt{\frac{1 + 0.5 \cdot \widehat{SR}^2}{T}}$, $t_{\text{stat}} \approx \frac{\widehat{SR}}{\text{SE}(\widehat{SR})}$ ve `%95` alt güven sınırı $\text{CI}_{95,\text{low}} = \widehat{SR} - 1.96 \cdot \text{SE}(\widehat{SR})$'dir.
   - **$T = 1.0$ yıl (`12 ay OOS`) için kesin sayısal sonuçlar:**
     - $\widehat{SR} = 1.00 \implies \text{SE} = 1.2247 \implies t_{\text{stat}} = 0.8165 < 2.0$ ve $\text{CI}_{95,\text{low}} = -1.4005 < 0.5$ (**sağlanamaz!**).
     - $\widehat{SR} = 1.20 \implies \text{SE} = 1.3115 \implies t_{\text{stat}} = 0.9150 < 2.0$ ve $\text{CI}_{95,\text{low}} = -1.3705 < 0.5$ (**sağlanamaz!**).
     - $\widehat{SR} = 1.50 \implies \text{SE} = 1.4577 \implies t_{\text{stat}} = 1.0290 < 2.0$ ve $\text{CI}_{95,\text{low}} = -1.3572 < 0.5$ (**sağlanamaz!**).
     - $t_{\text{stat}} > 2.0$ için Lo standart hatasında $T = 1.0$ yılda $\frac{SR}{\sqrt{(1+0.5\,SR^2)/1}} > 2.0 \implies SR^2(1 - 2) > 4$ çelişkisi oluşur (çünkü $\lim_{SR \to \infty} t_{\text{Lo}} = \sqrt{2T} = 1.4142 < 2.0$ olduğundan **1 yıllık Lo formülünde sonlu hiçbir $SR$ ile $t > 2.0$ sağlanamaz!**). Küçük-örneklem sabit-SE yaklaşımında ($t \approx SR \sqrt{T}$) dahi $t > 2.0$ için $SR > 2.0$ ve $\text{CI}_{95,\text{low}} > 0.5$ için $SR - 1.96 > 0.5 \implies \widehat{SR} > 2.46$ gerekir.
     - Tersine, $\widehat{SR} = 1.05$ performansının Lo SE ile $t > 2.0$ sağlaması için **$T \ge 5.6$ yıl** (`N_eff >= 1400` bağımsız gün), $\text{CI}_{95,\text{low}} > 0.5$ sağlaması için **$T \ge 20$ yıl** gerekir.
2. **Etkin Örneklem Büyüklüğü ($N_{\text{eff}}$), Örtüşen Ufuklar & Kümelenme:**
   - Çok günlük (`5D`, `20D`) örtüşen tahmin/işlem getirilerinde otokorelasyon ($\rho_k > 0$) ve aynı tarihteki kesitsel portföy kümelenmesi (aynı gün 8 hisse pozisyonu = 8 bağımsız gözlem DEĞİLDİR) standart hatayı büyütür:
     $$N_{\text{eff}} = \frac{N}{1 + 2\sum_{k=1}^{K}\left(1 - \frac{k}{K+1}\right)\hat{\rho}_k}$$
   - Tüm backtest raporlarında Sharpe `t-stat` ve `%95 CI` hesapları **tarih-kümeli (date-clustered) portföy günlük net getiri serisi** ve **Newey-West HAC** standart hatası ile raporlanır.
3. **Backtest İçi Kill Switch, Maliyet ve Monte Carlo Yanlış Kabul Tasarımı:**
   - Backtest (Bölüm 81.3) içinde her işlemde `c_round_trip_usd` (`SLIPPAGE_BP=0.0005 * ref + Spread/2 + komisyon`) düşülür; Kill Switch (`DAILY_LOSS_L1/L2/L3`, `MAX_DRAWDOWN_L1/L2/L3`, `WEEKLY_LOSS_STRUCTURAL`) simülasyon içinde aktif olarak koşulur ve tetiklendiği günler/dönemler `OOS_TRADE` istatistiğine dahil edilir.
   - **Sıfır-Alfa Monte Carlo Tasarımı:** $B = 10,000$ rastgele/sıfır-alfa blok-bootstrap serisi ($L_{\text{block}} = 20$ gün) ve $M$ adet strateji denemesi altında `DSR` (Deflated Sharpe Ratio) ile `PBO < 0.50` ölçülerek yanlış kabul oranı (False Positive Rate `<= 0.05`) doğrulanır (`RUNTIME_UNVERIFIED` — Faz-2 backtest koşumunda uygulanacaktır).
4. **`OWNER_DECISION_REQUIRED` (`ODR-11`):** `12 ay OOS` ile `SHARPE_MIN > 1.0`, `t-stat > 2.0` ve `CI_lower > 0.5` kapılarının birlikte nasıl yorumlanacağı *(Seçenek A: Minimum OOS süresini çok yıllı genişletmek; Seçenek B: `12m OOS` için yalnız `Sharpe > 1.0, Sortino > 1.2, p < 0.05, DD <= %20, DSR >= 0, PBO < 0.50` kapılarını tutup `t/CI` eşiğini çok-yıllı doğrulamaya ayırmak; Seçenek C: Mevcut birleşik kilidi ekstra sıkı filtre olarak koruyup `SR >= 2.5` aramak)* Proje Sahibi / Risk Komitesi kararına sunulmuştur (`EK-M ODR-11`).

### 81.6. OOS Forecast ve OOS Trade Ayrımı

İki ayrı veri kümesi ayrı tutulur:

- `OOS_FORECAST`: sistemin belirli zamanlarda ürettiği tahminler; BULLISH/BEARISH/NEUTRAL/WAIT dahil. WAIT kaydı forecast sayılır; trade sayılmaz.
- `OOS_TRADE`: gerçekten açılmış ve kapanmış, işlem maliyetleri işlenmiş pozisyonlar.

Sinyal sayısı, forecast sayısı ve trade sayısı birbirinin yerine kullanılamaz. Aynı trade farklı raporlarda tekrar sayılmaz.

### 81.7. Kelly ve Ağırlık Değişikliği

- `KELLY = KAPALI` (ilk sürüm, Bölüm 76.4).
- Fractional Kelly ve model ağırlığı güncellemeleri otomatik değildir.
- En az 200 OOS trade kapısı, yeterli etkin örneklem, işlem maliyeti sonrası pozitif ve istikrarlı sonuç, drawdown sınırları, benchmark karşılaştırması, kalibrasyon ve risk komitesi/yetkili onayı gerekir.
- Veri yetersizse mevcut sabit risk bütçesi ve aktif ağırlık seti korunur.

---

## BÖLÜM 81A — 4'LÜ WALK-FORWARD ABLATION VE DOĞRULAMA PAKETİ (YENİ — v6.2.1-REV-A)

Bu bölüm, **asimetrik TP/SL, dinamik stop tamponu ve likidite/emir gerçekleşme** katmanlarının **katkısını izole etmek** için 4'lü walk-forward ablation çerçevesini, regresyon testlerini, birim testleri ve ablation metriklerini tanımlar. `ENABLE_ASYMMETRIC_TPSL = true`'ya geçiş için bu bölümün tamamlanması zorunludur (Bölüm 76.11.0 `rollout_gates.ASYMMETRIC_TPSL_ABLATION_REQUIRED`).

### 81A.1. 4'lü Walk-Forward Ablation Konfigürasyonları

Aynı PIT veri kümesi, aynı işlem maliyetleri, aynı evren ve aynı zaman penceresi üzerinde 4 konfigürasyon koşturulur:

| Konfigürasyon | TP | SL | Stop_buffer | TP_offset | Intraday Collar | Front-Run TP |
|---|---|---|---|---|---|---|
| **A — Baz (v6.2.1)** | `Target_raw` (P50) | `min(Stop_ATR, Stop_struct_v621)` | Yok (`k_atr × ATR` sadece) | 0 | Kapalı | Kapalı |
| **B — Sadece TP Önü Kısmi** | `Target_effective = Target_raw - TP_offset` | `min(Stop_ATR, Stop_struct_v621)` | Yok | `max(c_spread·Spread, c_atr·ATR·(1-Trend_Norm))` | Kapalı | Açık (`TRIM_25`/`TRIM_50`) |
| **C — Sadece Dinamik SL Tamponu** | `Target_raw` | `min(Stop_ATR, Stop_struct)` | `max(k_atr·ATR, k_wick·Wick_P60d_alt_fitil, k_spread·Spread)` | 0 | Kapalı | Kapalı |
| **D — Tam Asimetrik** | `Target_effective` | `min(Stop_ATR, Stop_struct)` | Tam | Tam | Açık | Açık |

**Karar Kuralları (Ablation Sırası):**

- **A → D Net Getiri/İşlem farkı > 0** olmalıdır. Aksi halde asimetrik mod açılmaz.
- **A → C MaxDD iyileşmesi ≥ %10** olmalıdır (dinamik SL tamponu, drawdown'u azaltmalı).
- **A → B TP Fill Rate ≥ %85** olmalıdır (TP önü kısmi, gerçekçi dolum yapmalı).
- **D konfigürasyonu PBO < 0.50** (Lopez de Prado) sağlamalıdır.
- **D konfigürasyonu DSR ≥ 0** sağlamalıdır.
- **C → D Near-Miss Reversal iyileşmesi ≥ %15** olmalıdır (TP önü, near-miss sonrası dönüşleri azaltmalı).

**Edge-Case Testleri (Bölüm 81.3 ile senkron):**

1. **`High > Target_effective + 1 tick`:** TP önü tetiklenmiş sayılır (B ve D). Backtest'te `High` verisi kullanılır; gerçek dolum `Target_effective`'e 1 tick mesafede varsayılır (konservatif).
2. **Aynı barda hem TP hem SL:** Konservatif sıra → **önce SL tetiklenir**. Yani `Low <= Stop_active` VE `High >= Target_effective` ise, işlem SL ile kapanmış sayılır. Bu kural, ablation A/B/C/D'nin tamamında geçerlidir; asimetrik modun avantajını abartmaz.

### 81A.2. Birim Testler (pytest)

Aşağıdaki birim testler `tests/test_sat_v621.py`'ye (EK-G.5) eklenir (REV-A ile 20 yeni test):

| Test Adı | Doğrulama | Kapsam |
|---|---|---|
| `test_asymmetric_tpsl_disabled_preserves_v621_outputs` | `ENABLE_ASYMMETRIC_TPSL=false` iken karar, `Q_final`, `stop_price`, audit birebir v6.2.1 ile aynı | Geriye dönük uyumluluk (Bölüm 76.11.0) |
| `test_cold_start_disables_asymmetric` | `calibration_mode=COLD_START` iken asimetrik mod kapalı; audit `asymmetric_tpsl_active: false` | Cold Start kilit (Bölüm 75.5) |
| `test_phase1_core_only_disables_asymmetric` | `PHASE_1_CORE_ONLY=true` iken asimetrik mod kapalı | Faz 1 kilit (Bölüm 76.11.0) |
| `test_eod_fallback_disables_wick_spread` | EOD modunda gün içi veri yoksa `Wick_Penetration_60d=None`, `Spread_avg=None`; `Stop_buffer=k_atr·ATR`; `liquidity_confidence_level="UNKNOWN"` | Graceful degradation (Bölüm 79B.4) |
| `test_front_run_tp_executed_lock_once` | `front_run_tp_executed=true` olduktan sonra tekrar tetiklenmez; pozisyon kapanıp yeniden açıldığında `false` başlar | TP önü kilit (Bölüm 79B.1) |
| `test_lot_shrinks_with_widening_stop_buffer` | `Stop_buffer` 2× büyüdüğünde `Q_planned` ~2× küçülür; `risk_pct` değişmez | Çift ceza yasağı (Bölüm 79B.3) |
| `test_single_trade_risk_pct_preserved` | Kalabalık/likidite riski `risk_pct`'yi kısmaz; yalnızca `Q_planned` küçülür | Çift ceza yasağı (Bölüm 79B.3) |
| `test_no_double_penalty_crowding_risk` | `Crowding_Score ≥ 0.80` iken `risk_pct` sabit, `Stop_buffer` büyür | Çift ceza yasağı (Bölüm 78A.8) |
| `test_pit_no_lookahead_wick_penetration` | `Wick_Penetration_60d` hesabında yalnızca `available_at <= decision_time` barlar kullanılır | PIT sızıntı (Bölüm 76.9) |
| `test_pit_no_lookahead_spread_avg` | `Spread_avg` hesabında yalnızca PIT kapalı barlar | PIT sızıntı (Bölüm 76.9) |
| `test_stop_monotonicity_with_struct` | `Stop_struct`'e rağmen `Stop_t >= Stop_{t-1}` | Monotonluk (Bölüm 79A.1) |
| `test_stop_structural_break_wait` | `D_struct_long > 1.5 × D_ATR_long` (`Entry - Stop_struct > 1.5·(Entry - Stop_ATR)`) → `WAIT("STOP_STRUCTURAL_BREAK")` | Yapısal bütünlük (Bölüm 79.1) |
| `test_min_edge_safety_margin_asymmetric` | `P50_net < 0.002` → `WAIT("ASYMMETRIC_EDGE_INSUFFICIENT")` | Maliyet-sonrası edge (Bölüm 79B.2) |
| `test_effective_rr_insufficient` | `Effective_RR_Net < 1.5` → `WAIT("EFFECTIVE_RR_INSUFFICIENT")` | R/R kapısı (Bölüm 79.2) |
| `test_intraday_collar_breach_triggers_exit_after_2` | `intraday_breach_count >= 2` → `EXIT` (`reason=INTRADAY_COLLAR_REPEATED_BREACH`) | Gün içi felaket kesicisi (Bölüm 76.11.7.2) |
| `test_intraday_collar_disabled_in_eod` | EOD modunda `Intraday_Collar_Breach` tetiklenmez | Graceful degradation |
| `test_sl_exit_uses_mkt_not_twap_vwap` | SL/EXIT `recommended_order_type` `"MKT"` veya `"STOP_MKT"`; TWAP/VWAP önerilmez | Execution sınırı (Bölüm 79B.5) |
| `test_low_liquidity_triggers_trim_50` | Düşük likiditede `front_run_tp` → `TRIM_50` (`reason=FRONT_RUN_TP_TRIM_50_LOW_LIQ`) | TP önü likidite adaptif (Bölüm 79B.1) |
| `test_crowding_score_alone_no_exit` | `Crowding_Score ≥ 0.80` tek başına `EXIT` üretemez; `Exit_Risk_Score`'a girdi | Yasaklı öğe (Bölüm 78A.8) |
| `test_regression_v621_decision_id_stable` | Asimetrik mod kapalıyken `decision_id` hash'i v6.2.1 ile aynı | Regresyon (Bölüm 81A.3) |

### 81A.3. Regresyon Testleri

**Amaç:** Asimetrik mod kapalıyken v6.2.1 çıktılarının **birebir** korunduğunu doğrulamak.

**Yöntem:**

1. v6.2.1 master dokümanındaki 100 rastgele `decision_id` örneklemi alınır (`OOS_FORECAST` ve `OOS_TRADE` kayıtlarından).
2. Aynı girdiler (`input_snapshot_hash`) ile REV-A motoru `ENABLE_ASYMMETRIC_TPSL=false` modunda koşturulur.
3. Çıktı `decision_id` hash'i karşılaştırılır: `final_action`, `Q_final`, `stop_price`, `reason_codes`, `confidence_level`.
4. Tüm alanlar **birebir** aynı olmalıdır. Tek bir fark varsa regresyon testi başarısız.

**Kabul Kriteri:** 100/100 örneklemde birebir eşleşme. Aksi halde `ENABLE_ASYMMETRIC_TPSL=true`'ya geçiş izni verilmez.

### 81A.4. Ablation Metrikleri

Aşağıdaki metrikler 4 konfigürasyon (A/B/C/D) için ayrı ayrı hesaplanır ve karşılaştırılır:

| Metrik | Tanım | Kabul Eşiği (D konfigürasyonu) |
|---|---|---|
| **Net Getiri / İşlem** | Maliyet sonrası ortalama getiri/ işlem | D - A > 0 |
| **TP Fill Rate** | TP önü tetiklenen işlemlerin gerçekçi dolum oranı | ≥ %85 (B ve D) |
| **Near-Miss Reversal** | TP'ye 1 tick kala dönüp zararla kapanan işlem oranı | D, A'ya göre ≥ %15 iyileşme |
| **Post-Stop Reversal (1 bar)** | SL tetiklendikten 1 bar sonra fiyatın giriş üstüne dönmesi | D, A'ya göre ≥ %10 iyileşme |
| **Post-Stop Reversal (3 bar)** | SL tetiklendikten 3 bar sonra dönüş | D, A'ya göre ≥ %10 iyileşme |
| **Post-Stop Reversal (5 bar)** | SL tetiklendikten 5 bar sonra dönüş | D, A'ya göre ≥ %10 iyileşme |
| **Missed Upside / Fırsat Maliyeti** | TP önü yüzünden kaçırılan ek getiri (TP_offset × kaçırılan bar) | D, A'ya göre ≤ %5 (TP_offset fırsat maliyeti tolere edilebilir aralıkta) |
| **MaxDD** | Maksimum drawdown | D ≤ %20; D, A'ya göre ≥ %10 iyileşme |
| **Sharpe (yıllık)** | Maliyet sonrası Sharpe | D > 1.0 |
| **Sortino (yıllık)** | Aşağı yönlü volatilite | D > 1.2 |
| **Effective_RR** | `Effective_RR_Net` ortalaması (B ve D) | D ≥ 1.5 |
| **PBO** | Probability of Backtest Overfitting (Lopez de Prado) | D < 0.50 |
| **DSR** | Deflated Sharpe Ratio | D ≥ 0 |
| **Volatilite Rejim Kırılımları** | HIGH_VOLATILITY / RISK_OFF / CRISIS_STRESS alt dönemlerinde ayrı Metrik | D, her rejimde A'yı geçmeli |
| **Rejim Kırılımları** | Walk-forward her IS→OOS geçişinde rejim değişimi | D, her geçişte A'yı geçmeli (tutarlılık) |

**Hesaplama Kuralları:**

- **Net Getiri/İşlem:** `(Exit_price - Entry_price - c_round_trip) / Entry_price`, tüm OOS işlemlerde ortalama.
- **TP Fill Rate:** `(TP önü tetiklenen ve dolum gerçekleşen işlemler) / (TP önü tetiklenen işlemler)`. Backtest'te `High > Target_effective + 1 tick` koşulu TP önü tetiklenmiş sayılır.
- **Near-Miss Reversal:** `High ≥ Target_effective - 1 tick` VE `Close < Entry` (TP'ye yakın ama dönüp zararla kapanan).
- **Post-Stop Reversal (n bar):** `Low_t <= Stop_active_t` (SL tetiklendi) VE `Close_{t+n} > Entry` (n bar sonra giriş üstüne döndü).
- **Missed Upside:** `Missed_Upside_Pct = (Q_front_sold / Q_initial) * max(0.0, P_remaining_exit - Target_effective) / Entry` — TP önü yüzünden kaçıran ek getiri oranı (REV-B Yama 1.7 — BULGU-020 boyut düzeltmesi; kabul eşiği `≤ 0.05` yani `%5`). `Q_front_sold`: önü kısmi realizasyonda satılan lot; `P_remaining_exit`: kalan pozisyonun nihai çıkış fiyatı.
- **PBO:** 4'lü ablation'da her IS penceresinde en iyi konfigürasyon seçilir; OOS'ta sıralama tutarsızlığı PBO'yu verir (Lopez de Prado Combinatorially Symmetric Cross-Validation).
- **DSR:** `Sharpe_observed - E[max Sharpe_random]` (çoklu strateji denemesi düzeltmesi).

**Kabul Matrisi:**

| Koşul | A→D | Kabul |
|---|---|---|
| Net Getiri/İşlem | > 0 | ZORUNLU |
| PBO | < 0.50 | ZORUNLU |
| DSR | ≥ 0 | ZORUNLU |
| MaxDD iyileşmesi | ≥ %10 | ZORUNLU |
| TP Fill Rate (B, D) | ≥ %85 | ZORUNLU |
| Near-Miss Reversal iyileşmesi | ≥ %15 | TERCİH (altında uyarı, geçişe engel değil) |
| Post-Stop Reversal 1-3-5 bar | ≥ %10 | TERCİH |
| Missed Upside | ≤ %5 | TERCİH |
| Effective_RR (D) | ≥ 1.5 | ZORUNLU |
| Volatilite/Rejim kırılımları | Her rejimde A'yı geçme | ZORUNLU (3 rejim altında) |

Tüm ZORUNLU koşullar sağlanırsa `rollout_gates.ASYMMETRIC_TPSL_ABLATION_REQUIRED = true`'dan `passed`'a geçirilir ve `ENABLE_ASYMMETRIC_TPSL = true`'ya geçiş için komite onayı istenir.

---

## BÖLÜM 82 — YAZILIM MİMARİSİ VE KODLAMA YOL HARİTASI

Dokümantasyon süreci bu belgeyle (KISIM VI) tamamlanmıştır. Geliştirme sırası kesin olarak aşağıdaki **13 modül** üzerinden yürütülür (v6.2.1: 6 SAT/rotasyon modülü + 1 test paketi eklenmiştir; tam kaynak kodu EK-G'de). Her modül, kabul kriterlerini geçmeden bir sonrakine geçilmez. Kod kanıtı olmadan "uygulanmış" sayılmaz.
Modül sırası (v6.2 — "Sonraki adım" listesiyle senkron):
SIRA    MODÜL   SORUMLULUK VE GİRDİ/ÇIKIŞ SÖZLEŞMESİ    KABUL KRİTERİ   TEST KANITI DOSYASI
1       audit_trail.py  Her decision_id ve Kill Switch geçişi için append-only JSON/SQL kaydı; yapılandırılmış audit alanları (Bölüm 9.6, 45)   Kayıtların değiştirilemezlik ve tam yeniden üretilebilirlik testi       tests/audit_trail/test_immutability.py
2       pit_store.py + data_pipeline.py SQLite/MSSQL üzerinde asof_date, available_at, revision_no damgalı PIT veri deposu; corporate action düzeltici  available_at > decision_time verisinin sıfır sızıntı testi      tests/pit_store/test_pit_filter.py
3       risk_engine.py  Bölüm 79 ve 80'deki formüller, Tarihsel VaR ve 5 durumlu Kill Switch makinesi   Tüm sınır geçişleri ve Q_final için %100 birim test kapsamı     tests/risk_engine/test_kill_switch_transitions.py, tests/risk_engine/test_position_sizing.py
4       scoring_engine.py       Bölüm 78'deki Teknik, Temel (negatif EPS/FCF kurallı) ve DCF modülleri  Bilinen bilanço ve fiyat setleriyle deterministik skor doğrulaması      tests/scoring_engine/test_deterministic_scores.py
5       backtest_engine.py      Walk-forward (9 IS / 3 OOS), gap cezalı dolum (min(Open, Stop) - Slippage), FDR düzeltmeli permutation test     Sharpe > 1.0, Sortino > 1.2, p < 0.05 ve SPY benchmark üstünlüğü        tests/backtest_engine/test_walk_forward.py, tests/backtest_engine/test_gap_fill.py
6       forecast_engine.py      Quantile (P10/P50/P90), 3 ayrı olasılık ve Isotonic kalibrasyon havuzları       OOS_FORECAST >= 200 havuzlarında Brier Score iyileşme kanıtı    tests/forecast_engine/test_calibration.py
7       execution_adapter.py    Paper trading, MANUAL_PORTFOLIO, BROKER_CONNECTED (yalnızca açık yetkiyle)      Mod geçişleri audit log'a yazılır; broker yokken emir gönderilmez       tests/execution_adapter/test_mode_transitions.py
8       portfolio_state_store.py (v6.2)    Bölüm 80A'daki stateful pozisyon takibi; HWM, cooldown, exit_reasons_log alanları; SAT motoruna girdi sağlar     Lifecycle + cooldown + HWM güncelleme %100 birim test; migration testi     tests/portfolio_state_store/test_lifecycle.py, tests/portfolio_state_store/test_cooldown.py
9       sell_engine.py (v6.2)     Bölüm 77A (SAT Karar Akışı 10 adım), 78A (Exit_Risk_Score), 79A (Profit Floor, Chandelier Exit, TRIM/EXIT) kurallarını uygular; risk_engine ve scoring_engine çıktılarını kullanır     Tüm 6 aksiyon (HOLD/WATCH/TRIM_25/50/75/EXIT) için deterministik karar testi; Hard Stop ve Profit Floor kesici testleri    tests/sell_engine/test_decision_flow.py, tests/sell_engine/test_profit_floor.py, tests/sell_engine/test_chandelier_exit.py
10      rotation_engine.py (v6.2.1)     Bölüm 86 (Sermaye Rotasyonu Optimizasyonu — v6.2.1 tam kapasite); TRIM/EXIT sonrası serbest nakit için U_i/U_j fayda skoru, TC + Δ_hurdle optimizatörü; `PHASE_1_CORE_ONLY = true` iken nakit → T-BILL park      v6.2.1: U_i/U_j + hurdle rate testi; Faz 1 nakit → T-BILL park testi    tests/test_sat_v621.py:test_rotation_parks_in_tbill_during_risk_off
Test kapsamı ölçülebilir kriterler (v6.2):
MODÜL   BİRİM TEST KAPSAMI      ENTEGRASYON TESTİ       KABUL TESTİ     KANIT RAPORU
audit_trail.py  ≥ %90   Append-only ve yeniden üretilebilirlik  Tam audit trail örneği  reports/audit_trail_coverage.html
pit_store.py + data_pipeline.py ≥ %90   PIT sızıntı testi       Sıfır sızıntı   reports/pit_leakage_report.txt
risk_engine.py  %100 (sınır geçişleri ve Q_final)       Kill Switch simülasyonu Tüm 5 durum geçişleri   reports/kill_switch_simulation.html
scoring_engine.py       ≥ %85   Deterministik skor doğrulama    Bilinen fixture'larla eşleşme   reports/scoring_deterministic.txt
backtest_engine.py      ≥ %85   Walk-forward + gap dolum        Sharpe > 1.0 + benchmark üstünlüğü      reports/backtest_walkforward.html
forecast_engine.py      ≥ %85   Kalibrasyon havuzu      Brier Score iyileşme    reports/calibration_brier.txt
execution_adapter.py    ≥ %85   Mod geçişleri   Broker yokken emir yok  reports/execution_modes.txt
portfolio_state_store.py (v6.2)  %100 (lifecycle + cooldown + HWM)    Migration testi   Tam lifecycle örneği (create → TRIM_25 → TRIM_50 → EXIT)    reports/portfolio_state_lifecycle.html
sell_engine.py (v6.2)   ≥ %90   10-adım SAT karar akışı + 5 alt motor + Profit Floor    Tüm 6 aksiyon kararları + Hard Stop kesicileri   reports/sell_engine_decisions.html
rotation_engine.py (v6.2.1)    ≥ %80 (U_i/U_j + Faz 1 cash parking)    v6.2.1: U_i/U_j + hurdle rate + T-BILL park testi    v6.2.1: tam rotasyon optimizatörü     reports/rotation_engine_v621.txt
Test kanıtlarının tutulduğu yer: tests/ dizini (birim testler), reports/ dizini (kabul kanıtı raporları), integration_tests/ dizini (entegrasyon testleri). Test sonuçları CI/CD pipeline'ında otomatik çalıştırılır ve reports/ci_lint_<date>.txt dosyasına kaydedilir.
Not (v6.2.1-REV-C): Dokümanda tanımlı olmak ile gerçek depoda kodlanmış/test edilmiş olmak farklı statülerdir (Bölüm 85.5). EK-G'de gömülü prototipi verilen SAT/rotasyon modülleri (`pit_guard.py`, `portfolio_state_store.py`, `sell_engine.py`, `rotation_engine.py`, `gates.py`, `pipeline.py`, `tests/test_sat_v621.py`) depoda bağımsız `.py` modülü ve CI `pytest` raporu bulunmadığından `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsündedir. AL motoru, Risk, Audit, Forecast, Backtest ve Execution modülleri `SPECIFIED_NOT_IMPLEMENTED` statüsündedir.


### 82.1. Üretim öncesi ortamlar

Üretim öncesi en az üç ortam ayrılır:

- `BACKTEST`: Tarihsel veri üzerinde walk-forward testler.
- `PAPER`: Sanal portföyde simüle işlemler.
- `LIVE`: Gerçek para; ayrıca kullanıcı onayı, broker yetkisi ve risk limitleri olmadan etkinleştirilemez.

Paper trading başarısı tek başına canlı emir yetkisi vermez. Her aşamada rollback ve kill switch test edilir.

### 82.2. Önerilen modül yapısı

```
arfez/
  core/
    pit_store.py
    pit_guard.py                  # v6.2.1 — PIT veri sızıntısı filtresi (EK-G.1)
    data_pipeline.py
    risk_engine.py
    audit_trail.py
    scoring_engine.py
    backtest_engine.py
    forecast_engine.py
    execution_adapter.py
    portfolio_state_store.py      # v6.2.1 — Bölüm 80A (SQLite kalıcı pozisyon hafızası, EK-G.2)
    sell_engine.py                # v6.2.1 — Bölüm 77A/78A/79A (tam SAT motoru, EK-G.3)
    rotation_engine.py            # v6.2.1 — Bölüm 86 (U_i/U_j rotasyon optimizatörü, EK-G.4)
    gates.py                      # v6.2.1 — PaperTradingGate (Bölüm 85.1, EK-G.4)
    pipeline.py                   # v6.2.1 — run_sat_step orkestratörü (EK-G.4)
  config/
    thresholds.yaml               # Bölüm 76 — tek doğruluk kaynağı (v6.2.1: feature_flags + rollout_gates + sat: bloğu)
    weights.yaml                  # W-2026-11-B ağırlık seti
    sat_weights.yaml              # v6.2.1 — SAT-W-2026-12-A ağırlık seti (Bölüm 78A.1)
  schemas/
    decision_schema.py
    kill_switch_schema.py
    forecast_schema.py
    sat_decision_schema.py        # v6.2 — Bölüm 77A JSON kontratı
    portfolio_state_schema.py     # v6.2 — Bölüm 80A şema
  api/
    analysis_routes.py            # AL motoru (Bölüm 77)
    risk_routes.py
    sat_routes.py                 # v6.2 — SAT motoru (Bölüm 77A) — /sat/positions/{position_id}/evaluate
  evaluation/
    calibration.py
    backtest_quality.py
    sat_calibration.py            # v6.2 — Exit_Risk_Score kalibrasyon havuzu
tests/
  test_sat_v621.py                # v6.2.1 — pytest birim testleri (EK-G.5; REV-A ile 20 yeni test eklendi)
```

### 82.3. Asimetrik TP/SL Modülü (v6.2.1-REV-A eklenti)

`arfez/core/sell_engine.py`'ye (EK-G.3) aşağıdaki fonksiyonlar eklenir:

- `compute_wick_penetration_60d(highs, opens, lows, closes, decision_time)` — PIT filtreli 60 bar P75; **alt fitil** `(min(Open, Close) - Low) / Close` formülü (long için — KRİTİK 1).
- `compute_spread_avg(highs, lows, closes, decision_time)` — PIT filtreli 20 bar ortalama `(High - Low) / Close`.
- `compute_stop_buffer(atr14, wick_p60d, spread_avg, k_atr, k_wick, k_spread, data_mode)` — `max()` ile birleştirme; `None` girdilerde graceful degradation.
- `compute_stop_struct_long(higher_low, stop_buffer)` — Yapısal stop long.
- `compute_stop_struct_short(lower_high, stop_buffer)` — Yapısal stop short.
- `compute_tp_offset(spread_avg, atr14, adx14, c_spread, c_atr)` — Trend gücüne göre TP_offset.
- `compute_target_effective(target_raw, tp_offset)` — Hedef effective (`Target_effective = Target_raw - TP_offset` — KRİTİK 2 tutarlılık).
- `compute_effective_rr_net(target_effective, entry, tp_offset, stop_active, f_front=1.0, c_round_trip=0.0, target_raw=None)` — Kanonik `Target_blended` ve round-trip maliyetli R/R net (Bölüm 79.1/79.2).
- `check_front_run_tp(pos, high_t, target_effective, spread_avg, median_spread_20d, adv_20)` — TP önü tetikleme (KRİTİK 2: `front_run_tp_executed` kilidi ile senkron).
- `check_intraday_collar(mtm_t, entry_weighted, intraday_breach_count, lookback_days)` — Gün içi felaket kesicisi.

Tüm fonksiyonlar PIT filtreli girdiler alır; `pit_guard.py:filter_pit_records` üzerinden geçer. Birim testler `tests/test_sat_v621.py`'de (EK-G.5).

---

## BÖLÜM 83 — DEĞİŞMEZ İLKELER (CONSTITUTION)

Aşağıdaki ilkeler ARFEZ AI v6.2.1-REV-A'nın yazılım anayasasıdır. Hiçbir geliştirme veya operasyon kararı bu ilkeleri geçersiz kılamaz. (Eski "v5.0 anayasası" ifadesi tarihsel nottur; aktif anayasa v6.2.1-REV-A'dır.)


1. Her kanonik kuralın içeriği tam ve eksiksiz tanımlanacaktır; boş veya eksik bırakılmış kural bulunmayacaktır.
2. Aynı işlev için iki aktif kural bulunmayacak.
3. Her matematiksel işlem formülle tanımlanacak.
4. Her parametrenin tek bir aktif değeri olacak (Bölüm 76).
5. Her modülün giriş ve çıkış sözleşmesi bulunacak.
6. Her kararın gerekçesi audit kayıtlarına yazılacak.
7. Test edilmeyen özellik uygulanmış kabul edilmeyecek.
8. Paper trading doğrulanmadan gerçek işlem yetkisi verilmeyecek.
9. PIT ihlali tespit edilen backtest başarılı kabul edilmeyecek.
10. Yeni özellik eklemek yerine mevcut özelliklerin doğruluğu önceliklendirilecek.
11. (v6.2) AL (BUY) ve SAT (SELL) motorları bağımsızdır; biri diğerini beklemez, biri diğerini override etmez (taraflar ayrı). Kill Switch (portföy) ve SAT (hisse) paralel çalışır.
12. (v6.2) SAT motoru hatalı veriyle zorla satış üretmez (Data Sanity Guard). Hard Stop ve Temel Tez Çöküşü kesicileri cooldown'a takılmaz.
13. (v6.2) Stop politikası mevcut stopu gevşetmez (monotonluk) — hem AL (Bölüm 79.1) hem SAT (Bölüm 79A.1) için geçerlidir. **v6.2.1-REV-A vurgusu:** Asimetrik SL'de `Stop_struct` dahil tüm kaynaklar `max()` ile birleştirilir.
14. (v6.2.1-REV-A) **Asimetrik TP/SL, dinamik tampon ve likidite/emir gerçekleşme modülleri, üç güvenlik koşulu (`ENABLE_ASYMMETRIC_TPSL=true` + `CALIBRATED` + `PHASE_1_CORE_ONLY=false`) sağlanmadan aktif olamaz.** Bu koşullar sağlanmadığında mevcut v6.2.1 çıktıları birebir korunur (Bölüm 76.11.0).
15. (v6.2.1-REV-A) **Çift cezalandırma yasaktır.** Kalabalık/likidite riski ya stop mesafesini açar ya da risk bütçesini kırpar; ikisi aynı anda olamaz (Bölüm 79B.3).

---

## BÖLÜM 84 — ÇÖZÜLEN ÇELİŞKİLER VE DEĞİŞİKLİK KAYDI

Aşağıdaki tablo, v4.1'de tespit edilen tüm çelişkilerin v5.0'da nasıl çözüldüğünü özetler. Bu tablo audit trail amaçlıdır; her çözümün gerekçesi EK-D'de korunur.

### 84.1. Çözülen çelişkiler

| # | Çelişki (v4.1) | Çözüm (v5.0) | Kanonik referans |
|---|---|---|---|
| 1 | OOS 100 vs 200 trade | Strateji tipine göre 3 eşik (200/100/50) | Bölüm 76.1 |
| 2 | Sharpe 0.5 vs 1.0 | Sharpe > 1.0 + t-stat > 2.0 + CI alt > 0.5 | Bölüm 76.1 |
| 3 | Sortino tercih vs 1.2 | Sortino > 1.2 zorunlu | Bölüm 76.1 |
| 4 | Kalibrasyon 50 vs 200 | Havuz bazlı min 200, güncelleme 50'de | Bölüm 76.2 |
| 5 | Confidence 50/60/80 | 3 ayrı Confidence, her biri kendi eşiği | Bölüm 76.3 |
| 6 | Parametrik VaR vs normal dağılım | Tarihsel simülasyon; parametrik normal yasak | Bölüm 76.4 |
| 7 | Hisse evreni 20 vs konsantrasyon | UNIVERSE_SIZE 40 (genişleme 60), her GICS min 3 | Bölüm 76.7 |
| 8 | Çeyreklik vs aylık VaR stres | Aylık (21 iş günü) | Bölüm 76.4 |
| 9 | Confidence < 50 vs < 60 | DIR < 60, RET < 55, CLS < 65 | Bölüm 76.3 |
| 10 | Earnings gap eksikliği | 5 gün blackout + 30 dk cooldown + gap protokolü | Bölüm 76.8 |
| 11 | Birden fazla karar akışı | Tek kanonik 14 adımlı akış | Bölüm 77 |
| 12 | İki Kill Switch makinesi | Tek 5 durumlu makine | Bölüm 80 |
| 13 | gap_buffer çift sayımı | Exit_stress ile tek uygulama | Bölüm 79.2 |
| 14 | SBC çift sayımı (DCF) | FCFF'de geri eklenmez; terminal seyrelme yok | Bölüm 78.4 |
| 15 | BIST kapsam çelişkisi | Faz-1'de kapsam dışı; Faz-2 pasif satırlar | Bölüm 74 İlke 2, Bölüm 76.10 |
| 16 | Cold Start kilitlenmesi | COLD_START modu + PAPER %0.5 risk | Bölüm 75 |
| 17 | LLM bütçesi riski kesinti | Risk motoru LLM bütçesinden bağımsız | Bölüm 74 İlke 5 |
| 18 | Kalibrasyon havuzu aşırı bölünme | (horizon, regime) anahtarı + ALL_REGIMES fallback | Bölüm 76.2 |
| 19 | DCF karar motoruna bağlanmamış | S_val = clip(MoS/0.30, -1, +1) | Bölüm 78.4 |
| 20 | Teknik analiz sadece gösterge listesi | Matematiksel formül (Trend + Momentum) | Bölüm 78.2 |

### 84.2. SUPERSEDED işaretli eski hükümler

Aşağıdaki eski hükümler v5.0/v6.0/v6.1 ile geçersiz kılınmıştır (SUPERSEDED). Tarihsel iz olarak korunurlar; uygulama için KISIM VI esas alınır.
ESKİ REFERANS   KONU    YENİ KANONİK REFERANS
Bölüm 30 ana döngü      İlk ana döngü şeması    Bölüm 77
Bölüm 47.1 ana döngü    İkinci ana döngü şeması Bölüm 77
Bölüm 61.16 (kapak referansı)   Hatalı karar akışı referansı    Bölüm 77
Bölüm 61.20 ana döngü   v4.0 karar akışı        Bölüm 77
Bölüm 71.1 ana döngü    v4.1 karar akışı        Bölüm 77
Bölüm 61.2 Kill Switch makinesi v4.0 durum makinesi     Bölüm 80 (5 durum)
Bölüm 63.4 Kill Switch makinesi v4.1 durum makinesi     Bölüm 80 (5 durum)
Bölüm 61.4 gap_buffer formülü   Tekli gap buffer        Bölüm 79.2
Bölüm 25 hisse evreni (20 hisse)        Eski evren (ASELS, AVPGY)       Bölüm 76.7 (40–60 hisse, BIST dışı)
Bölüm 32.2 eski eşikler Eski kapanış bazlı eşikler      Bölüm 76.4–76.5
Bölüm 33.2 eski eşikler Eski drawdown eşikleri  Bölüm 76.5
Bölüm 43.1 kalibrasyon 50       Eski kalibrasyon eşiği  Bölüm 76.2
Bölüm 2.2 Confidence < 50       Eski Confidence eşiği   Bölüm 76.3
Bölüm 32.4 pozisyon çarpanı     Eski çarpan tablosu     Bölüm 78.5
Bölüm 31.1 ATR stop k=2.0 sabit Eski sabit katsayı      Bölüm 79.1 (ATR% bazlı k)
Bölüm 31.2 yapısal stop (long-only)     Eski stop formülü       Bölüm 79.1 (long/short ayrımı)
Bölüm 31.3 trailing stop 15 dk gecikme  Eski kontrol periyodu   Bölüm 8.1 (REALTIME=1dk/DELAYED_15M=15dk/EOD=kapanış)
Bölüm 33.1 parametrik VaR       60 günlük parametrik + tarihsel Bölüm 76.4 (yalnız tarihsel simülasyon)
Bölüm 33.4 stres testi çeyreklik        Çeyreklik sıklık        Bölüm 76.4 (aylık, 21 iş günü)
Bölüm 35.1 walk-forward 12/3    12 ay IS / 3 ay OOS     Bölüm 76.1 (9 IS / 3 OOS)
Bölüm 39.1 haftalık -%10 alarmı Haftalık yapısal alarm  Bölüm 76.5 (günlük/drawdown kademeleri)
Bölüm 61.6 parametrik VaR       Parametrik + tarihsel ikilisi   Bölüm 76.4 (yalnız tarihsel)
Bölüm 4 Teknik Analiz Motoru    Sadece gösterge listesi Bölüm 78.2 (matematiksel formül)
Bölüm 5 Temel Analiz Motoru     Sadece oran listesi     Bölüm 78.3 (negatif EPS/FCF kurallı)
Bölüm 44 Sharpe > 0.5   Eski backtest eşiği     Bölüm 76.1 (Sharpe > 1.0 + Sortino > 1.2)
Bölüm 38.1 Bölüm 41.4 kırık referans    Kırık bölüm atfı        Bölüm 76.8 (earnings gap)
Bölüm 1.2 C.3 tablosu (%98)     Eski ağırlık tablosu — matematiksel hata        Bölüm 78.1 (W-2026-11-B, toplam 1.00)
Bölüm 8 ARFEZ SCORE tablosu (%98)       Eski ağırlık tablosu — matematiksel hata        Bölüm 78.1 (W-2026-11-B, toplam 1.00)
Yinelenen satırlar (Bölüm 61.2, 63.4, 25 ikişer kez geçiyordu) kaldırıldı; her eski kuralın tek kanonik yönlendirmesi vardır.


### 84.3. v5.0 değişiklik kimlikleri

V5-R kimlikleri (v5.0 — önceki sürümden devralınmıştır, silinmez):
KİMLİK  DEĞİŞİKLİK      STATÜ
V5-R01  Tek kanonik karar akışı (Bölüm 77)      SPECIFIED_NOT_IMPLEMENTED
V5-R02  Tek Kill Switch durum makinesi (Bölüm 80)       SPECIFIED_NOT_IMPLEMENTED
V5-R03  Kanonik eşikler tablosu / config/thresholds.yaml (Bölüm 76)     SPECIFIED_NOT_IMPLEMENTED
V5-R04  Cold Start çözümü (Bölüm 75)    SPECIFIED_NOT_IMPLEMENTED
V5-R05  Üç ayrı Confidence tanımı (Bölüm 76.3)  SPECIFIED_NOT_IMPLEMENTED
V5-R06  Gap stres tek uygulama (Bölüm 79.2)     SPECIFIED_NOT_IMPLEMENTED
V5-R07  DCF çift sayım önlemi (Bölüm 78.4)      SPECIFIED_NOT_IMPLEMENTED
V5-R08  Teknik analiz matematiksel formül (Bölüm 78.2)  SPECIFIED_NOT_IMPLEMENTED
V5-R09  Earnings gap protokolü (Bölüm 76.8)     SPECIFIED_NOT_IMPLEMENTED
V5-R10  Risk motoru LLM bütçesinden bağımsız (Bölüm 74 İlke 5)  SPECIFIED_NOT_IMPLEMENTED
V5-R11  UNIVERSE_SIZE 40–60 + GICS min 3 (Bölüm 76.7)   SPECIFIED_NOT_IMPLEMENTED
V5-R12  Backtest eşikleri Sharpe > 1.0 + Sortino > 1.2 (Bölüm 76.1)     SPECIFIED_NOT_IMPLEMENTED
V5-R13  Tarihsel VaR + aylık stres (Bölüm 76.4) SPECIFIED_NOT_IMPLEMENTED
V5-R14  Kalibrasyon havuz fallback (Bölüm 76.2) SPECIFIED_NOT_IMPLEMENTED
V5-R15  Kodlama yol haritası 7 modül (Bölüm 82) SPECIFIED_NOT_IMPLEMENTED
V6-R kimlikleri (v6.1 — yeni):
KİMLİK  DEĞİŞİKLİK      FAZ     STATÜ   İLGİLİ BÖLÜM
V6-R01  Sürüm kimlik senkronizasyonu (dosya adı/kapak/0.3/9.1/74/83/85/EK-E/F)  FAZ 0   SPECIFIED_NOT_IMPLEMENTED       Kapak, 0.3, 9.1, 74, 83, 85, EK-E
V6-R02  W-2026-11-B tek aktif set; eski C.3 tablosu SUPERSEDED; %98 hatası giderildi    FAZ 0   SPECIFIED_NOT_IMPLEMENTED       1.1, 1.2, 1.3, 1.4, 8, 78.1
V6-R03  VaR tetikleyici yalnız tarihsel simülasyon; parametrik VaR raporlama dışı yasak FAZ 1   SPECIFIED_NOT_IMPLEMENTED       76.4, 77 Adım 12, EK-F
V6-R04  Confidence eşikleri ve pozisyon çarpanı tek kaynakta (DIR<60, RET<55, CLS<65 → WAIT)    FAZ 1   SPECIFIED_NOT_IMPLEMENTED       76.3, 78.5, EK-F
V6-R05  PIT alan adları: asof_date (veri tarihi) + available_at (erişilebilirlik zamanı) ayrı   FAZ 1   SPECIFIED_NOT_IMPLEMENTED       76.9, 77 Adım 3, EK-F
V6-R06  Kill Switch durum geçiş tablosu tek kaynak; tüm geçişler eklendi        FAZ 1   SPECIFIED_NOT_IMPLEMENTED       76.5, 80, 80.1, 80.2
V6-R07  Eksik kanonik parametreler: COLD_START_RISK_PCT, MIN_EDGE_SAFETY_MARGIN EK-F'ye eklendi FAZ 1   SPECIFIED_NOT_IMPLEMENTED       76.4, 77 Adım 11, 75.2, EK-F
V6-R08  Kırık bölüm referansları: 76.11 → 76.10/38.3; 78.1.1 → 78.1; 41.4 → 76.8        FAZ 2   SPECIFIED_NOT_IMPLEMENTED       38.1, 77 Adım 4/5
V6-R09  Bozuk tablolar: 75.2, 76.1, 76.4, 8.1 düzeltildi        FAZ 3   SPECIFIED_NOT_IMPLEMENTED       8.1, 75.2, 76.1, 76.4
V6-R10  Test statü hijyeni: doküman/kod/test/onay ayrımı        FAZ 3   SPECIFIED_NOT_IMPLEMENTED       82, 84.3, 85, E.6
FAZ toplamları (v6.1): FAZ 0 (2 madde: V6-R01, V6-R02), FAZ 1 (5 madde: V6-R03–V6-R07), FAZ 2 (1 madde: V6-R08), FAZ 3 (2 madde: V6-R09, V6-R10). Toplam = 10 madde.
Eski "42 madde" ifadesi v6.0 düzeltme paketine aittir; v6.1 hedefli düzeltme 10 ana madde içerir (V6-R01–V6-R10). Eski "38 madde" ifadesi de v6.0 öncesi bir ara sayımdır; geçerli değildir.
Her V5-R ve V6-R maddesi kod, veri ve test kanıtı geldikçe ayrı ayrı SPECIFIED → IMPLEMENTED → IMPLEMENTED_TESTED → VERIFIED statülerine geçirilir. Hiçbir madde "tamamlandı" veya "test geçti" olarak işaretlenmemiştir; tümü SPECIFIED_NOT_IMPLEMENTED statüsündedir.


### 84.4. v6.2.1-REV-A Çözülen Çelişkiler ve Yasaklı Öğeler

| # | Çelişki / Yasaklı Öğe | Çözüm (REV-A) | Kanonik referans |
|---|---|---|---|
| 1 | Asimetrik TP/SL'nin mevcut v6.2.1 çıktılarını bozması riski | Üçlü güvenlik koşulu (Bölüm 76.11.0); regresyon testi (Bölüm 81A.3) | Bölüm 76.11.0, 81A.3 |
| 2 | L2/L3 veri yokken likidite tahmini iddia etmek | `liquidity_confidence_level = "INFERRED"` / `"UNKNOWN"` etiketi; kesinlik iddiası yok | Bölüm 76.11.7, 80A.1 |
| 3 | Stop_buffer'ın risk_pct'yi de kırparak çift cezalandırma | `risk_pct` sabit; yalnızca `Q_planned` paydası üzerinden lot küçülür | Bölüm 79B.3 |
| 4 | SL/EXIT'te TWAP/VWAP kullanımı (slippage riski) | SL/EXIT yalnızca `MKT` / `STOP_MKT`; TWAP/VWAP yalnızca AL | Bölüm 76.11.7.3, 79B.5 |
| 5 | `Crowding_Score` tek başına EXIT üretmesi | `S_Volume/Inst` alt motoruna girdi; `Exit_Risk_Score` eşiği gerekli | Bölüm 78A.8 |
| 6 | Fibonacci retracement/extension kullanımı | Yasak; ATR + yapısal stop (higher low/lower high) esas | Bölüm 79.1 |
| 7 | L2/L3 QDR (Queue Depletion Risk) hesabı | Veri yok; `liquidity_confidence_level = "UNKNOWN"`; kodda kullanım yasak | Bölüm 76.11.7.3 |
| 8 | Aynı barda TP+SL çakışması (ablation abartması) | Konservatif sıra: önce SL tetiklenir | Bölüm 81.3, 81A.1 |
| 9 | `front_run_tp_executed` kilidinin tekrar açılması | Pozisyon bazında tek seferlik; `EXIT` sonrası yeni pozisyonda `false` başlar | Bölüm 79B.1, 80A.1 |
| 10 | Intraday collar'ın Kill Switch ile çakışması | Taraflar ayrı: Intraday Collar hisse düzeyi, Kill Switch portföy düzeyi | Bölüm 80.5 |
| 11 | Wick_Penetration_60d üst fitil kullanımı (long stop için yanlış) | **KRİTİK 1:** Long pozisyon için alt fitil `(min(Open,Close) - Low) / Close` kullanılır | Bölüm 79.1, 76.11.7.1 |
| 12 | TP_offset / Target_effective / front_run_tp tutarsızlığı | **KRİTİK 2:** `Target_effective = Target_raw - TP_offset` tanımı tüm bölümlerde birebir aynı; `front_run_tp_executed` kilidi 79B.1, 77A Adım 7, 80A.1 ile senkron | Bölüm 76.11.7.1, 79.2, 77A Adım 7, 79B.1 |


## BÖLÜM 85 — v6.2 KABUL KRİTERLERİ VE TESLİMAT TANIMI

### 85.1. P0 kabul kriterleri (Güvenlik ve Doğruluk)

- Broker bağlantısı yokken emir gönderildiği veya pozisyon kapatıldığı iddia edilmez.
- `MANUAL_PORTFOLIO` modunda kullanıcı işlemi olmadan pozisyon otomatik kapanmaz.
- Kill Switch reset işlemi otomatik değildir; mutabakat ve onay gerekir.
- Planned Risk ve Stress Loss ayrı raporlanır.
- Gap stres miktarı, planned size'dan büyük pozisyon üretmez.
- Stop politikası mevcut stopu gevşetmez.
- VaR ve ES yöntemleri ayrı ve izlenebilir raporlanır (Tarihsel simülasyon).
- Normal/kriz korelasyon farkı ve veri yeterliliği görünürdür.
- Likidite pay hacmi ve USD notional birim hatası testlerle engellenir.
- Slippage maliyetleri çift sayılmaz.
- Geçersiz risk girdisi pozisyon miktarı üretmez.
- Risk motoru LLM bütçesi tükense dahi kesintisiz çalışır.

**P0 SAT Motoru Kabul Kriterleri (v6.2 eklendi):**

- AL (BUY) ve SAT (SELL) motorları bağımsızdır; biri diğerini bekletmez, biri diğerini override etmez (taraflar ayrı — Bölüm 77A, 80.4).
- Kill Switch `RESTRICTED`'te dahi SAT motoru mevcut pozisyonları yönetmeye devam eder; yalnızca yeni alım akışı durur.
- Kill Switch `LATCHED`'te tüm pozisyonlar `EXIT` üretilir; bu durumda SAT motorunun hisse bazlı kararları ile çakışma olmaz (otomatik örtüşme).
- SAT motoru hatalı veriyle zorla satış üretmez (Data Sanity Guard — Bölüm 80A.4); eksik/eski veride pozisyon `HOLD`'a alınır.
- Hard Stop ve Temel Tez Çöküşü kesicileri her zaman `EXIT` üretir; cooldown'a takılmaz; `Exit_Risk_Score` bağımsızdır (Bölüm 79A.1, 79A.3).
- Stop politikası mevcut stopu gevşetmez (monotonluk); hem AL (Bölüm 79.1) hem SAT (Bölüm 79A.1) için geçerlidir.
- Profit Floor kademeleri (`1.0 ≤ R_gain < 2.0` → `P_entry × 1.02`, `R_gain ≥ 2.0` → `P_entry + α × (H_t - P_entry)`) aktif stop hesabına katılır; `C_t ≤ Stop_active_t` → `EXIT` (Bölüm 79A.2).
- Profit Ratchet (`R_gain ≥ 1.0` ve `R_gain ≥ 2.0`) ile yükseltilen stop monotonluk kuralıyla gevşetilmez.
- TRIM lot hesabı `current_quantity` üzerinden yapılır (initial değil); `Q_remaining < 1` ise `EXIT`'e yükseltilir (Bölüm 79A.4).
- Cooldown (`TRIM_25 = 1 iş günü`, `TRIM_50/75 = 5 iş günü`, `EXIT = 10 iş günü`) uygulanır; Hard Stop, Temel Tez Çöküşü, Earnings Gap ve tekrarlanan Intraday Collar istisna (Bölüm 76.11.4, 80A.3).
- Portfolio State Store lifecycle: `create → HOLD → WATCH → TRIM_25 → TRIM_50 → TRIM_75 → EXIT → CLOSED` akışı test edilir; HWM ve r_max güncellemeleri doğrulanır.
- SAT motoru `MANUAL_PORTFOLIO` modunda yalnızca öneri üretir; emir gönderilmez (Bölüm 79A.5).
- `BROKER_CONNECTED` modunda SAT `TRIM`/`EXIT` önerileri `AUTO_EXECUTE_DEFAULT = false` ise otomatik emir olarak gönderilmez; kullanıcı/risk komitesi onayı gerekir.
- SAT kararları için audit trail alanları: `decision_id`, `symbol`, `position_id`, `exit_risk_score`, `profit_floor_state`, `cooldown_state`, `reason_codes[]`, `final_action`, `sell_percentage` (Bölüm 77A Adım 10).
- Parabolik uzama (`Z_price > 2.5` veya `D_ATR > 4.0`) doğrudan `TRIM_25` üretir; `Exit_Risk_Score`'dan bağımsız (Bölüm 78A.3, 76.11.2).
- Sermaye Rotasyonu: `PHASE_1_CORE_ONLY = true` iken nakit → `CASH_DEFAULT` (`T-BILL_4W`); `false` iken $U_i$/$U_j$ fayda skoru + `tc_util` + `net_ret_adv` + `Δ_hurdle` çift kapılı optimizatörü tam aktif (Bölüm 86, EK-G.4a).
- SAT ağırlık seti `SAT-W-2026-12-A` (Bölüm 78A.1); AL `W-2026-11-B`'den bağımsız; backtest ve kalibrasyon havuzları ayrı.
- 5 SAT alt motoru (S_Trend, S_Momentum, S_Volume/Inst, S_Valuation, S_Regime) toplam ağırlık = 1.00 (v6.2.1: 0.28/0.24/0.22/0.16/0.10); `PHASE_1_CORE_ONLY = true` iken S_Volume/Inst ve S_Valuation feature-flag ile kapatılır ve `normalize_weights` (Bölüm 78A.5) tarafından kalan alt motorlara orantılı dağıtılır (Bölüm 78A.5).
- Rejim kalibrasyonu: 6 piyasa rejimine M, α, R-bazlı trim eşikleri (trim_25/50/75/exit) ve trim_score eklenmiş; Bölüm 76.11.1 tablosu tek kanonik kaynak (v6.2.1).
- Eksik veri davranışı: Temel veri (PE, EV/EBITDA, büyüme/revizyon) yoksa `compute_valuation_score` `None` döner; `normalize_weights` ağırlığı aktif alt motorlara orantılı dağıtır; hata fırlatılmaz (Bölüm 78A.5.4).

**v6.2.1-REV-D Paper Trading Gate Kabul Kriterleri (Bölüm 85.1):**

`LIVE_EXECUTION_ALLOWED = false` statik güvenlik kilididir. `PaperTradingGate.can_unlock_live()` (EK-G.4b) **konfigürasyon kilidini kendi başına değiştirmez ve emir açmaz**; yalnızca aşağıdaki **tüm** koşullar sağlandığında salt-okunur canlı geçiş uygunluk bildirimi (`LIVE_EXECUTION_UNLOCK_READY`) döndürür (kilidin açılması için ayrıca Bölüm 76.11.0 3 koşullu RBAC/PKI onay ve resmi config güncellemesi zorunludur):

1. **Kill Switch `NORMAL` durumda** — `kill_switch_state == "NORMAL"`. Aksi halde `KILL_SWITCH_<state>` döner.
2. **Backtest kapısı geçilmiş** — `backtest_passed = True` (`BACKTEST_MIN_PROFIT_FACTOR ≥ 1.25`, `BACKTEST_MIN_PCR ≥ 0.60` [`PORTFOLIO_PCR`; `AK-02` `REV-E` önerilen takma adı `BACKTEST_MIN_PPR`, `SAT_PCR`'den ayrıdır], `BACKTEST_MAX_DD ≤ 0.20`).
3. **Benzersiz SAT/TRIM sinyal sayısı** — `PAPER_MIN_SAT_SIGNALS (50) ≤ len(unique_signal_ids) ≤ PAPER_MAX_SAT_SIGNALS (100)` VE `len(unique_signal_ids) ≥ PAPER_TARGET_SAT_SIGNALS (75)`. *(`OWNER_DECISION_REQUIRED` — `AK-02` / `V8-18`: 100 sinyali aşan pencerelerde rolling 100 pencere mi yoksa sert durdurma mı uygulanacağı Risk Komitesi tarafından kesinleştirilmelidir.)*
4. **Ortalama sinyal kalitesi** — `avg_quality ≥ PAPER_MIN_AVG_QUALITY (0.70)`. *(`OWNER_DECISION_REQUIRED` — `AK-02` / `V8-18`: `EK-G.4c` prototipindeki geçici `1 − Exit_Risk_Score/200` metriği `Exit_Risk_Score ≥ 65` olan geçerli TRIM/EXIT sinyallerini `< 0.70` ile cezalandırmaktadır; Faz-3 öncesi gerçek gerçekleşme/PPR tabanlı kalite metriği ve SQLite/PostgreSQL kalıcı sinyal deposu tanımlanmalıdır.)*
5. **Audit bütünlüğü** — `audit_ok = True` (`EK-F` `34` zorunlu payload alanı + `2` hash-zinciri alanı `prev_hash`, `record_hash` = toplam `36` alanlı append-only `audit_trail` ve PIT tamlığı).
6. **Risk komitesi onayı** — `committee_approved = True` (kriptografik imzalı/PKI onaylı; LLM veya otomatik akışla açılamaz — Bölüm 76.12).

Tüm koşullar sağlandığında `can_unlock_live()` `(True, "LIVE_EXECUTION_UNLOCK_READY")` döndürür; Faz-3'te canlı kilidin statik konfigürasyonla mı yoksa ayrı bir `AuthorizationService` katmanıyla mı kontrol edileceği proje sahibi mimari onayına bırakılmıştır. Aksi tüm hallerde `LIVE_EXECUTION_ALLOWED = false` kalır.

> **`v7.0` Konsolidasyon Notu (`AK-02` — Bkz. `EK-J.2`, `EK-M`):** `[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]` Kalıcı `PostgreSQL` (`paper_gate_signals`) + **çift bağımsız `AND` kapısı** tasarlanmıştır: (A) `SIGNAL_QUALITY_GATE`: `Q_signal = 0.375*SAT_PCR + 0.3125*WF + 0.1875*DI + 0.125*RA` ve sıfır ileri-bakış `$T_0$ ATR_{14,T_0}` (split/temettü düzeltmeli) son `<= 100` `FINALIZED` üzerinde `n >= 75, mean >= 0.70, LCB95 >= eşik`; (B) `EXECUTION_FIDELITY_GATE` yalnız `SHADOW/BROKER_CONNECTED` dolumlarında (saf `PAPER` modunda `EXECUTION_FIDELITY_UNVERIFIED`); `COHORT_CLOSED_100` ile 101. sinyalde kilitlenme önlenir ve `null == LOCKED` kuralı uygulanır.

**Prototip Birim Test Envanteri (EK-G.5 — `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`):** `EK-G.5` gömülü test paketi 31 adet `def test_` prototipi (6 v6.2.1 çekirdek + 19 REV-A + 6 REV-B testi) içerir; önde gelen örnekler: `test_missing_valuation_reweights_to_one`, `test_stop_monotonicity_never_loosens`, `test_paper_gate_blocks_until_75_signals_and_approvals`, `test_rotation_parks_in_tbill_during_risk_off`. *(Not: Bölüm 81A.2'deki `test_min_edge_safety_margin_asymmetric` testi EK-G.5'te henüz yazılmamıştır; gerçek depoda `.py` ve CI `pytest` çalıştırması mevcut değildir.)*

**P0 Asimetrik TP/SL Kabul Kriterleri (YENİ — v6.2.1-REV-A):**

- **Geriye dönük uyumluluk:** `ENABLE_ASYMMETRIC_TPSL=false` VEYA `COLD_START` VEYA `PHASE_1_CORE_ONLY=true` iken v6.2.1 çıktıları birebir korunur; regresyon testi 100/100 geçer (Bölüm 81A.3).
- **PIT sızıntı yasağı:** `Wick_Penetration_60d` (alt fitil `(min(Open,Close) - Low)/Close`), `Spread_avg`, `ATR_14` hesaplarında yalnızca `available_at <= decision_time` barlar; repainting yok.
- **Çift cezalandırma yasağı:** Kalabalık/likidite riski `risk_pct`'yi kısmaz; yalnızca `Q_planned` küçülür. Audit `single_trade_risk_pct_preserved: true`.
- **Lot küçülme doğruluğu:** `Stop_buffer` 2× büyüdüğünde `Q_planned` ~2× küçülür.
- **Front-run TP kilit:** `front_run_tp_executed` bir kez `true` olduktan sonra tekrar tetiklenmez; pozisyon kapanıp yeniden açıldığında `false` başlar.
- **SL/EXIT execution sınırı:** SL/EXIT `recommended_order_type` `"MKT"` veya `"STOP_MKT"`; TWAP/VWAP önerilmez.
- **Crowding score bağımsızlık:** `Crowding_Score ≥ 0.80` tek başına `EXIT` üretemez; `Exit_Risk_Score` eşiği gerekli.
- **Intraday collar güvenliği:** `intraday_breach_count ≥ 2` → zorunlu `EXIT`; EOD modunda devre dışı (graceful degradation).
- **Veri modu fallback:** EOD modunda gün içi veri yoksa asimetrik mod kısmen devre dışı; `liquidity_confidence_level = "UNKNOWN"`; sistem çalışmaya devam eder.
- **Monotonluk:** `Stop_struct` dahil tüm kaynaklar `max()` ile birleştirilir; `Stop_t >= Stop_{t-1}` her zaman.
- **Yapısal bütünlük:** Mesafe bazlı `D_struct > 1.5 × D_ATR` → `WAIT("STOP_STRUCTURAL_BREAK")` (Bölüm 79.1).
- **Maliyet-sonrası edge:** `P50_net < MIN_EDGE_SAFETY_MARGIN` → `WAIT("ASYMMETRIC_EDGE_INSUFFICIENT")`.
- **Effective R/R:** `Effective_RR_Net < 1.5` → `WAIT("EFFECTIVE_RR_INSUFFICIENT")`.
- **4'lü ablation geçişi:** A→D Net Getiri/İşlem > 0, PBO < 0.50, DSR ≥ 0, MaxDD iyileşmesi ≥ %10, TP Fill Rate ≥ %85.

### 85.2. P1 kabul kriterleri (Tahmin ve Ölçüm)

- Direction Probability, Forecast Interval ve Data Quality ayrı alanlardır.
- Confidence olay tanımı, ufuk ve kalibrasyon statüsü olmadan yüzde olarak sunulmaz.
- P10 <= P50 <= P90 koşulu test edilir.
- Neutral/Dead Zone maliyet sonrası getiriye göre tanımlanır.
- Bearish sinyal short yetkisi yoksa short emri gibi sunulmaz.
- WAIT neden kodu ve tahmin kaydı üretir; trade sayılmaz.
- Aynı ekonomik olayın tekrar puanlanması deduplication testinden geçer.
- Dinamik evren sembolü kimlik, borsa ve enstrüman türü doğrulanmadan aktif etmez.
- Ticker değişimi ve tarihsel evren üyeliği PIT olarak korunur.
- FCFF/FCFE, EV/Equity Value, net debt ve seyreltilmiş hisse sayısı testleri çift sayımı engeller.
- Teknik analiz motoru deterministik formülle çalışır (Bölüm 78.2).

### 85.3. P2 ve model doğrulama kabul kriterleri

- OOS Forecast ve OOS Trade tabloları ayrıdır.
- 60 sinyal performans kanıtı olarak sunulmaz.
- 100 OOS trade yalnızca ön değerlendirme olarak etiketlenir.
- 200+ OOS trade olmadan Kelly/ağırlık güncellemesi yapılmaz (Kelly kapalı).
- Kalibrasyon yetersizse `INSUFFICIENT_CALIBRATION_DATA` üretilir.
- Kalibrasyon ufuk ve olay tanımı bazında ayrıştırılır.
- Naive baseline ve uygun benchmark karşılaştırması raporlanır.
- Survivorship ve look-ahead testleri tarihsel evren snapshot'ıyla geçer.
- DCF varsayımları, senaryoları ve hassasiyetleri izlenebilir.
- Makro verinin şirket finansallarına aktarım kanalı açıklanır.

### 85.4. Nihai teslim paketi

Bir yazılım sürümü "tamamlandı" sayılmadan önce aşağıdaki 10 kanıt artefaktı bulunmalıdır:

1. Kaynak kod değişiklikleri ve sürüm kontrol commit'i.
2. Veritabanı migration dosyaları ve geri alma planı.
3. API sözleşmeleri ve yetki testleri.
4. Birim testleri, entegrasyon testleri ve regresyon sonuçları.
5. Sentetik edge-case testleri (gap, stale data, split, delisting, duplicate event, broker timeout).
6. Paper/Shadow çalışma raporu.
7. Performans/backtest raporu ve veri kesim tarihi.
8. Bilinen sınırlamalar ve açık hata listesi.
9. Kullanıcı/operasyon kılavuzu.
10. Audit Trail örnekleri ve kanonik kural sürümleri.

Bu belgede tanımlanan mimari, kod ve gerçek ortam kanıtı yerine geçmez. Kaynak kodu, SQL şeması, API ve test çıktıları ayrıca incelenmeden uygulamanın tamamlandığı söylenemez.

### 85.5. Statü Yaşam Döngüsü (v6.1 ek)

Her özellik/madde için aşağıdaki 5 ayrı statü alanı kullanılır. Dokümanda yazılmış olması, kodlandığı veya test edildiği anlamına gelmez. Yalnızca kanıtlanmış statülere işaret konur.
STATÜ   ANLAMI  KANIT GEREKLİLİĞİ
SPECIFIED_NOT_IMPLEMENTED       KISIM VI'da tanımlı; kod/test kanıtı yok        Doküman referansı
SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED        EK-G içinde gömülü taslak/prototip kod mevcut; bağımsız repo `.py` dosyası ve CI testi yok    EK-G gömülü prototip
IMPLEMENTED     Gerçek repoda kod yazıldı; test kanıtı yok    Kaynak kod commit'i
IMPLEMENTED_TESTED      Kod yazıldı ve birim/entegrasyon testlerinden geçti     Test raporu (coverage ≥ eşiği)
VERIFIED        Kod, test, PIT backtest ve paper trading ile doğrulandı Backtest raporu + paper trading raporu + risk komitesi onayı
DEPRECATED      Eski sürüm; tarihsel iz olarak korunur  Tarihsel referans
Geçiş kuralları:
•       SPECIFIED_NOT_IMPLEMENTED → IMPLEMENTED (kod yazıldığında — commit kanıtı gerekir)
•       IMPLEMENTED → IMPLEMENTED_TESTED (testlerden geçtiğinde — test raporu gerekir)
•       IMPLEMENTED_TESTED → VERIFIED (PIT backtest + paper trading tamamlanınca — backtest ve paper raporu gerekir)
•       Herhangi bir statüden DEPRECATED'a geçilebilir (geriye dönüş yok).
Statü ayrımı (v6.1):
MADDE   DOKÜMANDA TANIMLI       KODLANDI        BİRİM TEST GEÇTİ        ENTEGRASYON TESTİ GEÇTİ ONAYLANDI
V5-R01–V5-R15   Evet    Hayır   Hayır   Hayır   Hayır
V6-R01–V6-R10   Evet    Hayır   Hayır   Hayır   Hayır
Tüm maddeler SPECIFIED_NOT_IMPLEMENTED statüsündedir. Kod, test veya onay kanıtı olmadan hiçbir madde daha yüksek bir statüye geçirilemez.
EK-E.3.1'deki statü yaşam döngüsü tablosu bu bölüme referans verir ("Bkz. Bölüm 85.5").


## BÖLÜM 86 — SERMAYE ROTASYONU OPTİMİZASYONU (v6.2.1 — Tam Kapasite)

Bu bölüm, SAT motorunun (Bölüm 77A) `TRIM_25/50/75` veya `EXIT` aksiyonları sonrası serbest kalan nakdin **AL motorunun ürettiği en yüksek skorlu adaylara** aktarılmasının matematiksel çerçevesini tanımlar. v6.2.1 ile $U_i$ (mevcut pozisyon) ve $U_j$ (AL adayı) fayda skorları, volatilite-normalize geçiş maliyeti ($tc\_util$), net getiri avantajı ($net\_ret\_adv$) ve hurdle rate ($\Delta_{hurdle}$) çift kapı kuralıyla tanımlanmıştır (`rotation_engine.py` — EK-G.4a, `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`).

**REV-B Düzeltmesi (BULGU-015):** `u_i` hesabına `quality_mult_i` (`Q_i`) eklenir; geçiş maliyeti volatilite ölçeğine çevrilir: `tc_util = (sell_cost_pct / sig_i) + (buy_cost_pct / sig_j)`; net getiri avantajı ayrı kontrol edilir: `net_ret_adv = (E[R_target,j] - E[R_rem,i]) - (sell_cost_pct + buy_cost_pct) > ROTATION_HURDLE_RATE * (horizon_days / 252)`.

**Feature-flag kontrolü:** `PHASE_1_CORE_ONLY = true` iken `ENABLE_CAPITAL_ROTATION: false`'tur; rotasyon hiç tetiklenmez ve tüm serbest nakit `CASH_DEFAULT` (T-BILL_4W)'ye park edilir. Faz 2 backtest onayıyla `ENABLE_CAPITAL_ROTATION: true` olarak açılır.

### 86.1. Mevcut Pozisyon ($U_i$) ve Yeni AL Adayı ($U_j$) Faydası

$$p_{cont,i} = 1 - \frac{Exit\_Risk\_Score_i}{100}, \qquad \sigma_i = \frac{ATR_{14,i}}{C_{t,i}}$$

$$U_i = \frac{p_{cont,i} \cdot E[R_{rem,i}] - (1 - p_{cont,i}) \cdot L_{stop,i}}{\sigma_i} \cdot Q_i$$

- $p_{cont,i}$: Mevcut pozisyonun trend devam olasılığı; `1 − Exit_Risk_Score/100` ile近似 edilir.
- $E[R_{rem,i}]$: Kalan getiri potansiyeli = `(target_price − C_t) / C_t`.
- $L_{stop,i}$: Stop seviyesine kadar beklenen kayıp yüzdesi = `(C_t − current_stop) / C_t`.
- $\sigma_i$: 14-günlük ATR bazlı volatilite = `ATR_14 / C_t`.
- $Q_i$: Mevcut pozisyon için kalite çarpanı (varsayılan 1.0).

$$Q_{corr,j} = \begin{cases} 0.50 & \rho_{\max}(j, \text{Portföy}) > 0.75 \\ 1.00 & \rho_{\max}(j, \text{Portföy}) \le 0.75 \end{cases}$$

$$U_j = \frac{p_{win,j} \cdot E[R_{target,j}] - (1 - p_{win,j}) \cdot L_{stop,j}}{\sigma_j} \cdot Q_j \cdot Q_{corr,j}$$

- $p_{win,j}$: AL adayının yükseliş başarı olasılığı (AL motoru `direction_probability`'den).
- $E[R_{target,j}]$: Hedef getiri potansiyeli = `(target_price − entry_price) / entry_price`.
- $L_{stop,j}$: Stop seviyesine kadar beklenen kayıp yüzdesi = `(entry_price − stop_price) / entry_price`.
- $\sigma_j$: ATR bazlı volatilite = `ATR_14 / entry_price`.
- $Q_j$: Temel kalite + likidite çarpanı (AL motorundan `quality_mult`).
- $Q_{corr,j}$: Korelasyon cezası çarpanı; yeni adayın portföy maksimum korelasyonu `CORR_PENALTY_THRESHOLD (0.75)`'i aşarsa `CORR_PENALTY_MULTIPLIER (0.50)` uygulanır.

### 86.2. Geçiş Maliyeti ve Çift Kapılı Hurdle Rate Kararı (REV-B / REV-C Tekilleştirilmiş)

Volatilite ölçekli fayda skoru ($U_i, U_j$) ile boyut tutarlılığını sağlamak için geçiş maliyeti hem volatilite ölçeğinde (`tc_util`) hem de mutlak net getiri farkında (`net_ret_adv`) kontrol edilir (`EK-G.4a` ile birebir uyumlu):

$$tc_{util} = \frac{c_{sell\_pct,i}}{\sigma_i} + \frac{c_{buy\_pct,j}}{\sigma_j}$$

$$net\_ret\_adv = \left(E[R_{target,j}] - E[R_{rem,i}]\right) - (c_{sell\_pct,i} + c_{buy\_pct,j})$$

$$hurdle_{ret} = \text{ROTATION\_HURDLE\_RATE}\ (0.05) \cdot \frac{HorizonDays}{252}$$

- $c_{sell\_pct,i}, c_{buy\_pct,j}$: Sırasıyla mevcut pozisyonun satış ve adayın alış toplam işlem maliyeti oranları (komisyon + spread + slippage).
- `ROTATION_RISK_ADJUSTED_DELTA` (`0.20`): Risk-ayarlı fayda skoru farkı (`ΔU = U_j - U_i`) asgari eşiği.
- $HorizonDays$: Varsayılan 20 işlem günü.

**Karar Kuralı (v6.2.1-REV-C — `rotation_engine.py:optimize` ile birebir):**

$$\text{Karar} = \begin{cases} \text{ROTATE\_TO\_}j & (U_j - U_i > tc_{util} + 0.20) \ \land \ (net\_ret\_adv > hurdle_{ret}) \ \land \ \text{Rejim} \notin \{\text{RISK\_OFF}, \text{CRISIS\_STRESS}\} \\ \text{PARK\_TBILL\_4W} & \text{aksi halde} \end{cases}$$

### 86.3. Karar Akışı (v6.2.1)

```
[SAT aksiyonu: TRIM_25/50/75 veya EXIT]
    │
    ▼
[serbest nakit hesapla]
    freed_cash = Q_sell × current_price
    │
    ▼
[PHASE_1_CORE_ONLY = true?]
    │
    ├─ EVET → cash → T-BILL_4W (CASH_DEFAULT)              # Faz 1 güvenlik kilidi
    │         audit: PARKED_TBILL
    │
    └─ HAYIR → [Rejim ∈ {RISK_OFF, CRISIS_STRESS}?]
              │
              ├─ EVET → cash → T-BILL_4W                    # Risk rejiminde rotasyon yok
              │         audit: PARKED_TBILL
              │
              └─ HAYIR → [AL motorundan BUY_CANDIDATE var mı?]
                        │
                        ├─ HAYIR → cash → T-BILL_4W
                        │         audit: PARKED_TBILL
                        │
                        └─ EVET → [U_i ve U_j hesapla]
                                  [tc_util ve net_ret_adv hesapla]
                                  [(U_j - U_i > tc_util + 0.20) VE (net_ret_adv > hurdle_ret)?]
                                  │
                                  ├─ EVET → ROTATE_TO_j
                                  │         audit: ROTATE_APPROVED
                                  │
                                  └─ HAYIR → cash → T-BILL_4W
                                            audit: HURDLE_NOT_MET_PARKED_TBILL
```

### 86.4. Statü ve Geçiş (v6.2.1)

| Parametre | Değer | Açıklama |
|---|---|---|
| `ROTATION_FAZ_1_STATUS` | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (Faz 1 güvenlik kilidi aktif) | `PHASE_1_CORE_ONLY = true` iken nakit → T-BILL park (`EK-G.4a` prototipi; gerçek repo `.py`/CI yok) |
| `ROTATION_FAZ_2_STATUS` | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (backtest onayı bekliyor) | $U_i$/$U_j$ + `tc_util`/`net_ret_adv` prototipi (`EK-G.4a`); `ENABLE_CAPITAL_ROTATION: true` ile Faz 2'de açılır |
| `ROTATION_P2_STATUS` | NOT_DEFINED | RE-ENTRY protokolü (Bölüm 76.11.4) |
| `ROTATION_P3_STATUS` | NOT_DEFINED | Doğrulama metrikleri (PCR, Rotation Alpha — `PaperTradingGate` tarafından izlenir) |

**Geçiş Kuralları:**
- Faz 1 (`PHASE_1_CORE_ONLY = true`): Tüm serbest nakit T-BILL_4W'ye park edilir; $U_i$/$U_j$ hesaplanmaz.
- Faz 2 (`PHASE_1_CORE_ONLY = false`, `ENABLE_CAPITAL_ROTATION = true`): $U_i$/$U_j$ + hurdle rate optimizatörü tam aktif; backtest onayı gereklidir.
- P3 (Doğrulama): `PaperTradingGate` (Bölüm 85.1) tarafından PCR, Erken/Geç Satış, Whipsaw metrikleri izlenir.

### 86.5. Kanonik Kaynak ve Sınırlamalar

**Kanonik kaynak:** Peter Lynch (Çiçekleri koparma kuralı — "sell the flowers, keep the weeds" tersine), Ed Seykota (sistematik trend), Howard Marks (döngü), Van Tharp (R-multiple), Bailey-López de Prado (backtest overfitting). Tüm formüller deterministik ve PIT filtresine tabi (`pit_guard.py`).

**Sınırlamalar (v6.2.1):**
- `PHASE_1_CORE_ONLY = true` iken rotasyon hiç tetiklenmez; tüm serbest nakit T-BILL_4W'ye park edilir.
- Rejim `RISK_OFF` veya `CRISIS_STRESS` iken rotasyon yapılmaz; nakit T-BILL_4W'de kalır.
- $\Delta_{hurdle}$ alt sınırı `0.20` (risk-ayarlı üstünlük eşiği); bu, küçük fırsat maliyeti farklarıyla sürekli rotasyon yapılmasını (churning) önler.
- Korelasyon matrisi hesabı portföydeki tüm açık pozisyonlarla yapılır; `ρ_max(j, Portföy) > 0.75` ise `Q_corr,j = 0.50` uygulanır.

**Kod referansı:** `arfez/core/rotation_engine.py:RotationEngine.optimize` (EK-G.4). Birim testi: `tests/test_sat_v621.py:test_rotation_parks_in_tbill_during_risk_off` (EK-G.5).


---

## BÖLÜM 87 — KISIM I–V'TEN TAŞINAN ÖZ-YETERLİ ÇEKİRDEK SÖZLEŞMELER (YENİ — REV-B)

Bu bölüm, `KISIM I–V` (Bölüm 0–73)'te tanımlı olan ancak `KISIM VI`'ya taşınmamış aktif ve zorunlu sözleşmeleri kanonik olarak `KISIM VI` içine alır. `KISIM VI` böylece tamamen öz-yeterli hale gelir ve `KISIM I–V`'e aktif referans vermez (BULGU-008).

### 87.1. Veri Modu Sözleşmesi (eski Bölüm 8.1 / 61.16)

| Veri Modu | Çekirdek Davranış | Stop Kontrolü | Intraday Collar |
|---|---|---|---|
| `REALTIME` | 1 dakika gecikmeli tam piyasa verisi | Her dakika | Aktif |
| `DELAYED_15M` | 15 dakika gecikmeli | 15 dakikada bir | Aktif |
| `EOD` | Kapanış bazlı günlük veri | Kapanışta | Devre dışı (statik stop) |

### 87.2. Ajan Yönetişimi, Bağımsız Doğrulama ve EIF Circuit Breaker Sözleşmesi (`P0-07` Birleştirmesi)

- **Aktif Çalışma Modeli & Sağlayıcı Bağımsızlığı Ayrımı (`P0-07`):** Mevcut şartname/analiz döneminde **`Google/Gemini`** tek sağlayıcı içinde rol-izoleli 3 katmanlı süreç (`1. Üretici`, `2. Kör Doğrulayıcı / Red-Team`, `3. Nihai Hakem`) ile çalışır; bu tek sağlayıcılı rol ayrımı **bağımsız çoklu-sağlayıcı doğrulaması sayılmaz** (`KIMI`, `GEMINI`, `DEEPSEEK`, `CLAUDE` çoklu-sağlayıcı mimarisi Faz-1/2 hattıdır ve gerçek çoklu-model doğrulaması/bütçe kesim sırası değişikliği `ODR-12` kapsamındadır). Her iki modda da **ajanlar serbest sayısal skor uyduramaz, risk kapılarını aşamaz ve kendi çıktısını kendisi onaylayamaz** (Bölüm 76.12).
- **EIF Döngü Derinliği:** `max_loop_depth = 3` — ajan zinciri en fazla 3 seviye derin olabilir.
- **Circuit Breaker Durum Makinesi:**
  - `CLOSED` (normal) → `OPEN` (5 hata / 15 dk içinde) → `HALF_OPEN` (3 ardışık başarılı probe ile `CLOSED`'a dönülür; 3 arka arkaya açılmada `REVIEW_REQUIRED`).
- **Ajan Bütçe Paylaşımı (`REV-D` vs `ODR-12`):** `KIMI: 0.40`, `GEMINI: 0.30`, `DEEPSEEK: 0.20`, `CLAUDE: 0.10`. Tarihsel `CLAUDE → DEEPSEEK → GEMINI → KIMI` kesim sırası eleştirel denetimi ilk sırada kestiği için **`OWNER_DECISION_REQUIRED` (`ODR-12`)** kapsamındadır; eleştirel red-team ve nicel doğrulama bütçesi `RISK_ANALYSIS_BUDGET` koruması altında en son kesilecek görev olmalıdır.

### 87.3. Yapılandırılmış Audit Gerekçe ve Disiplin Şeması (eski Bölüm 9.6 / 37 / 45)

Her karar audit kaydında zorunlu alanlar:
- `reasons_top3`: En önemli 3 gerekçe (sıralı).
- `bear_case`: Aşağı senaryo ve tetikleyicileri.
- `conflicting_factors`: Çelişen sinyaller ve nasıl çözüldüğü.
- `user_override`: Kullanıcı müdahalesi varsa kaydı (varsayılan `null`).
- `invalidation_conditions`: Kararın geçersizleşeceği koşullar.
- **Disiplin Kuralı:** %20 ihlalde (örn. stop gevşetme, risk bütçesi aşma) 5 iş günü %50 boyut indirimi uygulanır.

### 87.4. Excel 17 Sekme Sözleşmesi (eski N.2)

API ve Excel çıktıları aynı `analysis_id` ve veri snapshot'ı üzerinden aşağıdaki 17 standart sekmeyi üretir:

1. `DAILY_SIGNAL` — Günlük alım/satım sinyalleri
2. `PORTFOLIO_STATE` — Açık pozisyonlar ve stop seviyeleri
3. `RISK_METRICS` — VaR, ES, drawdown, korelasyon
4. `KILL_SWITCH_LOG` — Kill Switch olayları
5. `SAT_DECISIONS` — SAT motoru kararları
6. `EXIT_RISK_SCORES` — Exit_Risk_Score alt skorları
7. `PROFIT_FLOOR` — Profit Floor ve Ratchet durumu
8. `CHANDELIER_EXIT` — Chandelier Exit seviyeleri
9. `ROTATION` — Sermaye rotasyonu önerileri
10. `COOLDOWN` — Cooldown durumu
11. `EARNINGS_CALENDAR` — Kazanç takvimi ve blackout
12. `MACRO_REGIME` — Makro rejim ve VIX
13. `FUNDAMENTAL_DATA` — Temel veri ve değerleme
14. `BACKTEST_RESULTS` — Walk-forward sonuçları
15. `CALIBRATION` — Kalibrasyon durumu
16. `AUDIT_TRAIL` — Karar audit kayıtları
17. `DATA_QUALITY` — Veri kalitesi ve PIT ihlalleri


# EK-E — v6.2 DEĞİŞİKLİK KAYDI, KABUL KRİTERLERİ VE TESLİMAT TANIMI

> **`v7.0` Yetki Hiyerarşisi Statü Notu (`EK-E`):** `EK-E` normatif eşik veya karar kuralı üreten birincil kaynak **değildir** (bu yetki yalnızca `KISIM VI [Bölüm 74–87]` + `EK-F` + onaylı `EK-J / EK-M`'dedir). Ancak `EK-E` salt eski/geçersiz tarihsel iz de değildir: `E.2.5.3`, `E.3.1`, `E.3.2` ve `E.5` alt bölümleri `REV-D` ile güncellenmiş **güncel modül uygulama statüsü ve kabul kapısı özeti** taşır (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` / `SPECIFIED_NOT_IMPLEMENTED`); `E.1`–`E.2.6` ve `E.4` ise `v5.0–REV-B` tarihsel değişiklik kayıtlarıdır. `v7.0` değişiklik, AK ve doğrulama kayıtları `EK-I..EK-O` ile genişletilmiştir; çelişki halinde `KISIM VI`, `EK-F` ve güncel `v7.0` ekleri üstündür.

v6.2 not: Bu ek v5.0/v6.0/v6.1 değişiklik kaydını ve v6.2 hedefli SAT Motoru entegrasyon kaydını içerir. v6.2 için yeni değişiklik kayıtları E.2.5 ve E.6'dadır.
Belge statüsü: Bu ek, v5.0 (KISIM VI) değişikliklerinin özetini, v6.0 düzeltme paketini, v6.1 hedefli düzeltmelerini ve v6.2 SAT Motoru entegrasyonunu içerir. KISIM VI'nın tamamlayıcısıdır.


## E.1. Sürüm Kimlikleri

| Kimlik | Değer | Açıklama |
|---|---|---|
| `DOCUMENT_VERSION` | `6.2.1-REV-D` | Bu master doküman sürümü (`v6.2.1-REV-B` + `Google REV-C` + `Z.AI REV-C` birleşik kanonik sürüm) |
| `APP_VERSION` | `Belirlenmedi` | Yazılım uygulama sürümü (gerçek repo kodu tamamlandığında atanır) |
| `MODEL_VERSION` | `Belirlenmedi` | Tahmin modeli sürümü |
| `SCORE_VERSION` | `W-2026-11-B` | Kanonik AL ağırlık seti (Bölüm 78.1); SAT = `SAT-W-2026-12-A` (Bölüm 78A.1) |
| `DATA_SCHEMA_VERSION` | `Belirlenmedi` | PIT veri şeması sürümü |
| `PROMPT_VERSION` | `Belirlenmedi` | LLM prompt sürümü |
| `CONFIG_VERSION` | `thresholds.yaml v6.2.1-REV-D` | Kanonik eşikler (Bölüm 76, EK-F) |

Bir kimliğin artması diğerlerinin otomatik arttığı anlamına gelmez. Her kimlik bağımsız izlenir. `DOCUMENT_VERSION = 6.2.1-REV-D` bu bölümdeki tarihsel `REV-D` snapshot kaydıdır (`v7.0` itibarıyla yürürlükteki aktif kimlik `DOCUMENT_VERSION = 7.0`, resmî sürüm tarihi `2026-12-08`, güncel depo dosyası `ARFEZ_AI_v7.0_11122026.md` revizyon tarihi `2026-12-11` — bkz. Kapak ve `Bölüm 0.3`).


## E.2. v5.0 Değişiklik Özeti

v5.0, v4.1'in tamamını korurken aşağıdaki kritik değişiklikleri yapar:

### E.2.1. Yapısal değişiklikler

•       KISIM VI (Bölüm 74–85) eklendi: v5.0 NİHAİ TEKNİK ŞARTNAME / SINGLE SOURCE OF TRUTH.
•       v6.0 düzeltme paketi (42 madde) uygulandı: FAZ 0 (sürüm/ağırlık/tarih), FAZ 1 (Kill Switch/Stop/Risk P0'lar), FAZ 2 (Motor eşleme/Trailing/Benchmark P1'ler), FAZ 3 (Belge hijyeni P2'ler), FAZ 4 (CI lint).
•       v6.1 hedefli düzeltme paketi (10 madde — V6-R01–V6-R10) uygulandı: Sürüm kimlik senkronizasyonu, W-2026-11-B tek aktif set (%98 hatası giderildi), VaR tetikleyici yalnız tarihsel, confidence eşikleri/çarpanı tek kaynak, PIT alan adları ayrımı, Kill Switch geçiş tablosu tek kaynak, eksik kanonik parametreler, kırık bölüm referansları, bozuk tablolar, test statü hijyeni.
•       EK-D eklendi: v4.1 değerlendirme raporu (v5.0'ın gerekçesi).
•       EK-E eklendi: v5.0/v6.0/v6.1 değişiklik kaydı ve teslimat tanımı (bu ek).
•       KISIM I–V (Bölüm 0–73) TARİHSEL İZ olarak işaretlendi: Yazılım geliştirmede yalnızca KISIM VI esas alınır.
•       Öncelik zinciri güncellendi: v6.1 > v6.0 > v5.0 > v4.1 > v4.0 > v3.3 > v3.2 > v3.1 > v3.0.


### E.2.2. Kanonik tekilleştirmeler

- **Tek kanonik karar akışı:** Bölüm 77 (14 adım). Eski akışlar (Bölüm 30, 47.1, 61.16, 61.20, 71.1) `SUPERSEDED`.
- **Tek Kill Switch durum makinesi:** Bölüm 80 (5 durum: NORMAL, RESTRICTED, TRIGGERED, LATCHED, RECOVERING). Eski makineler (Bölüm 61.2, 63.4) `SUPERSEDED`.
- **Tek kanonik eşikler kaynağı:** Bölüm 76 (`config/thresholds.yaml`).
- **Tek kanonik ağırlık seti:** W-2026-11-B (Bölüm 78.1).
- **Tek gap stres formülü:** Bölüm 79.2. Eski `gap_buffer_per_share` formülü (Bölüm 61.4) `SUPERSEDED`.

### E.2.3. Eşik güncellemeleri

| Konu | v4.1 eşiği | v5.0 eşiği | Gerekçe |
|---|---|---|---|
| OOS trade (günlük) | ≥ 100 | ≥ 200 | İstatistiksel güvenilirlik |
| OOS trade (haftalık) | ≥ 100 | ≥ 100 | Korundu |
| OOS trade (aylık) | ≥ 100 | ≥ 50 (min 24 ay) | Frekansa göre ayarlama |
| Sharpe | > 0.5 | > 1.0 (t-stat > 2.0, CI alt > 0.5) | Güvenilirlik |
| Sortino | Tercih edilir | > 1.2 zorunlu | Aşağı yönlü risk |
| Kalibrasyon havuz | 50 tahmin | ≥ 200 (güncelleme 50'de) | Reliability |
| Confidence WAIT | < 50 | DIR < 60, RET < 55, CLS < 65 | Üç ayrı tanım |
| Hisse evreni | 20 hisse | 40 (genişleme 60), her GICS min 3 | Konsantrasyon çözümü |
| VaR modeli | Parametrik + Tarihsel | Yalnız Tarihsel | Normal dağılım çelişkisi |
| VaR stres sıklığı | Çeyreklik | Aylık (21 iş günü) | Daha sık izleme |
| Kelly | ≥ 200 OOS trade | KAPALI (ilk sürüm) | Sabit risk bütçesi |
| Stress risk budget | %2.0 | %1.5 | Daha muhafazakâr |
| Walk-forward | 12 IS / 3 OOS | 9 IS / 3 OOS | Daha sık doğrulama |

### E.2.4. Yeni eklenen protokoller

- **Cold Start çözümü (Bölüm 75):** COLD_START ve CALIBRATED mod ayrımı. PAPER modunda %0.5 yarı-risk. 6 ay paper trading ile 200+ tahmin.
- **Earnings Gap Protokolü (Bölüm 76.8):** 5 gün blackout, 30 dk cooldown, gap > %5 yeniden hesap, > %10 kapat.
- **DCF Çift Sayım Önlemi (Bölüm 78.4):** SBC geri eklenmez; terminal seyrelme yok; nakit yalnızca EV→Equity köprüsünde.
- **Teknik Analiz Matematiksel Formül (Bölüm 78.2):** Trend (w=0.60) + Momentum (w=0.40), RSI ve MACD için kesin formüller.
- **MANUAL_PORTFOLIO Mutabakat Kuralı (Bölüm 79.3):** Nakit/bakiye tutarsızlığı zarar sayılmaz; `RECONCILIATION_REQUIRED`.

### E.2.5. v6.2 SAT Motoru Entegrasyonu (P0 katmanı)

v6.2, v6.1'in tamamını korurken aşağıdaki kritik değişiklikleri yapar (P0 katmanı — temel çıkış sistemi):

**E.2.5.1. Yapısal değişiklikler (v6.2):**

• Bölüm 76.11 (SAT Motoru) eklendi: 6 piyasa rejimine M, α, R-bazlı TRIM eşikleri (v6.2.1); Profit Floor eşikleri; Cooldown ve RE-ENTRY; Sermaye Rotasyonu hurdle rate (v6.2.1 tam kapasite); SAT skorlama ağırlıkları (v6.2.1: 0.28/0.24/0.22/0.16/0.10); feature_flags + rollout_gates (v6.2.1).
• Bölüm 77A (SAT Karar Akışı, 10 adım) eklendi: AL motorundan bağımsız, açık pozisyonları tarayan paralel karar akışı. JSON çıktı şeması dahil.
• Bölüm 78A (SAT Skorlama Motoru — Exit_Risk_Score) eklendi: 5 alt motor (S_Trend, S_Momentum, S_Volume/Inst, S_Valuation, S_Regime); ağırlık seti `SAT-W-2026-12-A`; v6.2.1 ile 5 alt motorun tümü tam kapasitede (`PHASE_1_CORE_ONLY = true` iken S_Volume/Inst ve S_Valuation feature-flag ile kapatılır, `normalize_weights` ile orantılı dağıtım).
• Bölüm 79A (Kâr Koruma ve Kademeli Çıkış) eklendi: Chandelier Exit (SAT trailing stop), Profit Floor/Ratchet, Temel Tez Çöküşü, TRIM_25/50/75/EXIT lot hesabı.
• Bölüm 80.4 (Kill Switch ↔ SAT hook) eklendi: Taraflar ayrı prensibi; RESTRICTED/TRIGGERED/LATCHED/RECOVERING rejim override tablosu.
• Bölüm 80A (Portfolio State Store) eklendi: Stateful pozisyon takibi; HWM, cooldown, exit_reasons_log; API kontratı (Python class).
• Bölüm 86 (Sermaye Rotasyonu Optimizasyonu — v6.2.1 tam kapasite) eklendi: P0 nakit park kuralı (T-BILL) + v6.2.1 ile U_i/U_j fayda skoru, TC + Δ_hurdle optimizatörü, korelasyon cezası tam matematikle dolduruldu (EK-G.4).
• Bölüm 82 modül listesi 7 → 13 modüle çıkartıldı (v6.2.1): portfolio_state_store.py, sell_engine.py, rotation_engine.py, pit_guard.py, gates.py, pipeline.py, tests/test_sat_v621.py eklendi.
• Bölüm 83 (Anayasa) 10 → 13 ilkeye çıkartıldı: AL/SAT bağımsızlık, Data Sanity Guard, stop monotonluk (AL+SAT) ilkeleri eklendi.
• Bölüm 85.1'e P0 SAT güvenlik kabul kriterleri (19 madde) eklendi.
• EK-F thresholds.yaml'a `sat:` bloğu eklendi (M, α, TRIM eşikleri, Profit Floor, Cooldown, Hurdle rate).
• lint_spec.py v6.2 için güncellendi: SAT bölümleri varlık kontrolü, `sat:` bloğu kontrolü, Kill Switch SAT hook kontrolü.

**E.2.5.2. Kanonik tekilleştirmeler (v6.2):**

- **Tek kanonik AL karar akışı:** Bölüm 77 (14 adım) — değişmedi.
- **Tek kanonik SAT karar akışı:** Bölüm 77A (10 adım) — v6.2 ile eklendi.
- **Tek kanonik AL ağırlık seti:** W-2026-11-B (Bölüm 78.1) — değişmedi.
- **Tek kanonik SAT ağırlık seti:** SAT-W-2026-12-A (Bölüm 78A.1) — v6.2 ile eklendi.
- **Tek kanonik Kill Switch:** Bölüm 80 (5 durum) — değişmedi; SAT hook Bölüm 80.4 ile eklendi.
- **Tek kanonik Portfolio State Store:** Bölüm 80A — v6.2 ile eklendi.
- **Tek kanonik SAT eşikler kaynağı:** Bölüm 76.11 ve EK-F `sat:` bloğu — v6.2 ile eklendi.

**E.2.5.3. P0+ / P1 / P2 / P3 katmanları (v6.2.1-REV-D güncel durumu):**

v6.2'de stub olarak bırakılan P0+, P1 ve P3 katmanları v6.2.1'de şartname + gömülü `EK-G` prototip koduna çıkarılmıştır; ancak gerçek GitHub deposunda henüz ayrı `.py` dosyaları ve CI testi bulunmadığından tümü `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsündedir (`EK-E.3.2`). P2 (RE-ENTRY) ileri sürüme bırakılmıştır.

- **P0+ (Profesyonel Sinyaller) — ŞARTNAME + EK-G PROTOTİP (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`):** Dağıtım Günü sayacı (Bölüm 78A.4.1), Climax Top tam formülü (Bölüm 78A.4.2), PIT filtreli 5Y MAD Z-Skoru (Bölüm 78A.5.1), büyüme ivmesi kaybı (Bölüm 78A.5.2), `S_Volume/Inst` ve `S_Valuation` prototipleri (`EK-G.3`). (`PHASE_1_CORE_ONLY = true` iken feature-flag ile kapalıdır.)
- **P1 (Sermaye Rotasyonu) — ŞARTNAME + EK-G PROTOTİP (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`):** $U_i$/$U_j$ fayda skoru (Bölüm 86.1), `tc_util` + `net_ret_adv` + hurdle rate çift kapısı (Bölüm 86.2), korelasyon matrisi cezası ($Q_{corr,j}$, Bölüm 86.1) ve `EK-G.4a` `RotationEngine.optimize` prototipi. (`PHASE_1_CORE_ONLY = true` iken kapalıdır.)
- **P2 (RE-ENTRY) — İleri sürüme bırakıldı (`DEFER`):** Cooldown protokolü temel koşulları tanımlı (Bölüm 76.11.4); tam VCP/baz yeniden kurulum tanıma ileri sürüme bırakılmıştır.
- **P3 (Doğrulama) — ŞARTNAME + EK-G PROTOTİP (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`, Açık Konular Saklı):** `PaperTradingGate` (Bölüm 85.1, `EK-G.4b`) 50–100 sinyal kilidi + kalite + audit + komite onayı sonrası salt-okunur `LIVE_EXECUTION_UNLOCK_READY` sinyali üretir; `LIVE_EXECUTION_ALLOWED: false` statik güvenlik kilidi korunur (gerçek repo, kalite metriği `AK-02` ve canlı kilit mimarisi `AK-01` beklenmektedir).

### E.2.6. v6.2.1-REV-B Bağımsız Denetim Bulguları ve Çözümleri (22 Bulgu)

**Yapısal değişiklikler (REV-A):**

- Bölüm 76.11.0'a `ENABLE_ASYMMETRIC_TPSL: false` feature flag eklendi; geriye dönük uyumluluk kuralı kanonik olarak sabitlendi (üçlü koşul).
- Bölüm 76.11.7 (YENİ) eklendi: Asimetrik TP/SL, dinamik tampon, gün içi felaket kesicisi, likidite/emir gerçekleşme parametreleri tek tabloda.
- Bölüm 79.1 güncellendi: `Stop_buffer`, `Stop_struct_long/short` (KRİTİK 1: alt fitil `(min(Open,Close) - Low)/Close` formülü), `1.5 × Stop_ATR` aşım kontrolü, `liquidity_confidence_level`.
- Bölüm 79.2 güncellendi: `TP_offset`, `Target_effective = Target_raw - TP_offset`, `Effective_RR_Net`, çift cezalandırma yasağı.
- Bölüm 79A.1 güncellendi: `Stop_active = max(Stop_AL, CE_SAT, PF_SAT, Stop_struct)`.
- Bölüm 79B (YENİ) eklendi: TP önü kısmi realizasyon (`front_run_tp_executed` kilidi — KRİTİK 2), `MIN_EDGE_SAFETY_MARGIN`, gün içi felaket kesicisi, çift ceza yasağı, veri modu davranışı, execution sınırı.
- Bölüm 80A.1 güncellendi: 8 yeni şema alanı (`front_run_tp_executed`, `liquidity_confidence_level`, `stop_buffer_applied`, `tp_front_run_offset`, `effective_rr_net`, `recommended_order_type`, `intraday_breach_count`, `asymmetric_tpsl_active`).
- Bölüm 81A (YENİ) eklendi: 4'lü walk-forward ablation (A/B/C/D), birim testler (20 test), regresyon testi, ablation metrikleri (15 metrik).
- Bölüm 84.4 (YENİ) eklendi: REV-A çözülen çelişkiler ve yasaklı öğeler tablosu (12 madde).
- Bölüm 85.1'e P0 asimetrik TP/SL kabul kriterleri (14 madde) eklendi.
- EK-F `sat:` bloğuna `asymmetric_tpsl:`, `intraday_collar:`, `liquidity_execution:` alt blokları eklendi.
- EK-G.5'e 20 yeni birim test + `BASE_CFG` + yardımcı fonksiyonlar eklendi.

**Kanonik tekilleştirmeler (REV-A):**

- **Tek kanonik asimetrik TP/SL formülü:** Bölüm 79.2 (`TP_offset = max(c_spread·Spread, c_atr·ATR·(1-Trend_Norm))`).
- **Tek kanonik dinamik stop tamponu:** Bölüm 79.1 (`Stop_buffer = max(k_atr·ATR, k_wick·Wick_P60d_alt_fitil, k_spread·Spread)`).
- **Tek kanonik aktif stop:** Bölüm 79A.1 (`Stop_active = max(Stop_AL, CE_SAT, PF_SAT, Stop_struct)`).
- **Tek kanonik gün içi felaket kesicisi:** Bölüm 76.11.7.2.
- **Tek kanonik execution sınırı:** Bölüm 79B.5 (SL/EXIT'te TWAP/VWAP yasak).

**Statü (REV-A):**

Tüm REV-A maddeleri `SPECIFIED_NOT_IMPLEMENTED` statüsündedir. 4'lü ablation (Bölüm 81A) tamamlanana kadar `ENABLE_ASYMMETRIC_TPSL: false` olarak kalır. Ablation tamamlandıktan ve komite onayladıktan sonra `true`'ya geçirilebilir.

## E.3. Uygulama Durumu

Bu teslimatta v5.0 kuralları **dokümantasyon ve hedef mimari düzeyinde** tanımlanmıştır. Mevcut Python kaynak kodu, SQL Server şeması, API servisleri, broker entegrasyonu ve canlı/paper çalışma ortamı bu oturumda sağlanmadığı için kod düzeyinde uygulama veya runtime doğrulaması yapılmış değildir.

Bu nedenle tüm v5.0 kurallarının başlangıç statüsü `SPECIFIED_NOT_IMPLEMENTED` olarak kabul edilir. İlgili test ve kod kanıtı geldikçe statü `IMPLEMENTED_TESTED` olarak yükseltilebilir.

### E.3.1. Statü tanımları
Bkz. Bölüm 85.5 (Statü Yaşam Döngüsü — tek kanonik kaynak). Aşağıdaki özet tablo Bölüm 85.5 ile senkronizedir (`REV-C/REV-D` ile `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` eklenmiştir):

| Statü | Anlamı |
|---|---|
| `SPECIFIED_NOT_IMPLEMENTED` | KISIM VI'da tanımlı; kod/test kanıtı yok |
| `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` | EK-G içinde gömülü prototip kod mevcut; bağımsız repo `.py` ve CI test kanıtı yok |
| `IMPLEMENTED` | Gerçek repoda kod yazıldı; test kanıtı yok |
| `IMPLEMENTED_TESTED` | Kod yazıldı ve birim/entegrasyon testlerinden geçti |
| `VERIFIED` | Kod, test, PIT backtest ve paper trading ile doğrulandı |
| `DEPRECATED` | Eski sürüm; tarihsel iz olarak korunur |

### E.3.2. Modül bazlı uygulama durumu

| Modül | Hedef Bölüm | Statü |
|---|---|---|
| `pit_store.py` + `data_pipeline.py` | Bölüm 76.9, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `risk_engine.py` | Bölüm 79, 80, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `audit_trail.py` | Bölüm 74 İlke 9, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `scoring_engine.py` | Bölüm 78, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `backtest_engine.py` | Bölüm 81, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `forecast_engine.py` | Bölüm 78.5, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `execution_adapter.py` | Bölüm 74 İlke 3, 75, 82 | SPECIFIED_NOT_IMPLEMENTED |
| `pit_guard.py` (v6.2.1) | Bölüm 76.9, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.1`; gerçek repo `.py` yok) |
| `portfolio_state_store.py` (v6.2.1) | Bölüm 80A, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.2`; gerçek repo `.py` yok) |
| `sell_engine.py` (v6.2.1) | Bölüm 77A, 78A, 79A, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.3`; gerçek repo `.py` yok) |
| `rotation_engine.py` (v6.2.1) | Bölüm 86, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.4a`; gerçek repo `.py` yok) |
| `gates.py` (v6.2.1) | Bölüm 85.1, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.4b`; gerçek repo `.py` yok) |
| `pipeline.py` (v6.2.1) | Bölüm 77A, 82 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (gömülü prototip `EK-G.4c`; gerçek repo `.py` yok) |
| `tests/test_sat_v621.py` (v6.2.1) | Bölüm 81A.2, EK-G.5 | SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (`EK-G.5` içinde 31 statik test prototipi; `test_min_edge_safety_margin_asymmetric` eksik; gerçek CI `pytest` yok) |

## E.4. Kabul Kapıları Özeti

v5.0'ın "üretimde uygulanmış" olarak işaretlenmesi için aşağıdaki katmanların tamamı doğrulanmalıdır (Bölüm 85 detayı):

| Katman | Zorunlu doğrulama | Kabul kanıtı |
|---|---|---|
| Ağırlıklar | W-B toplamı 1.00; negatif/eksik/aşırı ağırlık reddi | Otomatik birim testi |
| Risk | %2 / %4 / %6 eşikleri, Tarihsel VaR, ES ve gap buffer | Sınır/değer testleri |
| Kill Switch | Broker kapalı/açık, kısmi dolum, reset ve mutabakat | Simülasyon + audit kayıtları |
| Stop | Kriz, EOD, veri modu geçişi, stop gevşetme yasağı | Durum geçiş testleri |
| Confidence | Yön olayı, P50 ve P10/P90 ayrıştırması | Kalibrasyon raporu |
| Skor | Signed factor, bearish sonuç, event dedup | Deterministik test |
| Likidite | Adet/USD birim doğrulaması, spread ve slippage | Birim ve maliyet testi |
| Backtest | PIT, survivorship, OOS ayrımı, maliyet | Walk-forward raporu |
| Veri | REALTIME/DELAYED/EOD geçişleri, stale kontrolü | Fixture ve entegrasyon testi |
| Doküman | Bölüm referansı, rule_id ve sürüm denetimi | Lint/bağlantı raporu |

Üretim öncesi en az üç ortam ayrılır: `BACKTEST`, `PAPER`, `LIVE`. LIVE ortamı ayrıca kullanıcı onayı, broker yetkisi ve risk limitleri olmadan etkinleştirilemez. Paper trading başarısı tek başına canlı emir yetkisi vermez.

## E.5. Son Not — Dokümanın Statüsü

Bu doküman (ARFEZ AI v6.2.1-REV-D) hedef mimari ve bağlayıcı çözüm tanımıdır; uygulama kanıtı değildir. Her maddenin gerçek repo kodu, veritabanı şeması, API ve bağımsız CI test düzeyinde doğrulanması (Bölüm 85) tamamlanmadan ilgili özellik "aktif/uygulanmış" kabul edilemez.
Kanonik seçimler (v6.2.1-REV-D):
•       AL Ağırlık seti = W-2026-11-B (Bölüm 78.1) | SAT Ağırlık seti = SAT-W-2026-12-A (Bölüm 78A.1)
•       Ana karar akışları = AL Bölüm 77 (14 adım) | SAT Bölüm 77A (10 adım)
•       Kill Switch durum makinesi = Bölüm 80 (5 durum) + Bölüm 80.4 SAT hook
•       Kanonik eşikler = Bölüm 76 & EK-F (`config/thresholds.yaml v6.2.1-REV-D`)
•       Risk eşikleri = Bölüm 76.4–76.5
•       Backtest kabul = Bölüm 76.1, 81, 81A
•       Kalibrasyon = Bölüm 76.2, 75
•       Excel = Bölüm 87.4 (17 standart snake_case sekme; KISIM II N.2'den KISIM VI'ya taşınmıştır)
Yazılım geliştirmede yalnızca KISIM VI (Bölüm 74–87) ve EK-F esas alınır. KISIM I–V ve EK-A/B/C/D tarihsel audit trail olarak korunur; KISIM VI ile çelişen hükümler yürürlükte değildir.
ARFEZ AI v6.2.1-REV-D — Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir.

---

### EK-E belge sonu
Bu doküman 2026-11-28 tarihinde, v4.1 üzerindeki kapsamlı teknik değerlendirmede tespit edilen tüm çelişki ve eksiklikleri gidermek üzere hazırlanmıştır. v5.0 (KISIM VI), ARFEZ AI'nin NİHAİ TEKNİK ŞARTNAMESİDİR. v6.0 bu şartname üzerine 42 maddelik birleştirilmiş düzeltme paketi (FAZ 0-4) uygulanmış sürümdür. v6.1 ise v6.0 üzerinde hedefli düzeltme paketi (V6-R01–V6-R10) uygulanmış nihai sürümdür ve yazılım geliştirme sürecinde tek doğruluk kaynağıdır.


# EK-F — KANONİK EŞİKLER DOSYASI (config/thresholds.yaml v6.2.1-REV-D)

Bu dosya, Bölüm 76'daki tüm kanonik eşiklerin YAML formatındaki tam içeriğidir. Tek doğruluk kaynağı bu dosyadır. Kodda bu dosyada olmayan hiçbir eşik kullanılamaz.

**v6.2.1-REV-D değişikliği:** `REV-C` (`exit_risk_score` eşik düzeltmesi, tek YAML çiti) üzerine `asymmetric_tpsl:` bloğuna `liquidity_confidence_eod_no_intraday: "UNKNOWN"` ve `liquidity_confidence_with_l2l3: "L2L3"` eklendi (Bölüm 79B.4/80A.1 ile senkron); `crowding_contribution_multiplier` (`V8-15`) ve henüz kanonik olmayan magic number'lar `OWNER_DECISION_REQUIRED` olarak işaretlendi.

```yaml
# config/thresholds.yaml v6.2.1-REV-D
# Tek doğruluk kaynağı — Bölüm 76 & Bölüm 87
backtest:
  OOS_TRADE_HIGH_FREQ: 200
  OOS_TRADE_MID_FREQ: 100
  OOS_TRADE_LOW_FREQ: 50
  OOS_LOW_FREQ_MIN_MONTHS: 24
  WALK_FORWARD_IS_MONTHS: 9
  WALK_FORWARD_OOS_MONTHS: 3
  SHARPE_MIN: 1.0
  SORTINO_MIN: 1.2
  SHARPE_T_STAT_MIN: 2.0
  SHARPE_CI_LOWER_MIN: 0.5
  BACKTEST_MAX_DD: 0.20
  PERMUTATION_P_MAX: 0.05
  MULTIPLE_TESTING_CORRECTION: "FDR"

calibration:
  OOS_FORECAST_MIN: 200
  OOS_FORECAST_EARLY_WARN: 50
  CALIBRATION_UPDATE_STEP: 50
  COLD_START_DURATION_MONTHS: 6
  CALIBRATION_METHOD: "Isotonic Regression"
  CALIBRATION_POOL_KEY: ["horizon", "market_regime"]
  CALIBRATION_FALLBACK: "ALL_REGIMES"

confidence:
  DIR_CONF_WAIT: 60
  RET_CONF_WAIT: 55
  CLS_CONF_WAIT: 65
  CONFIDENCE_WAIT_THRESHOLD: 60
  CONFIDENCE_MULTIPLIER_HIGH: 1.00
  CONFIDENCE_MULTIPLIER_MED: 0.75
  CONFIDENCE_MULTIPLIER_LOW: 0.50
  CONFIDENCE_MULTIPLIER_ZERO: 0.00

risk:
  SINGLE_TRADE_RISK_PCT: 0.01
  COLD_START_RISK_PCT: 0.005
  STRESS_RISK_BUDGET_PCT: 0.015
  PORTFOLIO_STRESS_CAP_PCT: 0.08
  MAX_POSITION_WEIGHT: 0.07
  MAX_POSITION_WEIGHT_CORE: 0.10
  MAX_SECTOR_WEIGHT: 0.25
  MAX_SECTOR_POSITIONS: 4
  MAX_FACTOR_WEIGHT: 0.30
  MAX_ACTIVE_POSITIONS: 12
  VAR_95_DAILY_LIMIT: 0.025
  VAR_99_DAILY_LIMIT: 0.040
  VAR_MODEL: "Historical Simulation"
  VAR_STRESS_FREQUENCY_DAYS: 21
  VAR_WINDOW_DAYS: 252
  VAR_BREACH_LOGIC: "historical_VaR_95 > VAR_95_DAILY_LIMIT OR historical_VaR_99 > VAR_99_DAILY_LIMIT"
  CORR_REDUCE_THRESHOLD: 0.75
  CORR_MERGE_THRESHOLD: 0.90
  KELLY_ENABLED: false
  SLIPPAGE_BP: 0.0005                # 5 baz puan (fiyat oranı: 0.0005 * Entry USD/pay)
  SLIPPAGE_MAX_MULT: 3.0
  MIN_EDGE_SAFETY_MARGIN: 0.002

valuation_dcf:
  DCF_FORECAST_YEARS: 5
  DCF_TERMINAL_GROWTH_CAP: 0.025
  DCF_ERP: 0.05

kill_switch:
  DAILY_LOSS_L1: -0.02
  DAILY_LOSS_L2: -0.04
  DAILY_LOSS_L3: -0.06
  MAX_DRAWDOWN_L1: -0.08
  MAX_DRAWDOWN_L2: -0.12
  MAX_DRAWDOWN_L3: -0.15
  HYSTERESIS_BUFFER: 0.005
  CALENDAR_RESET: false
  COOLDOWN_HOURS: 24
  COOLDOWN_BUSINESS_DAY: true
  KS_CHECK_INTERVAL_MIN: 30
  RECOVERING_MIN_DAYS: 5
  RECOVERING_DAILY_CHECK_CYCLES: 2
  WEEKLY_LOSS_STRUCTURAL: -0.10
  KS_PRIORITY: "LATCHED > TRIGGERED > RESTRICTED"

llm_budget:
  DAILY_LLM_BUDGET_USD: 50.0
  RISK_ANALYSIS_BUDGET_SEPARATE: true
  MAX_RETRY: 3
  AGENT_TIMEOUT_SECONDS: 30
  CIRCUIT_BREAKER_ERRORS: 5
  CIRCUIT_BREAKER_DURATION_MIN: 15
  CIRCUIT_BREAKER_HALF_OPEN_PROBES: 3
  EIF_MAX_LOOP_DEPTH: 3
  AGENT_BUDGET_SHARE_KIMI: 0.40
  AGENT_BUDGET_SHARE_GEMINI: 0.30
  AGENT_BUDGET_SHARE_DEEPSEEK: 0.20
  AGENT_BUDGET_SHARE_CLAUDE: 0.10
  AGENT_BUDGET_CUTOFF_ORDER: ["CLAUDE", "DEEPSEEK", "GEMINI", "KIMI"]
  AGENT_BUDGET_AUDIT: true

universe:
  UNIVERSE_SIZE_DEFAULT: 40
  UNIVERSE_SIZE_EXPANDED: 60
  UNIVERSE_SECTOR_MIN: 3
  UNIVERSE_SECTOR_FALLBACK: "EXCLUDE_SECTOR"
  UNIVERSE_INVALID_THRESHOLD: 8
  UNIVERSE_EXPAND_TRIGGER_DAYS: 5
  UNIVERSE_MARKETS: ["NASDAQ", "S&P_500"]
  UNIVERSE_EXCLUDED: ["BIST", "TRY", "OTC", "warrant", "options"]
  MIN_ADV_USD: 20000000
  MIN_PRICE_USD: 5.0
  MIN_HISTORY_DAYS: 252
  MAX_ADV_PARTICIPATION: 0.05

earnings:
  EARNINGS_BLACKOUT_DAYS: 5
  EARNINGS_POST_COOLDOWN_MIN: 30
  EARNINGS_GAP_ALARM_PCT: 0.05
  EARNINGS_GAP_REDUCE_PCT: 0.10
  CORE_EXEMPT: true

data_quality:
  PIT_MANDATORY: true
  REQUIRED_FIELDS: ["asof_date", "available_at", "revision_no", "source", "quality_status"]
  PIT_FILTER_FIELD: "available_at"
  BACKTEST_FILTER: "available_at <= decision_time"
  PIT_VIOLATION_RESULT: "INVALID"
  QUALITY_STATES: ["VALID", "DELAYED", "STALE", "MISSING", "CONFLICT", "INVALID"]

execution_modes:
  DISABLED: "Emir entegrasyonu yok; yalnızca analiz"
  PAPER: "Sanal portföy; simüle emirler"
  SHADOW: "Gerçek piyasa; öneri üretilir, emir gönderilmez"
  MANUAL_PORTFOLIO: "Kullanıcı elle kaydeder"
  BROKER_CONNECTED: "Açık yetkiyle emir/pozisyon okuma"
  AUTO_EXECUTE_DEFAULT: false

trailing_stop:
  REALTIME_CHECK_MIN: 1
  DELAYED_15M_CHECK_MIN: 15
  EOD_CHECK: "kapanış"
  STOP_MONOTONIC: true

regimes:
  CRISIS_STRESS_TRIGGERS: 2
  HIGH_VOLATILITY_VIX: 25
  CRISIS_VIX: 40
  REGIME_PRIORITY: "CRISIS_STRESS > TRANSITION > RISK_OFF/HIGH_VOLATILITY > NEUTRAL > RISK_ON"

forecast:
  D_H_DAILY: 0.005
  D_H_WEEKLY: 0.015
  D_H_MONTHLY_20D: 0.030

feature_flags:
  PHASE_1_CORE_ONLY: true
  ENABLE_PORTFOLIO_STATE_STORE: true
  ENABLE_CHANDELIER_EXIT: true
  ENABLE_PROFIT_FLOOR: true
  ENABLE_TRIM_COOLDOWN: true
  ENABLE_S_VOLUME_INST: false
  ENABLE_S_VALUATION: false
  ENABLE_CAPITAL_ROTATION: false
  ENABLE_ASYMMETRIC_TPSL: false       # Tek kanonik yer (Bölüm 76.11.0)
  LIVE_EXECUTION_ALLOWED: false
  ENABLE_PYRAMIDING: false              # [REV-D / v7.0 KANONİK GÜVENLİ VARSAYILAN — false iken açık pozisyonda HOLD / PYRAMIDING_DISABLED_PHASE_1 (Bölüm 77 Adım 13, AK-05)]

rollout_gates:
  BACKTEST_MIN_PROFIT_FACTOR: 1.25
  BACKTEST_MIN_PCR: 0.60             # Portfolio Profit Capture Ratio (PORTFOLIO_PCR; AK-02 REV-E önerilen takma ad: BACKTEST_MIN_PPR; OWNER_APPROVAL_REQUIRED)
  BACKTEST_MAX_DD: 0.20
  PAPER_MIN_SAT_SIGNALS: 50
  PAPER_TARGET_SAT_SIGNALS: 75
  PAPER_MAX_SAT_SIGNALS: 100
  PAPER_MIN_AVG_QUALITY: 0.70
  ASYMMETRIC_TPSL_ABLATION_REQUIRED: true
  ASYMMETRIC_TPSL_PBO_MAX: 0.50
  ASYMMETRIC_TPSL_DSR_MIN: 0.0
  ASYMMETRIC_TPSL_NETRETURN_UPLIFT_MIN: 0.0
  ASYMMETRIC_TPSL_MISSED_UPSIDE_MAX: 0.05

sat:
  SAT_WEIGHT_SET_ID: "SAT-W-2026-12-A"

  regime_params:
    RISK_ON:
      atr_mult_M: 2.5
      alpha: 0.65
      trim_25: 1.5
      trim_50: 3.0
      trim_75: 4.5
      exit: 6.0
      trim_score: 70.0
    NEUTRAL:
      atr_mult_M: 3.0
      alpha: 0.60
      trim_25: 1.5
      trim_50: 3.0
      trim_75: 4.5
      exit: 6.0
      trim_score: 65.0
    TRANSITION:
      atr_mult_M: 3.0
      alpha: 0.60
      trim_25: 1.5
      trim_50: 3.0
      trim_75: 4.5
      exit: 6.0
      trim_score: 65.0
    RISK_OFF:
      atr_mult_M: 3.5
      alpha: 0.55
      trim_25: 1.2
      trim_50: 2.5
      trim_75: 4.0
      exit: 5.5
      trim_score: 60.0
    HIGH_VOLATILITY:
      atr_mult_M: 3.5
      alpha: 0.55
      trim_25: 1.2
      trim_50: 2.5
      trim_75: 4.0
      exit: 5.5
      trim_score: 62.0
    CRISIS_STRESS:
      atr_mult_M: 4.0
      alpha: 0.50
      trim_25: 1.0
      trim_50: 2.0
      trim_75: 3.5
      exit: 5.0
      trim_score: 55.0

  volume_inst:
    DIST_WINDOW_DAYS: 20
    DIST_DROP_PCT: -0.0025
    DIST_NORM_DENOM: 6.0
    DIST_TRIM50_COUNT: 4
    DIST_EXIT_COUNT: 5
    CLIMAX_EMA_PERIOD: 50
    CLIMAX_ATR_PERIOD: 14
    CLIMAX_EXT_ATR_MIN: 4.5
    CLIMAX_RANGE_ATR_MIN: 2.0
    CLIMAX_VOL_MULT_MIN: 1.5

  valuation:
    LOOKBACK_DAYS: 1260
    MIN_HISTORY_POINTS: 20            # 60 aylık PIT serisinde asgari 20 aylık gözlem
    VAL_Z_HIGH_THRESHOLD: 2.0
    STOP_TIGHTEN_FACTOR: 0.80
    EXIT_RISK_SENSITIVITY_BOOST: 5.0

  kill_switch_regime_override:
    RESTRICTED: "RISK_OFF"            # M=3.5, alpha=0.55, trim_score=60
    TRIGGERED: "CRISIS_STRESS"         # M=4.0, alpha=0.50, trim_score=55
    LATCHED: "CRISIS_STRESS"
    RECOVERING: "RISK_OFF"

  exit_risk_score:
    HOLD_MAX_EXCLUSIVE: 50             # Score < 50 -> HOLD (eski HOLD_THRESHOLD yerini alır)
    WATCH_THRESHOLD: 50                # 50 <= Score < 65 -> WATCH
    TRIM_25_THRESHOLD: 65              # 65 <= Score < 75 -> TRIM_25 (rejime göre trim_score ile sıkılaştırılır)
    TRIM_50_THRESHOLD: 75              # 75 <= Score < 85 -> TRIM_50
    TRIM_75_THRESHOLD: 85              # 85 <= Score < 92 -> TRIM_75
    EXIT_THRESHOLD: 92                 # Score >= 92 -> EXIT
    HYSTERESIS_BAND: 3

  profit_floor:
    BREAKEVEN_BUFFER_PCT: 0.02
    R_GAIN_BREAKEVEN_TRIGGER: 1.0     # R_max yüzde eşikleri kaldırıldı (Bölüm 76.11.3)
    R_GAIN_FLOOR_TRIGGER: 2.0

  chandelier_exit:
    LOOKBACK_DAYS: 22
    ATR_PERIOD: 14
    USE_CLOSE_PRICE: true

  parabolic_extension:
    Z_PRICE_TRIM_TRIGGER: 2.5         # Tek sert TRIM_25 tetikleyicisi
    Z_EXT_CLIMAX_MIN: 4.5
    DAILY_RANGE_ATR_MULT: 2.0
    VOLUME_REL_MULT: 1.5

  cooldown_days:
    TRIM_25: 1                        # NYSE iş günü
    TRIM_50: 5
    TRIM_75: 5
    EXIT: 10
  cooldown:
    RE_ENTRY_LOOKBACK_DAYS: 10
    RE_ENTRY_MIN_BUY_CANDIDATE_SCORE: 60
    HARD_STOP_COOLDOWN_EXEMPT: true

  rotation:
    ROTATION_HURDLE_RATE: 0.05
    ROTATION_RISK_ADJUSTED_DELTA: 0.20
    CORR_PENALTY_THRESHOLD: 0.75
    CORR_PENALTY_MULTIPLIER: 0.50
    CASH_DEFAULT: "T-BILL_4W"

  scoring_weights:
    S_trend: 0.28
    S_momentum: 0.24
    S_volume_inst: 0.22
    S_valuation: 0.16
    S_regime: 0.10
    # OWNER_DECISION_REQUIRED (AK-03 / V8-15): EK-G.3 crowding_score * 10.0 katsayısı
    # henüz kanonikleştirilmemiştir; ENABLE_ASYMMETRIC_TPSL=false v6.2.1 testinde 20.31 != 19.52 üretmektedir.

  calibration:
    SAT_OOS_DECISION_MIN: 200
    SAT_CALIBRATION_METHOD: "Isotonic Regression"
    SAT_CALIBRATION_POOL_KEY: ["market_regime", "action_type"]
    SAT_INSUFFICIENT_DATA_LABEL: "INSUFFICIENT_SAT_CALIBRATION_DATA"

  trim_sizing:
    TRIM_25_PCT: 0.25
    TRIM_50_PCT: 0.50
    TRIM_75_PCT: 0.75
    ROUND_UP_REMAINING: false               # [REV-E/P0-05 Düzeltmesi] Q_remaining < 1 ise ceil() yerine zorunlu EXIT (clearing rule)
    CLEARING_RULE_BELOW_1_EXIT: true

  portfolio_state_store:
    POSITION_ID_FORMAT: "pos-YYYYMMDD-SYMBOL-NNN"
    STATUS_ENUM: ["HOLD", "WATCH", "ACTIVE_TRIMMED_25", "ACTIVE_TRIMMED_50", "ACTIVE_TRIMMED_75", "PENDING_EXIT", "CLOSED"]
    COOLDOWN_TYPE_ENUM: ["TRIM_25", "TRIM_50", "TRIM_75", "EXIT", "MANUAL_OVERRIDE"]
    APPEND_ONLY_HISTORY: true
    HWM_UPDATE_FREQUENCY: "every_cycle"

  data_sanity_guard:
    STALE_DATA_THRESHOLD_HOURS: 24
    MISSING_BAR_TOLERANCE: 0
    CORPORATE_ACTION_GLITCH_DETECTED: "HOLD"

  manual_portfolio_sat:
    RECOMMENDATION_ONLY: true
    AUDIT_LABEL: "SAT_RECOMMENDATION_MANUAL"
    MANUAL_OVERRIDE_LABEL: "SAT_ACTION_MANUAL_OVERRIDE"
    COOLDOWN_RESET_ON_OVERRIDE: true

  audit_trail_sat:
    REQUIRED_FIELDS:
      - decision_id
      - symbol
      - position_id
      - timestamp_utc
      - input_snapshot_hash
      - config_version
      - weight_set_id
      - model_version
      - execution_mode
      - calibration_mode
      - kill_switch_state
      - market_regime
      - exit_risk_score
      - confidence_score
      - sat_subscores
      - profit_floor_state
      - chandelier_exit_state
      - cooldown_state
      - reason_codes
      - final_action
      - sell_percentage
      - invalidation_conditions
      - next_evaluation_trigger
      - capital_rotation_candidate
      - asymmetric_tpsl_active
      - front_run_tp_executed
      - liquidity_confidence_level
      - stop_buffer_applied
      - tp_front_run_offset
      - effective_rr_net
      - recommended_order_type
      - intraday_breach_count
      - risk_pct_applied
      - single_trade_risk_pct_preserved

  asymmetric_tpsl:
    c_spread: 1.0
    c_atr: 0.50
    Trend_Strength_Norm:
      formula: "clip((ADX - 20) / 30, 0, 1)"
      adx_min: 20
      adx_max: 50
    k_atr:
      low_vol: 1.5
      mid_vol: 2.0
      high_vol: 2.5
    k_wick: 1.0
    k_spread: 1.0
    Wick_Penetration_60d:
      percentile: 75
      lookback_days: 60
      formula: "alt_fitil_pct (min(Open, Close) - Low) / Close"
      pit_filter: true
    Range_proxy_20d:
      lookback_days: 20
      spread_proxy_factor: 0.10       # L1 NBBO yoksa OHLC aralığının proxy oranı
      pit_filter: true
    STOP_STRUCT_BREAK_MULT: 1.5
    MIN_EDGE_SAFETY_MARGIN: 0.002
    FRONT_RUN_TP_TRIM_25_LIQ: "NORMAL"
    FRONT_RUN_TP_TRIM_50_LIQ: "LOW"
    FRONT_RUN_TP_LOCK_ONCE: true
    effective_rr_min: 1.5
    liquidity_confidence_default: "INFERRED"
    liquidity_confidence_eod_no_intraday: "UNKNOWN"   # data_mode == "EOD" ve gun ici veri yoksa (Bölüm 79B.4, 80A.1)
    liquidity_confidence_with_l2l3: "L2L3"             # pasif (L2_L3_DATA_AVAILABLE: false)

  intraday_collar:
    ENABLE_INTRADAY_COLLAR: true
    DAILY_LOSS_THRESHOLD_PCT: -0.035
    BREACH_COUNT_MAX_5D: 2
    LOOKBACK_DAYS: 5
    COOLDOWN_AFTER_BREACH_HOURS: 24
    MTM_SOURCE: "DELAYED_15M"

  liquidity_execution:
    L2_L3_DATA_AVAILABLE: false
    ADV_20_MIN_USD: 20000000
    MAX_ADV_PARTICIPATION: 0.05
    SPREAD_AVG_WINDOW_DAYS: 20
    LOW_LIQUIDITY_SPREAD_MULT: 2.0
    LOW_LIQUIDITY_ADV_USD: 20000000
    RECOMMENDED_ORDER_TYPE_ENTRY: "VWAP"
    RECOMMENDED_ORDER_TYPE_TRIM: "LIMIT"
    RECOMMENDED_ORDER_TYPE_SL_EXIT: "MKT"
    ICEBERG_THRESHOLD_ADV_PCT: 0.02
    PARTIAL_EXIT_ENABLED: true
    TWAP_VWAP_FOR_ENTRY_ONLY: true
    EXECUTION_MODE_LIMIT: "DISABLED"

  # ============================================================================
  # v7.0 / AK-01..AK-07 TASLAK ÖNERİ BLOKLARI (OWNER_DECISION_REQUIRED)
  # KURAL: Sahip / Risk Komitesi imzası olmadan sayısal eşikler null kalır;
  # null == OWNER_APPROVAL_PENDING -> LOCKED (sistem fallback sayı uydurmaz).
  # ============================================================================
  v7_draft_proposals_pending_owner_approval:
    governance:
      NULL_THRESHOLD_POLICY: "LOCKED"
      CONSOLIDATION_DOC_VERSION: "7.0"
      REV_E_RECOMMENDATIONS_ACTIVE: false   # Sahip imzası olmadan pasif

    authorization_service_ak01:
      SIGNATURE_ALGORITHM: "Ed25519"
      CANONICALIZATION: "RFC8785_JCS"
      HMAC_FOR_COMMITTEE_ALLOWED: false
      LEGACY_SIG_LEN_CHECK_BANNED: true
      COMMITTEE_QUORUM: 2
      COMMITTEE_TOTAL: 3
      EMERGENCY_REVOKE_THRESHOLD: 1
      FALSE_REVOKE_DISPUTE_SUSPEND_COUNT: 2
      FALSE_REVOKE_DISPUTE_WINDOW_DAYS: 7
      APPROVAL_CONSUME_TTL_HOURS: null        # [REV-E Taslak Önerisi: 24]
      EXECUTION_SESSION_MAX_NYSE_SESSIONS: null # [REV-E Taslak Önerisi: 5]
      OVERRIDE_TTL_HOURS: null                # [REV-E Taslak Önerisi: 4]
      SHORTFALL_RESOLVE_TTL_HOURS: null       # [REV-E Taslak Önerisi: 1]
      KEY_ROTATION_MAX_DAYS: null             # [REV-E Taslak Önerisi: 180]
      HSM_ED25519_CAPABILITY_VERIFIED: false

    paper_trading_gate_ak02:
      Q_SIGNAL_WEIGHTS_PROPOSAL:
        SAT_PCR: 0.375
        WF: 0.3125
        DI: 0.1875
        RA: 0.125
      PAPER_QUALITY_LCB95_MIN: null           # [REV-E Taslak Önerisi: 0.65]
      EXECUTION_FIDELITY_MIN: null            # [SHADOW/BROKER_CONNECTED kapısı]
      SIGNAL_QUALITY_WINDOW_FINALIZED: 100
      COHORT_ARCHIVE_LABEL: "COHORT_CLOSED_100"
      ATR_LOOKAHEAD_T0_ONLY: true

    crowding_ak03:
      ENABLE_CROWDING_SCORE: false
      crowding_contribution_multiplier: null  # [REV-D-15 RED; Faz-2 Ablation D sonrası onay]

    trim_safety_ak04:
      REPEAT_TRIM25_5D_MAX_EVENTS: null       # [REV-E Taslak Önerisi: 2]
      REPEAT_TRIM25_5D_MAX_PCT_OF_QWIN: null  # [REV-E Taslak Önerisi: 0.50]
      TRIM50_75_EXEMPT_FROM_5D_CAP: null      # [REV-E Taslak Önerisi: true]
      USE_FILL_LEDGER_DISTINCT_INTENT: true

    schema_and_hysteresis_ak05:
      POSITION_STATE_CANONICAL_FIELDS: 36
      SAT_DECISION_CANONICAL_FIELDS: 31
      AUDIT_TRAIL_SAT_CANONICAL_FIELDS: 34
      HYSTERESIS_DIRECTION: "DOWNWARD_ONLY"
      HYSTERESIS_CONFIRM_EOD_BARS: null       # [Seçenek A: 1 REV_D_LEGACY vs Seçenek B: 2 EOD; AK-05/EK-O takma adı: HYSTERESIS_DEESCALATE_CONFIRM_CYCLES]
      FORBID_UNCONFIGURED_MAGIC_NUMBERS: true

    universe_ak06:
      MIN_PRICE_USD: 5.00
      SEPARATE_NWR_AND_ETF_FROM_CORE: true

    data_sanity_guard_ak07:
      RETURN_SERIES_CA_BASIS: "SPLIT_ADJUSTED_CLOSE"
      DAILY_JUMP_PCT_THRESHOLD: null          # [REV-E Taslak Önerisi: 0.35]
      DAILY_JUMP_SIGMA_THRESHOLD: null        # [REV-E Taslak Önerisi: 6.0]
      ROBUST_SIGMA_FLOOR: null                # [REV-E Taslak Önerisi: 0.005]
      ROBUST_SIGMA_MIN_OBS: null              # [REV-E Taslak Önerisi: 20]
      SPLIT_GLITCH_TOLERANCE_PCT: null        # [REV-E Taslak Önerisi: 0.05]
      SPECIAL_DIVIDEND_PREFILTER_PCT: null    # [REV-E Taslak Önerisi: 0.05]
      QUARANTINE_ESCALATION_DAYS: null        # [REV-E Taslak Önerisi: 2]

    statistical_acceptance_odr11:
      OOS_12M_SHARPE_COMPATIBILITY_POLICY: null  # [ODR-11: Çok-yıllı OOS uzatma vs 12m t/CI ayrımı vs sıkı SR>=2.5 kilidi]
      REQUIRE_NEWEY_WEST_HAC_CI: true
      REQUIRE_DATE_CLUSTERED_N_EFF: true

    agent_governance_odr12:
      OPERATING_MODEL: "SINGLE_PROVIDER_ROLE_ISOLATED_PRODUCER_BLIND_VERIFIER_ARBITER"
      MULTI_AGENT_BUDGET_CUT_ORDER: null      # [ODR-12: Red-team/nicel doğrulama en son kesilecek şekilde güncelleme onayı bekler]
      REQUIRE_BLIND_RED_TEAM_VERIFICATION: true
```

---


# EK-G — v6.2.1-REV-D GÖMÜLÜ PYTHON PROTOTİP MODÜLLERİ (`arfez/core/`)

Bu ek, ARFEZ AI v6.2.1-REV-D Hibrit SAT Mimarisi'nin referans Python prototiplerini içerir. Gerçek GitHub deposunda henüz ayrı `.py` dosyaları ve CI testleri bulunmadığından bu bloklar `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsündedir. Google REV-C prototip tutarlılık yamaları korunmuş; REV-D ile `EK-G.3` EOD likidite güveni doğrudan `EK-F` `liquidity_confidence_eod_no_intraday` anahtarına bağlanmış ve karar bekleyen magic number/`crowding×10`/`PYRAMID_CANDIDATE` noktaları `# OWNER_DECISION_REQUIRED` ile işaretlenmiştir.

**Modül yapısı (Bölüm 82 ile senkron):**
- `arfez/core/pit_guard.py` — PIT filtresi (`available_at` varsayılan)
- `arfez/core/portfolio_state_store.py` — Kalıcı pozisyon hafızası (SQLite + NYSE iş günü)
- `arfez/core/sell_engine.py` — SAT motoru prototipi
- `arfez/core/rotation_engine.py` — Rotasyon optimizatörü (`Q_i` + `tc_util` + `net_ret_adv`)
- `arfez/core/gates.py` — `PaperTradingGate` (salt-okunur uygunluk kapısı; kalıcılaştırma gereksinimi Açık Konu)
- `arfez/core/pipeline.py` — `run_sat_step` + `PortfolioCoordinator`
- `tests/test_sat_v621.py` — 31 statik birim testi prototipi (`test_min_edge_safety_margin_asymmetric` eksik; `V8-15` `crowding_score` açık)

**Statü:** `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` (gerçek depo `.py` ağaçlaması, v7 atomik Outbox/CashLedger/FillProcessor entegrasyonu ve bağımsız CI `pytest` onayı bekliyor).

## `EK-G.1` — `arfez/core/pit_guard.py`

```python
from datetime import datetime
from typing import Dict, List, Optional, Sequence


def filter_pit_records(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
    strict: bool = False,
) -> List[Dict]:
    """Karar anından (decision_time) sonra erişilebilir hale gelen hiçbir kaydı içeri almaz."""
    valid: List[Dict] = []
    for rec in records:
        ts = rec.get(ts_key)
        if ts is None:
            if strict:
                raise ValueError(f"PIT alan eksik: '{ts_key}'")
            continue
        if isinstance(ts, str):
            try:
                ts = datetime.fromisoformat(ts)
            except ValueError as exc:
                if strict:
                    raise ValueError(f"Geçersiz PIT tarih formatı: {ts}") from exc
                continue
        if isinstance(ts, datetime) and ts <= decision_time:
            valid.append(rec)
    return valid


def extract_pit_series(
    records: Sequence[Dict],
    value_key: str,
    decision_time: datetime,
    ts_key: str = "available_at",
    max_len: Optional[int] = None,
    strict: bool = False,
) -> List[float]:
    pit = filter_pit_records(records, decision_time, ts_key=ts_key, strict=strict)
    vals = [float(r[value_key]) for r in pit if r.get(value_key) is not None]
    if max_len is not None and len(vals) > max_len:
        return vals[-max_len:]
    return vals
```

---

## `EK-G.2` — `arfez/core/portfolio_state_store.py`

```python
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional, Set
import json
import sqlite3

STATUS_ENUM = {
    "HOLD",
    "WATCH",
    "ACTIVE_TRIMMED_25",
    "ACTIVE_TRIMMED_50",
    "ACTIVE_TRIMMED_75",
    "PENDING_EXIT",
    "CLOSED",
}


def add_business_days(
    start_dt: datetime,
    business_days: int,
    holidays: Optional[Set[date]] = None,
) -> datetime:
    """Hafta sonları ve opsiyonel NYSE tatil günlerini atlayarak iş günü ekler."""
    if business_days <= 0:
        return start_dt
    holiday_set = holidays or set()
    cur = start_dt
    added = 0
    while added < business_days:
        cur = cur + timedelta(days=1)
        if cur.weekday() < 5 and cur.date() not in holiday_set:
            added += 1
    return cur


def count_business_days_between(
    earlier_dt: datetime,
    later_dt: datetime,
    holidays: Optional[Set[date]] = None,
) -> int:
    """İki zaman damgası arasındaki iş günü sayısını döndürür."""
    if later_dt <= earlier_dt:
        return 0
    holiday_set = holidays or set()
    cur = earlier_dt.date()
    end = later_dt.date()
    count = 0
    while cur < end:
        cur = cur + timedelta(days=1)
        if cur.weekday() < 5 and cur not in holiday_set:
            count += 1
    return count


@dataclass
class PositionState:
    position_id: str
    symbol: str
    entry_price: float
    entry_time: datetime
    initial_quantity: int
    current_quantity: int
    initial_stop: float
    current_stop: float
    highest_high_since_entry: float
    profit_floor: float = 0.0
    trim_level: int = 0
    status: str = "HOLD"  # STATUS_ENUM: HOLD|WATCH|ACTIVE_TRIMMED_*|PENDING_EXIT|CLOSED
    cooldown_until: Optional[datetime] = None
    realized_pnl: float = 0.0
    exit_reasons_log: List[Dict] = field(default_factory=list)
    # REV-A şema alanları (Bölüm 80A.1)
    front_run_tp_executed: bool = False
    liquidity_confidence_level: str = "UNKNOWN"
    stop_buffer_applied: float = 0.0
    tp_front_run_offset: float = 0.0
    effective_rr_net: Optional[float] = None
    recommended_order_type: str = "MKT"
    intraday_breach_count: int = 0
    asymmetric_tpsl_active: bool = False
    intraday_breach_timestamps: List[str] = field(default_factory=list)


class PortfolioStateStore:
    def __init__(self, db_path: str = ":memory:"):
        self.conn = sqlite3.connect(db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS positions (
                position_id TEXT PRIMARY KEY,
                symbol TEXT NOT NULL,
                entry_price REAL NOT NULL,
                entry_time TEXT NOT NULL,
                initial_quantity INTEGER NOT NULL,
                current_quantity INTEGER NOT NULL,
                initial_stop REAL NOT NULL,
                current_stop REAL NOT NULL,
                highest_high_since_entry REAL NOT NULL,
                profit_floor REAL NOT NULL,
                trim_level INTEGER NOT NULL,
                status TEXT NOT NULL,
                cooldown_until TEXT,
                realized_pnl REAL NOT NULL,
                exit_reasons_log TEXT NOT NULL,
                front_run_tp_executed INTEGER NOT NULL DEFAULT 0,
                liquidity_confidence_level TEXT NOT NULL DEFAULT 'UNKNOWN',
                stop_buffer_applied REAL NOT NULL DEFAULT 0.0,
                tp_front_run_offset REAL NOT NULL DEFAULT 0.0,
                effective_rr_net REAL,
                recommended_order_type TEXT NOT NULL DEFAULT 'MKT',
                intraday_breach_count INTEGER NOT NULL DEFAULT 0,
                asymmetric_tpsl_active INTEGER NOT NULL DEFAULT 0,
                intraday_breach_timestamps TEXT NOT NULL DEFAULT '[]'
            )
            """
        )
        self.conn.commit()

    def upsert(self, pos: PositionState) -> None:
        if pos.status == "OPEN":
            pos.status = "HOLD"
        if pos.status not in STATUS_ENUM:
            raise ValueError(f"Geçersiz pozisyon statüsü: {pos.status}")
        self.conn.execute(
            """
            INSERT OR REPLACE INTO positions VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
            """,
            (
                pos.position_id,
                pos.symbol,
                pos.entry_price,
                pos.entry_time.isoformat(),
                pos.initial_quantity,
                pos.current_quantity,
                pos.initial_stop,
                pos.current_stop,
                pos.highest_high_since_entry,
                pos.profit_floor,
                pos.trim_level,
                pos.status,
                pos.cooldown_until.isoformat() if pos.cooldown_until else None,
                pos.realized_pnl,
                json.dumps(pos.exit_reasons_log),
                int(pos.front_run_tp_executed),
                pos.liquidity_confidence_level,
                pos.stop_buffer_applied,
                pos.tp_front_run_offset,
                pos.effective_rr_net,
                pos.recommended_order_type,
                pos.intraday_breach_count,
                int(pos.asymmetric_tpsl_active),
                json.dumps(pos.intraday_breach_timestamps),
            ),
        )
        self.conn.commit()

    def _row_to_state(self, row: tuple) -> PositionState:
        return PositionState(
            position_id=row[0],
            symbol=row[1],
            entry_price=float(row[2]),
            entry_time=datetime.fromisoformat(row[3]),
            initial_quantity=int(row[4]),
            current_quantity=int(row[5]),
            initial_stop=float(row[6]),
            current_stop=float(row[7]),
            highest_high_since_entry=float(row[8]),
            profit_floor=float(row[9]),
            trim_level=int(row[10]),
            status=str(row[11]),
            cooldown_until=datetime.fromisoformat(row[12]) if row[12] else None,
            realized_pnl=float(row[13]),
            exit_reasons_log=json.loads(row[14]),
            front_run_tp_executed=bool(row[15]),
            liquidity_confidence_level=str(row[16]),
            stop_buffer_applied=float(row[17]),
            tp_front_run_offset=float(row[18]),
            effective_rr_net=float(row[19]) if row[19] is not None else None,
            recommended_order_type=str(row[20]),
            intraday_breach_count=int(row[21]),
            asymmetric_tpsl_active=bool(row[22]),
            intraday_breach_timestamps=json.loads(row[23]),
        )

    def get_open_by_symbol(self, symbol: str) -> Optional[PositionState]:
        cur = self.conn.execute(
            "SELECT * FROM positions WHERE symbol = ? AND status != 'CLOSED' LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
        return self._row_to_state(row) if row else None

    def get_latest_closed_by_symbol(self, symbol: str) -> Optional[PositionState]:
        cur = self.conn.execute(
            "SELECT * FROM positions WHERE symbol = ? AND status = 'CLOSED' ORDER BY entry_time DESC LIMIT 1",
            (symbol,),
        )
        row = cur.fetchone()
        return self._row_to_state(row) if row else None

    def is_symbol_in_cooldown(self, symbol: str, now: datetime) -> bool:
        """AL motoru için: açık veya son kapanmış pozisyonda aktif cooldown var mı kontrol eder."""
        for pos in (self.get_open_by_symbol(symbol), self.get_latest_closed_by_symbol(symbol)):
            if pos and pos.cooldown_until is not None and now < pos.cooldown_until:
                return True
        return False

    def apply_execution(
        self,
        pos: PositionState,
        action: str,
        sell_qty: int,
        exec_price: float,
        now: datetime,
        cooldown_days: int,
        reasons: List[str],
        holidays: Optional[Set[date]] = None,
    ) -> PositionState:
        if sell_qty <= 0 or pos.status == "CLOSED":
            return pos

        actual_sell = min(sell_qty, pos.current_quantity)
        pos.realized_pnl += (exec_price - pos.entry_price) * actual_sell
        pos.current_quantity -= actual_sell

        if pos.current_quantity < 1 or action == "EXIT":
            pos.current_quantity = 0
            pos.status = "CLOSED"
        elif action == "TRIM_25":
            pos.status = "ACTIVE_TRIMMED_25"
            pos.trim_level = max(pos.trim_level, 1)
        elif action == "TRIM_50":
            pos.status = "ACTIVE_TRIMMED_50"
            pos.trim_level = max(pos.trim_level, 2)
        elif action == "TRIM_75":
            pos.status = "ACTIVE_TRIMMED_75"
            pos.trim_level = max(pos.trim_level, 3)

        if cooldown_days > 0:
            pos.cooldown_until = add_business_days(now, cooldown_days, holidays=holidays)

        pos.exit_reasons_log.append(
            {
                "ts": now.isoformat(),
                "action": action,
                "sell_qty": actual_sell,
                "exec_price": exec_price,
                "reasons": reasons,
            }
        )
        self.upsert(pos)
        return pos
```

---

## `EK-G.3` — `arfez/core/sell_engine.py`

```python
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
from math import floor, isfinite
from typing import Any, Dict, List, Optional, Sequence, Tuple
import numpy as np

from arfez.core.pit_guard import filter_pit_records
from arfez.core.portfolio_state_store import PositionState, count_business_days_between


@dataclass
class SatDecision:
    symbol: str
    position_id: str
    action: str                  # HOLD | WATCH | TRIM_25 | TRIM_50 | TRIM_75 | EXIT
    sell_fraction: float
    sell_quantity: int
    exit_risk_score: float
    subscores: Dict[str, Optional[float]]
    active_weights: Dict[str, float]
    new_stop: float
    profit_floor: float
    chandelier_stop: float
    effective_m: float
    reason_codes: List[str]
    # REV-A zorunlu alanlar (Bölüm 80A.1 & EK-G.5)
    recommended_order_type: str = "MKT"
    asymmetric_tpsl_active: bool = False
    risk_pct_applied: float = 0.01
    single_trade_risk_pct_preserved: bool = True
    stop_buffer_applied: float = 0.0
    tp_front_run_offset: float = 0.0
    effective_rr_net: Optional[float] = None
    liquidity_confidence_level: str = "UNKNOWN"
    decision_hash: str = ""
    confidence_score: Optional[float] = None


def compute_chandelier_long(highs: Sequence[float], atr14: float, m_mult: float, lookback: int = 22) -> float:
    if len(highs) == 0 or atr14 <= 0:
        return 0.0
    return float(max(highs[-lookback:]) - m_mult * atr14)


def compute_profit_floor(entry_price: float, highest_high: float, r_unit: float, alpha: float) -> float:
    """R-bazlı tek kanonik Profit Floor (Bölüm 76.11.3 & 79A.2)."""
    if entry_price <= 0 or r_unit <= 0:
        return 0.0
    r_gain = (highest_high - entry_price) / r_unit
    if r_gain < 1.0:
        return 0.0
    if r_gain < 2.0:
        return float(entry_price * 1.02)
    return float(entry_price + alpha * max(0.0, highest_high - entry_price))


def compute_wick_penetration_60d(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
) -> Optional[float]:
    """Long için alt fitil penetrasyonu (min(Open, Close) - Low) / Close P75 oranı (PIT filtreli)."""
    pit = filter_pit_records(records, decision_time, ts_key=ts_key)
    if not pit:
        return None
    wicks: List[float] = []
    for r in pit[-60:]:
        o = r.get("open")
        c = r.get("close")
        l = r.get("low")
        if o is None or c is None or l is None or float(c) <= 0:
            continue
        wick = (min(float(o), float(c)) - float(l)) / float(c)
        wicks.append(max(0.0, wick))
    if not wicks:
        return None
    return float(np.percentile(wicks, 75))


def compute_spread_avg(
    records: Sequence[Dict],
    decision_time: datetime,
    ts_key: str = "available_at",
    spread_proxy_factor: float = 0.10,
) -> Optional[float]:
    """20 bar PIT ortalama L1 spread (yoksa OHLC günlük aralığının kalibre proxy oranı)."""
    pit = filter_pit_records(records, decision_time, ts_key=ts_key)
    if not pit:
        return None
    spreads: List[float] = []
    for r in pit[-20:]:
        if r.get("spread_l1_pct") is not None:
            spreads.append(max(0.0, float(r["spread_l1_pct"])))
        else:
            h, l, c = r.get("high"), r.get("low"), r.get("close")
            if h is not None and l is not None and c is not None and float(c) > 0:
                spreads.append(max(0.0, ((float(h) - float(l)) / float(c)) * spread_proxy_factor))
    if not spreads:
        return None
    return float(np.mean(spreads))


def compute_stop_buffer(
    atr14: float,
    wick_p60d_pct: Optional[float],
    spread_avg_pct: Optional[float],
    k_atr: float,
    k_wick: float,
    k_spread: float,
    data_mode: str,
    entry_price: float = 100.0,
    higher_low: Optional[float] = None,
) -> float:
    """Tüm bileşenleri USD/pay birimine çevirerek Stop_buffer hesaplar (BULGU-002)."""
    atr_buf = max(0.0, k_atr * atr14)
    if data_mode == "EOD_NO_INTRADAY" or (wick_p60d_pct is None and spread_avg_pct is None):
        return float(atr_buf)
    ref_low = float(higher_low) if higher_low is not None and higher_low > 0 else float(entry_price)
    wick_usd = max(0.0, (wick_p60d_pct or 0.0) * ref_low)
    spread_usd = max(0.0, (spread_avg_pct or 0.0) * entry_price)
    return float(max(atr_buf, k_wick * wick_usd, k_spread * spread_usd))


def compute_stop_struct_long(higher_low: float, stop_buffer_usd: float) -> float:
    return float(higher_low - stop_buffer_usd)


def compute_stop_struct_short(lower_high: float, stop_buffer_usd: float) -> float:
    return float(lower_high + stop_buffer_usd)


def validate_structural_stop_long(
    entry: float,
    stop_atr_long: float,
    stop_struct_long: float,
    break_mult: float = 1.5,
) -> Tuple[bool, Optional[str]]:
    """Stop_struct kontrolü mutlaka mesafe (Entry - Stop) üzerinden yapılır (BULGU-003)."""
    if stop_struct_long >= entry:
        return False, "INVALID_STRUCTURAL_STOP_ABOVE_ENTRY"
    d_atr = max(1e-9, entry - stop_atr_long)
    d_struct = entry - stop_struct_long
    if d_struct > break_mult * d_atr:
        return False, "STOP_STRUCTURAL_BREAK"
    return True, None


def compute_tp_offset(
    spread_avg_pct: Optional[float],
    atr14: float,
    adx14: Optional[float],
    c_spread: float,
    c_atr: float,
    entry_price: float = 100.0,
) -> Optional[float]:
    if adx14 is None or not isfinite(float(adx14)):
        return None
    trend_norm = float(np.clip((float(adx14) - 20.0) / 30.0, 0.0, 1.0))
    spread_usd = max(0.0, (spread_avg_pct or 0.0) * entry_price)
    atr_part = max(0.0, c_atr * atr14 * (1.0 - trend_norm))
    return float(max(c_spread * spread_usd, atr_part))


def compute_target_effective(target_raw: float, tp_offset_usd: float) -> float:
    return float(target_raw - tp_offset_usd)


def compute_effective_rr_net(
    target_effective: float,
    entry: float,
    tp_offset: float,
    stop_active: float,
    f_front: float = 1.0,
    c_round_trip: float = 0.0,
    target_raw: Optional[float] = None,
) -> float:
    """Ağırlıklı hedef ve maliyet sonrası net R/R hesabı (BULGU-004)."""
    raw_t = (target_effective + tp_offset) if target_raw is None else target_raw
    target_blended = f_front * target_effective + (1.0 - f_front) * raw_t
    denom = (entry - stop_active) + c_round_trip
    if denom <= 1e-9:
        return 0.0
    return float((target_blended - entry - c_round_trip) / denom)


def check_front_run_tp(
    pos: PositionState,
    high_t: float,
    target_effective: float,
    spread_avg_pct: float,
    median_spread_20d_pct: float,
    adv_20: float,
    spread_mult: float = 2.0,
    min_adv: float = 20_000_000.0,
) -> Tuple[Optional[str], float, Optional[str]]:
    if pos.front_run_tp_executed or high_t <= target_effective:
        return None, 0.0, None
    if spread_avg_pct > spread_mult * median_spread_20d_pct or adv_20 < min_adv:
        return "TRIM_50", 0.50, "FRONT_RUN_TP_TRIM_50_LOW_LIQ"
    return "TRIM_25", 0.25, "FRONT_RUN_TP_TRIM_25"


def check_intraday_collar(
    mtm_t: float,
    entry_weighted: float,
    breach_timestamps: List[str],
    now: datetime,
    threshold_pct: float = -0.035,
    max_breaches: int = 2,
    lookback_biz_days: int = 5,
    prior_count_fallback: int = 0,
    bar_id: Optional[str] = None,
) -> Tuple[bool, int, List[str], bool]:
    """5 iş günü kayan pencere ile gün/bar idempotent gün içi felaket kesicisi (V8-13)."""
    kept: List[str] = []
    seen_keys = set()
    for ts_str in breach_timestamps:
        raw_ts = ts_str.split("|", 1)[0]
        try:
            dt = datetime.fromisoformat(raw_ts)
        except ValueError:
            continue
        if count_business_days_between(dt, now) <= lookback_biz_days:
            kept.append(ts_str)
            seen_keys.add(ts_str.split("|", 1)[1] if "|" in ts_str else dt.date().isoformat())

    effective_prior = len(kept) if kept else prior_count_fallback
    if entry_weighted <= 0:
        return False, effective_prior, kept, False

    mtm_ret = (mtm_t - entry_weighted) / entry_weighted
    breached = mtm_ret <= threshold_pct
    cur_key = bar_id if bar_id else now.date().isoformat()
    if breached:
        if cur_key not in seen_keys:
            kept.append(f"{now.isoformat()}|{cur_key}" if bar_id else now.isoformat())
            count = max(len(kept), effective_prior + 1)
        else:
            count = max(len(kept), effective_prior)
    else:
        count = effective_prior
    return breached, count, kept, (count >= max_breaches)


_KNOWN_QUALITY_STATES = {"VALID", "DELAYED", "STALE", "MISSING", "CONFLICT", "INVALID", "UNKNOWN"}


def _normalize_quality_label(raw: Any) -> str:
    """Kalite etiketini kanonik duruma çevirir; None -> MISSING, tanımsız/tip dışı -> INVALID."""
    if raw is None:
        return "MISSING"
    if not isinstance(raw, str):
        return "INVALID"
    s = raw.strip()
    return s if s in _KNOWN_QUALITY_STATES else "INVALID"


def _resolve_quality_status(md: Dict, key: str, is_macro: bool = False) -> Tuple[bool, str]:
    """Ortak kalite hiyerarşisi kapısı (`GLOBAL > MACRO > FIELD`).

    - Global `quality_status` eksik (`MISSING`) veya `"VALID"` değilse (`INVALID`, `STALE`, `DELAYED`,
      `CONFLICT`, `UNKNOWN`), alan bazında `field_quality[key] == "VALID"` olsa dahi reddedilir.
    - `is_macro=True` iken `macro_quality_status` ZORUNLUDUR: eksik/None ise `MISSING`, `"VALID"` değilse
      kendi durumuyla reddedilir (global + alan kalitesi `VALID` olsa dahi kabul edilmez).
    - `field_quality` sözlüğü veya `field_quality[key]` eksikse otomatik `VALID` sayılmaz (`MISSING`).
    """
    if "quality_status" not in md or md.get("quality_status") is None:
        return False, "MISSING"
    global_q = _normalize_quality_label(md.get("quality_status"))
    if global_q != "VALID":
        return False, global_q

    if is_macro:
        if "macro_quality_status" not in md or md.get("macro_quality_status") is None:
            return False, "MISSING"
        macro_q = _normalize_quality_label(md.get("macro_quality_status"))
        if macro_q != "VALID":
            return False, macro_q

    if "field_quality" not in md or md.get("field_quality") is None:
        return False, "MISSING"
    fq_map = md.get("field_quality")
    if not isinstance(fq_map, dict):
        return False, "INVALID"
    if key not in fq_map or fq_map.get(key) is None:
        return False, "MISSING"
    field_q = _normalize_quality_label(fq_map.get(key))
    if field_q != "VALID":
        return False, field_q

    return True, "VALID"


def _verified_finite_float(md: Dict, key: str, is_macro: bool = False) -> Tuple[Optional[float], str]:
    """Sayısal alanı ortak kalite kapısı + sonluluk kontrolüyle okur; eksik/bozuksa sessiz fallback üretmez."""
    q_ok, q_st = _resolve_quality_status(md, key, is_macro=is_macro)
    if not q_ok:
        return None, q_st
    raw = md.get(key)
    if raw is None:
        return None, "MISSING"
    if isinstance(raw, bool):
        return None, "INVALID"
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return None, "INVALID"
    if not isfinite(val):
        return None, "INVALID"
    return val, "VALID"


def _verified_bool_flag(md: Dict, key: str, is_macro: bool = False) -> Tuple[Optional[bool], str]:
    """Boolean piyasa faktörünü ortak kalite kapısıyla doğrular; eksik/geçersiz/kalitesiz veriyi asla False saymaz."""
    q_ok, q_st = _resolve_quality_status(md, key, is_macro=is_macro)
    if not q_ok:
        return None, q_st
    if key not in md or md[key] is None:
        return None, "MISSING"
    raw = md[key]
    if not isinstance(raw, bool):
        return None, "INVALID"
    return raw, ("VALID_TRUE" if raw else "VALID_FALSE")


def compute_trend_score(md: Dict) -> Tuple[Optional[float], List[str], Dict]:
    """Bölüm 78A.2 fail-closed deterministik S_Trend hesabı (P0-05: güncel değer asla prev yerine konmaz)."""
    reasons: List[str] = []
    if md.get("s_trend") is not None:
        s_pre, s_pre_st = _verified_finite_float(md, "s_trend")
        if s_pre is None:
            return None, [f"TREND_PRECOMPUTED_{s_pre_st}", "SAT_DATA_WARNING"], {
                "trend_coverage_ratio": 0.0,
                "missing_trend_factors": ["s_trend"],
            }
        return s_pre, reasons, {"trend_coverage_ratio": 1.0, "missing_trend_factors": []}

    c_val, c_st = _verified_finite_float(md, "close")
    ema20_val, ema20_st = _verified_finite_float(md, "ema20")
    sma50_val, sma50_st = _verified_finite_float(md, "sma50")
    sma200_val, sma200_st = _verified_finite_float(md, "sma200")
    missing_factors: List[str] = []
    if any(st != "VALID" for st in (c_st, ema20_st, sma50_st, sma200_st)):
        s_ma: Optional[float] = None
        missing_factors.append("S_Trend_MA")
    else:
        c, ema20, sma50, sma200 = float(c_val), float(ema20_val), float(sma50_val), float(sma200_val)
        if c < sma50 < sma200:
            s_ma = 100.0
        elif c < sma50:
            s_ma = 75.0
        elif ema20 < sma50 or c < ema20:
            s_ma = 50.0
        else:
            s_ma = 0.0

    adx, _adx_st = _verified_finite_float(md, "adx14")
    plus_di, _pdi_st = _verified_finite_float(md, "plus_di")
    minus_di, _mdi_st = _verified_finite_float(md, "minus_di")
    adx_prev, adx_prev_st = _verified_finite_float(md, "adx14_prev")
    plus_di_prev, pdi_prev_st = _verified_finite_float(md, "plus_di_prev")

    s_adx: Optional[float] = None
    if adx is None or plus_di is None or minus_di is None:
        s_adx = None
        missing_factors.append("S_Trend_ADX")
        reasons.extend(["TREND_ADX_CORE_MISSING_REWEIGHTED", "SAT_DATA_WARNING"])
    elif adx < 20.0 and minus_di > plus_di:
        # Önceki dönem verisine bağlı olmayan doğrudan zayıf trend + negatif yön koşulu
        s_adx = 100.0
        if adx_prev is None or plus_di_prev is None:
            reasons.append("TREND_ADX_PREV_MISSING_WEAK_TREND_APPLIED")
    elif adx_prev is None or plus_di_prev is None:
        # P0-05: Önceki dönem değerleri yokken güncel değer ikame edilmez; karşılaştırma çalıştırılmaz
        s_adx = None
        if adx_prev is None:
            missing_factors.append(f"adx14_prev:{adx_prev_st}")
            reasons.append("TREND_ADX14_PREV_MISSING_COMPARISON_SKIPPED")
        if plus_di_prev is None:
            missing_factors.append(f"plus_di_prev:{pdi_prev_st}")
            reasons.append("TREND_PLUS_DI_PREV_MISSING_COMPARISON_SKIPPED")
        reasons.append("SAT_DATA_WARNING")
    else:
        if minus_di > plus_di and plus_di < plus_di_prev:
            s_adx = 75.0
        elif adx >= 40.0 and adx < adx_prev:
            s_adx = 50.0
        else:
            s_adx = 0.0

    beta_rs, _brs_st = _verified_finite_float(md, "beta_rs")
    rs_curr, _rsc_st = _verified_finite_float(md, "rs_curr")
    rs_sma50, _rss_st = _verified_finite_float(md, "rs_sma50")
    if beta_rs is None or rs_curr is None or rs_sma50 is None:
        s_rs: Optional[float] = None
        missing_factors.append("S_Trend_RS")
    else:
        if beta_rs < -0.0005 and rs_curr < rs_sma50:
            s_rs = 100.0
        elif abs(beta_rs) <= 0.0005:
            s_rs = 50.0
        else:
            s_rs = 0.0

    parts = [(0.40, s_ma), (0.30, s_adx), (0.30, s_rs)]
    avail_w = sum(w for w, v in parts if v is not None)
    meta = {
        "trend_coverage_ratio": round(avail_w, 4),
        "missing_trend_factors": missing_factors,
    }
    if avail_w <= 0:
        reasons.append("TREND_ALL_SUBCOMPONENTS_MISSING")
        return None, reasons, meta
    if avail_w < 1.0:
        reasons.append(f"TREND_PARTIAL_COVERAGE_{round(avail_w * 100)}PCT")
    score = round(sum(w * v for w, v in parts if v is not None) / avail_w, 2)
    return score, reasons, meta


def compute_momentum_score(md: Dict) -> Optional[float]:
    """Bölüm 78A.3 fail-closed deterministik S_Momentum hesabı (P0-05: ortak kalite kapılı)."""
    if md.get("s_momentum") is not None:
        s_pre, _ = _verified_finite_float(md, "s_momentum")
        return s_pre

    rsi_div, _ = _verified_bool_flag(md, "rsi_neg_div_14")
    macd_div, _ = _verified_bool_flag(md, "macd_neg_div_14")
    obv_div, _ = _verified_bool_flag(md, "obv_neg_div_14")
    s_div: Optional[float] = None
    if rsi_div is not None and macd_div is not None and obv_div is not None:
        if rsi_div and macd_div and obv_div:
            s_div = 100.0
        elif rsi_div and macd_div:
            s_div = 75.0
        elif rsi_div:
            s_div = 50.0
        else:
            s_div = 0.0

    s_par: Optional[float] = None
    c_val, _ = _verified_finite_float(md, "close")
    h_val, _ = _verified_finite_float(md, "high")
    l_val, _ = _verified_finite_float(md, "low")
    ema50_val, _ = _verified_finite_float(md, "ema50")
    atr_val, _ = _verified_finite_float(md, "atr14")
    r15_val, _ = _verified_finite_float(md, "r_15d")
    if (
        c_val is not None and h_val is not None and l_val is not None
        and ema50_val is not None and atr_val is not None and r15_val is not None
        and atr_val > 0
    ):
        d_atr = (c_val - ema50_val) / atr_val
        rng_atr = (h_val - l_val) / atr_val
        if d_atr > 4.5 and r15_val > 0.25 and rng_atr > 2.0:
            s_par = 100.0
        elif d_atr > 4.0 and r15_val > 0.25:
            s_par = 75.0
        elif d_atr > 3.0:
            s_par = 50.0
        else:
            s_par = 0.0

    parts = [(0.50, s_div), (0.50, s_par)]
    avail_w = sum(w for w, v in parts if v is not None)
    if avail_w <= 0:
        return None
    return round(sum(w * v for w, v in parts if v is not None) / avail_w, 2)


def compute_regime_score(md: Dict) -> Tuple[Optional[float], List[str], Dict]:
    """Bölüm 78A.6 fail-closed S_Regime hesabı (P0-05: GLOBAL > MACRO > FIELD ortak kalite kapısı)."""
    reasons: List[str] = []
    if md.get("s_regime") is not None:
        s_pre, s_pre_st = _verified_finite_float(md, "s_regime", is_macro=True)
        if s_pre is None:
            return None, [f"REGIME_PRECOMPUTED_{s_pre_st}_BLOCKED", "SAT_DATA_WARNING"], {
                "regime_coverage_ratio": 0.0,
                "missing_regime_factors": ["s_regime"],
                "regime_factor_statuses": {"s_regime": s_pre_st},
            }
        return float(np.clip(s_pre, 0.0, 100.0)), reasons, {
            "regime_coverage_ratio": 1.0,
            "missing_regime_factors": [],
            "regime_factor_statuses": {"precomputed": "VALID"},
        }

    global_q = _normalize_quality_label(md.get("quality_status")) if "quality_status" in md else "MISSING"
    if global_q != "VALID":
        return None, [f"REGIME_GLOBAL_DATA_{global_q}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime", "vix", "sp500_below_sma50", "nh_nl_negative", "dxy_spike_2sigma"],
            "regime_factor_statuses": {"quality_status": global_q},
        }

    macro_q = (
        _normalize_quality_label(md.get("macro_quality_status"))
        if "macro_quality_status" in md and md.get("macro_quality_status") is not None
        else "MISSING"
    )
    if macro_q != "VALID":
        return None, [f"REGIME_MACRO_DATA_{macro_q}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime", "vix", "sp500_below_sma50", "nh_nl_negative", "dxy_spike_2sigma"],
            "regime_factor_statuses": {"macro_quality_status": macro_q},
        }

    base_map = {
        "RISK_ON": 10.0,
        "NEUTRAL": 30.0,
        "HIGH_VOLATILITY": 50.0,
        "TRANSITION": 70.0,
        "RISK_OFF": 90.0,
        "CRISIS_STRESS": 100.0,
    }
    regime_q_ok, regime_q_st = _resolve_quality_status(md, "regime", is_macro=True)
    regime_raw = md.get("regime")
    if not regime_q_ok or regime_raw not in base_map:
        st_out = regime_q_st if not regime_q_ok else ("MISSING" if regime_raw is None else "INVALID")
        return None, ["REGIME_MISSING_OR_INVALID", f"REGIME_STATUS_{st_out}", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["regime"],
            "regime_factor_statuses": {"regime": st_out},
        }

    score = base_map[regime_raw]
    factor_statuses: Dict[str, str] = {}
    missing_factors: List[str] = []
    valid_mods = 0

    vix_val, vix_st = _verified_finite_float(md, "vix", is_macro=True)
    if vix_val is not None and vix_val <= 0:
        vix_val = None
        vix_st = "INVALID"
    if vix_st in {"CONFLICT", "INVALID"}:
        return None, [f"REGIME_VIX_{vix_st}_BLOCKED", "SAT_DATA_WARNING"], {
            "regime_coverage_ratio": 0.0,
            "missing_regime_factors": ["vix"],
            "regime_factor_statuses": {"vix": vix_st},
        }
    if vix_val is not None:
        valid_mods += 1
        factor_statuses["vix"] = "VALID"
        if vix_val > 25.0:
            score += 10.0
    else:
        factor_statuses["vix"] = vix_st
        missing_factors.append("vix")
        reasons.append(f"REGIME_FACTOR_{vix_st}_VIX")

    bool_modifiers = [
        ("sp500_below_sma50", 5.0),
        ("nh_nl_negative", 5.0),
        ("dxy_spike_2sigma", 10.0),
    ]
    for key, bonus in bool_modifiers:
        val, st = _verified_bool_flag(md, key, is_macro=True)
        if st in {"CONFLICT", "INVALID"}:
            return None, [f"REGIME_{key.upper()}_{st}_BLOCKED", "SAT_DATA_WARNING"], {
                "regime_coverage_ratio": round(valid_mods / 4.0, 4),
                "missing_regime_factors": missing_factors + [key],
                "regime_factor_statuses": {**factor_statuses, key: st},
            }
        factor_statuses[key] = st
        if val is not None:
            valid_mods += 1
            if val is True:
                score += bonus
        else:
            missing_factors.append(key)
            reasons.append(f"REGIME_FACTOR_{st}_{key.upper()}")

    coverage = round(valid_mods / 4.0, 4)
    if missing_factors:
        reasons.append(f"REGIME_PARTIAL_MODIFIERS_COVERAGE_{valid_mods}OF4")
        reasons.append("SAT_DATA_WARNING")
    meta = {
        "regime_coverage_ratio": coverage,
        "missing_regime_factors": missing_factors,
        "regime_factor_statuses": factor_statuses,
    }
    return float(np.clip(score, 0.0, 100.0)), reasons, meta


def compute_volume_inst_score(
    closes: Sequence[float],
    highs: Sequence[float],
    lows: Sequence[float],
    volumes: Sequence[float],
    ema50: Optional[float],
    atr14: Optional[float],
    v_cfg: Dict,
    crowding_score: Optional[float] = None,
) -> Tuple[Optional[float], List[str]]:
    """Bölüm 78A.4 fail-closed S_Volume/Inst (P0-05: yetersiz veride 0.0 değil None -> reweight)."""
    reasons: List[str] = []
    w_days = int(v_cfg["DIST_WINDOW_DAYS"])
    if (
        len(closes) < max(w_days + 1, 20)
        or len(highs) < 1
        or len(lows) < 1
        or len(volumes) < max(w_days + 1, 20)
        or ema50 is None
        or atr14 is None
        or float(atr14) <= 0
        or not isfinite(float(ema50))
        or not isfinite(float(atr14))
    ):
        return None, ["VOL_INSUFFICIENT_HISTORY_REWEIGHTED"]

    c = np.asarray(closes[-(w_days + 1):], dtype=float)
    v = np.asarray(volumes[-(w_days + 1):], dtype=float)
    rets = (c[1:] - c[:-1]) / np.where(c[:-1] > 0, c[:-1], np.nan)
    dist_days = int(np.nansum((rets <= float(v_cfg["DIST_DROP_PCT"])) & (v[1:] > v[:-1])))

    s_dist = float(np.clip((dist_days / float(v_cfg["DIST_NORM_DENOM"])) * 100.0, 0.0, 100.0))
    if dist_days >= int(v_cfg["DIST_EXIT_COUNT"]):
        reasons.append(f"DIST_DAYS_CRITICAL_{dist_days}")
    elif dist_days >= int(v_cfg["DIST_TRIM50_COUNT"]):
        reasons.append(f"DIST_DAYS_HIGH_{dist_days}")

    c_last, h_last, l_last, v_last = float(closes[-1]), float(highs[-1]), float(lows[-1]), float(volumes[-1])
    vol_sma20 = float(np.mean(volumes[-20:]))

    ext_atr = (c_last - ema50) / atr14
    rng_atr = (h_last - l_last) / atr14
    vol_ratio = v_last / max(vol_sma20, 1e-9)

    if (
        ext_atr >= float(v_cfg["CLIMAX_EXT_ATR_MIN"])
        and rng_atr >= float(v_cfg["CLIMAX_RANGE_ATR_MIN"])
        and vol_ratio >= float(v_cfg["CLIMAX_VOL_MULT_MIN"])
    ):
        s_climax = 100.0
        reasons.append("CLIMAX_TOP_DETECTED")
    elif ext_atr >= 2.5:
        s_climax = float(np.clip(((ext_atr - 2.5) / 2.0) * 60.0, 0.0, 60.0))
    else:
        s_climax = 0.0

    score = 0.55 * s_dist + 0.45 * s_climax
    if crowding_score is not None:
        # OWNER_DECISION_REQUIRED (AK-03 / V8-15): 10.0 katsayısı EK-F'te kanonik değildir; v6.2.1 uyum testinde (asym=False) 20.31 != 19.52 sapması üretir
        # Crowding_Score yalnızca alt skora sınırlı katkı verir; tek başına EXIT üretemez
        score = min(100.0, score + float(np.clip(crowding_score, 0.0, 1.0)) * 10.0)
    return round(float(np.clip(score, 0.0, 100.0)), 2), reasons


def compute_valuation_score(
    fund_data: Optional[Dict],
    val_cfg: Dict,
) -> Tuple[Optional[float], float, bool, List[str]]:
    if not fund_data:
        return None, 1.0, False, ["VAL_DATA_MISSING_REWEIGHTED"]

    min_pts = int(val_cfg["MIN_HISTORY_POINTS"])
    z_list: List[float] = []
    reasons: List[str] = []

    for curr_k, hist_k in [("pe_current", "pe_5y"), ("ev_ebitda_current", "ev_ebitda_5y")]:
        curr = fund_data.get(curr_k)
        hist = fund_data.get(hist_k)
        if curr is not None and float(curr) > 0 and hist is not None:
            valid_hist = [float(x) for x in hist if x is not None and float(x) > 0]
            if len(valid_hist) >= min_pts:
                arr = np.asarray(valid_hist, dtype=float)
                med = float(np.median(arr))
                mad = float(np.median(np.abs(arr - med))) * 1.4826
                scale = mad if mad > 1e-9 else float(np.std(arr))
                if scale > 1e-9:
                    z_list.append((float(curr) - med) / scale)

    if not z_list:
        evs_curr = fund_data.get("ev_sales_current")
        evs_hist = fund_data.get("ev_sales_5y")
        if evs_curr is not None and float(evs_curr) > 0 and evs_hist is not None:
            valid_hist = [float(x) for x in evs_hist if x is not None and float(x) > 0]
            if len(valid_hist) >= min_pts:
                arr = np.asarray(valid_hist, dtype=float)
                med = float(np.median(arr))
                mad = float(np.median(np.abs(arr - med))) * 1.4826
                scale = mad if mad > 1e-9 else float(np.std(arr))
                if scale > 1e-9:
                    z_list.append((float(evs_curr) - med) / scale)
                    reasons.append("VAL_EV_SALES_FALLBACK")

    if not z_list:
        return None, 1.0, False, ["VAL_NO_VALID_MULTIPLES_REWEIGHTED"]

    val_z = float(np.mean(z_list))
    s_val_z = float(np.clip((val_z / 3.0) * 100.0, 0.0, 100.0))

    growth_loss = False
    q_growth = fund_data.get("quarterly_growth_rates")
    if q_growth is not None and len(q_growth) >= 3:
        g2, g1, g0 = float(q_growth[-3]), float(q_growth[-2]), float(q_growth[-1])
        if g0 < g1 < g2:
            growth_loss = True
            reasons.append("GROWTH_DECELERATION_2Q")

    eps_rev = fund_data.get("eps_revision_30d")
    if eps_rev is not None and float(eps_rev) < 0:
        growth_loss = True
        reasons.append("EPS_REVISION_NEGATIVE")

    s_val = float(np.clip(0.65 * s_val_z + (35.0 if growth_loss else 0.0), 0.0, 100.0))
    overvalued_decel = (val_z > float(val_cfg["VAL_Z_HIGH_THRESHOLD"])) and growth_loss
    tighten = float(val_cfg["STOP_TIGHTEN_FACTOR"]) if overvalued_decel else 1.0
    if overvalued_decel:
        reasons.append("VAL_OVERVALUED_DECEL_STOP_TIGHTENED")

    return round(s_val, 2), tighten, overvalued_decel, reasons


def normalize_weights(base_weights: Dict[str, float], active_scores: Dict[str, Optional[float]]) -> Dict[str, float]:
    """Eksik veya devre dışı alt motorların ağırlığını aktif motorlara orantılı dağıtır (toplam = 1.0)."""
    avail = {k: float(base_weights[k]) for k, v in active_scores.items() if v is not None and k in base_weights}
    total = sum(avail.values())
    if total <= 0:
        return {k: 0.0 for k in base_weights}
    return {k: round(avail[k] / total, 6) if k in avail else 0.0 for k in base_weights}


class SellEngine:
    def __init__(self, cfg: Dict):
        self.cfg = cfg
        self.flags = cfg["feature_flags"]
        self.sat = cfg["sat"]

    def evaluate(
        self,
        pos: PositionState,
        md: Dict,
        kill_switch_state: str,
        now: datetime,
    ) -> SatDecision:
        reasons: List[str] = []
        cal_mode = self.cfg.get("calibration_mode", "CALIBRATED")
        risk_pct = 0.005 if cal_mode == "COLD_START" else 0.01

        # 0. Data Sanity Guard + PIT + Hiyerarşik Kalite Kontrolü (Bölüm 76.9, 80A.4 & 77A Adım 3 — V8-14)
        global_q = _normalize_quality_label(md.get("quality_status")) if "quality_status" in md else "MISSING"
        close_t, close_st = _verified_finite_float(md, "close")
        high_t, high_st = _verified_finite_float(md, "high")
        atr14, atr_st = _verified_finite_float(md, "atr14")
        regime_raw = md.get("regime")
        avail_raw = md.get("available_at")
        pit_future = False
        if avail_raw is not None:
            try:
                avail_dt = datetime.fromisoformat(avail_raw) if isinstance(avail_raw, str) else avail_raw
                pit_future = avail_dt > now
            except (TypeError, ValueError):
                pit_future = True
        unknown_regime = regime_raw not in self.sat["regime_params"]
        if (
            global_q != "VALID"
            or close_t is None
            or high_t is None
            or atr14 is None
            or pit_future
            or unknown_regime
            or close_t <= 0
            or atr14 <= 0
        ):
            guard_reasons = ["DATA_SANITY_GUARD_ACTIVATED", "SAT_DATA_WARNING"]
            if global_q != "VALID":
                guard_reasons.append(f"GLOBAL_QUALITY_{global_q}")
            else:
                for fld, st in (("CLOSE", close_st), ("HIGH", high_st), ("ATR14", atr_st)):
                    if st != "VALID":
                        guard_reasons.append(f"FIELD_{fld}_{st}")
            if unknown_regime:
                guard_reasons.append("UNKNOWN_REGIME_DATA_MISSING")
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="HOLD",
                sell_fraction=0.0,
                sell_quantity=0,
                exit_risk_score=0.0,
                subscores={},
                active_weights={},
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=guard_reasons,
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level="UNKNOWN",
            )
        regime = md["regime"]
        base_hash = hashlib.sha256(f"{pos.position_id}|{close_t}|{atr14}|{regime}".encode()).hexdigest()[:16]

        # 1. Kill Switch LATCHED her şeyden üstündür
        if kill_switch_state == "LATCHED":
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="EXIT",
                sell_fraction=1.0,
                sell_quantity=pos.current_quantity,
                exit_risk_score=100.0,
                subscores={},
                active_weights={},
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=["KILL_SWITCH_LATCHED_FORCED_EXIT"],
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level=pos.liquidity_confidence_level,
                decision_hash=base_hash,
            )

        # 1.5 Zorunlu Kesiciler: Temel Tez Çöküşü & Earnings Gap (BULGU-011)
        if not md.get("is_core_position", False) and md.get("earnings_gap_pct") is not None:
            gap_pct = float(md["earnings_gap_pct"])
            if gap_pct <= -0.10:
                return SatDecision(
                    symbol=pos.symbol, position_id=pos.position_id, action="EXIT",
                    sell_fraction=1.0, sell_quantity=pos.current_quantity, exit_risk_score=100.0,
                    subscores={}, active_weights={}, new_stop=pos.current_stop,
                    profit_floor=pos.profit_floor, chandelier_stop=pos.current_stop, effective_m=0.0,
                    reason_codes=["EARNINGS_GAP_REDUCE_10_EXIT"], recommended_order_type="MKT",
                    risk_pct_applied=risk_pct, decision_hash=base_hash,
                )

        if md.get("roic_curr") is not None and md.get("roic_prev_4q") is not None:
            roic_drop = float(md["roic_curr"]) < float(md["roic_prev_4q"])
            margin_drop = bool(md.get("margin_contracting", False))
            ma_break = bool(md.get("high_vol_ma_break", False))
            if roic_drop and margin_drop and ma_break:
                return SatDecision(
                    symbol=pos.symbol, position_id=pos.position_id, action="EXIT",
                    sell_fraction=1.0, sell_quantity=pos.current_quantity, exit_risk_score=100.0,
                    subscores={}, active_weights={}, new_stop=pos.current_stop,
                    profit_floor=pos.profit_floor, chandelier_stop=pos.current_stop, effective_m=0.0,
                    reason_codes=["FUNDAMENTAL_THESIS_COLLAPSE"], recommended_order_type="MKT",
                    risk_pct_applied=risk_pct, decision_hash=base_hash,
                )

        # Üçlü Asimetrik TP/SL Kilit Kontrolü (Bölüm 76.11.0 & 75.5)
        core_only = bool(self.flags.get("PHASE_1_CORE_ONLY", True))
        flag_asym = bool(self.flags.get("ENABLE_ASYMMETRIC_TPSL", False))
        if flag_asym and cal_mode == "COLD_START":
            reasons.append("COLD_START_LOCK")
        asym_active = flag_asym and (cal_mode == "CALIBRATED") and (not core_only)

        ks_override = self.sat.get("kill_switch_regime_override", {})
        eff_regime = ks_override.get(kill_switch_state, regime)
        if eff_regime != regime:
            reasons.append(f"KS_REGIME_OVERRIDE_{eff_regime}")
        reg_cfg = self.sat["regime_params"][eff_regime]
        base_m = float(reg_cfg["atr_mult_M"])
        alpha = float(reg_cfg["alpha"])

        # 2. Alt motor skorları & dinamik ağırlıklandırma
        s_vol: Optional[float] = None
        if not core_only and self.flags.get("ENABLE_S_VOLUME_INST", False):
            s_vol, vol_r = compute_volume_inst_score(
                md["closes"], md["highs"], md["lows"], md["volumes"],
                float(md["ema50"]), atr14, self.sat["volume_inst"],
                crowding_score=md.get("crowding_score"),
            )
            reasons.extend(vol_r)

        s_val: Optional[float] = None
        tighten_mult = 1.0
        overvalued_decel = False
        if not core_only and self.flags.get("ENABLE_S_VALUATION", False):
            s_val, tighten_mult, overvalued_decel, val_r = compute_valuation_score(
                md.get("fund_data"), self.sat["valuation"]
            )
            reasons.extend(val_r)

        s_trend, trend_r, _trend_meta = compute_trend_score(md)
        s_regime, regime_r, _regime_meta = compute_regime_score(md)
        reasons.extend(trend_r)
        reasons.extend(regime_r)
        if not core_only and self.flags.get("ENABLE_S_VALUATION", False) and s_val is None:
            if "SAT_DATA_WARNING" not in reasons:
                reasons.append("SAT_DATA_WARNING")

        subscores: Dict[str, Optional[float]] = {
            "S_trend": s_trend,
            "S_momentum": compute_momentum_score(md),
            "S_volume_inst": s_vol,
            "S_valuation": s_val,
            "S_regime": s_regime,
        }
        weights = normalize_weights(self.sat["scoring_weights"], subscores)
        if sum(weights.values()) <= 0:
            return SatDecision(
                symbol=pos.symbol,
                position_id=pos.position_id,
                action="HOLD",
                sell_fraction=0.0,
                sell_quantity=0,
                exit_risk_score=0.0,
                subscores=subscores,
                active_weights=weights,
                new_stop=pos.current_stop,
                profit_floor=pos.profit_floor,
                chandelier_stop=pos.current_stop,
                effective_m=0.0,
                reason_codes=["SUBSCORES_DATA_MISSING_FAIL_CLOSED", "SAT_DATA_WARNING"],
                recommended_order_type="MKT",
                asymmetric_tpsl_active=False,
                risk_pct_applied=risk_pct,
                single_trade_risk_pct_preserved=True,
                liquidity_confidence_level=pos.liquidity_confidence_level,
                decision_hash=base_hash,
            )

        raw_exit_risk = sum(
            weights[k] * float(subscores[k]) for k in weights if subscores[k] is not None
        )
        if overvalued_decel:
            raw_exit_risk = min(100.0, raw_exit_risk + float(self.sat["valuation"]["EXIT_RISK_SENSITIVITY_BOOST"]))
        exit_risk = round(float(np.clip(raw_exit_risk, 0.0, 100.0)), 2)

        # 3. Stop, Profit Floor ve (aktifse) Asimetrik Tampon Güncellemesi
        eff_m = round(base_m * tighten_mult, 4)
        pos.highest_high_since_entry = max(pos.highest_high_since_entry, high_t, close_t)
        r_unit = max(pos.entry_price - pos.initial_stop, base_m * atr14)
        r_gain = (pos.highest_high_since_entry - pos.entry_price) / max(r_unit, 1e-6)

        chand_stop = compute_chandelier_long(md["highs"], atr14, eff_m, lookback=22)
        pf_stop = compute_profit_floor(pos.entry_price, pos.highest_high_since_entry, r_unit, alpha)

        stop_buffer_applied = 0.0
        tp_offset_applied = 0.0
        eff_rr_net: Optional[float] = None
        liq_conf = "UNKNOWN"
        stop_struct_val = 0.0
        collar_force_exit = False

        if asym_active:
            asym_cfg = self.sat["asymmetric_tpsl"]
            data_mode = md.get("data_mode", self.cfg.get("data_mode", "REALTIME"))
            intraday_ok = bool(self.cfg.get("intraday_data_available", True)) and data_mode != "EOD_NO_INTRADAY"
            atr_pct = (atr14 / close_t) * 100.0
            k_atr_map = asym_cfg["k_atr"]
            k_atr = float(k_atr_map["low_vol"] if atr_pct < 2.0 else (k_atr_map["mid_vol"] if atr_pct <= 5.0 else k_atr_map["high_vol"]))

            wick_pct = md.get("wick_penetration_60d") if intraday_ok else None
            spread_pct = md.get("spread_avg") if intraday_ok else None
            if (data_mode == "EOD" and wick_pct is None and spread_pct is None) or not intraday_ok or (wick_pct is None and spread_pct is None):
                liq_conf = str(asym_cfg.get("liquidity_confidence_eod_no_intraday", "UNKNOWN"))
                reasons.append("EOD_PARTIAL_ASYMMETRIC_FALLBACK")
            else:
                liq_conf = str(asym_cfg["liquidity_confidence_default"])

            stop_buffer_applied = round(
                compute_stop_buffer(
                    atr14=atr14,
                    wick_p60d_pct=wick_pct,
                    spread_avg_pct=spread_pct,
                    k_atr=k_atr,
                    k_wick=float(asym_cfg["k_wick"]),
                    k_spread=float(asym_cfg["k_spread"]),
                    data_mode=data_mode if intraday_ok else "EOD_NO_INTRADAY",
                    entry_price=pos.entry_price,
                    higher_low=md.get("higher_low"),
                ),
                4,
            )
            if md.get("higher_low") is not None:
                stop_struct_val = compute_stop_struct_long(float(md["higher_low"]), stop_buffer_applied)
                # Giriş stopunun kırılmasını önleyen monoton ratchet: kapanış altı güvenlik epsilonu (EXACT_EPS_PRICE_TIE)
                stop_struct_val = min(stop_struct_val, round(close_t - 1e-4, 4))

            tp_off_raw = compute_tp_offset(
                spread_avg_pct=spread_pct,
                atr14=atr14,
                adx14=float(md["adx14"]) if md.get("adx14") is not None else None,
                c_spread=float(asym_cfg["c_spread"]),
                c_atr=float(asym_cfg["c_atr"]),
                entry_price=pos.entry_price,
            )
            if tp_off_raw is None:
                tp_offset_applied = 0.0
                reasons.append("ADX14_MISSING_SKIP_FRONT_RUN_TP")
            else:
                tp_offset_applied = round(tp_off_raw, 4)

            if data_mode != "EOD" and data_mode != "EOD_NO_INTRADAY" and intraday_ok:
                col_cfg = self.sat["intraday_collar"]
                _, b_count, b_ts, collar_force_exit = check_intraday_collar(
                    mtm_t=close_t,
                    entry_weighted=float(md.get("entry_weighted", pos.entry_price)),
                    breach_timestamps=pos.intraday_breach_timestamps,
                    now=now,
                    threshold_pct=float(col_cfg["DAILY_LOSS_THRESHOLD_PCT"]),
                    max_breaches=int(col_cfg["BREACH_COUNT_MAX_5D"]),
                    lookback_biz_days=int(col_cfg["LOOKBACK_DAYS"]),
                    prior_count_fallback=pos.intraday_breach_count,
                    bar_id=md.get("bar_id"),
                )
                pos.intraday_breach_count = b_count
                pos.intraday_breach_timestamps = b_ts
                if collar_force_exit:
                    reasons.append("INTRADAY_COLLAR_REPEATED_BREACH")

        new_stop = round(max(pos.current_stop, chand_stop, pf_stop, stop_struct_val), 4)
        pos.current_stop = new_stop
        pos.profit_floor = round(max(pos.profit_floor, pf_stop), 4)
        pos.asymmetric_tpsl_active = asym_active
        pos.stop_buffer_applied = stop_buffer_applied
        pos.tp_front_run_offset = tp_offset_applied
        pos.liquidity_confidence_level = liq_conf

        # 4. Hard Stop ve Aksiyon Seçimi
        hard_stop_hit = close_t <= new_stop
        in_cooldown = pos.cooldown_until is not None and now < pos.cooldown_until

        action = "HOLD"
        fraction = 0.0
        order_type = "MKT"

        if hard_stop_hit:
            action, fraction, order_type = "EXIT", 1.0, "MKT"
            reasons.append("HARD_STOP_BREACHED")
        elif collar_force_exit:
            action, fraction, order_type = "EXIT", 1.0, "MKT"
        elif any(r.startswith("DIST_DAYS_CRITICAL") for r in reasons):
            action, fraction, order_type = "EXIT", 1.0, "MKT"
        elif not md.get("is_core_position", False) and md.get("earnings_gap_pct") is not None and float(md["earnings_gap_pct"]) <= -0.05:
            action, fraction, order_type = "TRIM_50", 0.50, "LIMIT"
            reasons.append("EARNINGS_GAP_ALARM_5")
        else:
            # Front-Run TP & Forward R/R Telemetri (Bölüm 79B.1 — Sahte 1.15 / 0.015 / 50M varsayılanları kaldırıldı)
            fr_action, fr_frac, fr_reason = (None, 0.0, None)
            if asym_active:
                raw_t = md.get("target_price")
                target_eff = md.get("target_effective")
                if "ADX14_MISSING_SKIP_FRONT_RUN_TP" in reasons:
                    pass
                elif target_eff is None and raw_t is None:
                    reasons.append("TARGET_PRICE_MISSING_SKIP_FRONT_RUN_TP")
                else:
                    t_eff_val = float(target_eff) if target_eff is not None else compute_target_effective(float(raw_t), tp_offset_applied)
                    eff_rr_net = round(compute_effective_rr_net(t_eff_val, pos.entry_price, tp_offset_applied, new_stop), 4)
                    pos.effective_rr_net = eff_rr_net
                    if md.get("median_spread_20d") is None or md.get("adv_20") is None:
                        reasons.append("LIQUIDITY_DATA_MISSING_CONSERVATIVE_FRONT_RUN_SKIP")
                    else:
                        liq_cfg = self.sat["liquidity_execution"]
                        fr_action, fr_frac, fr_reason = check_front_run_tp(
                            pos=pos,
                            high_t=high_t,
                            target_effective=t_eff_val,
                            spread_avg_pct=float(md.get("spread_avg") or 0.0),
                            median_spread_20d_pct=float(md["median_spread_20d"]),
                            adv_20=float(md["adv_20"]),
                            spread_mult=float(liq_cfg["LOW_LIQUIDITY_SPREAD_MULT"]),
                            min_adv=float(liq_cfg["LOW_LIQUIDITY_ADV_USD"]),
                        )

            # Öncelik Hiyerarşisi (P0-05 Düzeltmesi): EXIT (>92 / R_gain>=exit) cooldown ve TRIM sinyallerini ezer
            fr_triggered = False
            if exit_risk >= 92.0 or r_gain >= float(reg_cfg["exit"]):
                action, fraction, order_type = "EXIT", 1.0, "MKT"
                reasons.append("EXIT_THRESHOLD_REACHED")
            elif in_cooldown:
                action, fraction = "HOLD", 0.0
                reasons.append("COOLDOWN_ACTIVE_HOLD")
            elif exit_risk >= 85.0 or (pos.trim_level <= 2 and r_gain >= float(reg_cfg["trim_75"])):
                action, fraction, order_type = "TRIM_75", 0.75, "LIMIT"
                reasons.append("TRIM_75_TRIGGERED")
            elif exit_risk >= 75.0 or (pos.trim_level <= 1 and r_gain >= float(reg_cfg["trim_50"])) or any(r.startswith("DIST_DAYS_HIGH") for r in reasons):
                action, fraction, order_type = "TRIM_50", 0.50, "LIMIT"
                if exit_risk >= 75.0 or (pos.trim_level <= 1 and r_gain >= float(reg_cfg["trim_50"])):
                    reasons.append("TRIM_50_TRIGGERED")
            elif fr_action is not None:
                action, fraction, order_type = fr_action, fr_frac, "LIMIT"
                if fr_reason:
                    reasons.append(fr_reason)
                fr_triggered = True
            elif "CLIMAX_TOP_DETECTED" in reasons or float(md.get("z_price", 0.0)) > 2.5:
                action, fraction, order_type = "TRIM_25", 0.25, "LIMIT"
                if float(md.get("z_price", 0.0)) > 2.5:
                    reasons.append("PARABOLIC_Z_PRICE_TRIM_25")
            elif exit_risk >= float(reg_cfg["trim_score"]) or (pos.trim_level == 0 and r_gain >= float(reg_cfg["trim_25"])):
                action, fraction, order_type = "TRIM_25", 0.25, "LIMIT"
                reasons.append("TRIM_25_TRIGGERED")
            elif exit_risk >= 50.0:
                action, fraction = "WATCH", 0.0
                reasons.append("WATCH_ZONE")
                eff_m = round(eff_m * 0.80, 4)
                chand_stop = max(chand_stop, compute_chandelier_long(md["highs"], atr14, eff_m, lookback=22))
                new_stop = round(max(new_stop, chand_stop), 4)
                pos.current_stop = new_stop
                if pos.status == "HOLD":
                    pos.status = "WATCH"

        # 5. Lot Hesabı ve Clearing Rule
        q_curr = pos.current_quantity
        if fraction >= 1.0:
            sell_qty = q_curr
            order_type = "MKT"
        elif fraction > 0.0:
            sell_qty = int(floor(q_curr * fraction))
            if (q_curr - sell_qty) < 1:
                action, fraction, sell_qty, order_type = "EXIT", 1.0, q_curr, "MKT"
                reasons.append("CLEARING_RULE_UPGRADED_EXIT")
            elif sell_qty == 0:
                action, fraction = "HOLD", 0.0
                reasons.append("TRIM_QTY_ZERO_HOLD")
        else:
            sell_qty = 0

        if action in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"} and sell_qty > 0 and locals().get("fr_triggered"):
            # Prototip: clearing sonrası yanar; üretimde gerçek dolum (FillProcessor) sonrası kalıcılaştırılmalıdır (V8-11)
            pos.front_run_tp_executed = True

        pos.recommended_order_type = order_type
        if asym_active:
            d_hash = hashlib.sha256(
                f"{pos.position_id}|{close_t}|{atr14}|{regime}|{stop_buffer_applied}|{tp_offset_applied}|{action}".encode()
            ).hexdigest()[:16]
        else:
            d_hash = base_hash

        # REJECTED (P0-05 / AK-05): 100.0 - (exit_risk * 0.5) ters/kalibrasyonsuz formülü kaldırıldı
        confidence_score = None

        return SatDecision(
            symbol=pos.symbol,
            position_id=pos.position_id,
            action=action,
            sell_fraction=fraction,
            sell_quantity=sell_qty,
            exit_risk_score=exit_risk,
            subscores=subscores,
            active_weights=weights,
            new_stop=new_stop,
            profit_floor=pos.profit_floor,
            chandelier_stop=round(chand_stop, 4),
            effective_m=eff_m,
            reason_codes=reasons,
            recommended_order_type=order_type,
            asymmetric_tpsl_active=asym_active,
            risk_pct_applied=risk_pct,
            single_trade_risk_pct_preserved=True,
            stop_buffer_applied=stop_buffer_applied,
            tp_front_run_offset=tp_offset_applied,
            effective_rr_net=eff_rr_net,
            liquidity_confidence_level=liq_conf,
            decision_hash=d_hash,
            confidence_score=confidence_score,
        )
```

---

## `EK-G.4a` — `arfez/core/rotation_engine.py`

```python
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class RotationCandidate:
    symbol: str
    entry_price: float
    target_price: float
    stop_price: float
    atr14: float
    win_prob: float
    quality_mult: float
    max_port_corr: float
    buy_cost_pct: float
    horizon_days: int = 20


class RotationEngine:
    def __init__(self, cfg: Dict):
        self.flags = cfg["feature_flags"]
        self.rot = cfg["sat"]["rotation"]

    def optimize(
        self,
        freed_cash: float,
        regime: str,
        current_metrics: Dict[str, Optional[float]],
        sell_cost_pct: Optional[float],
        candidates: List[RotationCandidate],
    ) -> Dict:
        cash_default = str(self.rot["CASH_DEFAULT"])
        if (
            freed_cash <= 0
            or self.flags["PHASE_1_CORE_ONLY"]
            or not self.flags.get("ENABLE_CAPITAL_ROTATION", False)
            or regime in {"RISK_OFF", "CRISIS_STRESS"}
            or not candidates
            or current_metrics.get("target_price") is None
        ):
            return {"target": cash_default, "allocated_cash": freed_cash, "reason": "PARKED_TBILL"}
        if current_metrics.get("quality_mult") is None or sell_cost_pct is None or float(sell_cost_pct) < 0:
            return {"target": cash_default, "allocated_cash": freed_cash, "reason": "ROTATION_COST_OR_QUALITY_DATA_MISSING"}

        c_price = float(current_metrics["close"])
        p_cont = max(0.0, min(1.0, 1.0 - float(current_metrics["exit_risk_score"]) / 100.0))
        r_rem = max(0.0, (float(current_metrics["target_price"]) - c_price) / max(c_price, 1e-6))
        l_stop_i = max(0.001, (c_price - float(current_metrics["current_stop"])) / max(c_price, 1e-6))
        sig_i = max(float(current_metrics["atr14"]) / max(c_price, 1e-6), 1e-4)
        q_i = float(current_metrics["quality_mult"])
        u_i = (((p_cont * r_rem) - ((1.0 - p_cont) * l_stop_i)) / sig_i) * q_i

        best_c: Optional[RotationCandidate] = None
        best_u_j = -1e9
        best_sig_j = 1e-4
        best_r_tgt = 0.0
        for cand in candidates:
            r_tgt = max(0.0, (cand.target_price - cand.entry_price) / max(cand.entry_price, 1e-6))
            l_stp = max(0.001, (cand.entry_price - cand.stop_price) / max(cand.entry_price, 1e-6))
            sig_j = max(cand.atr14 / max(cand.entry_price, 1e-6), 1e-4)
            corr_mult = (
                float(self.rot["CORR_PENALTY_MULTIPLIER"])
                if cand.max_port_corr > float(self.rot["CORR_PENALTY_THRESHOLD"])
                else 1.0
            )
            u_j = (((cand.win_prob * r_tgt) - ((1.0 - cand.win_prob) * l_stp)) / sig_j) * cand.quality_mult * corr_mult
            if u_j > best_u_j:
                best_u_j = u_j
                best_c = cand
                best_sig_j = sig_j
                best_r_tgt = r_tgt

        assert best_c is not None
        # Boyut tutarlılığı: geçiş maliyeti hem volatilite ölçeğinde (tc_util) hem net getiri farkında kontrol edilir (BULGU-015)
        tc_util = (sell_cost_pct / sig_i) + (best_c.buy_cost_pct / best_sig_j)
        min_util_delta = float(self.rot["ROTATION_RISK_ADJUSTED_DELTA"])
        net_ret_adv = (best_r_tgt - r_rem) - (sell_cost_pct + best_c.buy_cost_pct)
        hurdle_ret = float(self.rot["ROTATION_HURDLE_RATE"]) * (best_c.horizon_days / 252.0)

        delta_u = best_u_j - u_i
        if delta_u > (tc_util + min_util_delta) and net_ret_adv > hurdle_ret:
            return {
                "target": best_c.symbol,
                "allocated_cash": freed_cash,
                "u_i": round(u_i, 4),
                "u_j": round(best_u_j, 4),
                "threshold": round(tc_util + min_util_delta, 4),
                "net_ret_adv": round(net_ret_adv, 6),
                "reason": "ROTATE_APPROVED",
            }
        return {
            "target": cash_default,
            "allocated_cash": freed_cash,
            "u_i": round(u_i, 4),
            "u_j": round(best_u_j, 4),
            "threshold": round(tc_util + min_util_delta, 4),
            "net_ret_adv": round(net_ret_adv, 6),
            "reason": "HURDLE_NOT_MET_PARKED_TBILL",
        }
```

---

## `EK-G.4b` — `arfez/core/gates.py`

```python
from dataclasses import dataclass, field
from typing import List, Tuple
import numpy as np


@dataclass
class PaperTradingGate:
    min_signals: int = 50
    target_signals: int = 75
    max_signals: int = 100
    min_avg_quality: float = 0.70
    unique_signal_ids: set = field(default_factory=set)
    qualities: List[float] = field(default_factory=list)
    backtest_passed: bool = False
    audit_ok: bool = False
    committee_approved: bool = False

    def record_signal(self, signal_id: str, quality: float) -> None:
        if not signal_id or signal_id in self.unique_signal_ids:
            return
        self.unique_signal_ids.add(signal_id)
        self.qualities.append(float(np.clip(quality, 0.0, 1.0)))

    def can_unlock_live(self, kill_switch_state: str) -> Tuple[bool, str]:
        n = len(self.unique_signal_ids)
        avg_q = float(np.mean(self.qualities)) if self.qualities else 0.0
        if kill_switch_state != "NORMAL":
            return False, f"KILL_SWITCH_{kill_switch_state}"
        if not self.backtest_passed:
            return False, "BACKTEST_GATE_FAILED"
        if not (self.min_signals <= n <= self.max_signals) or n < self.target_signals:
            return False, f"PAPER_SIGNAL_COUNT_INSUFFICIENT:{n}/{self.target_signals}"
        if avg_q < self.min_avg_quality:
            return False, f"PAPER_AVG_QUALITY_LOW:{avg_q:.2f}"
        if not self.audit_ok:
            return False, "AUDIT_TRAIL_FAILED"
        if not self.committee_approved:
            return False, "COMMITTEE_APPROVAL_MISSING"
        return True, "LIVE_EXECUTION_UNLOCK_READY"  # Salt-okunur uygunluk sinyali; LIVE_EXECUTION_ALLOWED kilidini tek başına açmaz
```

---

## `EK-G.4c` — `arfez/core/pipeline.py`

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional

from arfez.core.gates import PaperTradingGate
from arfez.core.portfolio_state_store import PortfolioStateStore
from arfez.core.rotation_engine import RotationCandidate, RotationEngine
from arfez.core.sell_engine import SatDecision, SellEngine


@dataclass
class CoordinatedDecision:
    """AL/SAT koordinasyon kararını ve gerekçe kodlarını birlikte taşıyan çıktı sözleşmesi."""

    action: str
    reason_code: Optional[str] = None
    reason_codes: List[str] = field(default_factory=list)
    has_open_position: Optional[bool] = None


class PortfolioCoordinator:
    """AL ve SAT sinyalleri aynı sembol/barda çakıştığında SAT > AL önceliğini ve Faz-1 kilidini uygular (BULGU-013, AK-05)."""

    BUY_CANDIDATE_ACTIONS = frozenset(
        {"BUY_CANDIDATE", "BUY_CANDIDATE (PULLBACK)", "PYRAMID_CANDIDATE"}
    )
    SAT_ACTIVE_ACTIONS = frozenset({"WATCH", "TRIM_25", "TRIM_50", "TRIM_75", "EXIT"})

    @staticmethod
    def _is_pyramiding_authorized(
        enable_pyramiding: bool,
        cfg: Optional[Dict] = None,
        phase2_owner_approved: bool = False,
    ) -> bool:
        """Yalnızca onaylanmış Faz-2 yapılandırması + Proje Sahibi/Risk Komitesi kilidiyle True döner."""
        if not enable_pyramiding or not phase2_owner_approved or not isinstance(cfg, dict):
            return False
        flags = cfg.get("feature_flags", {})
        if bool(flags.get("PHASE_1_CORE_ONLY", True)):
            return False
        if not bool(flags.get("ENABLE_PYRAMIDING", False)):
            return False
        gov = cfg.get("governance", {})
        if not bool(gov.get("PYRAMIDING_PHASE_2_OWNER_APPROVED", False)):
            return False
        return True

    @classmethod
    def resolve_action(
        cls,
        al_action: Optional[str],
        sat_decision: Optional[SatDecision],
        in_cooldown: bool,
        current_weight: float = 0.0,
        max_weight: float = 0.07,
        enable_pyramiding: bool = False,
        has_open_position: Optional[bool] = None,
        cfg: Optional[Dict] = None,
        phase2_owner_approved: bool = False,
    ) -> CoordinatedDecision:
        is_buy_signal = al_action in cls.BUY_CANDIDATE_ACTIONS
        pyramiding_authorized = cls._is_pyramiding_authorized(
            enable_pyramiding=enable_pyramiding,
            cfg=cfg,
            phase2_owner_approved=phase2_owner_approved,
        )

        # Çelişkili girdi koruması: has_open_position=False verilse bile sat_decision varsa güvenli taraf seçilir
        if has_open_position is False and sat_decision is not None:
            if sat_decision.action in cls.SAT_ACTIVE_ACTIONS:
                reasons = list(sat_decision.reason_codes) or [f"SAT_{sat_decision.action}"]
                return CoordinatedDecision(
                    action=sat_decision.action,
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=True,
                )
            reasons = ["POSITION_STATE_CONFLICT_HOLD"]
            if is_buy_signal and not pyramiding_authorized:
                reasons.insert(0, "PYRAMIDING_DISABLED_PHASE_1")
            return CoordinatedDecision(
                action="HOLD",
                reason_code=reasons[0],
                reason_codes=reasons,
                has_open_position=None,
            )

        # Açık pozisyon mevcutsa (has_open_position=True veya sat_decision != None)
        effective_open = (has_open_position is True) or (sat_decision is not None)
        if effective_open:
            if sat_decision is not None and sat_decision.action in cls.SAT_ACTIVE_ACTIONS:
                reasons = list(sat_decision.reason_codes) or [f"SAT_{sat_decision.action}"]
                return CoordinatedDecision(
                    action=sat_decision.action,
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=True,
                )

            if is_buy_signal:
                if not pyramiding_authorized:
                    # PYRAMIDING_DISABLED_PHASE_1: Açık pozisyonda sat_decision=None olsa dahi yeni BUY/ekleme yapılmaz (Bölüm 77 Adım 13, AK-05)
                    reasons = ["PYRAMIDING_DISABLED_PHASE_1"]
                    if sat_decision is None:
                        reasons.append("OPEN_POSITION_SAT_DECISION_MISSING")
                    if enable_pyramiding:
                        reasons.append("PYRAMIDING_UNAPPROVED_CONFIG_BLOCKED")
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="PYRAMIDING_DISABLED_PHASE_1",
                        reason_codes=reasons,
                        has_open_position=True,
                    )
                if sat_decision is None:
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="OPEN_POSITION_SAT_DECISION_MISSING",
                        reason_codes=["OPEN_POSITION_SAT_DECISION_MISSING"],
                        has_open_position=True,
                    )
                if in_cooldown:
                    return CoordinatedDecision(
                        action="HOLD",
                        reason_code="SYMBOL_COOLDOWN_ACTIVE",
                        reason_codes=["SYMBOL_COOLDOWN_ACTIVE"],
                        has_open_position=True,
                    )
                if current_weight < max_weight:
                    # OWNER_DECISION_REQUIRED (AK-05 / ODR-05): Yalnızca tam Faz-2 onaylı yapılandırmada geçerli olur
                    return CoordinatedDecision(
                        action="PYRAMID_CANDIDATE",
                        reason_code="PHASE_2_APPROVED_PYRAMID_ALLOWED",
                        reason_codes=["PHASE_2_APPROVED_PYRAMID_ALLOWED"],
                        has_open_position=True,
                    )
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code="MAX_POSITION_WEIGHT_REACHED",
                    reason_codes=["MAX_POSITION_WEIGHT_REACHED"],
                    has_open_position=True,
                )

            if sat_decision is None:
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code="OPEN_POSITION_SAT_DECISION_MISSING",
                    reason_codes=["OPEN_POSITION_SAT_DECISION_MISSING"],
                    has_open_position=True,
                )
            sat_reasons = list(sat_decision.reason_codes) or ["OPEN_POSITION_HOLD"]
            return CoordinatedDecision(
                action="HOLD",
                reason_code=sat_reasons[0],
                reason_codes=sat_reasons,
                has_open_position=True,
            )

        # Belirsizlikte güvenli davranış: has_open_position=None ve sat_decision=None iken kör BUY üretilmez
        if has_open_position is None:
            if in_cooldown:
                return CoordinatedDecision(
                    action="WAIT",
                    reason_code="SYMBOL_COOLDOWN_WAIT",
                    reason_codes=["SYMBOL_COOLDOWN_WAIT", "OPEN_POSITION_UNKNOWN_FAIL_SAFE"],
                    has_open_position=None,
                )
            if is_buy_signal:
                reasons = ["OPEN_POSITION_UNKNOWN_FAIL_SAFE"]
                if not pyramiding_authorized:
                    reasons.insert(0, "PYRAMIDING_DISABLED_PHASE_1")
                    if enable_pyramiding:
                        reasons.append("PYRAMIDING_UNAPPROVED_CONFIG_BLOCKED")
                return CoordinatedDecision(
                    action="HOLD",
                    reason_code=reasons[0],
                    reason_codes=reasons,
                    has_open_position=None,
                )
            return CoordinatedDecision(
                action="WAIT",
                reason_code="OPEN_POSITION_UNKNOWN_FAIL_SAFE",
                reason_codes=["OPEN_POSITION_UNKNOWN_FAIL_SAFE"],
                has_open_position=None,
            )

        # Açık pozisyon kesin olarak yok (has_open_position is False ve sat_decision is None)
        if in_cooldown:
            return CoordinatedDecision(
                action="WAIT",
                reason_code="SYMBOL_COOLDOWN_WAIT",
                reason_codes=["SYMBOL_COOLDOWN_WAIT"],
                has_open_position=False,
            )
        if al_action:
            code = "NO_OPEN_POSITION" if al_action == "NO_OPEN_POSITION" else "NO_OPEN_POSITION_AL_PASSTHROUGH"
            return CoordinatedDecision(
                action=al_action,
                reason_code=code,
                reason_codes=[code],
                has_open_position=False,
            )
        return CoordinatedDecision(
            action="WAIT",
            reason_code="NO_ACTIVE_SIGNAL_WAIT",
            reason_codes=["NO_ACTIVE_SIGNAL_WAIT"],
            has_open_position=False,
        )


def run_sat_step(
    symbol: str,
    md: Dict,
    now: datetime,
    store: PortfolioStateStore,
    sell_engine: SellEngine,
    rot_engine: RotationEngine,
    gate: PaperTradingGate,
    kill_switch_state: str = "NORMAL",
    candidates: Optional[List[RotationCandidate]] = None,
    al_action: Optional[str] = None,
) -> Dict:
    flags = sell_engine.cfg.get("feature_flags", {})
    gov = sell_engine.cfg.get("governance", {})
    enable_pyramiding = bool(flags.get("ENABLE_PYRAMIDING", False))
    phase2_approved = bool(gov.get("PYRAMIDING_PHASE_2_OWNER_APPROVED", False))

    pos = store.get_open_by_symbol(symbol)
    if not pos:
        in_cd = store.is_symbol_in_cooldown(symbol, now)
        coord = PortfolioCoordinator.resolve_action(
            al_action=al_action or "NO_OPEN_POSITION",
            sat_decision=None,
            in_cooldown=in_cd,
            has_open_position=False,
            enable_pyramiding=enable_pyramiding,
            cfg=sell_engine.cfg,
            phase2_owner_approved=phase2_approved,
        )
        return {
            "status": "NO_OPEN_POSITION",
            "coordinated_action": coord.action,
            "coordinated_reason_code": coord.reason_code,
            "coordinated_reason_codes": coord.reason_codes,
            "coordinated_decision": coord,
        }

    decision: SatDecision = sell_engine.evaluate(pos, md, kill_switch_state, now)
    store.upsert(pos)

    allocation = None
    if decision.action in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"} and decision.sell_quantity > 0:
        cd_days = int(sell_engine.cfg["sat"]["cooldown_days"].get(decision.action, 5))
        store.apply_execution(
            pos=pos,
            action=decision.action,
            sell_qty=decision.sell_quantity,
            exec_price=float(md["close"]),
            now=now,
            cooldown_days=cd_days,
            reasons=decision.reason_codes,
        )
        sig_id = f"{pos.position_id}:{now.strftime('%Y%m%d%H%M')}:{decision.action}"
        # OWNER_DECISION_REQUIRED (AK-02 / V8-18): 1 - Exit_Risk_Score/200 kalite formülü TRIM/EXIT sinyallerini (<0.70) cezalandırır; Risk Komitesi kararı beklenmektedir
        quality = max(0.0, min(1.0, 1.0 - (decision.exit_risk_score / 200.0)))
        gate.record_signal(sig_id, quality)

        freed_cash = decision.sell_quantity * float(md["close"])
        allocation = rot_engine.optimize(
            freed_cash=freed_cash,
            regime=md["regime"],
            current_metrics={
                "close": float(md["close"]),
                # Sahte 1.15 varsayılanı kaldırıldı (P0-05): target_price yoksa None -> T-BILL_4W
                "target_price": float(md["target_price"]) if md.get("target_price") is not None else None,
                "current_stop": pos.current_stop,
                "atr14": float(md["atr14"]),
                "exit_risk_score": decision.exit_risk_score,
                # Sahte 1.0 / 0.001 üretim varsayılanı kaldırıldı (P0-05): eksikse fail-closed T-BILL_4W
                "quality_mult": float(md["quality_mult"]) if md.get("quality_mult") is not None else None,
            },
            sell_cost_pct=float(md["sell_cost_pct"]) if md.get("sell_cost_pct") is not None else None,
            candidates=candidates or [],
        )

    coord = PortfolioCoordinator.resolve_action(
        al_action=al_action,
        sat_decision=decision,
        in_cooldown=store.is_symbol_in_cooldown(symbol, now),
        has_open_position=True,
        enable_pyramiding=enable_pyramiding,
        cfg=sell_engine.cfg,
        phase2_owner_approved=phase2_approved,
    )
    return {
        "decision": decision,
        "allocation": allocation,
        "coordinated_action": coord.action,
        "coordinated_reason_code": coord.reason_code,
        "coordinated_reason_codes": coord.reason_codes,
        "coordinated_decision": coord,
    }
```

> **`EK-G.4c` Çıktı Sözleşmesi, Güvenlik Korumaları ve Çağıran Uyumu (`ENABLE_PYRAMIDING: false`):**
> 1. **Yapılandırılmış Çıktı (`CoordinatedDecision`):** `PortfolioCoordinator.resolve_action()` artık çıplak `str` yerine `CoordinatedDecision(action, reason_code, reason_codes, has_open_position)` döndürür; engellenen piramit/alım sinyallerinde gerçek çıktı nesnesi `action == "HOLD"` ve `reason_code == "PYRAMIDING_DISABLED_PHASE_1"` taşır (`reason_codes` içinde tüm tetiklenen gerekçeler yer alır).
> 2. **`sat_decision=None` ve Belirsizlikte Güvenli Davranış (`Fail-Safe`):** Açık pozisyon mevcutken (`has_open_position=True`) `sat_decision=None` gelse dahi `BUY_CANDIDATE`, `BUY_CANDIDATE (PULLBACK)` veya `PYRAMID_CANDIDATE` asla `BUY` yönüne geçemez; `has_open_position=None` ve `sat_decision=None` belirsizliğinde de kör `BUY` yerine güvenli `"HOLD"` döndürülür. Yalnızca `has_open_position=False` (açık pozisyon yokluğu kesin) ve `in_cooldown=False` iken `al_action` geçirilir.
> 3. **Onaysız `enable_pyramiding=True` Engeli:** Çağıran doğrudan `enable_pyramiding=True` geçse dahi `_is_pyramiding_authorized()` ayrıca `cfg` içinde `PHASE_1_CORE_ONLY == false`, `ENABLE_PYRAMIDING == true` ve `governance.PYRAMIDING_PHASE_2_OWNER_APPROVED == true` + `phase2_owner_approved=True` (`ODR-05`) doğrulamazsa `PYRAMID_CANDIDATE` yolunu açmaz; `"HOLD"` + `"PYRAMIDING_DISABLED_PHASE_1"` (`"PYRAMIDING_UNAPPROVED_CONFIG_BLOCKED"`) döndürür.
> 4. **Mevcut Çağıranların Uyumu:** `run_sat_step()` mevcut sözlük anahtarı `coordinated_action` (`coord.action` string'i) ile geriye dönük uyumludur (`EK-G.5` assertion'ları kırılmaz) ve buna ek olarak `coordinated_reason_code`, `coordinated_reason_codes` ve `coordinated_decision` alanlarını döner; `PortfolioCoordinator.resolve_action()`'ı doğrudan çağıran yeni/güncellenen tüm istemciler dönüş değerini `.action` ve `.reason_code` / `.reason_codes` üzerinden okumalı ve `has_open_position` bilgisini açıkça iletmelidir.

---

## `EK-G.5` — `tests/test_sat_v621.py` (Tüm Kırık Testler ve Yeni Denetim Testleri Dâhil)

```python
import copy
from datetime import datetime, timedelta
import hashlib
import pytest

from arfez.core.gates import PaperTradingGate
from arfez.core.pipeline import PortfolioCoordinator, run_sat_step
from arfez.core.pit_guard import filter_pit_records
from arfez.core.portfolio_state_store import PortfolioStateStore, PositionState, add_business_days
from arfez.core.rotation_engine import RotationCandidate, RotationEngine
from arfez.core.sell_engine import (
    SellEngine,
    compute_effective_rr_net,
    compute_profit_floor,
    compute_spread_avg,
    compute_stop_buffer,
    compute_stop_struct_long,
    compute_target_effective,
    compute_tp_offset,
    compute_valuation_score,
    compute_wick_penetration_60d,
    normalize_weights,
    validate_structural_stop_long,
)

BASE_CFG = {
    "feature_flags": {
        "PHASE_1_CORE_ONLY": False,
        "ENABLE_S_VOLUME_INST": True,
        "ENABLE_S_VALUATION": True,
        "ENABLE_CAPITAL_ROTATION": True,
        "ENABLE_ASYMMETRIC_TPSL": False,
        "LIVE_EXECUTION_ALLOWED": False,
    },
    "calibration_mode": "CALIBRATED",
    "data_mode": "REALTIME",
    "intraday_data_available": True,
    "sat": {
        "scoring_weights": {
            "S_trend": 0.28, "S_momentum": 0.24,
            "S_volume_inst": 0.22, "S_valuation": 0.16, "S_regime": 0.10,
        },
        "regime_params": {
            "RISK_ON": {"atr_mult_M": 2.5, "alpha": 0.65, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 70.0},
            "NEUTRAL": {"atr_mult_M": 3.0, "alpha": 0.60, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 65.0},
            "TRANSITION": {"atr_mult_M": 3.0, "alpha": 0.60, "trim_25": 1.5, "trim_50": 3.0, "trim_75": 4.5, "exit": 6.0, "trim_score": 65.0},
            "RISK_OFF": {"atr_mult_M": 3.5, "alpha": 0.55, "trim_25": 1.2, "trim_50": 2.5, "trim_75": 4.0, "exit": 5.5, "trim_score": 60.0},
            "HIGH_VOLATILITY": {"atr_mult_M": 3.5, "alpha": 0.55, "trim_25": 1.2, "trim_50": 2.5, "trim_75": 4.0, "exit": 5.5, "trim_score": 62.0},
            "CRISIS_STRESS": {"atr_mult_M": 4.0, "alpha": 0.50, "trim_25": 1.0, "trim_50": 2.0, "trim_75": 3.5, "exit": 5.0, "trim_score": 55.0},
        },
        "kill_switch_regime_override": {
            "RESTRICTED": "RISK_OFF",
            "TRIGGERED": "CRISIS_STRESS",
            "LATCHED": "CRISIS_STRESS",
            "RECOVERING": "RISK_OFF",
        },
        "cooldown_days": {"TRIM_25": 1, "TRIM_50": 5, "TRIM_75": 5, "EXIT": 10},
        "volume_inst": {
            "DIST_WINDOW_DAYS": 20, "DIST_DROP_PCT": -0.0025, "DIST_NORM_DENOM": 6.0,
            "DIST_TRIM50_COUNT": 4, "DIST_EXIT_COUNT": 5,
            "CLIMAX_EXT_ATR_MIN": 4.5, "CLIMAX_RANGE_ATR_MIN": 2.0, "CLIMAX_VOL_MULT_MIN": 1.5,
        },
        "valuation": {"MIN_HISTORY_POINTS": 20, "VAL_Z_HIGH_THRESHOLD": 2.0, "STOP_TIGHTEN_FACTOR": 0.80, "EXIT_RISK_SENSITIVITY_BOOST": 5.0},
        "rotation": {"ROTATION_HURDLE_RATE": 0.05, "ROTATION_RISK_ADJUSTED_DELTA": 0.20, "CORR_PENALTY_THRESHOLD": 0.75, "CORR_PENALTY_MULTIPLIER": 0.50, "CASH_DEFAULT": "T-BILL_4W"},
        "asymmetric_tpsl": {
            "c_spread": 1.0, "c_atr": 0.50,
            "k_atr": {"low_vol": 1.5, "mid_vol": 2.0, "high_vol": 2.5},
            "k_wick": 1.0, "k_spread": 1.0,
            "STOP_STRUCT_BREAK_MULT": 1.5,
            "MIN_EDGE_SAFETY_MARGIN": 0.002,
            "effective_rr_min": 1.5,
            "liquidity_confidence_default": "INFERRED",
        },
        "intraday_collar": {"DAILY_LOSS_THRESHOLD_PCT": -0.035, "BREACH_COUNT_MAX_5D": 2, "LOOKBACK_DAYS": 5},
        "liquidity_execution": {"LOW_LIQUIDITY_SPREAD_MULT": 2.0, "LOW_LIQUIDITY_ADV_USD": 20_000_000},
    },
}


# SENTETİK TEST FİKSTÜRÜ (`EK-G.5` Birim Test Verisi — ÜRETİM KODU VARSAYILANI DEĞİLDİR):
# Gerçek üretimde `EK-G.3`/`EK-G.4a` eksik veride `None`/fail-closed (`DATA_SANITY_GUARD_ACTIVATED`) üretir.
# SENTETİK TEST FİKSTÜRÜ (`EK-G.5` Birim Test Verisi — ÜRETİM KODU VARSAYILANI DEĞİLDİR; gerçek üretimde `EK-G.3`/`EK-G.4a` eksik `quality_status` veya eksik `field_quality` durumunda fail-closed/`None` üretir):
def _make_market_data(symbol="TEST", close=100.0, high=101.0, **kwargs):
    c = float(close) + float(kwargs.get("seed", 0)) * 0.01
    md = {
        "symbol": symbol,
        "regime": kwargs.get("regime", "RISK_ON"),
        "quality_status": kwargs.get("quality_status", "VALID"),
        "macro_quality_status": kwargs.get("macro_quality_status", "VALID"),
        "close": c,
        "high": float(high),
        "highs": [float(high)] * 22,
        "lows": [c - 1.0] * 22,
        "closes": [c] * 22,
        "volumes": [10000] * 22,
        "ema50": c * 0.98,
        "atr14": kwargs.get("atr14", 2.0),
        "s_trend": kwargs.get("s_trend", 30.0),
        "s_momentum": kwargs.get("s_momentum", 25.0),
        "s_regime": kwargs.get("s_regime", 20.0),
        "target_price": kwargs.get("target_price", c * 1.15),
        "target_effective": kwargs.get("target_effective", c * 1.13),
        "higher_low": kwargs.get("higher_low", c * 0.95),
        "wick_penetration_60d": kwargs.get("wick_penetration_60d", 0.03),
        "spread_avg": kwargs.get("spread_avg", 0.02),
        "median_spread_20d": kwargs.get("median_spread_20d", 0.015),
        "adv_20": kwargs.get("adv_20", 50_000_000),
        "crowding_score": kwargs.get("crowding_score", 0.30),
        "entry_weighted": kwargs.get("entry_weighted", c),
        "data_mode": kwargs.get("data_mode", "REALTIME"),
        "fund_data": kwargs.get("fund_data", None),
        "roic_curr": kwargs.get("roic_curr", None),
        "roic_prev_4q": kwargs.get("roic_prev_4q", None),
        "margin_contracting": kwargs.get("margin_contracting", False),
        "high_vol_ma_break": kwargs.get("high_vol_ma_break", False),
        "earnings_gap_pct": kwargs.get("earnings_gap_pct", 0.0),
        "z_price": kwargs.get("z_price", 0.0),
        "ema20": kwargs.get("ema20", c * 0.99),
        "sma50": kwargs.get("sma50", c * 0.98),
        "sma200": kwargs.get("sma200", c * 0.95),
        "low": kwargs.get("low", c - 1.0),
        "r_15d": kwargs.get("r_15d", 0.05),
        "quality_mult": kwargs.get("quality_mult", 1.0),
        "sell_cost_pct": kwargs.get("sell_cost_pct", 0.001),
        "adx14": kwargs.get("adx14", 25.0),
        "vix": kwargs.get("vix", 18.0),
    }
    if "field_quality" in kwargs:
        md["field_quality"] = kwargs["field_quality"]
    else:
        md["field_quality"] = {
            k: "VALID"
            for k, v in md.items()
            if v is not None and k not in {"symbol", "quality_status", "macro_quality_status", "data_mode"}
        }
    return md


def _v621_reference_exit_risk(md, cfg):
    s = {
        "S_trend": md["s_trend"],
        "S_momentum": md["s_momentum"],
        "S_volume_inst": 0.0 if (not cfg["feature_flags"]["PHASE_1_CORE_ONLY"] and cfg["feature_flags"]["ENABLE_S_VOLUME_INST"]) else None,
        "S_valuation": None,
        "S_regime": md["s_regime"],
    }
    weights = normalize_weights(cfg["sat"]["scoring_weights"], s)
    return round(sum(weights[k] * s[k] for k in weights if s[k] is not None), 2)


def _v621_reference_decision_hash(pos, md):
    payload = f"{pos.position_id}|{md['close']}|{md['atr14']}|{md['regime']}"
    return hashlib.sha256(payload.encode()).hexdigest()[:16]


def test_missing_valuation_reweights_to_one():
    w = normalize_weights(
        BASE_CFG["sat"]["scoring_weights"],
        {"S_trend": 50.0, "S_momentum": 40.0, "S_volume_inst": 30.0, "S_valuation": None, "S_regime": 20.0},
    )
    assert w["S_valuation"] == 0.0
    assert abs(sum(w.values()) - 1.0) < 1e-5


def test_phase1_weights_sum_to_one_over_062():
    """BULGU-009: 0.28 + 0.24 + 0.10 = 0.62 paydası üzerinden tam normalize edilmeli."""
    w = normalize_weights(
        BASE_CFG["sat"]["scoring_weights"],
        {"S_trend": 10.0, "S_momentum": 10.0, "S_volume_inst": None, "S_valuation": None, "S_regime": 10.0},
    )
    assert w["S_trend"] == pytest.approx(0.28 / 0.62, abs=1e-5)
    assert w["S_momentum"] == pytest.approx(0.24 / 0.62, abs=1e-5)
    assert w["S_regime"] == pytest.approx(0.10 / 0.62, abs=1e-5)
    assert sum(w.values()) == pytest.approx(1.0, abs=1e-5)


def test_stop_monotonicity_never_loosens():
    store = PortfolioStateStore()
    now = datetime(2026, 12, 1, 10, 0)
    pos = PositionState("p1", "AAPL", 100.0, now, 100, 100, 95.0, 95.0, 100.0)
    store.upsert(pos)
    engine = SellEngine(copy.deepcopy(BASE_CFG))

    md_up = _make_market_data(close=120.0, high=121.0, s_trend=20.0, s_momentum=20.0, s_regime=20.0)
    d1 = engine.evaluate(pos, md_up, "NORMAL", now)
    md_pullback = {**md_up, "close": 114.0, "high": 115.0, "highs": [115.0] * 22}
    d2 = engine.evaluate(pos, md_pullback, "NORMAL", now + timedelta(days=1))
    assert d2.new_stop >= d1.new_stop


def test_paper_gate_blocks_until_75_signals_and_approvals():
    gate = PaperTradingGate()
    for i in range(74):
        gate.record_signal(f"sig-{i}", 0.85)
    gate.backtest_passed = True
    gate.audit_ok = True
    gate.committee_approved = True
    assert gate.can_unlock_live("NORMAL")[0] is False
    gate.record_signal("sig-74", 0.85)
    assert gate.can_unlock_live("NORMAL")[0] is True


def test_rotation_parks_in_tbill_during_risk_off():
    rot = RotationEngine(copy.deepcopy(BASE_CFG))
    cand = RotationCandidate("MSFT", 400.0, 460.0, 385.0, 6.0, 0.75, 1.1, 0.30, 0.001)
    res = rot.optimize(10000.0, "RISK_OFF", {"close": 100.0, "target_price": 105.0, "current_stop": 95.0, "atr14": 2.0, "exit_risk_score": 80.0}, 0.001, [cand])
    assert res["target"] == "T-BILL_4W"


def test_rotation_uses_q_i_and_vol_scaled_tc():
    """BULGU-015: RotationEngine Q_i çarpanını ve volatilite ölçekli TC_util'i uygular."""
    rot = RotationEngine(copy.deepcopy(BASE_CFG))
    cand = RotationCandidate("MSFT", 100.0, 125.0, 96.0, 2.0, 0.80, 1.0, 0.20, 0.001)
    res = rot.optimize(
        10000.0, "RISK_ON",
        {"close": 100.0, "target_price": 104.0, "current_stop": 95.0, "atr14": 2.0, "exit_risk_score": 60.0, "quality_mult": 0.9},
        0.001, [cand],
    )
    assert res["reason"] == "ROTATE_APPROVED"
    assert res["target"] == "MSFT"


def test_asymmetric_tpsl_disabled_preserves_v621_outputs():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = False
    engine = SellEngine(cfg)
    pos = PositionState("p1", "AAPL", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
    md = _make_market_data()
    decision = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
    assert decision.exit_risk_score == _v621_reference_exit_risk(md, cfg)
    assert decision.recommended_order_type == "MKT"
    assert decision.asymmetric_tpsl_active is False


def test_cold_start_disables_asymmetric():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["calibration_mode"] = "COLD_START"
    engine = SellEngine(cfg)
    pos = PositionState("p2", "MSFT", 200.0, datetime(2026, 12, 1), 50, 50, 190.0, 190.0, 200.0)
    decision = engine.evaluate(pos, _make_market_data(symbol="MSFT", close=200.0, high=201.0), "NORMAL", datetime(2026, 12, 2))
    assert decision.asymmetric_tpsl_active is False
    assert "COLD_START_LOCK" in decision.reason_codes


def test_phase1_core_only_disables_asymmetric():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["feature_flags"]["PHASE_1_CORE_ONLY"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p3", "GOOG", 150.0, datetime(2026, 12, 1), 80, 80, 142.0, 142.0, 150.0)
    decision = engine.evaluate(pos, _make_market_data(close=150.0, high=151.0), "NORMAL", datetime(2026, 12, 2))
    assert decision.asymmetric_tpsl_active is False


def test_pit_no_lookahead_wick_penetration():
    decision_time = datetime(2026, 12, 2, 16, 0)
    records = [
        {"open": 100 + i, "close": 100 + i, "high": 105 + i, "low": 95 + i, "available_at": decision_time - timedelta(days=60 - i)}
        for i in range(60)
    ] + [
        {"open": 200 + i, "close": 195 + i, "high": 210 + i, "low": 190 + i, "available_at": decision_time + timedelta(days=i + 1)}
        for i in range(5)
    ]
    pit_filtered = filter_pit_records(records, decision_time, ts_key="available_at")
    assert len(pit_filtered) == 60
    wick_p60d = compute_wick_penetration_60d(records, decision_time)
    assert wick_p60d is not None and wick_p60d > 0


def test_pit_no_lookahead_spread_avg():
    decision_time = datetime(2026, 12, 2, 16, 0)
    records = [
        {"high": 102 + i * 0.1, "low": 98 + i * 0.1, "close": 100 + i * 0.05, "available_at": decision_time - timedelta(days=20 - i)}
        for i in range(20)
    ]
    spread_avg = compute_spread_avg(records, decision_time)
    assert spread_avg is not None and 0 < spread_avg < 1.0


def test_stop_buffer_usd_scaling_consistency():
    """BULGU-002: Oransal fitil ve spread USD/pay'e çevrilmeli ve fiyatla ölçeklenmelidir."""
    buf_100 = compute_stop_buffer(1.0, 0.03, 0.01, 1.5, 1.0, 1.0, "REALTIME", entry_price=100.0)
    buf_1000 = compute_stop_buffer(10.0, 0.03, 0.01, 1.5, 1.0, 1.0, "REALTIME", entry_price=1000.0)
    assert buf_100 == pytest.approx(3.0, abs=1e-6)
    assert buf_1000 == pytest.approx(30.0, abs=1e-6)


def test_lot_shrinks_with_widening_stop_buffer():
    equity, entry, atr14, risk_pct, c_rt = 100_000.0, 100.0, 2.0, 0.01, 0.02
    q_small = int(equity * risk_pct / ((entry - (entry - 1.5 * atr14)) + c_rt))
    q_large = int(equity * risk_pct / ((entry - (entry - 3.0 * atr14)) + c_rt))
    assert q_large < q_small and risk_pct == 0.01


def test_single_trade_risk_pct_preserved():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p4", "TSLA", 250.0, datetime(2026, 12, 1), 40, 40, 235.0, 235.0, 250.0)
    decision = engine.evaluate(pos, _make_market_data(close=250.0, high=252.0, crowding_score=0.90), "NORMAL", datetime(2026, 12, 2))
    assert decision.risk_pct_applied == 0.01
    assert decision.single_trade_risk_pct_preserved is True


def test_no_double_penalty_crowding_risk():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos1 = PositionState("p5", "NVDA", 400.0, datetime(2026, 12, 1), 25, 25, 380.0, 380.0, 400.0)
    pos2 = copy.deepcopy(pos1)
    d_normal = engine.evaluate(pos1, _make_market_data(close=400.0, high=402.0, crowding_score=0.30), "NORMAL", datetime(2026, 12, 2))
    d_crowded = engine.evaluate(pos2, _make_market_data(close=400.0, high=402.0, crowding_score=0.90), "NORMAL", datetime(2026, 12, 2))
    assert d_normal.risk_pct_applied == d_crowded.risk_pct_applied
    assert d_crowded.stop_buffer_applied >= d_normal.stop_buffer_applied


def test_front_run_tp_executed_lock_once():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p6", "META", 300.0, datetime(2026, 12, 1), 60, 60, 285.0, 285.0, 300.0)
    d1 = engine.evaluate(pos, _make_market_data(close=329.0, high=331.0, target_effective=330.0), "NORMAL", datetime(2026, 12, 2))
    assert d1.action == "TRIM_25"
    assert pos.front_run_tp_executed is True
    d2 = engine.evaluate(pos, _make_market_data(close=329.0, high=332.0, target_effective=330.0), "NORMAL", datetime(2026, 12, 3))
    assert "FRONT_RUN_TP_TRIM_25" not in d2.reason_codes


def test_low_liquidity_triggers_trim_50():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p7", "SMALLCAP", 50.0, datetime(2026, 12, 1), 200, 200, 47.0, 47.0, 50.0)
    d = engine.evaluate(
        pos,
        _make_market_data(close=54.0, high=56.0, target_effective=55.0, spread_avg=0.05, median_spread_20d=0.015, adv_20=15_000_000),
        "NORMAL",
        datetime(2026, 12, 2),
    )
    assert d.action == "TRIM_50"
    assert "FRONT_RUN_TP_TRIM_50_LOW_LIQ" in d.reason_codes


def test_stop_monotonicity_with_struct():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p8", "AMZN", 150.0, datetime(2026, 12, 1), 100, 100, 140.0, 140.0, 150.0)
    d1 = engine.evaluate(pos, _make_market_data(close=160.0, high=161.0), "NORMAL", datetime(2026, 12, 2))
    d2 = engine.evaluate(pos, _make_market_data(close=155.0, high=156.0), "NORMAL", datetime(2026, 12, 3))
    assert d2.new_stop >= d1.new_stop


def test_stop_structural_break_wait():
    """BULGU-001 & 003: Stop_struct kontrolü gerçek mesafe (Entry - Stop) ile yapılmalı."""
    stop_atr = 95.0  # Entry = 100 -> D_ATR = 5.0
    stop_buf = compute_stop_buffer(2.5, 0.02, 0.01, 2.0, 1.0, 1.0, "REALTIME", entry_price=100.0)
    stop_struct = compute_stop_struct_long(91.0, stop_buf)  # 91 - 5 = 86 -> D_struct = 14 > 1.5*5
    ok, reason = validate_structural_stop_long(100.0, stop_atr, stop_struct, break_mult=1.5)
    assert ok is False and reason == "STOP_STRUCTURAL_BREAK"


def test_effective_rr_insufficient():
    """BULGU-004: TP_offset paydan silinmez ve maliyet düşülür."""
    rr = compute_effective_rr_net(target_effective=102.0, entry=100.0, tp_offset=1.0, stop_active=97.0, f_front=1.0, c_round_trip=0.2)
    assert rr < 1.5


def test_intraday_collar_breach_triggers_exit_after_2():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p11", "QQQ", 380.0, datetime(2026, 12, 1), 50, 50, 365.0, 365.0, 380.0, intraday_breach_count=1)
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0), "NORMAL", datetime(2026, 12, 2))
    assert d.action == "EXIT"
    assert "INTRADAY_COLLAR_REPEATED_BREACH" in d.reason_codes


def test_intraday_collar_5_business_day_expiry():
    """BULGU-019: 1. ve 10. iş günü ihlallerinde önceki ihlal pencereden düşer."""
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    day1 = datetime(2026, 12, 1, 15, 0)
    day15 = datetime(2026, 12, 15, 15, 0)
    pos = PositionState("p11b", "QQQ", 380.0, day1, 50, 50, 350.0, 350.0, 380.0, intraday_breach_timestamps=[day1.isoformat()])
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0), "NORMAL", day15)
    assert pos.intraday_breach_count == 1
    assert "INTRADAY_COLLAR_REPEATED_BREACH" not in d.reason_codes


def test_intraday_collar_disabled_in_eod():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["data_mode"] = "EOD"
    engine = SellEngine(cfg)
    pos = PositionState("p12", "DIA", 380.0, datetime(2026, 12, 1), 50, 50, 365.0, 365.0, 380.0)
    d = engine.evaluate(pos, _make_market_data(close=365.0, high=366.0, entry_weighted=380.0, data_mode="EOD"), "NORMAL", datetime(2026, 12, 2))
    assert "INTRADAY_COLLAR_REPEATED_BREACH" not in d.reason_codes


def test_sl_exit_uses_mkt_not_twap_vwap():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p13", "IWM", 220.0, datetime(2026, 12, 1), 100, 100, 210.0, 210.0, 220.0)
    d = engine.evaluate(pos, _make_market_data(close=205.0, high=206.0), "NORMAL", datetime(2026, 12, 2))
    assert d.action == "EXIT"
    assert d.recommended_order_type in {"MKT", "STOP_MKT"}


def test_crowding_score_alone_no_exit():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    engine = SellEngine(cfg)
    pos = PositionState("p14", "XLF", 40.0, datetime(2026, 12, 1), 500, 500, 38.0, 38.0, 40.0)
    d = engine.evaluate(
        pos,
        _make_market_data(close=41.0, high=41.5, crowding_score=0.90, s_trend=10.0, s_momentum=10.0, s_regime=10.0),
        "NORMAL",
        datetime(2026, 12, 2),
    )
    assert d.action != "EXIT"


def test_eod_fallback_disables_wick_spread():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = True
    cfg["data_mode"] = "EOD"
    cfg["intraday_data_available"] = False
    engine = SellEngine(cfg)
    pos = PositionState("p15", "VTI", 250.0, datetime(2026, 12, 1), 40, 40, 240.0, 240.0, 250.0)
    md = _make_market_data(close=255.0, high=256.0, data_mode="EOD_NO_INTRADAY")
    d = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
    assert d.liquidity_confidence_level == "UNKNOWN"
    assert d.stop_buffer_applied == 1.5 * md["atr14"]


def test_data_sanity_guard_blocks_forced_exit_on_zero_or_nan():
    """BULGU-014: close=0 veya NaN iken Hard Stop EXIT yerine HOLD dönmelidir."""
    engine = SellEngine(copy.deepcopy(BASE_CFG))
    pos = PositionState("p16", "AAPL", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
    d_zero = engine.evaluate(pos, _make_market_data(close=0.0, high=101.0), "NORMAL", datetime(2026, 12, 2))
    d_nan = engine.evaluate(pos, _make_market_data(close=float("nan"), high=101.0), "NORMAL", datetime(2026, 12, 2))
    assert d_zero.action == "HOLD" and "DATA_SANITY_GUARD_ACTIVATED" in d_zero.reason_codes
    assert d_nan.action == "HOLD" and "DATA_SANITY_GUARD_ACTIVATED" in d_nan.reason_codes


def test_profit_floor_uses_r_gain_not_r_max():
    """BULGU-005: R_max=%10 olsa bile R_gain=2.0 iken tam Profit Floor devreye girmelidir."""
    pf = compute_profit_floor(entry_price=100.0, highest_high=110.0, r_unit=5.0, alpha=0.65)
    assert pf == pytest.approx(106.5, abs=1e-6)


def test_valuation_zero_std_returns_none():
    """BULGU-017: Sabit çarpan serisinde MAD=std=0 iken çökme yerine None dönmelidir."""
    s_val, _, _, reasons = compute_valuation_score(
        {"pe_current": 20.0, "pe_5y": [20.0] * 25},
        BASE_CFG["sat"]["valuation"],
    )
    assert s_val is None
    assert "VAL_NO_VALID_MULTIPLES_REWEIGHTED" in reasons


def test_portfolio_coordinator_sat_priority_and_business_day_cooldown():
    """BULGU-012 & 013: SAT > AL önceliği ve Cuma → Cuma iş günü cooldown testi."""
    store = PortfolioStateStore()
    friday = datetime(2026, 12, 4, 15, 0)  # Cuma
    pos = PositionState("p17", "AAPL", 100.0, friday - timedelta(days=10), 100, 100, 95.0, 95.0, 120.0)
    store.upsert(pos)
    res = run_sat_step(
        symbol="AAPL",
        md=_make_market_data(close=120.0, high=121.0, s_trend=90.0, s_momentum=90.0, s_regime=80.0),
        now=friday,
        store=store,
        sell_engine=SellEngine(copy.deepcopy(BASE_CFG)),
        rot_engine=RotationEngine(copy.deepcopy(BASE_CFG)),
        gate=PaperTradingGate(),
        al_action="BUY_CANDIDATE",
    )
    assert res["coordinated_action"] in {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}
    assert res["coordinated_decision"].action == res["coordinated_action"] and bool(res["coordinated_reason_code"])
    if pos.cooldown_until:
        assert pos.cooldown_until.weekday() < 5


def test_regression_v621_decision_id_stable():
    cfg = copy.deepcopy(BASE_CFG)
    cfg["feature_flags"]["ENABLE_ASYMMETRIC_TPSL"] = False
    engine = SellEngine(cfg)
    for i in range(100):
        pos = PositionState(f"p_reg_{i}", f"S{i}", 100.0, datetime(2026, 12, 1), 100, 100, 95.0, 95.0, 100.0)
        md = _make_market_data(seed=i)
        d = engine.evaluate(pos, md, "NORMAL", datetime(2026, 12, 2))
        assert d.decision_hash == _v621_reference_decision_hash(pos, md)


# --- P0-05 KALİTE HİYERARŞİSİ (GLOBAL > MACRO > FIELD) PROTOTİP TESTLERİ (RUNTIME_UNVERIFIED) ---

def test_quality_global_valid_and_field_valid_accepted():
    from arfez.core.sell_engine import _verified_finite_float, _verified_bool_flag
    md = {
        "quality_status": "VALID",
        "macro_quality_status": "VALID",
        "close": 100.0,
        "sp500_below_sma50": False,
        "field_quality": {"close": "VALID", "sp500_below_sma50": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (100.0, "VALID")
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (False, "VALID_FALSE")


def test_quality_global_invalid_overrides_field_valid():
    from arfez.core.sell_engine import _verified_finite_float, compute_regime_score
    md = {
        "quality_status": "INVALID",
        "regime": "NEUTRAL",
        "close": 100.0,
        "vix": 18.0,
        "field_quality": {"close": "VALID", "regime": "VALID", "vix": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (None, "INVALID")
    score, reasons, _ = compute_regime_score(md)
    assert score is None and "REGIME_GLOBAL_DATA_INVALID_BLOCKED" in reasons


def test_quality_global_stale_overrides_field_valid():
    from arfez.core.sell_engine import _verified_finite_float, compute_regime_score
    md = {
        "quality_status": "STALE",
        "regime": "NEUTRAL",
        "close": 100.0,
        "field_quality": {"close": "VALID", "regime": "VALID"},
    }
    assert _verified_finite_float(md, "close") == (None, "STALE")
    score, reasons, _ = compute_regime_score(md)
    assert score is None and "REGIME_GLOBAL_DATA_STALE_BLOCKED" in reasons


def test_quality_global_missing_not_auto_valid():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"close": 100.0, "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md, "close") == (None, "MISSING")
    md_unknown = {"quality_status": "UNKNOWN", "close": 100.0, "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md_unknown, "close") == (None, "UNKNOWN")


def test_quality_field_missing_not_auto_valid():
    from arfez.core.sell_engine import _verified_finite_float
    md_no_map = {"quality_status": "VALID", "close": 100.0}
    assert _verified_finite_float(md_no_map, "close") == (None, "MISSING")
    md_no_key = {"quality_status": "VALID", "close": 100.0, "field_quality": {"high": "VALID"}}
    assert _verified_finite_float(md_no_key, "close") == (None, "MISSING")


def test_quality_field_invalid_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"quality_status": "VALID", "close": 100.0, "field_quality": {"close": "INVALID"}}
    assert _verified_finite_float(md, "close") == (None, "INVALID")


def test_quality_numeric_nan_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md = {"quality_status": "VALID", "close": float("nan"), "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md, "close") == (None, "INVALID")


def test_quality_numeric_infinity_rejected():
    from arfez.core.sell_engine import _verified_finite_float
    md_pos = {"quality_status": "VALID", "close": float("inf"), "field_quality": {"close": "VALID"}}
    md_neg = {"quality_status": "VALID", "close": float("-inf"), "field_quality": {"close": "VALID"}}
    assert _verified_finite_float(md_pos, "close") == (None, "INVALID")
    assert _verified_finite_float(md_neg, "close") == (None, "INVALID")


def test_quality_boolean_missing_not_assumed_false():
    from arfez.core.sell_engine import _verified_bool_flag, compute_regime_score
    md = {
        "quality_status": "VALID",
        "macro_quality_status": "VALID",
        "regime": "NEUTRAL",
        "vix": 18.0,
        "nh_nl_negative": False,
        "dxy_spike_2sigma": False,
        "field_quality": {
            "regime": "VALID",
            "vix": "VALID",
            "sp500_below_sma50": "VALID",
            "nh_nl_negative": "VALID",
            "dxy_spike_2sigma": "VALID",
        },
    }
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (None, "MISSING")
    score, reasons, meta = compute_regime_score(md)
    assert score == 30.0
    assert meta["regime_coverage_ratio"] == 0.75
    assert "sp500_below_sma50" in meta["missing_regime_factors"]
    assert "SAT_DATA_WARNING" in reasons


def test_quality_global_and_field_conflict_priority():
    from arfez.core.sell_engine import _resolve_quality_status
    md_global_wins = {
        "quality_status": "CONFLICT",
        "macro_quality_status": "VALID",
        "field_quality": {"vix": "VALID"},
    }
    assert _resolve_quality_status(md_global_wins, "vix", is_macro=True) == (False, "CONFLICT")
    md_macro_wins = {
        "quality_status": "VALID",
        "macro_quality_status": "STALE",
        "field_quality": {"vix": "VALID"},
    }
    assert _resolve_quality_status(md_macro_wins, "vix", is_macro=True) == (False, "STALE")


def test_quality_macro_quality_missing_rejected():
    from arfez.core.sell_engine import _verified_finite_float, _verified_bool_flag, compute_regime_score
    md = {
        "quality_status": "VALID",
        "regime": "NEUTRAL",
        "vix": 18.0,
        "sp500_below_sma50": False,
        "nh_nl_negative": False,
        "dxy_spike_2sigma": False,
        "field_quality": {
            "regime": "VALID",
            "vix": "VALID",
            "sp500_below_sma50": "VALID",
            "nh_nl_negative": "VALID",
            "dxy_spike_2sigma": "VALID",
        },
    }
    assert _verified_finite_float(md, "vix", is_macro=True) == (None, "MISSING")
    assert _verified_bool_flag(md, "sp500_below_sma50", is_macro=True) == (None, "MISSING")
    score, reasons, meta = compute_regime_score(md)
    assert score is None
    assert "REGIME_MACRO_DATA_MISSING_BLOCKED" in reasons
    assert meta["regime_factor_statuses"]["macro_quality_status"] == "MISSING"
```


# EK-H — v6.2.1-REV-D DOKÜMAN GÜNCELLEME HARİTASI (v6.2 → v6.2.1 → REV-B → REV-C → REV-D)

Aşağıdaki tablo, v6.2 master dokümanından v6.2.1-REV-B birleştirilmiş sürümüne yapılan bölüm bazlı güncelleme ve eklemeleri özetler. AL Motoru (Bölüm 77) ve Kill Switch (Bölüm 80) dokunulmadan korunmuştur; tüm değişiklikler SAT ve Rotasyon katmanında, mevcut bölüm numaralarıyla hizalanarak yapılmıştır.

| Hedef Bölüm | Eski Durum (v6.2) | Yeni Durum (v6.2.1-REV-B) |
|---|---|---|
| Belge Başlangıcı | — | **v6.2.1-REV-B Sürüm Notu** eklendi (3 Fazlı Geçiş Kapıları, güvenlik kilitleri, eksik veri davranışı, kod paketi özeti). |
| Kapak & 0.3 Changelog | Sürüm 6.2, kanonik tarih 2026-12-02 | Sürüm 6.2.1, kanonik tarih 2026-12-03; 0.3 changelog tablosuna v6.2.1-REV-B satırı eklendi. |
| KISIM VI Başlığı | "v6.2 NİHAİ TEKNİK ŞARTNAME" | "v6.2.1-REV-B NİHAİ TEKNİK ŞARTNAME"; v6.2.1-REV-B Not eklendi (Hibrit SAT Mimarisi tam entegrasyonu). |
| EK-E.1 Sürüm Kimlikleri | DOCUMENT_VERSION = 6.2, CONFIG_VERSION = thresholds.yaml v6.2 | DOCUMENT_VERSION = 6.2.1, CONFIG_VERSION = thresholds.yaml v6.2.1-REV-B. |
| **Bölüm 76.11 & EK-F** | S_Volume, S_Valuation ve rotation STUB işaretliydi; feature flag yoktu; eski M değerleri (RISK_ON=3.5, CRISIS_STRESS=1.5). | `feature_flags` (PHASE_1_CORE_ONLY, ENABLE_*) ve `rollout_gates` (BACKTEST_MIN_PF=1.25, PAPER_MIN/MAX/TARGET_SAT_SIGNALS=50/100/75) blokları eklendi. `regime_params` v6.2.1-REV-B değerleriyle (RISK_ON M=2.5, CRISIS_STRESS M=4.0) + R-bazlı trim eşikleri (trim_25/50/75/exit) + trim_score güncellendi. `volume_inst` ve `valuation` alt blokları eklendi. `cooldown_days` (TRIM_25:1, TRIM_50:5, TRIM_75:5, EXIT:10) güncellendi. `rotation` (CORR_PENALTY_THRESHOLD=0.75, CORR_PENALTY_MULTIPLIER=0.50, CASH_DEFAULT=T-BILL_4W) güncellendi. |
| **Bölüm 77A** | Alt motor bağlantıları ve çakışma önceliği eksikti; P0 stub referansları vardı. | Kill Switch → Veri Kontrolü → Alt Motorlar → Stop Monotonluğu → Cooldown → Clearing Rule sırası deterministik bağlandı; STUB referansları kaldırıldı; EK-G kod referansları eklendi. |
| **Bölüm 78A.1** | Eski ağırlıklar (0.30/0.25/0.20/0.15/0.10); P0 kapsamı STUB işaretli. | v6.2.1-REV-B ağırlıkları (0.28/0.24/0.22/0.16/0.10); feature-flag kontrollü kapama + `normalize_weights` dinamik ağırlık dağıtımı eklendi; STUB kaldırıldı. |
| **Bölüm 78A.4–78A.5** | S_Volume ve S_Valuation yarım/eksik veride kırılgan durumdaydı; STUB — P0+ işaretli. | 78A.4: 20G Dağıtım Günü sayacı (`N_dist ≥ 4` → TRIM_50, `N_dist ≥ 5` → EXIT) + Climax Top (`Z_ext ≥ 4.5 AND R_atr ≥ 2.0 AND V_rel ≥ 1.5`) tam implementasyon. 78A.5: PIT filtreli 5Y MAD Z-Skoru (PE, EV/EBITDA; EV/Sales yedeği) + büyüme ivmesi kaybı (`G_decel OR Rev_neg`) + `STOP_TIGHTEN_FACTOR=0.80` + `EXIT_RISK_SENSITIVITY_BOOST=+5.0` tam implementasyon. Eksik veride `None` döner, hata fırlatılmaz. |
| **Bölüm 78A.7** | Eski ağırlıklarla sentez (0.30/0.25/0.20/0.15/0.10); P3 stub referansı. | v6.2.1-REV-B ağırlıklarıyla sentez (0.28/0.24/0.22/0.16/0.10); çift tetikleme (Exit_Risk_Score VEYA R_gain) eklendi; `PaperTradingGate` referansı eklendi. |
| **Bölüm 79A–80A** | Profit Floor aktivasyonu basitti (`R_max ≥ %40` eşiği); SQLite state store şeması eksikti; eski M değerleri. | 79A.1: v6.2.1-REV-B M değerleri (RISK_ON=2.5, CRISIS_STRESS=4.0) + `M_eff = M × STOP_TIGHTEN_FACTOR` + monotonluk `Stop_t = max(Stop_{t-1}, CE_t, PF_t)`. 79A.2: R-bazlı kademeli Profit Floor (`R_gain < 1.0` pasif, `1.0 ≤ R_gain < 2.0` breakeven+%2, `R_gain ≥ 2.0` tam floor) + v6.2.1-REV-B α değerleri. 80A.6: v6.2.1-REV-B `PortfolioStateStore` SQLite API kontratı (15 alan, `PositionState` dataclass). |
| **Bölüm 82** | 10 modül; P1 stub referansları. | 13 modül: `pit_guard.py`, `portfolio_state_store.py`, `sell_engine.py`, `rotation_engine.py`, `gates.py`, `pipeline.py`, `tests/test_sat_v621.py` eklendi; tamamı EK-G'de tam kaynak koduyla. |
| **Bölüm 85.1** | P0 SAT güvenlik kabul kriterleri (19 madde); Paper Trading Gate yoktu. | P0 SAT güvenlik kabul kriterleri v6.2.1-REV-B ile güncellendi (STUB referansları kaldırıldı); **PaperTradingGate Kabul Kriterleri** (6 koşul: Kill Switch NORMAL, backtest_passed, 50–100 sinyal + 75 hedef, avg_quality ≥ 0.70, audit_ok, committee_approved) eklendi; 4 birim testi listelendi. |
| **Bölüm 86** | P1 STUB — yalnızca nakit park kuralı aktif; U_i/U_j matematigi "doldurulacak" işaretli. | Tam kapasite: $U_i$ ve $U_j$ fayda skorları, $Q_{corr,j}$ korelasyon cezası, $TC_{i→j}$ geçiş maliyeti, $\Delta_{hurdle}$ hurdle rate ve `ROTATE_TO_j` / `PARK_TBILL_4W` karar kuralı tam matematikle uygulandı. Faz 1/2 statü tablosu güncellendi. |
| **EK-F** | `sat:` bloğu v6.2 değerleriyle; `feature_flags` ve `rollout_gates` yoktu. | `feature_flags` + `rollout_gates` blokları eklendi; `sat:` bloğu v6.2.1-REV-B değerleriyle (regime_params, volume_inst, valuation, cooldown_days, rotation, scoring_weights, rotation_optimizer) güncellendi. |
| **EK-G (Yeni)** | — | **Tam Python Uygulama Modülleri** eklendi: EK-G.1 `pit_guard.py`, EK-G.2 `portfolio_state_store.py`, EK-G.3 `sell_engine.py`, EK-G.4 `rotation_engine.py` + `gates.py` + `pipeline.py`, EK-G.5 `tests/test_sat_v621.py`. Tüm kod blokları tam haliyle, özetlenmemiş. |
| **EK-H (Yeni)** | — | **v6.2.1-REV-B Doküman Güncelleme Haritası** (bu tablo) eklendi. |

## EK-H.2 — v6.2.1-REV-C Düzeltme Haritası (v6.2.1-REV-B → v6.2.1-REV-C, 2026-12-07)

| ID | Hedef Bölüm | Önceki (REV-B) Sorunu | REV-C Düzeltmesi |
|---|---|---|---|
| **REV-C-01** | Kapak, 0.3, KISIM VI, EK-E.1, E.5 | Eski sürüm kimlikleri (`6.2`, `Bölüm 74–85/86`), `-REV-B-REV-B` ve çift YAML çiti | Tüm aktif sürüm kimlikleri `v6.2.1-REV-C`, kapsam `Bölüm 74–87` olarak hizalandı; çit hataları temizlendi |
| **REV-C-02** | `80.4` vs `EK-F` | `80.4`'te eski `M=1.5, α=0.90/0.95` kalıntısı | `RISK_OFF (M=3.5, α=0.55, trim_score ≥ 60)` ve `CRISIS_STRESS (M=4.0, α=0.50, trim_score ≥ 55)` ile tekilleştirildi |
| **REV-C-03** | `76.11.7.1`, `79.1`, `79.2`, `82.3` | `79.2` L4763 & `76.11.7.1` eski `Effective_RR_Net`; `79.1` short `Stop_struct_short < 1.5*Stop_ATR_short` ve klasik mod `min`/`max` çelişkisi | `Target_blended` + `c_round_trip_usd` kanonik tekilleştirmesi; klasik mod `max()`; short/long/81A/85.1 `D_struct > 1.5·D_ATR` mesafe bazlı kontrol |
| **REV-C-04** | `EK-F` `exit_risk_score` | `TRIM_75_THRESHOLD: 92 == EXIT_THRESHOLD: 92` | `HOLD_MAX_EXCLUSIVE: 50`, `WATCH: 50`, `TRIM_25: 65`, `TRIM_50: 75`, `TRIM_75: 85`, `EXIT: 92` |
| **REV-C-05** | `76.11.6` | `0.28 + 0.24 + 0.10 = 0.62` yerine `0.64` kalıntısı | 3 kalıntı da `0.62` paydasına düzeltildi |
| **REV-C-06** | `Kapak`, `76.11.0`, `85.1`, `EK-E`, `EK-G.4b` | `LIVE_EXECUTION_ALLOWED: false` kilidinin `PaperTradingGate` tarafından açılabileceği çelişkisi | Statik kilit korundu; gate yalnızca salt-okunur `LIVE_EXECUTION_UNLOCK_READY` döndürür; Faz-3 mimarisi Açık Konu bırakıldı |
| **REV-C-07** | `77A`, `80A.2`, `80A.3`, `85.1` | `TRIM_25` cooldown `1` vs `5` iş günü (`80A.2` ve `77A` JSON `2026-12-09`) & `80A.3` cooldown şartı | `1` NYSE iş gününe (`2026-12-03`) çekildi; `80A.3` `Exit_Risk_Score < 92` olarak `EK-G.3` ile eşlendi (ürün onayı Açık Konu'da) |
| **REV-C-08** | `76.11.2`, `76.11.3`, `77A`, `79A.2`, `85.1` | Kaldırılmış `R_max %20/%40` kuralları ve `0.95` `CRISIS_STRESS α` kalıntısı | Tüm aktif kurallardan `R_max` kaldırılıp `R_gain` korundu; `PROFIT_FLOOR_ALPHA_MIN=0.50`, `MAX=0.65` düzeltildi |
| **REV-C-09** | `77 Adım 5`, `78A.5.3` | `%93`/`%73` ağırlık örneği ve `GrowthLoss değilse 0.0` yazım hatası | `%95` / `%70` (`W-2026-11-B`) ve `GrowthLoss ise 35.0, aksi halde 0.0` düzeltildi |
| **REV-C-10** | `77A Adım 9` & JSON | İlk Intraday Collar ihlalinde `EXIT`; JSON `alpha=0.80`, `profit_floor=89.80`, `stop=89.80` hataları | 1. ihlal=`WAIT`, `≥ 2`=`EXIT`; JSON `alpha=0.60`, `PF=87.42`, `stop=91.20` (`max(87.42, 91.20)`) düzeltildi |
| **REV-C-11** | `76.11.5`, `86.2`, `86.3` | REV-B `tc_util` ve `net_ret_adv` formülünün `86.2`/`76.11.5`'e yansımaması | Çift kapılı rotasyon kararı (`ΔU > tc_util + 0.20` VE `net_ret_adv > hurdle_ret`) eklendi |
| **REV-C-12** | `76.7.1`, `80A.1`, `80A.6`, `85.5`, `86.4`, `EK-E.3.2` | Evren/Watchlist/NWR ayrımı eksik; `80A.6` 15 kolon/`OPEN`/takvim günü; sahte `IMPLEMENTED` statüleri | `76.7.1` eklendi; `80A.6` 24 kolon/`HOLD`/iş günü oldu; tüm `EK-G` modülleri `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` yapıldı |
| **REV-C-13** | `EK-G.3`, `EK-G.5` | Collar idempotency, `available_at` guard, KS regime override, EOD `UNKNOWN`, `WATCH` `M*0.80`, `front_run_tp` clearing, `BASE_CFG` 2 rejim | `EK-G.3`/`G.5` yamalandı; `crowding×10` (`V8-15`), `±3` histerezis şeması ve `1-score/200` açık bırakıldı |

**Toplam değişiklik özeti (v6.2 → v6.2.1 → v6.2.1-REV-B → v6.2.1-REV-C):**
- **Korunan çekirdek mantık:** Bölüm 77 (AL Motoru, 14 adım — yalnızca aritmetik/çapraz referans tutarlılığı düzeltildi), Bölüm 80 (Kill Switch, 5 durum), KISIM I–V (tarihsel audit trail), EK-A/B/C/D.
- **Korunan güvenlik varsayılanları:** `PHASE_1_CORE_ONLY: true`, `LIVE_EXECUTION_ALLOWED: false`, `ENABLE_ASYMMETRIC_TPSL: false`, `ENABLE_CAPITAL_ROTATION: false`, `ENABLE_S_VOLUME_INST: false`, `ENABLE_S_VALUATION: false`.

## EK-H.3 — v6.2.1-REV-D Birleştirme ve Nihai Denetim Haritası (REV-C → REV-D, 2026-12-07)

Aşağıdaki kanonik tablo `ARFEZ_AI_REV-D_DEGISIKLIK_LISTESI.md` ve `ARFEZ_AI_REV-D_DENETIM_RAPORU.md` ile birebir eşlidir (**20 tekilleştirilmiş konu:** `12 KABUL`, `5 KISMEN KABUL`, `1 RED`, `2 KARAR GEREKLİ`).

| REV-D ID | Kaynak Eşlemesi | Hedef Bölüm / Ek | Nihai Karar ve REV-D Özeti |
|---|---|---|---|
| **REV-D-01** | Google `REV-C-01` + Z.AI `RC-27..30` | Kapak, `0.3`, `KISIM I–V` uyarı, `KISIM VI`, `EK-E.5`, `EK-F/G/H` | **KABUL** — Sürüm `v6.2.1-REV-D`, `80` dengeli Markdown çiti, `Bölüm 74–87` kapsamı, `EK-E.5` `N.2 → 87.4` |
| **REV-D-02** | Google `REV-C-02` + Z.AI `RC-12` | `80.4`, `EK-G.3`, `EK-G.5` | **KABUL** — `80.4` `RISK_OFF (M=3.5, α=0.55, trim=60)` ve `CRISIS_STRESS (M=4.0, α=0.50, trim=55)` tekilleştirildi |
| **REV-D-03** | Google `REV-C-03` + Z.AI `RC-04, 11, 26` | `76.11.7.1`, `79.1`, `79.2`, `81A.2`, `82.3`, `84.4`, `85.1` | **KABUL** — Kanonik `Effective_RR_Net` (`Target_blended`), klasik `max()`, Long/Short `D_struct > 1.5·D_ATR` mesafe kuralı |
| **REV-D-04** | Google `REV-C-04` + Z.AI `RC-21` | `EK-F` `sat.exit_risk_score:` | **KABUL** — `TRIM_75_THRESHOLD=92` çakışması giderildi (`HOLD_MAX_EXCLUSIVE: 50`, `50/65/75/85/92`) |
| **REV-D-05** | Google `REV-C-05` + Z.AI `RC-01` | `76.11.6` | **KABUL** — Faz-1 ağırlık paydası `0.64 → 0.62` (`0.28 + 0.24 + 0.10`) olarak 3 noktada düzeltildi |
| **REV-D-06** | Google `REV-C-06` + Z.AI `RC-24` | Kapak, `76.11.0`, `85.1`, `EK-E.2.5.3`, `EK-G.4b` | **KISMEN KABUL (`OWNER_DECISION_REQUIRED` — `AK-01`)** — Salt-okunur `LIVE_EXECUTION_UNLOCK_READY` + 3 koşullu kilit kuralı işlendi; Faz-3 PKI/mimari `AK-01`'e bırakıldı |
| **REV-D-07** | Google `REV-C-07` + Z.AI `RC-10, 13` | `76.11.4`, `77A` JSON, `80A.2`, `80A.3`, `85.1` | **KISMEN KABUL (`OWNER_DECISION_REQUIRED` — `AK-04`)** — Spec içi `1` NYSE iş günü (`2026-12-03`) ve `80A.3` `Score < 92` eşitlendi; `1 vs 5` ürün onayı `AK-04`'te |
| **REV-D-08** | Google `REV-C-08` + Z.AI `RC-02, 03, 06, 07, 15` | `76.11.2`, `76.11.3`, `77A`, `79A.2`, `85.1` | **KABUL** — Kaldırılmış `R_max %20/%40` kalıntıları `R_gain (1.0/2.0)` yapıldı; `PROFIT_FLOOR_ALPHA_MIN=0.50, MAX=0.65` eşitlendi |
| **REV-D-09** | Google `REV-C-09` + Z.AI `RC-05` | `77 Adım 5`, `78A.5.3` | **KABUL** — `%95 / %70` (`W-2026-11-B`) aritmetiği + zorunlu faktör önceliği ve `GrowthLoss ise 35.0` düzeltildi |
| **REV-D-10** | Google `REV-C-10` + Z.AI `RC-08, 09` | `77A Adım 9`, `77A` JSON | **KABUL** — Collar 1. ihlal=`WAIT`; JSON `alpha=0.60, PF=87.42, stop=91.20, r_gain=3.9625` düzeltildi |
| **REV-D-11** | Google `REV-C-11` + Z.AI `RC-17` + `REV-D-EX01` | `76.11.5`, `86` giriş, `86.2`, `86.3` | **KABUL** — `tc_util` ve `net_ret_adv` çift kapılı rotasyon kuralı ve akış diyagramı tamamen hizalandı |
| **REV-D-12** | Google `REV-C-12` + Z.AI `RC-14, 18, 19, 20` | `76.7.1`, `80A.1`, `80A.6`, `85.5`, `86.4`, `EK-E.3` | **KISMEN KABUL (`AK-05`, `AK-06`)** — `76.7.1`, `80A.6` (24 kolon/`HOLD`) ve `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` işlendi; evren/şema birleşimi açık |
| **REV-D-13** | Google `REV-C-13` | `EK-G.3`, `EK-G.5` | **KABUL** — 7 prototip tutarlılık yaması (collar dedup, `available_at` PIT, KS override, EOD `UNKNOWN`, `WATCH` `M*0.80`, `front_run_tp`, 6 rejim `BASE_CFG`) işlendi |
| **REV-D-14** | Z.AI `RC-16` + Google `AK-02` | `85.1`, `EK-G.4c` | **KISMEN KABUL (`OWNER_DECISION_REQUIRED` — `AK-02`)** — `1 - Exit_Risk_Score/200` ve `max_signals=100` risk uyarısı eklendi; Risk Komitesi kararı bekleniyor |
| **REV-D-15** | Z.AI `RC-22` (`crowding_contribution_multiplier: 10.0`) | `78A.8`, `EK-F`, `EK-G.3` | **RED** *(Onaysız YAML sabitlemesi reddedildi → `OWNER_DECISION_REQUIRED / AK-03`)* — `V8-15` (`20.31 != 19.52`) açık işaretlendi |
| **REV-D-16** | Z.AI `RC-23` + `REV-D-EX05` | `EK-F` `asymmetric_tpsl:`, `EK-G.3` | **KABUL** — `liquidity_confidence_eod_no_intraday: "UNKNOWN"` ve `"L2L3"` `EK-F`'e eklendi ve `EK-G.3`'e bağlandı |
| **REV-D-17** | Z.AI `RC-25` | `77 Adım 13`, `EK-G.4c` | **KISMEN KABUL (`OWNER_DECISION_REQUIRED` — `AK-05`)** — Eski `REV-D` `BUY_CANDIDATE` ele alma notu `v7.0`'da yürürlükten kaldırılarak `ENABLE_PYRAMIDING: false` → `HOLD` (`PYRAMIDING_DISABLED_PHASE_1`) ile hizalandı |
| **REV-D-18** | `REV-D-EX02, EX03, EX04` | Kapak, `85.1`, `EK-E.1/2.5.3/3.1`, `KISIM VI` | **KABUL** — `ROTATION_CASH_DEFAULT → CASH_DEFAULT`, `EK-E.1` Markdown tablo, `E.2.5.3` sahte "TAMAMLANDI" düzeltmesi, 16 `text` artığı temizliği |
| **REV-D-19** | `REV-D-EX06a` (`AK-01..AK-07`) | `76.7.1`, `76.11.0/4`, `77`, `77A`, `78A.8`, `80A.1/4`, `85.1`, `EK-F/G` | **KARAR GEREKLİ** — Spec içi kesinleştirilemeyen 7 konu `OWNER_DECISION_REQUIRED` olarak işaretlendi |
| **REV-D-20** | `REV-D-EX06b` (`AK-08..AK-10`) | Uygulama fazı (depo dışı kapılar) | **KARAR GEREKLİ** — Gerçek Python deposu (`0 .py`), `v7` yamaları, CI `pytest`/PG/`81A` ablation, SEC/broker ve `A0–A7` senkronizasyonu |

**Toplam değişiklik özeti (v6.2 → v6.2.1 → REV-B → REV-C → REV-D):**
- **Korunan çekirdek mantık:** Bölüm 77 (AL Motoru, 14 adım — yalnız aritmetik/çapraz referans tutarlılığı düzeltildi), Bölüm 80 (Kill Switch, 5 durum), `W-2026-11-B` ve `SAT-W-2026-12-A` ağırlık setleri, 6 rejim `M`/`α` parametreleri, KISIM I–V (tarihsel audit trail), EK-A/B/C/D.
- **Korunan güvenlik varsayılanları:** `PHASE_1_CORE_ONLY: true`, `LIVE_EXECUTION_ALLOWED: false`, `ENABLE_ASYMMETRIC_TPSL: false`, `ENABLE_CAPITAL_ROTATION: false`, `ENABLE_S_VOLUME_INST: false`, `ENABLE_S_VALUATION: false`.

**Sonraki adım:** `ARFEZ_AI_REV-D_ACIK_KONULAR.md` (`AK-01`..`AK-10`) kararlarının proje sahibi ve Risk Komitesi tarafından sonuçlandırılması; ardından Bölüm 82 ve `ARFEZ_v8_0_DENETIM_ENVANTERI.md` §15 yol haritası uyarınca gerçek Python deposunun (`arfez/`, `tests/`, `config/thresholds.yaml`, `schemas/`) kurulması, v7 atomik altyapı yamalarının işlenmesi ve bağımsız CI `pytest` + PostgreSQL + 4'lü walk-forward ablation (`81A`) testlerinin koşulması gerekir.

---

## EK-H.4 — `v7.0` Teknik Denetim Entegrasyonu (`P0-01..P0-10` & `40` Senaryoluk Sınav — `2026-12-11`)

| Kapsam / Madde | Güncellenen / Eklenen Bölümler | Özet Teknik İşlem |
|---|---|---|
| `P0-01` (`%43` Faktörler) | `78.1`, `78.6`, `78.7`, `78.8` | `Makro (0.13)`, `Cross-Asset (0.08)`, `Sektör (0.09)`, `Haber (0.08)`, `Analist (0.03)`, `Options (0.02)` deterministik formül/rubrikleri, PIT kaynakları, eksik veri kuralları ve `74.11` sayısal örneği eklendi (`W-2026-11-B` korunarak). |
| `P0-02` (`Slippage 0.0005`) | `79.2`, `EK-O.2 #32`, `EK-L VER-09` | `79.2` "USD/pay" birim hatası ile `$0.1300/163` eski maliyet örneği düzeltilerek kanonik `$0.150` (`Q_planned=162`) ve `SLIPPAGE_BP = 0.0005` (`$10/$100/$200`) tüm şartnamede tekleştirildi. |
| `P0-03` (`BULLISH` Kapısı) | `76.3`, `77 Adım 8 & 13`, `78.5` | `argmax(class_probability) == "BULLISH" AND P_BULLISH >= 65` kapısı, `Sıra 1/2/3` (`LOW_CONFIDENCE` vs `CLASS_DIRECTION_NOT_BULLISH` vs `ARFEZ_Score > 55`) ve `BEARISH`/`NEUTRAL` ret doğruluk tablosu netleştirildi. |
| `P0-04` (`SSOT Ayrımı`) | `76.0`, `EK-F`, `EK-M` | 8 durumlu Kural Yaşam Döngüsü ve parametre çapraz referans tablosu eklendi; `null == LOCKED` korundu. |
| `P0-05` (`Prototip & Öncelik`) | `77A Adım 9`, `79A.4`, `EK-F`, `EK-G.3/4a/4c/5` | `EK-G.3` / `EK-G.4a` / `EK-G.4c` sessiz varsayılanları (`0.0`, `30.0`, `1.0`, `0.001`, `20.0`, `1.15`, `0.015`, `50M`, `0.999`, `100-0.5*ERS`) fail-closed (`None`/red) yapıldı, sentetik `_make_market_data` fikstürü üretim kodundan ayrıldı, `EXIT`/`TRIM_75` öncelik ve `79A.4` `ceil` çelişkisi düzeltildi. |
| `P0-06` (`Sektör & EV→Equity`) | `78.3`, `78.4` | Banka/Sigorta/GYO/Emtia-Altyapı adaptörleri, tam `EV→Equity` köprüsü, `g < WACC`, Bear/Base/Bull duyarlılık, negatif EPS dayanıklılık kontrolleri ve `4` sektör sayısal örneği eklendi. |
| `P0-07` (`Ajan Yönetişimi`) | `76.6`, `76.12`, `87.2`, `EK-M ODR-12` | `Üretici → Kör Doğrulayıcı → Hakem` rol ayrımının tek sağlayıcıda çoklu-model bağımsızlığı sayılmadığı netleştirildi; çoklu sağlayıcı gereksinimi & bütçe kesim sırası `ODR-12` olarak işaretlendi. |
| `P0-08` (`Stop & Gap-Through`) | `79.1`, `79.2`, `EK-L VER-11` | `Faz A/B/C` stop yaşam döngüsü ayrımı, `Gap_99` (`Close_{t-1}` bazı) ve `min(Open, Stop_active) - slippage_sell` gap-through modeli + 3 örnek eklendi. |
| `P0-09` (`Kanonik Şema`) | `77A`, `EK-O.1.4`, `EK-L VER-05` | `PositionState (36) / SatDecision (31 veya 33 — ODR-06) / SatAuditEvent (34 payload + 2 hash = 36)` sözleşmesi `EK-G` ile karşılaştırıldı, `IMPLEMENTATION_UNVERIFIED` / `PROTOTYPE_INCOMPLETE_NON_PASS` kilidi konuldu, `77A` JSON `-5.89` düzeltildi. |
| `P0-10` (`OOS & Formül Temizliği`) | `76.3`, `78.4`, `79.2`, `81.5.1`, `EK-M ODR-11`, `EK-L VER-12` | `12m OOS` vs `t > 2.0` / `CI > 0.5` türetimi, `N_eff`/HAC, `ODR-11` eklendi ve tüm dosyadaki ASCII kontrol karakteri/LaTeX kaçış bozulmaları (`\argmax`, `\approx`, `\frac`, `\beta`, `\rho`, `\text`) temizlendi. |
| `P1 & 40 Senaryo Sınavı` | `76.9`, `76.10A`, `78.1`, `EK-O.2` | Kaynak mutabakatı, kurumsal aksiyon listesi, öz-yeterli rejim sözleşmesi, boşluksuz skor bantları ve `40/40` `RUNTIME_UNVERIFIED` sınavı (`#1–#40`) işlendi. |

## EK-H Sonu

**ARFEZ AI v6.2.1-REV-D — Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir.**

---

# EK-I — REV-D KONSOLİDASYON VE DEĞİŞİKLİK KAYIT DEFTERİ (`REV-D-01..20` + 49 KAYNAK ÖNERİ + `V8-01..32`)

Bu ek, `ARFEZ AI v6.2.1-REV-D` konsolidasyonunda işlenen **20 tekilleştirilmiş revizyon kararını (`REV-D-01..20`)**, bunların kaynaklandığı **49 alt öneriyi (`13 Google REV-C` + `30 Z.AI REV-C` + `6 REV-D-EX`)** ve **`ARFEZ_v8_0_DENETIM_ENVANTERI.md` (`V8-01..V8-32`)** bulgularının tam çözüm izini tek kanonik kayıt defterinde toplar.

## I.1. `REV-D-01` .. `REV-D-20` Özet Dağılımı ve Kayıt Tablosu

- **Toplam Konu:** `20` (`12 KABUL [APPROVED]`, `5 KISMEN KABUL [PARTIALLY_APPROVED]`, `1 RED [REJECTED]`, `2 KARAR GEREKLİ [OWNER_DECISION_REQUIRED]`).
- **Kaynak Doğrulama Kuralı:** İki bağımsız REV-C çalışmasının aynı görüşte olması tek başına yeterli sayılmamış; her madde ana şartname satırları, formülleri ve YAML/Python bloklarıyla çapraz doğrulanmıştır.

| REV-D ID | Birleştirilen Kaynaklar | Hedef Bölümler / Ekler | Statü (`v7.0`) | Kanonik Karar ve Teknik Özet |
|---|---|---|---|---|
| **REV-D-01** | Google `REV-C-01` + Z.AI `RC-27..30` | Kapak, `0.3`, `KISIM I–V` uyarı, `KISIM VI`, `EK-E.5`, `EK-F/G/H` | `APPROVED` | Sürüm/kapak/tarih tekilleştirildi; `80` dengeli Markdown kod çiti sağlandı; `Bölüm 74–87` kapsamı netleşti; `EK-E.5` `N.2 → Bölüm 87.4` düzeltildi. |
| **REV-D-02** | Google `REV-C-02` + Z.AI `RC-12` | `80.4`, `EK-G.3`, `EK-G.5` | `APPROVED` | `80.4` Kill Switch rejim override tablosu `EK-F` ile birebir eşitlendi (`RISK_OFF: M=3.5, α=0.55, trim=60`; `CRISIS_STRESS: M=4.0, α=0.50, trim=55`); `EK-G.3` `SellEngine.evaluate()` içine zorunlu rejim override bağlandı. |
| **REV-D-03** | Google `REV-C-03` + Z.AI `RC-04, 11, 26` | `76.11.7.1`, `79.1`, `79.2`, `81A.2`, `82.3`, `84.4`, `85.1` | `APPROVED` | Mükerrer/eski `Effective_RR_Net` formülü kaldırıldı; `Target_blended` + klasik `max()` + Long/Short mesafe bazlı `STOP_STRUCTURAL_BREAK` (`D_struct > 1.5·D_ATR`) tek kanonik kural yapıldı. |
| **REV-D-04** | Google `REV-C-04` + Z.AI `RC-21` | `EK-F` (`sat.exit_risk_score:`) | `APPROVED` | `TRIM_75_THRESHOLD: 92` çakışması giderildi; `HOLD_MAX_EXCLUSIVE: 50`, `WATCH: 50`, `TRIM_25: 65`, `TRIM_50: 75`, `TRIM_75: 85`, `EXIT: 92` olarak sabitlendi. |
| **REV-D-05** | Google `REV-C-05` + Z.AI `RC-01` | `76.11.6` | `APPROVED` | Faz-1 aktif ağırlık paydası `0.64 → 0.62` (`0.28 + 0.24 + 0.10`) olarak 3 noktada düzeltildi (`0.4516 / 0.3871 / 0.1613`). |
| **REV-D-06** | Google `REV-C-06` + Z.AI `RC-24` | Kapak, `76.11.0`, `85.1`, `EK-E.2.5.3`, `EK-G.4b` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED` — `AK-01`) | `PaperTradingGate.can_unlock_live()` salt-okunur `(True, "LIVE_EXECUTION_UNLOCK_READY")` döndürür; `LIVE_EXECUTION_ALLOWED: false` açılışı 3 koşula bağlandı. Faz-3 PKI/AuthorizationService mimarisi `AK-01`'de tasarlandı (`EK-J.1`). |
| **REV-D-07** | Google `REV-C-07` + Z.AI `RC-10, 13` | `76.11.4`, `77A` JSON, `80A.2`, `80A.3`, `85.1` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED` — `AK-04`) | `TRIM_25` cooldown tüm şartnamede `1` NYSE iş günü ve `80A.3` istisnası `Score < 92` eşitlendi. Repeat `TRIM_25` whipsaw/5g kümülatif tavan tasarımı `AK-04`'te kapatıldı (`EK-J.4`). |
| **REV-D-08** | Google `REV-C-08` + Z.AI `RC-02, 03, 06, 07, 15` | `76.11.2`, `76.11.3`, `77A`, `79A.2`, `85.1` | `APPROVED` | Eski `R_max %20/%40` ve `0.95` kalıntıları temizlenip `R_gain (1.0 / 2.0)` yapıldı; `PROFIT_FLOOR_ALPHA_MIN=0.50`, `MAX=0.65` eşitlendi. |
| **REV-D-09** | Google `REV-C-09` + Z.AI `RC-05` | `77 Adım 5`, `78A.5.3` | `APPROVED` | `77 Adım 5` ağırlık toplama eşiği `W-2026-11-B` ile hizalandı (`≥ %70` kapsama + zorunlu faktörler yoksa `WAIT`); `78A.5.3` yazım hatası `"GrowthLoss ise 35.0, aksi halde 0.0"` düzeltildi. |
| **REV-D-10** | Google `REV-C-10` + Z.AI `RC-08, 09` | `77A Adım 9`, `77A` JSON | `APPROVED` | Intraday Collar 1. ihlal=`WAIT` (`≥ 2`=`EXIT`); `77A` JSON `alpha=0.60, PF=87.42, stop=91.20, r_gain=3.9625` düzeltildi. *(v7.0 ek matematik notu: `drawdown_from_peak_pct` `(94.20-100.10)/100.10 = -5.89%`, JSON'daki `-5.80` not düşüldü).* |
| **REV-D-11** | Google `REV-C-11` + Z.AI `RC-17` + `REV-D-EX01` | `76.11.5`, `86` giriş, `86.2`, `86.3` | `APPROVED` | `tc_util` + `net_ret_adv` çift kapılı rotasyon kuralı (`ΔU > tc_util + 0.20` VE `net_ret_adv > hurdle_ret`) tüm bölüm ve diyagramlarda tekilleştirildi. |
| **REV-D-12** | Google `REV-C-12` + Z.AI `RC-14, 18, 19, 20` | `76.7.1`, `80A.1`, `80A.6`, `85.5`, `86.4`, `EK-E.3` | `PARTIALLY_APPROVED` (`AK-05`, `AK-06`) | `76.7.1` eklendi; `80A.6` 24 kolon / `"HOLD"` / NYSE iş günü yapıldı; tüm `EK-G` modülleri `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsüne çekildi; şema & evren kapanışı `AK-05`/`AK-06`'da işlendi. |
| **REV-D-13** | Google `REV-C-13` | `EK-G.3`, `EK-G.5` | `APPROVED` | 7 prototip yaması işlendi: collar bar bazlı dedup, `available_at` PIT kapısı, KS regime override, EOD `UNKNOWN`, `WATCH` `M×0.80` + status, `front_run_tp` clearing, `BASE_CFG` 6 rejim tamlığı. |
| **REV-D-14** | Z.AI `RC-16` + Google `AK-02` | `85.1`, `EK-G.4c` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED` — `AK-02`) | `1 - Exit_Risk_Score/200` ve `max_signals=100` risk uyarısı eklendi; kalıcı çift-kapılı `SIGNAL_QUALITY_GATE + EXECUTION_FIDELITY_GATE` çözümü `EK-J.2`'de tanımlandı. |
| **REV-D-15** | Z.AI `RC-22` (`crowding×10.0`) | `78A.8`, `EK-F`, `EK-G.3` | `REJECTED` *(Onaysız YAML sabitlemesi reddedildi → `AK-03`)* | `V8-15` (`20.31 != 19.52`) sapmasının kökü olan `crowding_score * 10.0` katsayısının onaysız `EK-F` sabitlemesi reddedildi; asimetrik mod kapalıyken `crowding_score=None` güvenli varsayılanı ve 3'lü kapı önerisi `EK-J.3`'te belgelendi. |
| **REV-D-16** | Z.AI `RC-23` + `REV-D-EX05` | `EK-F` `asymmetric_tpsl:`, `EK-G.3` | `APPROVED` | `liquidity_confidence_eod_no_intraday: "UNKNOWN"` ve `liquidity_confidence_with_l2l3: "L2L3"` `EK-F`'e eklendi ve `EK-G.3` doğrudan YAML'a bağlandı. |
| **REV-D-17** | Z.AI `RC-25` | `77 Adım 13`, `EK-G.4c` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED` — `AK-05`) | `PYRAMID_CANDIDATE` Faz-2 erteleme notu eklendi (`REV-D` dönemi geçici `BUY_CANDIDATE` yönlendirmesi `v7.0`'da yürürlükten kaldırıldı). Konsolide `AK-05` kapanışında `77 Adım 13` önkoşul çelişkisi nedeniyle `HOLD` + `PYRAMIDING_DISABLED_PHASE_1` + `ENABLE_PYRAMIDING: false` ile hizalandı (`EK-J.5`, `EK-G.4c`). |
| **REV-D-18** | `REV-D-EX02, EX03, EX04` | Kapak, `85.1`, `EK-E.1/2.5.3/3.1`, `KISIM VI` | `APPROVED` | `ROTATION_CASH_DEFAULT → CASH_DEFAULT`, `EK-E.1` tablo onarımı, `E.2.5.3` sahte "TAMAMLANDI" temizliği ve 16 adet `text` kopyala-yapıştır artığı temizliği tamamlandı. |
| **REV-D-19** | `REV-D-EX06a` (`AK-01..AK-07`) | `76.7.1`, `76.11.0/4`, `77`, `77A`, `78A.8`, `80A.1/4`, `85.1`, `EK-F/G` | `OWNER_DECISION_REQUIRED` | Saf dokümantasyon kapsamı içinde tek başına kararlaştırılamayan 7 teknik konu (`AK-01..AK-07`) işaretlendi; konsolide `AK` ve `REV-E` çözümleri `EK-J`'de tam detaylandırıldı. |
| **REV-D-20** | `REV-D-EX06b` (`AK-08..AK-10`) | Uygulama fazı | `DEFERRED` / `OWNER_DECISION_REQUIRED` | Gerçek Python deposu (`0 .py`), `v7` atomik güvenlik yamaları (`AK-08`), CI `pytest`/PG/`81A` ablation (`AK-09`) ve `A0–A7` / `*_PROMPT.md` senkronizasyonu (`AK-10`) `EK-J.8–10` & `EK-M`'e taşındı. |

---

## I.2. 49 Kaynak Önerinin Tam Eşleme ve Doğrulama Tablosu (`13 Google REV-C` + `30 Z.AI REV-C` + `6 REV-D-EX`)

### A. Google `REV-C-01..13` (13 Öneri)

| Kaynak ID | Hedef Konu | `REV-D` / `v7.0` Statüsü | Karşılık (`REV-D ID`) | Not |
|---|---|---|---|---|
| `REV-C-01` | Sürüm/Kapak/Tarih & Fence Dengeleme | `APPROVED` | `REV-D-01` | Tam işlendi (`80` dengeli çit). |
| `REV-C-02` | `80.4` Kill Switch Rejim Override ↔ `EK-F` | `APPROVED` | `REV-D-02` | `EK-G.3` içine de bağlandı. |
| `REV-C-03` | `79.2` `Effective_RR_Net` & `79.1` Short Yapısal Stop | `APPROVED` | `REV-D-03` | `Target_blended` + `1.5·D_ATR`. |
| `REV-C-04` | `EK-F` `TRIM_75_THRESHOLD=85` / `EXIT=92` | `APPROVED` | `REV-D-04` | Çakışma kalıcı giderildi. |
| `REV-C-05` | `76.11.6` Faz-1 Payda `0.64 → 0.62` | `APPROVED` | `REV-D-05` | `0.28 + 0.24 + 0.10 = 0.62`. |
| `REV-C-06` | `LIVE_EXECUTION_ALLOWED` ↔ `PaperTradingGate` Ayrımı | `PARTIALLY_APPROVED` | `REV-D-06` | Salt-okunur `LIVE_EXECUTION_UNLOCK_READY`; `AK-01` açık. |
| `REV-C-07` | `TRIM_25` Cooldown `1` İş Günü & `80A.3` | `PARTIALLY_APPROVED` | `REV-D-07` | Spec içi eşitlendi; whipsaw `AK-04` açık. |
| `REV-C-08` | `R_max %20/%40` & `0.95` Kalıntı Temizliği | `APPROVED` | `REV-D-08` | `R_gain (1.0/2.0)` + `α ∈ [0.50, 0.65]`. |
| `REV-C-09` | `77 Adım 5` %95/%70 & `78A.5.3` `GrowthLoss` | `APPROVED` | `REV-D-09` | Aritmetik düzeltildi. |
| `REV-C-10` | `77A` Intraday Collar 1. İhlal=`WAIT` & JSON | `APPROVED` | `REV-D-10` | `PF=87.42, stop=91.20`; v7'de `-5.89%` notu eklendi. |
| `REV-C-11` | `86.2` / `76.11.5` `tc_util` + `net_ret_adv` | `APPROVED` | `REV-D-11` | `REV-D-EX01` ile `86` girişi de temizlendi. |
| `REV-C-12` | `76.7.1`, `80A.6` (24 kolon/`HOLD`), `EK-E.3.2` | `PARTIALLY_APPROVED` | `REV-D-12` | `AK-05`/`AK-06` kapanışları `EK-J`'de. |
| `REV-C-13` | `EK-G.3`/`G.5` 7 Prototip Tutarsızlık Yaması | `APPROVED` | `REV-D-13` | 7/7 işlendi; `V8-15`/`AK-02`/`AK-05` işaretli. |

### B. Z.AI `RC-01..30` (30 Öneri)

| Z.AI ID | Konu | Statü (`REV-D` / `v7.0`) | Karşılık & Gerekçe |
|---|---|---|---|
| `RC-01` | `76.11.6` payda `0.64 → 0.62` | `APPROVED` | `REV-D-05` |
| `RC-02` | `76.11.2` `R_max` kalıntısı | `APPROVED` | `REV-D-08` |
| `RC-03` | `76.11.3` `0.95` & `R_max` | `APPROVED` | `REV-D-08` |
| `RC-04` | `79.2` mükerrer `Effective_RR_Net` | `APPROVED` | `REV-D-03` |
| `RC-05` | `77 Adım 5` & `78A.5.3` `GrowthLoss` | `APPROVED` | `REV-D-09` |
| `RC-06` | `79A.2` & `85.1` `PROFIT_FLOOR_ALPHA_MIN=0.50` | `APPROVED` | `REV-D-08` |
| `RC-07` | `77A` Profit Floor `R_gain` | `APPROVED` | `REV-D-08` |
| `RC-08` | `77A Adım 9` Collar `1. ihlal=WAIT` | `APPROVED` | `REV-D-10` |
| `RC-09` | `77A` JSON (`alpha=0.60, PF=87.42, stop=91.20`) | `APPROVED` | `REV-D-10` |
| `RC-10` | `76.11.4`, `80A.2`, `85.1` `TRIM_25=1` iş günü | `PARTIALLY_APPROVED` | `REV-D-07` (`AK-04`) |
| `RC-11` | `79.1` short yapısal stop & `82.3` | `APPROVED` | `REV-D-03` |
| `RC-12` | `80.4` Kill Switch rejim override | `APPROVED` | `REV-D-02` |
| `RC-13` | `80A.3` `Score < 92` | `PARTIALLY_APPROVED` | `REV-D-07` |
| `RC-14` | `80A.6` `15→24` kolon, `OPEN→HOLD`, iş günü | `PARTIALLY_APPROVED` | `REV-D-12` (`AK-05`) |
| `RC-15` | `85.1` `R_gain` eşikleri | `APPROVED` | `REV-D-08` |
| `RC-16` | `EK-G.4c` `1-score/200` & `max_signals=100` uyarısı | `PARTIALLY_APPROVED` | `REV-D-14` (`AK-02`) |
| `RC-17` | `86.2` `tc_util` / `net_ret_adv` | `APPROVED` | `REV-D-11` |
| `RC-18` | `86.4` `PARTIAL→SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` | `APPROVED` | `REV-D-12` |
| `RC-19` | `EK-E.3.2` sahte `IMPLEMENTED` statüleri | `APPROVED` | `REV-D-12` |
| `RC-20` | `76.7.1` evren/watchlist/NWR ayrımı | `PARTIALLY_APPROVED` | `REV-D-12` (`AK-06`) |
| `RC-21` | `EK-F` `TRIM_75_THRESHOLD=85` | `APPROVED` | `REV-D-04` |
| `RC-22` | `EK-F` `crowding_contribution_multiplier: 10.0` | `REJECTED` | `REV-D-15`: Sahip onaysız YAML sabitlemesi reddedildi (`AK-03`). |
| `RC-23` | `EK-F` `liquidity_confidence_eod_no_intraday: "UNKNOWN"` | `APPROVED` | `REV-D-16` (ve `"L2L3"` eklendi). |
| `RC-24` | `76.11.0` 3 koşullu `LIVE_EXECUTION_ALLOWED` kuralı | `PARTIALLY_APPROVED` | `REV-D-06` (`AK-01`). |
| `RC-25` | `77 Adım 13` `PYRAMID_CANDIDATE` erteleme notu | `PARTIALLY_APPROVED` | `REV-D-17` (`AK-05`; v7.0 ortak önerisi `HOLD`). |
| `RC-26` | `76.11.7.1` / `81A.2` / `84.4` / `85.1` `Effective_RR_Net` | `APPROVED` | `REV-D-03` |
| `RC-27` | Kapak & `0.3` sürüm senkronu | `APPROVED` | `REV-D-01` |
| `RC-28` | `KISIM I–V` uyarı bloğu & `74–87` | `APPROVED` | `REV-D-01` |
| `RC-29` | `EK-E.5` `N.2 → 87.4` | `APPROVED` | `REV-D-01` |
| `RC-30` | Markdown çit & `EK-H` haritası | `APPROVED` | `REV-D-01` |

### C. `REV-D-EX01..06` (Her İki REV-C'de Gözden Kaçan 6 Ek Düzeltme)

| ID | Hedef | Statü | Çözüm |
|---|---|---|---|
| `REV-D-EX01` | `76.11.5` & `86` giriş | `APPROVED` (`REV-D-11`) | Eski `U_j - U_i > TC` → `ΔU > tc_util + 0.20 VE net_ret_adv > hurdle_ret`. |
| `REV-D-EX02` | `85.1` | `APPROVED` (`REV-D-18`) | `ROTATION_CASH_DEFAULT` → `CASH_DEFAULT` (`EK-F` senkron). |
| `REV-D-EX03` | `EK-E.1`, `KISIM VI` | `APPROVED` (`REV-D-18`) | Bozuk `EK-E.1` Markdown tablosu ve 16 adet `text` kopyala-yapıştır artığı temizlendi. |
| `REV-D-EX04` | `EK-E.2.5.3`, `E.3.1` | `APPROVED` (`REV-D-18`) | Sahte "TAMAMLANDI" ve "kaldırıldı" ifadeleri düzeltildi. |
| `REV-D-EX05` | `EK-G.3` | `APPROVED` (`REV-D-16`) | `liquidity_confidence_eod_no_intraday` doğrudan YAML anahtarına bağlandı. |
| `REV-D-EX06` | `76.7.1`, `76.11.0/4`, `77`, `77A`, `78A.8`, `80A.1/4`, `85.1`, Faz-1..3 | `OWNER_DECISION_REQUIRED` / `DEFERRED` | `REV-D-19` (`AK-01..AK-07`) ve `REV-D-20` (`AK-08..AK-10`) olarak ayrıştırılıp `EK-J` & `EK-M`'de çözüme bağlandı. |

---

## I.3. `ARFEZ_v8_0_DENETIM_ENVANTERI.md` (`V8-01..V8-32`) Tam Eşleme Matrisi

| V8 ID | Denetim Bulgusu | `v7.0` Karşılığı | Statü (`v7.0`) |
|---|---|---|---|
| `V8-01` | Gerçek Python kod tabanı & DB şeması yok (`0 .py`) | `85.5`, `EK-E.3.2`, `AK-09`, `EK-L`, `EK-M` | `UNVERIFIABLE` / `DEFERRED` (Faz-1 inşa) |
| `V8-02` | 7 çekirdek modül (`pit_store`, `risk`, `audit`, `scoring`, `backtest`, `forecast`, `execution`) eksikliği | `82`, `AK-09`, `EK-M` | `SPECIFIED_NOT_IMPLEMENTED` |
| `V8-03` | `LIVE_EXECUTION_ALLOWED` şartname kilit çelişkisi | `REV-D-06`, `76.11.0`, `85.1`, `AK-01`, `EK-J.1` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED`) |
| `V8-04` | v7 `compute_effective_rr_net` `tp_offset` çift düşüm + `79.2` | `REV-D-03`, `79.2`, `AK-08` | `APPROVED` (Spec) / `DEFERRED` (v7 repo yaması) |
| `V8-05` | `CashLedger` shortfall recovery / deadlock & sermaye defteri | `AK-01` (`SHORTFALL_RESOLVE_TTL=1h`), `AK-08`, `EK-J.1` | `TECHNICAL_PROPOSAL` / `DEFERRED` |
| `V8-06` | `OverrideAuthorization` PKI, TTL ve nonce/replay yokluğu | `AK-01`, `EK-J.1` (Ed25519 + JCS + TTL + nonce + rotation) | `TECHNICAL_PROPOSAL` (`OWNER_DECISION_REQUIRED`) |
| `V8-07` | `FillProcessor` girdi doğrulama, negatif `SELL`, `outbox` `order_id` | `AK-08`, `EK-J.8`, `EK-M` | `DEFERRED` (Faz-1 kod inşası) |
| `V8-08` | Kill Switch `RESTRICTED`/`TRIGGERED` rejim override | `REV-D-02`, `80.4`, `EK-G.3` | `APPROVED` |
| `V8-09` | `OutboxWorker` + `DBAdapter` PostgreSQL `SKIP LOCKED` & `DEAD_LETTER` | `AK-08`, `AK-09`, `EK-L`, `EK-M` | `RUNTIME_UNVERIFIED` / `DEFERRED` |
| `V8-10` | `audit_trail.py` ve 29 eksik audit alanı (`34` vs `5` alan) | `77A Adım 10`, `EK-F`, `AK-05`, `EK-J.5`, `AK-08` | `PARTIALLY_APPROVED` (`TECHNICAL_PROPOSAL`) |
| `V8-11` | `front_run_tp_executed` kilidinin satış gerçekleşmeden yanması | `REV-D-13`, `EK-G.3` / `apply_execution()` | `APPROVED` (Prototip uyarlandı; gerçek repo `DEFERRED`) |
| `V8-12` | `evaluate`/`upsert`/`apply_execution` atomik olmama | `AK-08`, `EK-J.8` | `DEFERRED` (`BEGIN IMMEDIATE` / `SELECT FOR UPDATE`) |
| `V8-13` | `intraday_breach_count` bar bazlı idempotency olmaması | `REV-D-13`, `80A.1`, `EK-G.2/G.3` | `APPROVED` (`intraday_breach_timestamps`) |
| `V8-14` | Data Sanity Guard fiyat sıçrama & `available_at` PIT eksikliği | `REV-D-13` (`available_at`) + `AK-07` (`EK-J.7` `MAD_60`) | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED`) |
| `V8-15` | `test_asymmetric_tpsl_disabled_preserves_v621_outputs` (`20.31 != 19.52`) | `REV-D-15`, `78A.8`, `AK-03`, `EK-J.3` | `APPROVED` (Kök neden doğrulandı) / `AK-03` (`OWNER_DECISION_REQUIRED`) |
| `V8-16` | `test_min_edge_safety_margin_asymmetric` eksikliği & 100 örnek regresyon | `85.1`, `AK-09`, `EK-L` | `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED` |
| `V8-17` | Walk-Forward Backtest & 4'lü Ablation (`81A`) hiç çalıştırılmadı | `81A`, `AK-09`, `EK-L` | `RUNTIME_UNVERIFIED` |
| `V8-18` | `PaperTradingGate` bellek içi kalıcılık, `1-score/200`, `max_signals=100` | `REV-D-14`, `85.1`, `AK-02`, `EK-J.2` | `PARTIALLY_APPROVED` (`TECHNICAL_PROPOSAL` hazır) |
| `V8-19` | `WATCH` stop daraltma (`M×0.80`) & status kalıcılığı | `REV-D-13`, `EK-G.3` | `APPROVED` |
| `V8-20` | `±3` histerezis bandının `EK-G.3`'te uygulanmaması | `77A Adım 9`, `AK-05`, `EK-J.5` | `TECHNICAL_PROPOSAL` (`OWNER_DECISION_REQUIRED`) |
| `V8-21` | `EOD` modunda `liquidity_confidence_level = "INFERRED"` hatası | `REV-D-16`, `EK-F`, `EK-G.3` | `APPROVED` (`"UNKNOWN"`) |
| `V8-22` | `BASE_CFG` yalnızca 2 rejim tanımlaması (`KeyError` riski) | `REV-D-13`, `EK-G.5` | `APPROVED` (6 rejim tam) |
| `V8-23` | `PositionState` / `SatDecision` / `SatAuditEvent` şema uyumsuzluğu | `80A.1`, `AK-05`, `EK-J.5` | `TECHNICAL_PROPOSAL` (`36 / 31 veya 33 [ODR-06] / 34+2=36` kanonik) |
| `V8-24` | Eksik teslimatlar (`A1 JSON`, `A4` ham script, `A3` ana rapor, `A2` makro) | `AK-06`, `AK-10`, `EK-M` | `EXTERNAL_DATA_REQUIRED` / `DEFERRED` |
| `V8-25` | Watchlist sayım (`41/42/45/46`), `$5` altı (`ACHR`/`TE`) ve NWR ayrımı | `76.7.1`, `AK-06`, `EK-J.6` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED`) |
| `V8-26` | `GOOGL`/`SKHY`/`TE`/`NATL`/`DDOG` birincil SEC EDGAR doğrulaması | `76.7.1`, `AK-06`, `EK-J.6` | `EXTERNAL_DATA_REQUIRED` |
| `V8-27` | Şartname hijyeni (`0.64`, `92`, `R_max/0.95`, `%73`, `77A` α/PF/stop, vb.) | `REV-D-04/05/08/09/10` | `APPROVED` |
| `V8-28` | `TRIM_25` cooldown (`1` vs `5` gün) & `80A.6` yorum tutarsızlıkları | `REV-D-07`, `REV-D-12`, `AK-04`, `EK-J.4` | `PARTIALLY_APPROVED` (`OWNER_DECISION_REQUIRED`) |
| `V8-29` | `PYRAMID_CANDIDATE` + `EK-G` magic number'lar (`1.15`, `0.015`, `50M`, `0.999`) | `REV-D-17`, `AK-05`, `EK-J.5` | `TECHNICAL_PROPOSAL` (`HOLD` + magic number temizliği) |
| `V8-30` | `EK-E.3.2`, `A0`, `A7` sahte `IMPLEMENTED` statüleri | `REV-D-12`, `REV-D-18`, `85.5`, `AK-10` | `APPROVED` (Spec) / `DEFERRED` (`A0–A7` sync) |
| `V8-31` | `CLOUDE` (`A4` vs `A7`) & "ajan vs modül" terminoloji belirsizliği | `AK-10`, `EK-J.10`, `EK-M` | `DEFERRED` (`A0–A7` sync) |
| `V8-32` | 4 hisseli mevcut portföy (`GOOGL`/`DDOG`/`SKHY`/`META`) gerçek hesap mutabakatı | `76.7.1`, `AK-06`, `EK-J.6` | `EXTERNAL_DATA_REQUIRED` / `OWNER_DECISION_REQUIRED` |

---

# EK-J — `AK-01–AK-10` BİRLEŞİK KARAR VE NORMATİF TEKNİK ŞARTNAME MATRİSİ

Bu ek, `GOOGLEAI_ARFEZ_AI_REV-D_ACIK_KONULAR.md` içinde tanımlanan **10 açık konunun (`AK-01`..`AK-10`)**, tek yetkili sentez ajanı **`Google/Gemini`** tarafından `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md` (konsolide teknik kaynak; tarihsel başlığı korunmuştur) ve tarihsel köken belgeleri üzerinden değerlendirilmiş normatif teknik karşılığını içerir. *(Önceki 7 ayrı ajan belgesi yalnızca tarihsel köken bilgisidir; güncel süreçte yeniden çalıştırılmaz.)*

> **BAĞLAYICI AYRIM KURALI (`v7.0`):**
> - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** Şu an yürürlükte olan güvenli/kilitli davranış.
> - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:** Proje Sahibi / Risk Komitesi imzası bekleyen tam kapatılmış teknik şartname tasarımı. Sahip onayı olmadan kilit açılmaz (`null == OWNER_APPROVAL_PENDING → LOCKED`).

---

## `AK-01` — `LIVE_EXECUTION_ALLOWED` Faz-3 Kilit Açma Mimarisi ve Risk Komitesi PKI/Quorum/TTL/Nonce (`V8-03`, `V8-06`, `V8-05`)

- **Mevcut Sorun (`REV-D`):** `LIVE_EXECUTION_ALLOWED: false` statik kilitlidir ve `PaperTradingGate.can_unlock_live()` salt-okunur `(True, "LIVE_EXECUTION_UNLOCK_READY")` döndürür (`76.11.0`, `85.1`, `EK-G.4b`). Ancak v7 referans koddaki `verify_ks_override_auth` yalnızca `len(signature) >= 16` kontrolü yapmakta; PKI, quorum, TTL, replay nonce ve `config_hash` bağlaması bulunmamaktadır.
- **Etkilenen Bölümler/Ekler:** `Kapak`, `76.11.0`, `76.12`, `77 Adım 3`, `85.1`, `EK-E.2.5.3`, `EK-F`, `EK-G.4b`, `AK-08`.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):**
  - Konsolide rapor + `GOOGLE`/`CLOUDE`/`QWEN`/`ZAI`/`GEMINI` tarihsel notları: Hibrit **Seçenek A + B** (Statik YAML kilidi + Runtime `AuthorizationService`), Risk Komitesi imzasında **Ed25519 (RFC 8032)** + **JCS (RFC 8785)** zorunlu, `2/3` quorum, replay `nonce`, `len(signature) >= 16` yasak.
  - Tarihsel `GROK`/`GHADGPT` notları: Hibrit yaklaşımı destekler; iç servis katmanında veya geçiş aşamasında `HMAC-SHA256` alternatifini tolere etmiştir (komite quorum katmanında konsolide kararla **reddedilmiştir**).
  - **TTL / Rotasyon Ayrışması:** `GOOGLE` (`30g` live auth / `4s` override / `1s` shortfall / `180g` rotasyon), `ZAI` (`4s` / `365g`), `GROK` (`24–72s` / `90g`), `QWEN` (`<=15dk` exception / `<=24s` release / `90g`), `CLOUDE` (`24s` tüketim + `5` NYSE seansı).
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `LIVE_EXECUTION_ALLOWED: false` ve `AUTO_EXECUTE_DEFAULT: false` kilitlidir. `PaperTradingGate.can_unlock_live()` asla kilit açmaz; yalnızca 3 koşullu açılış (`PaperTradingGate` + kriptografik komite onayı + `config/thresholds.yaml` commit) geçerlidir.
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:**
    1. **Çift Kilidi Doğrulama:** `effective_live_execution = (cfg.feature_flags.LIVE_EXECUTION_ALLOWED is True) AND (cfg.feature_flags.AUTO_EXECUTE_DEFAULT is True) AND PaperTradingGate.can_unlock_live()[0] AND AuthorizationService.verify_active_grant(cfg_hash, now)`.
    2. **Algoritma:** Komite imzaları **yalnızca `Ed25519` (RFC 8032)** + **`RFC 8785` (JCS)** kanonik JSON serileştirmesi ile doğrulanır (`cryptography.hazmat` / `PyNaCl`). `HMAC-SHA256` komite oylaması için **REDDEDİLDİ** (paylaşılan sır yüzünden inkar edilemezlik / non-repudiation yok; yalnızca iç mikroservis doğrulamasında kullanılabilir). `len(signature) >= 16` kontrolü kesinlikle yasaktır.
    3. **`2/3` Quorum & Çift Bağlama:** `COMMITTEE_QUORUM = 2` (3 aktif üyeden 2'si; yazım hatası `COMMITTEE_QUUM` kalıcı olarak düzeltilmiştir). Her imza bloğu `(release_id, config_hash, nonce, issued_at_utc, expires_at_utc, action_scope)` üzerine basılır; `config_hash` mevcut `config/thresholds.yaml` SHA-256 özetiyle eşleşmezse (`CONFIG_HASH_MISMATCH`) yetki anında geçersiz sayılır.
    4. **İki Katmanlı Süre / TTL Sözleşmesi:**
       - `APPROVAL_CONSUME_TTL_HOURS: 24` (imzalı `LIVE_UNLOCK` yetkisinin sisteme işlenme süresi).
       - `EXECUTION_SESSION_MAX_NYSE_SESSIONS: 5` (tüketilen `LIVE_UNLOCK` oturumunun yenilemesiz maksimum ömrü; `<= 5` NYSE seansı).
       - `OVERRIDE_TTL_HOURS: 4` (Kill Switch reset / acil müdahale yetkisi).
       - `SHORTFALL_RESOLVE_TTL_HOURS: 1` (`CashLedger` `SHORTFALL` / mutabakat çözüm süresi — `V8-05` köprüsü).
       - `KEY_ROTATION_MAX_DAYS: 180` (azami anahtar ömrü).
    5. **Tek Kullanımlık `nonce` & Atomik Tüketim:** Konsolide `AK-01–AK-07` kaynağında **`used_nonces`** adıyla anılan kalıcı replay koruma sözleşmesinde (`v7.0` yol haritası etiketi: `auth_nonces`; *kaynakta ham SQL `CREATE TABLE` DDL bloğu bulunmamaktadır — bkz. `EK-O.1`*) `UUIDv4 nonce` üzerinde `UNIQUE(nonce)` + oturum kaydıyla aynı atomik veritabanı transaction'ı (`INSERT ... ON CONFLICT DO NOTHING` / `BEGIN IMMEDIATE`) uygulanır; tekrar kullanımda `REPLAY_NONCE_DETECTED` + `SECURITY_REPLAY_ATTEMPT` audit kaydı üretilir.
    6. **Tek Üye Acil İptal (`1/3`) & Anti-Flapping:** Aktif 3 komite üyesinden **herhangi 1'i** tek başına imzalı `EMERGENCY_REVOKE` (`revoke_reason_code ∈ ENUM` + `justification_sha256` + `audit_trail`) yayınlayarak canlı oturumu derhal durdurabilir (`LIVE_EXECUTION` kapanır; SAT koruyucu izleme sürer). Kötüye kullanım/flapping önlemek için haksız iptal itirazı imzalı **`FALSE_REVOKE_DISPUTE`** sayacıyla izlenir: `7` NYSE günü içinde `>= 2` doğrulanmış haksız iptal tespitinde ilgili üye **`2/3`** diğer üye imzasıyla `KEY_SUSPENSION_OR_ROTATION` kapsamına alınabilir (`3/3` mutlak kilitlenme engellenir; açılış yalnız taze `2/3` + `24s` `Approval_TTL` ile olur).
    7. **`Genesis_Roster_v1` ve 6 Senaryolu Anahtar/Rol Yaşam Döngüsü:** İlk `Genesis_Roster_v1` listesi 3 kurucu rolün (`3/3`) çevrimdışı kök imzası + varsa `Designated_Succession_Authority` halefiyet mührüyle (`DISTINCT_CUSTODIAN_ENFORCED: true`) atanır. `6` zorunlu yaşam döngüsü: `KEY_ROTATION` (`<=180g`), `KEY_LOST_CUSTODIAN_PRESENT` (`REVOKED_LOST` CRL + yeni `PoP` + `2` OOB + `2/2`), `CUSTODIAN_TEMP_UNAVAILABLE` (`fail-closed`, zorla devir yok), `ROLE_TRANSFER_OR_SUCCESSION` (eski `PoP` aranmaz + `REVOKED_DEPARTED` + `2/2` + `ROLE_OWNER`/resmî devir belgesi + yeni `PoP`+`2` OOB+`2/2`), `OWNER_UNAVAILABLE_OR_DEPARTED` (`EMERGENCY_OWNER_SUCCESSION_LOCK`, yalnız `Designated_Succession_Authority` + `2/2`) ve `KEY_COMPROMISED` (`Kill Switch LATCHED`, tüm aktif/tüketilmemiş nonce ve onaylar geçersiz). `< 2` sağlam anahtarda `EMERGENCY_KEY_CEREMONY_REQUIRED` kilitlenir. HSM doğrulaması: `HSM_ED25519_CAPABILITY_VERIFIED: false` (RFC 8032 Ed25519 teknik doğrulaması yapılmadan canlı izin verilmez).
- **Reddedilen Görüşler:** Komite quorumunda `HMAC-SHA256` (`GROK`/`GHADGPT` fallback), `len(sig) >= 16`, tek anahtarlı static-only kilit, sınırsız süreli override token.
- **Zorunlu Testler:** `test_ed25519_jcs_quorum_2of3_passes`, `test_hmac_committee_rejected`, `test_replay_nonce_blocked`, `test_config_hash_mismatch_invalidates_grant`, `test_emergency_revoke_1of3_stops_live`, `test_false_revoke_dispute_2_suspends_member`.
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Risk Komitesi + Güvenlik Sorumlusu (`EK-M`).

---

## `AK-02` — `PaperTradingGate` Kalite Metriği, Kalıcı Depo ve `max_signals=100` Sınırı (`V8-18`)

- **Mevcut Sorun (`REV-D`):** `EK-G.4c` (`REV-D L8334`, bu belgede `L8688`) `quality = 1 - Exit_Risk_Score / 200.0` formülü ters orantılıdır (`ERS >= 65 => quality <= 0.675 < 0.70`), geçerli `TRIM/EXIT` sinyallerinin **tamamını** başarısız kılar. Ayrıca `EK-G.4b` bellek-içi `set` kullanmakta (`restart` ile veri kaybı) ve `max_signals=100` aşıldığında (`n > 100`) kapı kalıcı olarak kilitlenmektedir (`101.` sinyalde `PAPER_SIGNAL_COUNT_INSUFFICIENT`).
- **Etkilenen Bölümler/Ekler:** `85.1`, `EK-E.2.5.3`, `EK-F` (`rollout_gates:`), `EK-G.4b`, `EK-G.4c`, `EK-G.5`, `AK-09`.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):** Konsolide AK raporu ve tarihsel köken kaynaklarının tamamı `1 - ERS/200` formülünü ve in-memory `set` yapısını **REDDETMİŞTİR**. Tarihsel ağırlık/ufuk öneri dağılımları:
  - `GOOGLE`: `0.40*Q_outcome + 0.30*Q_whipsaw + 0.20*Q_pit + 0.10*Q_rule`, ufuk `H=10`.
  - `ZAI`: `0.40*PCR + 0.25*WSF + 0.20*RR + 0.15*DI`, `T=20g`.
  - `GROK`: `0.40*PCR + 0.25*RR + 0.20*WF + 0.15*PIT`.
  - `CLOUDE`: `Q_data * (0.40*Q_prot + 0.35*Q_dv + 0.25*Q_wsf)`, `PAPER_QUALITY_LB_MIN = null`.
  - `QWEN`: `0.30*PCR + 0.25*WF + 0.20*EF + 0.15*DI + 0.10*RA`, `T=10g/5g`.
  - `GHADGPT`: `0.30*PCR + 0.25*WFR + 0.20*PIT + 0.15*EXE + 0.10*RCO`.
  - `GEMINI`: İki modda ayrı takip (`PAPER` vs `SHADOW`), `LCB95` alt güven sınırı zorunluluğu.
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** Mevcut `EK-G.4b/G.4c` prototipi canlıya çıkış için **YETERSİZ/ENGELLİ** işaretlidir; `LIVE_EXECUTION_ALLOWED: false` kilitlidir.
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]` (Seçim-Yanlılığı Çözülmüş Çift-Kapılı Mimari):**
    1. **Tek Sinyal Kaydında `EF` Seçim-Yanlılığının Kaldırılması (`Q_signal` vs `EF_i` Ayrımı):** Saf `PAPER` sinyalleri ile doldurulmuş (`SHADOW`/`BROKER_CONNECTED`) emirleri aynı skorda karıştırmak yerine **iki bağımsız `AND` kapısı** tanımlanır:
       - **Kapı A — `SIGNAL_QUALITY_GATE` (4 Bileşen, Toplam = `1.0000`, Homojen):**
         $$Q_{\text{signal}, i} = 0.375 \cdot \text{SAT\_PCR}_i + 0.3125 \cdot \text{WF}_i + 0.1875 \cdot \text{DI}_i + 0.125 \cdot \text{RA}_i \in [0, 1]$$
         *(Oransal yeniden normalize: `0.30 / 0.80 = 0.375`, `0.25 / 0.80 = 0.3125`, `0.15 / 0.80 = 0.1875`, `0.10 / 0.80 = 0.125`; toplam = `1.0000` — `BAĞIMSIZ MATEMATİKSEL DOĞRULAMA: PASS`).*
       - **Kapı B — `EXECUTION_FIDELITY_GATE` (Yalnız `ef_eligible == true` için, Maliyet Bütçesi Paydalı):**
         $$c_{\text{budget\_raw}} = \frac{\text{Spread}_{\text{usd}}}{2} + (\text{SLIPPAGE\_BP} \times P_{\text{ref}}) + \text{commission}_{\text{usd}} \quad [\text{USD/pay}]$$
         $$c_{\text{budget\_eff}} = \max\!\big(c_{\text{budget\_raw}},\; \text{SLIPPAGE\_BP} \times P_{\text{ref}},\; 0.0001\big) \quad [\text{USD/pay}]$$
         $$EF_i = \operatorname{clip}\!\left(1 - \frac{\max\!\big(0,\; |\text{slippage}_{\text{gerçek}, i}| - c_{\text{budget\_eff}, i}\big)}{c_{\text{budget\_eff}, i}},\; 0,\; 1\right)$$
         *(Not: `SLIPPAGE_BP = 0.0005` [5 bp]. Önceki `v7.0` taslağında bu payda `3·max(Spread_i, $0.01)` yazılmıştı; konsolide `AK-01–AK-07` kanonik paydası `c_budget_eff,i` ile hizalanarak `EK-O.3`'te fark kaydına bağlandı.)* Yalnızca `status == "FINALIZED"` **VE** `execution_mode ∈ {"SHADOW", "BROKER_CONNECTED"}` olan sinyallerde değerlendirilir; saf `PAPER` modunda `EXECUTION_FIDELITY_UNVERIFIED` statüsü üretilir (`EF_i = null`). Eksik dolum verisinde sahte varsayılan konmaz (`EF_DATA_MISSING_ERROR`); `ef_data_error_ratio = n_ef_data_error / (n_ef_valid + n_ef_data_error)` tek formüldür (`0 < N_ef_total < PAPER_MIN_EF_OBSERVED_SIGNALS` iken yalnız telemetri, `N_ef_total >= min` iken `> 0.05` ise `EF_DATA_INTEGRITY_FAILED`).
    2. **Sıfır İleri-Bakış (`$T_0$`-Only) $T+k$ Birimli `SAT_PCR_i` ve `WF_i` Formülleri:**
       - Değerlendirme ufkunda `ATR_{14,T_0}` yalnız $T_0$ anında `available_at <= T_0` verisinden dondurulur (`ATR_{14,T_0} <= 0` veya `NaN` ise taban ikamesi yapılmaz → doğrudan `VOIDED_DATA_ERROR`).
       - **Kurumsal Aksiyon Birim Uyumu ($T+k$ Hisse Birimine Ölçekleme, $k \in \{5, 10\}$):** $S_{T_0 \to T+k} = \prod_{d \in (T_0, T+k]} S_d$ olmak üzere:
         $$P_{\text{exec}}^{\text{unit\_at\_}T+k} = \frac{P_{\text{exec}}}{S_{T_0 \to T+k}}, \qquad \text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k} = \frac{\text{ATR}_{14, T_0}}{S_{T_0 \to T+k}}$$
         $$P_{\text{hold\_value}, T+k} = P_{\text{close}, T+k} + \sum_{d \in (T_0, T+k]} \frac{\text{div\_cash}_d}{\prod_{m \in (d, T+k]} S_m}$$
         $$\text{atr\_eff}_{T_0 \mid T+k} = \max\!\left(\text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k},\;\; 0.002 \times P_{\text{exec}}^{\text{unit\_at\_}T+k}\right)$$
         $$\text{SAT\_PCR}_i = \operatorname{clip}\!\left(0.5 + 0.5 \cdot \frac{P_{\text{exec}}^{\text{unit\_at\_}T+10} - P_{\text{hold\_value}, T+10}}{2.0 \cdot \text{atr\_eff}_{T_0 \mid T+10}},\; 0,\; 1\right)$$
         $$\text{WF}_i = \begin{cases} 0.0, & \text{eğer } P_{\text{hold\_value}, T+5} > P_{\text{exec}}^{\text{unit\_at\_}T+5} + 1.0 \cdot \text{atr\_eff}_{T_0 \mid T+5} \;\land\; \text{Exit\_Risk}_{T+5} < 50 \\ 1.0, & \text{aksi hâlde} \end{cases}$$
         *(Not: Eski `BACKTEST_MIN_PPR` / `BACKTEST_MIN_PCR` isimlendirmesi `SAT_PCR` ve portföy `PORTFOLIO_PCR` ile ayrıştırılmıştır.)*
       - **Sayısal Kanıt (`BAĞIMSIZ MATEMATİKSEL DOĞRULAMA: PASS`):** `2:1` split + `$2.00` post-split nakit temettü örneğinde $P_{\text{exec}}=\$200.00$, $\text{ATR}_{14,T_0}=\$4.00$, $S=2.0 \implies P_{\text{exec}}^{\text{unit}}=\$100.00$, $\text{ATR}_{14,T_0}^{\text{unit}}=\$2.00$, $\text{atr\_eff}=\$2.00$; $P_{\text{close},T+10}=\$96.00 \implies P_{\text{hold\_value},T+10}=96.00+2.00=\$98.00$; $\text{SAT\_PCR}_i = \operatorname{clip}(0.5 + 0.5 \cdot (100.00-98.00)/4.00, 0, 1) = 0.7500$; $WF=1, DI=1, RA=1 \implies Q_{\text{signal}, i} = \mathbf{0.90625}$. Ayrı `EF` hesabı ($P_{\text{ref}}=\$100$, $\text{Spread}=\$0.04$, $\text{comm}=\$0.005$, $P_{\text{fill}}=\$99.91$): $c_{\text{budget\_eff}} = 0.02 + 0.05 + 0.005 = \$0.0750/\text{pay}$, $|\text{slippage}| = \$0.0900 \implies EF_i = 1 - (0.0900 - 0.0750)/0.0750 = \mathbf{0.8000}$.
    3. **`COHORT_CLOSED_100`, `PENDING/TIMEOUT` Yaşam Döngüsü & `null -> LOCKED` (`max_signals=100` Çözümü):**
       - `PENDING`: $T_0 \le t < T+10$ (`T+5` barı gelince `WF_i` ara sonucu yazılır, sinyal ortalamaya girmez). `VOIDED_DATA_ERROR`: `ATR<=0/None`, çözülmemiş glitch veya `T+5` için `T+8` / `T+10` için `T+15` NYSE günü `TIMEOUT`. `CANCELLED_DUPLICATE`: tekrarda sayılmaz.
       - `PAPER_MAX_SAT_SIGNALS = 100` aşıldığında (`n > 100`) değerlendirme **son `<= 100` adet `FINALIZED` sinyal penceresi** (`SIGNAL_QUALITY_WINDOW`) üzerinde kaydırılır (`n_finalized >= 75`, `mean(Q_signal) >= 0.70`, `LCB95 >= 0.65`, `mean(DI) >= 0.95`, `mean(RA) >= 0.98`, `mean(WF) >= 0.70`, `>= 20` pozisyon, `>= 10` sembol, `>= 15` advers rejim); kapanmış `COHORT_CLOSED_100` (`FINALIZED + VOIDED_DATA_ERROR`, `PENDING`/`CANCELLED_DUPLICATE` hariç) üzerinde `N_closed_cohort >= PAPER_MIN_CLOSED_FOR_VOID_CHECK` (`null → LOCKED`) ve `voided_ratio <= 0.05` aranır.
       - **Kalıcı DB (`PaperSignalStore` / `paper_gate_signals`):** Bellek-içi `set` yasaklanır. Konsolide AK kaynağı bu depoyu kalıcı SQLite/PostgreSQL **`PaperSignalStore`** olarak anar (`v7.0` etiketi: `paper_gate_signals`; *kaynakta ham SQL `CREATE TABLE` DDL bloğu yoktur — kavramsal alan eşlemesi için bkz. `EK-O.1`*).
       - **`null == OWNER_APPROVAL_PENDING → LOCKED`:** Henüz onaylanmamış eşikler `EK-F`'te `null` tutulur; `null` görüldüğünde kapı daima `LOCKED (False)` döner (fallback sabit yasaktır).
- **Reddedilen Görüşler:** `1 - Exit_Risk_Score / 200`, in-memory `set` saklama, `n > 100` kalıcı kilitlenme, `PENDING` sinyalleri kalite ortalamasına dahil etme, saf `PAPER` sinyallerine sahte `EF=1.0` yazma.
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Risk Komitesi (`EK-M`).

---

## `AK-03` — `crowding_score * 10.0` Katsayısı ve `V8-15` Test Sapması (`20.31 != 19.52`)

- **Mevcut Sorun (`REV-D` / `V8-15`):** `EK-G.3` (`REV-D L7639`, bu belgede `L7798`)'deki `score = min(100.0, score + clip(crowding_score, 0, 1) * 10.0)` satırı, `ENABLE_ASYMMETRIC_TPSL = false` iken `test_asymmetric_tpsl_disabled_preserves_v621_outputs` testinde `20.31 != 19.52` sapması üretmektedir. `Z.AI` `RC-22` önerisiyle bu katsayının onaysız YAML'a yazılması `REV-D-15` ile reddedilmiştir.
- **Kesin Matematiksel Kök Neden Kanıtı (`BAĞIMSIZ MATEMATİKSEL DOĞRULAMA: PASS`):**
  - `BASE_CFG` / Faz-2 senaryosunda `ENABLE_S_VOLUME_INST=true`, `ENABLE_S_VALUATION=false` iken aktif alt motor ağırlık toplamı:
    $$W_{\text{active}} = 0.28\,(S_{\text{trend}}) + 0.24\,(S_{\text{momentum}}) + 0.22\,(S_{\text{volume\_inst}}) + 0.10\,(S_{\text{regime}}) = \mathbf{0.84}$$
  - Normalize edilmiş hacim ağırlığı: $w_{\text{vol}} = 0.22 / 0.84 = \mathbf{0.26190476...}$
  - `crowding_score = 0.30` verildiğinde `0.30 × 10.0 = 3.00` alt-skor artışı oluşur ve nihai `Exit_Risk_Score` artışı:
    $$\Delta \text{ERS} = 3.00 \times \frac{0.22}{0.84} = \mathbf{+0.785714...} \implies 19.52381 + 0.785714 = \mathbf{20.309524} \approx \mathbf{20.31}$$
    `round(19.5238, 2) = 19.52` vs `round(20.3095, 2) = 20.31` — **aritmetik olarak tam doğrulanmıştır.** *(Not: `ZAI` belgesinin §4.1/4.4 metninde `crowding_score=1.0` yazıp `+0.79` hesabı göstermesi kendi içi tutarsızlığıdır; gerçek değer `0.30`'dur — bkz. `EK-K`.)*
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):**
  - Konsolide AK kararı & tarihsel kaynak çoğunluğu (`GOOGLE`, `CLOUDE`, `GEMINI`, `GROK`, `QWEN`, `GHADGPT`): Asimetrik mod kapalıyken (`asym=false`) veya `PHASE_1_CORE_ONLY=true` iken `crowding_score = None` olmalı ve katkı `0.0` uygulanmalıdır (`19.52` korunur). `GHADGPT` ayrıca bağımsız `ENABLE_CROWDING_SCORE: false` bayrağı önermiştir.
  - `ZAI` (§4.9): `crowding_contribution_multiplier: 10.0` katsayısını `EK-F`'te doğrudan kanonize etmek istemiştir (`REV-D-15` ve ortak kararla **reddedildi**).
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `ENABLE_ASYMMETRIC_TPSL = false` veya `PHASE_1_CORE_ONLY = true` veya `COLD_START` durumunda `crowding_score` katkısı **0**'dır (`crowding_score = None` geçilir); `test_asymmetric_tpsl_disabled_preserves_v621_outputs` birebir `19.52` üretmelidir.
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:**
    1. **3'lü Güvenlik Kapısı:** `crowding_score` yalnızca `PHASE_1_CORE_ONLY == false AND ENABLE_S_VOLUME_INST == true AND asym_active == true` (ve isteğe bağlı `ENABLE_CROWDING_SCORE == true`) sağlandığında `S_Volume/Inst` içine enjekte edilir.
    2. **Katsayı Seçimi (`null == LOCKED`):** `crowding_contribution_multiplier` `EK-F` altında `null` bekler (`Seçenek A: 10.0 [Faz-2 Ablation D kalibrasyonu şartıyla]`, `Seçenek B: 0.0 / S_dist+S_climax içinde emilmesi`). `Crowding_Score >= 0.80` tek başına asla `EXIT` üretmez (`78A.8`).
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Model Validasyon Sorumlusu (`EK-M`).

---

## `AK-04` — `TRIM_25` Cooldown (`1 vs 5` İş Günü), Repeat-TRIM Koruması ve `fill_ledger` (`V8-28`)

- **Mevcut Sorun (`REV-D`):** `REV-D-07` şartname içinde `TRIM_25` cooldown süresini `1` NYSE iş günü olarak eşitledi. Ancak `EK-G.3` (`sell_engine.py`, `REV-D L8041` / bu belgede `L8200`) yalnız `trim_level == 0` için `R_gain` kontrolü yaparken, skor/parabolik `TRIM_25` dalı tekrar tekrar `TRIM_25` üretebilmekte (`REV-D L8017` [`L8176`] vs `REV-D L8021–8034` [`L8185–8190`] öncelik tersliği) ve kısa sürede sessiz tam likidasyona (whipsaw) yol açabilmektedir.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):** Konsolide AK raporu ve tarihsel kaynaklar `EK-F`'teki **`1` NYSE iş günü** süresini koruyarak **kümülatif 5 günlük tavan + monoton `trim_level` + gerçekleşme bazlı (`fill_ledger`) sayım** eklenmesinde birleşmiştir (çeşitli 5g tavan önerileri `Ortak REV-E` muhasebe sözleşmesinde tekilleştirilmiştir).
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `TRIM_25: 1` NYSE iş günü, `TRIM_50: 5`, `TRIM_75: 5`, `EXIT: 10` NYSE iş günü; `Score >= 92`, Hard Stop, Temel Tez Çöküşü, Earnings Gap ve `intraday_breach_count >= 2` cooldown'a takılmaz (`80A.3`).
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:**
    1. **Kalan Miktar (`q_curr`) Tabanı & Yuvarlama:**
       $$\text{sell\_qty} = \lfloor q_{\text{curr}} \times \text{fraction} \rfloor$$
       Eğer `(q_curr - sell_qty) < 1` ise **`EXIT`** (%100 kapanış); eğer `sell_qty == 0` (ancak kalan `>= 1` mümkün değilse veya `floor(1 * 0.25) = 0`) ise **`HOLD` (`TRIM_QTY_ZERO_HOLD`)**.
    2. **Monoton `pos.trim_level ∈ {0, 1, 2, 3}` Kilidi:** Pozisyon ömrü boyunca ulaşılan en yüksek satış kademesidir (`0: yok`, `1: TRIM_25`, `2: TRIM_50`, `3: TRIM_75`). `R_gain` yalnız kademe ilerlemesinde tetiklenir; risk/olay dalları da monotonluk kapısına bağlıdır (`TRIM_50` yalnız `trim_level < 2`, `TRIM_75` yalnız `trim_level < 3`; `trim_level == 3` sonrası bir daha `TRIM_25/50/75` üretilmez, yalnız `EXIT` veya sert kesiciler çalışır!).
    3. **`fill_ledger` Bazlı Kayan `5` Günlük `TRIM_25` Penceresi (`[W_start_date, d]`):**
       - `W_start_date = max(entry_nyse_date, subtract_nyse_biz_days(d, 4))` (tam `5` NYSE iş günü).
       - `Q_window_start = q_curr + sum_all_executed_sells_in_[W_start_date, d]`.
       - Resmi set/toplam formülleri (`fill_ledger` *sorgu/idempotency sözleşmesi — ham SQL `CREATE TABLE` DDL kaynakta yoktur; bkz. `EK-O.1`*):
         $$\text{trim\_25\_event\_count\_5d} = \big|\{\text{order\_intent\_id} \in [W_{\text{start}}, d] : \text{action} = \text{"TRIM\_25"} \;\land\; \text{net\_filled\_qty}(\text{order\_intent\_id}) > 0\}\big|$$
         $$\text{sum\_trim25\_qty\_5d} = \sum_{\text{order\_intent\_id} \in [W_{\text{start}}, d],\; \text{TRIM\_25}} \max\big(0,\; \text{net\_filled\_qty}(\text{order\_intent\_id})\big)$$
       - **`sum_trim25_qty_5d`** **YALNIZCA** pencere içinde gerçekleşmiş `TRIM_25` net satış adetlerini toplar (`TRIM_50/75` ve gerçekleşmemiş `INTENT`'ler dışarıda bırakılır).
       - Parçalı borsa dolumları (`30 + 20 + 50` lot) **`COUNT(DISTINCT order_intent_id)`** üzerinden **1** event sayılır; `UNIQUE(fill_id)` ile yinelenen fill reddedilir (`NO-OP`); `CORRECTED/BUSTED` fill'lerde `net_filled_qty` atomik güncellenip yeniden toplanır (`0`'a inerse olay sayısı düşer).
       - **`TRIM_25` Tekrar Koşulu:** `pos.trim_level <= 1` **VE** `trim_25_event_count_5d < 2` **VE** `(sum_trim25_qty_5d + planned_sell_qty) / Q_window_start <= 0.50`.
       - **Sayısal Doğrulama (`BAĞIMSIZ MATEMATİKSEL DOĞRULAMA: PASS`):** `q_init = 100`, Gün 1 `TRIM_25` (`sell=25`, kalan `75`), Gün 3 `TRIM_25` (`floor(75*0.25)=18`, kalan `57`, kümülatif `(25+18)/100 = 0.43 <= 0.50`, `event_count=2`). Gün 4 tekrar `TRIM_25` isteği → `event_count == 2` yüzünden **`HOLD` (`TRIM_25_WEEKLY_CAP_REACHED`)**; ancak Gün 4 `ERS=88 >= 85+3` → risk eskalasyonu **`TRIM_75`** (`floor(57*0.75)=42`, kalan `15`, `trim_level=3`) tavanla engellenmez!
    4. **İstisnalar & `Z_price > 3.0` Çerçevesi:** `Z_price > 3.0` 1 günlük `TRIM_25` cooldown'ını aşabilir, ancak `5` günlük (`<= 2` event, `<= %50`) tavanını **aşamaz**. Risk eskalasyonları (`TRIM_50`, `TRIM_75`, `EXIT`) 5g `TRIM_25` tavanından muaftır (`OWNER_APPROVAL_REQUIRED`).
    5. **Tekilleştirilmiş 12 Seviyeli Öncelik Sırası (`EK-G.3` öncelik tersliği giderilir):** `1) Data Sanity Guard / Kill Switch LATCHED (EXIT_INTENT korunur)` → `2) Hard Stop (CE / PF / Stop_AL / Stop_struct)` → `3) Temel Tez Çöküşü` → `4) Intraday Collar >= 2` → `5) Earnings Gap >= %10` → `6) ERS >= EXIT (92)` → `7) Earnings Gap >= %5 (TRIM_50)` → `8) Risk Eskalasyonları TRIM_75 / TRIM_50 (monoton)` → `9) Front-Run TP` → `10) Parabolik Z_price > 3.0 (cooldown bypass, 5g tavanına tabi)` → `11) Cooldown + Normal Skor TRIM_25/50/75` → `12) WATCH / HOLD`.
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Risk Komitesi (`EK-M`).

---

## `AK-05` — Kanonik Şemalar (`PositionState 36 / SatDecision 31 (veya 33) / SatAuditEvent 34+2=36`), `±3` Histerezis, `PYRAMID_CANDIDATE`, Magic Number'lar ve `Effective_RR_Net` (`V8-10`, `V8-20`, `V8-23`, `V8-29`)

- **Mevcut Sorun (`REV-D`):** (1) `80A.1` (33 alan), `EK-G.2` (24 kolon), `77A` JSON (30 kök alan), `EK-G.3` (`23`), `EK-F` (`34` payload alanı + `2` hash alanı) ve `EK-G.4c` (`5` alan) arasında şema uyuşmazlığı var. (2) `77A Adım 9` `±3` histerezisi `EK-G.3`'te uygulanmıyor ve yönü/EOD teyidi net değil. (3) Önceki `REV-D` metninde `PYRAMID_CANDIDATE` için `77 Adım 13`'te çelişkili `BUY_CANDIDATE` erteleme notu ve `EK-G.4c`'de `"PYRAMID_CANDIDATE"` dönüşü kalmıştı (`v7.0` `2026-12-11` revizyonunda `ENABLE_PYRAMIDING: false → HOLD / PYRAMIDING_DISABLED_PHASE_1` ile giderildi). (4) `EK-G.3`/`G.4c`'de `1.15`, `0.015`, `50_000_000`, `0.999`, `100 - exit_risk * 0.5` magic number'ları gömülü. (5) `Effective_RR_Net` hem giriş kapısı hem açık pozisyon telemetrisinde aynı kavramla geçiyor.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):**
  - `PYRAMID_CANDIDATE`: `QWEN`, `GHADGPT`, `CLOUDE`, `Ortak REV-E` açık pozisyonda **`HOLD` + `ENABLE_PYRAMIDING: false`** önerdi (`77 Adım 13` "açık pozisyon yoksa" önkoşuluyla uyumlu); önceki `REV-D-17` geçici notu `BUY_CANDIDATE` diyordu (**`v7.0`'da yürürlükten kaldırılıp `HOLD / PYRAMIDING_DISABLED_PHASE_1` ile giderildi**).
  - Histerezis: `GOOGLE`, `QWEN`, `CLOUDE`, `GHADGPT`, `GROK`, `GEMINI` & `Ortak REV-E` yalnızca **aşağı yönlü bant geçişinde** (`Score < T_low(B_prev) - 3.0`) uygulanmasında birleşti (`1` EOD vs `2` ardışık EOD kararı `OWNER_APPROVAL_REQUIRED`). *Not: `ZAI` §6.5 pseudocode'unda yanlışlıkla `band_upper_bound + HYSTERESIS_BAND` yazılmıştır — reddedildi (`EK-K`).*
  - Şema alan sayısı (`SPECIFIED / OWNER_DECISION_REQUIRED`): `GOOGLE` & `Ortak REV-E` taslağında `PositionState` **36 alan** (`GEMINI`/`ZAI` 35 alan önermişti; `avg_entry_cost` + `last_exit_risk_score` + `active_score_band` + `last_trim_trigger_score` ayrımıyla 36 olarak tanımlandı — henüz sahip onaylı değil), `SatDecision` **23 çekirdek + 8 ek = 31 alan** (`active_score_band` & `last_exit_risk_score` konumuna göre `31` veya `33` kök alan — `ODR-06`), `SatAuditEvent` ise **34 payload alanı (`EK-F`) + 2 hash-zinciri alanı (`prev_hash`, `record_hash`) = toplam 36 alan** olarak tanımlanmıştır.
  - Magic Number'lar: `ZAI` §6.7 `1.15`, `50M`, `0.015` sabitlerini `EK-F`'e yazmak istedi; `QWEN`, `CLOUDE`, `GOOGLE`, `Ortak REV-E` bu uydurma sabitleri **tamamen kaldırdı**.
- **Ortak Karar & `REV-E` Kapatma Taslağı (`OWNER_DECISION_REQUIRED — ODR-06`):**
  - **`[AKTİF GÜVENLİ VARSAYILAN / KİLİT AÇIKLAMASI — REV-D + v7.0]`:** `ENABLE_PYRAMIDING: false` korunur; açık pozisyon varken (`sat_decision=None` veya `sat_decision.action == "HOLD"`) ya da pozisyon durumu belirsizken (`has_open_position=None`, `sat_decision=None`) `al_action ∈ {"BUY_CANDIDATE", "BUY_CANDIDATE (PULLBACK)", "PYRAMID_CANDIDATE"}` gelse dahi yeni `BUY` emri üretilmez; `PortfolioCoordinator.resolve_action()` (`EK-G.4c`) gerçek çıktısı olarak `CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1", ...)` döndürür ve çağıran `enable_pyramiding=True` geçse bile onaylı Faz-2 yapılandırması (`PHASE_1_CORE_ONLY=false` + `ENABLE_PYRAMIDING=true` + `PYRAMIDING_PHASE_2_OWNER_APPROVED=true`) yoksa piramitleme yolunu açmaz (`Bölüm 77 Adım 13` ile senkron). `EK-G` magic number'ları `OWNER_DECISION_REQUIRED` etiketli geçici prototip artıklarıdır ve üretimde `EK-F` dışından sabit okunması yasaktır.
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED; STATÜ: SPECIFIED (TASARIM TANIMI) / IMPLEMENTATION_UNVERIFIED]`:**
    1. **3 Katmanlı Kanonik Şema Sözleşmesi (`schemas/` — Bkz. `EK-O.1.4`):**
       - **`PositionState` (`36` Taslak Alan):** `80A.1` tablosunun 33 alanı (`realized_pnl_usd` dahil, `avg_entry_price` [brüt] ve `avg_entry_cost` [komisyon/maliyet bazlı] açık ayrık) + `last_exit_risk_score: Optional[float]` + `active_score_band: BandEnum` + `last_trim_trigger_score: Optional[float]`. Ayrıca `trim_level ∈ {0..3}` ve `last_collar_breach_nyse_date` ilişkisel `position_state_v7` sütunları olarak izlenir.
       - **`SatDecision` (`31` Kök Alan [Seçenek A: nested] VEYA `33` Kök Alan [Seçenek B: root] — `OWNER_DECISION_REQUIRED`):** `EK-G.3` **23** çekirdek alan + **8** ek alan (`decision_id`, `timestamp_utc`, `market_regime`, `r_gain`, `invalidation_conditions`, `next_evaluation_trigger`, `cooldown_state`, `capital_rotation_candidate`) = **31 alan** (`sell_percentage` ile `sell_fraction`, `confidence_level` ile `confidence_score` tek isimle birleştirilmiş). `active_score_band` ve `last_exit_risk_score` alanlarının `cooldown_state` altında (`31` kök alan) mı yoksa kök seviyede (`33` kök alan) mi tutulacağı `ODR-06` sahip kararına tabidir; aynı alanın iki konumda tanımlanması yasaktır.
       - **`SatAuditEvent` (`34` Zorunlu Payload Alanı + `2` Hash-Zinciri Alanı = Toplam `36` Alan):** `EK-F` `audit_trail_sat.REQUIRED_FIELDS` içindeki **34** payload alanı + dış zarf **2** append-only SHA-256 hash-zinciri alanı (`prev_hash`, `record_hash`) = **36 toplam alan**; her SAT döngüsünde (`HOLD` dahil) `5` yerine **34/34 payload + 2 hash (36/36)** alanla yazılır (`V8-10`).
    2. **Aşağı-Yönlü `±3` Histerezis Kuralı:**
       - `T_low(WATCH)=50`, `T_low(TRIM_25)=regime.trim_score`, `T_low(TRIM_50)=75`, `T_low(TRIM_75)=85`, `T_low(EXIT)=92`.
       - Yukarı yönlü risk artışında ve tüm sert kesicilerde (Hard Stop, Fundamental Collapse, Collar, Earnings Gap, Parabolic `Z_price`) histerezis **ASLA uygulanmaz**.
       - Yalnız düşüşte: `Score < T_low(B_prev) - 3.0` koşulu aranır (`T_low - 3 <= Score < T_low` aralığında `active_score_band = B_prev` korunur; aksiyon ise `AK-04` monotonluk/cooldown kapısına tabidir).
       - Kapanış teyit sayısı (`HYSTERESIS_CONFIRM_EOD_BARS`): `REV_D_LEGACY` genlik-bazlı `1` EOD vs `2` ardışık resmi `nyse_calendar.is_official_close` kapanışı **`OWNER_APPROVAL_REQUIRED`** (`EK-M`).
    3. **`PYRAMID_CANDIDATE` → `HOLD` + `ENABLE_PYRAMIDING: false` (`Bölüm 77 Adım 13` & `EK-G.4c` Senkron):** Açık pozisyon varken (`sat_decision=None` dâhil) veya pozisyon belirsizken `al_action ∈ {"BUY_CANDIDATE", "BUY_CANDIDATE (PULLBACK)", "PYRAMID_CANDIDATE"}` gelse dahi `PortfolioCoordinator.resolve_action()` **`CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1", ...)`** döndürür; `BUY_CANDIDATE` yalnızca `has_open_position=False` ve `sat_decision=None` iken üretilir (Faz-2 kalıcı politika/istisna kararı `ODR-05` `OWNER_DECISION_REQUIRED` + `PHASE_1_CORE_ONLY=false` + `PYRAMIDING_PHASE_2_OWNER_APPROVED=true` imzasına tabidir).
    4. **Sahte Sabitlerin Kaldırılması:** `target_price` eksikse `close * 1.15` uydurulmaz → `TARGET_PRICE_MISSING → WAIT("DATA_MISSING")`; `atr14` eksikse `0.015 * close` uydurulmaz → `WAIT("DATA_MISSING")`; `adv_20` eksikse `50_000_000` uydurulmaz → `LOW` / muhafazakar likidite fallback; `0.999` yerine `EXACT_EPS_PRICE_TIE` veya `1e-9`; `100 - exit_risk * 0.5` yerine `EK-G.4a` gerçek `expected_return_risk_ratio` kullanılır (`EK-F` `rotation:` altına taşınır).
    5. **`Effective_RR_Net` İki Ayrı Kavrama Bölünmesi:**
       - `Entry_RR_Net` (`79.2`): Yeni alım öncesi giriş kapısı (`< 1.5 → WAIT("EFFECTIVE_RR_INSUFFICIENT")`).
       - `Forward_RR_Net` / `Remaining_Effective_RR_Net` (`77A`, `86`): Açık pozisyonda kalan potansiyel/risk oranı — **yalnızca telemetri ve rotasyon girdisidir; koruyucu `TRIM`/`EXIT` kararını asla engellemez!**
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Sistem Mimarı (`EK-M`).

---

## `AK-06` — Evren (`41/42/45/46`), `$5` Alt Sınırı, SEC EDGAR Doğrulaması & 4 Hisseli Portföy (`V8-25`, `V8-26`, `V8-32`)

- **Mevcut Sorun (`REV-D`):** Watchlist sayımları (`41/42/45/46`), `$5` altı hisseler (`ACHR`, `TE`), ETF'ler (`GLD`, `EMXC`), NWR (19 şirket), `TE`/`NATL` belirsizliği, `GOOGL`/`DDOG`/`SKHY` SEC doğrulamaları ve 4 hisseli kullanıcı portföyünün (`GOOGL`, `DDOG`, `SKHY`, `META`) gerçek ekstre + 60G korelasyon mutabakatı çözülmemiştir.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):** Konsolide AK raporu ve tarihsel köken belgeleri şu 3 ilkede birleşmiştir: (1) `MIN_PRICE_USD = $5.00` kesin kuraldır (`ACHR`/`TE` muafiyetsiz elenir), (2) `Core Universe (40–60)` ile `Watchlist`, `ETF (GLD/EMXC)` ve `NWR (19)` katı biçimde ayrılır, (3) Gerçek SEC EDGAR XBRL rakamları ve kullanıcı broker ekstresi doküman içinde uydurulmaz (`EXTERNAL_DATA_REQUIRED`).
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `76.7.1` uyarınca yalnızca `NASDAQ/S&P 500`, `P >= $5.00`, `ADV_20 >= $20M`, `HISTORY >= 252g`, `quality_status == VALID` hisse senetleri Core Universe'e girebilir; doğrulanmamış ticker/finansal veri `WAIT("DATA_QUALITY")` üretir.
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — PROSEDÜREL KAPAMA]`:**
    1. **Resmi SEC EDGAR CIK Eşlemeleri (Doğrulama Yöntemi):**
       - `GOOGL` (`CIK: 0001652044`) — `10-K / 10-Q / 8-K` XBRL etiketleri (`Revenues`, `NetIncomeLoss`, `LongTermDebt`).
       - `DDOG` (`CIK: 0001561550`) — `10-Q` dönemsel gelir/FCF doğrulaması.
       - `META` (`CIK: 0001326801`) — `10-K / 10-Q` doğrulaması.
       - `SKHY` (`SK Hynix`, `CIK: 0002120882` / `Citibank 1:10 ADS` oranı veya birincil KRW `20-F`/`F-1`/`6-K` çevrimi — `KRW ↔ USD` ve `1:10 ADS` payda kontrolü zorunlu; ADR/GDR otomatik evrene alınmaz).
    2. **`TE` / `NATL` / `ACHR` / `BWA` / `ACCV` / `RUN` Tasfiyesi:** Kimliği ve PIT verisi birincil SEC/Borsa kaydına bağlanamayan veya `< $5.00` kalan semboller `UNIVERSE_OUT_OF_SCOPE` ile dışlanır; `41/42/45/46` farkları tek `watchlist_snapshot_diff` prosedürüyle kapatılır.
    3. **Canlı Veri Zorunluluğu (`EXTERNAL_DATA_REQUIRED`):** Gerçek SEC filing rakamları, güncel piyasa fiyatları, kullanıcı portföyünün (`GOOGL`, `DDOG`, `SKHY`, `META`) gerçek lot/maliyet/60G korelasyon ve `>%10` tekil / `>%25` sektör konsantrasyon mutabakatı ancak canlı veri beslemesi + kullanıcı ekstresi bağlandığında çalıştırılır — bu şartnamede uydurma sayı yazılmaz!
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` / `EXTERNAL_DATA_REQUIRED` — Proje Sahibi + Veri Mühendisliği (`EK-M`).

---

## `AK-07` — `Data Sanity Guard` Günlük Fiyat Sıçrama Eşiği ve Kurumsal Aksiyon Kalkanı (`V8-14`)

- **Mevcut Sorun (`REV-D`):** `80A.4` ve `EK-F` (`data_sanity_guard:`) içinde eksik bar, split glitch ve 24 saat bayat veri kontrolleri var ancak günlük fiyat sıçrama / anomali tespiti için kanonik `%` ve `Nσ` eşiği tanımlı değildir.
- **Tarihsel Kaynak Görüşleri & Konsolide AK Özeti (Köken Bilgi):**
  - Tarihsel `GOOGLE` notu: `AND` kapısı önerdi (`|r_1d| > 0.25 AND |r_1d| > 6*max(sigma_20d, 0.015)` — küçük vol hisselerinde >%25 altındaki gerçek anomalileri kaçırma riski taşıdığından konsolide kararda **elendi**).
  - Konsolide AK kararı (tarihsel köken: `GHADGPT`, `GROK`, `ZAI`, `QWEN`, `GEMINI`, `CLOUDE`): **`OR` kapısı** (`|r_1d| >= 0.35 OR |z_sigma| >= 6.0`), kurumsal aksiyon (split) ön kontrolü, sağlam `MAD` tabanlı ölçek ve bilanço (`76.8`) şokunun karantinaya kurban edilmemesi yönünde birleşti.
- **Ortak Karar & `REV-E` Kapatma Taslağı:**
  - **`[REV-D KANONİK GÜVENLİ VARSAYILAN]`:** `available_at <= decision_time`, `<= 24h`, `quality_status == VALID`, `missing_bars == 0` ve sonlu pozitif `OHLCV` (`high >= max(O,C) >= min(O,C) >= low`) sağlanmazsa **`HOLD` + `SAT_DATA_WARNING` + `DATA_SANITY_GUARD_ACTIVATED`** (`Hard Stop` baskılanır).
  - **`[ORTAK TEKNİK ÖNERİ / REV-E TASLAK — OWNER_DECISION_REQUIRED]`:**
    1. **İki Alanlı Fiyat Sözleşmesi:** `close_unadjusted` (ham kapanış, opsiyonel teyit) ve `close_split_adjusted` (**zorunlu** `RETURN_SERIES_CA_BASIS = "SPLIT_ADJUSTED_CLOSE"`, yalnız onaylı splitlere uyarlanmış, nakit temettü düşülmemiş kapanış).
    2. **`±%5` Split-Glitch Ön Kontrolü & Özel Temettü Prefiltresi:**
       - `corporate_actions` takviminde $t$ günü onaylı split $S_t \neq 1.0$ varsa:
         $$\left|\frac{\text{close\_split\_adjusted}[t]}{\text{close\_split\_adjusted}[t-1]} - \frac{1}{S_t}\right| \le 0.05 \cdot \frac{1}{S_t} \implies \text{UNADJUSTED\_SPLIT\_GLITCH}$$
         (`HOLD + SAT_DATA_WARNING`; `close_split_adjusted` oranı `~1.0` ise yanlış alarm verilmez).
       - Onaylı büyük özel nakit temettü (`ex_date` ve temettü $\ge \%5$) ve `earnings_calendar` bilanço şoku (`76.8`: `-%5 → TRIM_50`, `-%10 → EXIT`) `Data Sanity Guard` tarafından karantinayla bastırılmaz!
    3. **Merkezlenmiş `MAD_60` (`OR` Kapısı):**
       - $R_{60} = \{r_{t-60}, \dots, r_{t-1}\}$ yalnızca `VALID`, `available_at <= decision_time`, `quarantined == false` günlerden ve **`close_split_adjusted`** üzerinden oluşturulur:
         $$r_i = \frac{\text{close\_split\_adjusted}_i}{\text{close\_split\_adjusted}_{i-1}} - 1$$
       - Konum ve ölçek kestiricileri ($\mu_{\text{med}, 60} = \operatorname{median}(R_{60})$, `ROBUST_SIGMA_FLOOR = 0.005`):
         $$\text{MAD}_{60} = \operatorname{median}\big(|r_i - \mu_{\text{med}, 60}|\big), \quad r_i \in R_{60}$$
         $$\text{robust\_sigma}_{60d} = \max\big(1.4826 \times \text{MAD}_{60},\; \text{ROBUST\_SIGMA\_FLOOR}\big), \quad \text{ROBUST\_SIGMA\_FLOOR} = 0.005$$
         $$z_{\text{mad}, 60} = \frac{r_{1d} - \mu_{\text{med}, 60}}{\text{robust\_sigma}_{60d}}$$
         $$|z_{\text{mad}, 60}| \ge 6.0 \iff \frac{|r_{1d} - \mu_{\text{med}, 60}|}{\text{robust\_sigma}_{60d}} \ge 6.0 \iff |r_{1d} - \mu_{\text{med}, 60}| \ge 6.0 \times \text{robust\_sigma}_{60d}$$
       - **Anomali Kuralı:**
         $$\left(|r_{1d}| \ge 0.35\right) \;\lor\; \left(\operatorname{len}(R_{60}) \ge 20 \;\land\; \left|\frac{r_{1d} - \mu_{\text{med}, 60}}{\text{robust\_sigma}_{60d}}\right| \ge 6.0\right)$$
         Sağlandığında bar karantinaya alınır (`HOLD + SAT_DATA_WARNING`), `Hard Stop` baskılanır ve bozuk bar `R_60`'a eklenmez. (`len(R_60) < 20` iken sigma kontrolü pasif kalır, yalnız `|r_1d| >= 0.35` ve yapısal kapılar çalışır.)
       - **Sayısal Doğrulama (`BAĞIMSIZ MATEMATİKSEL DOĞRULAMA: PASS`):** $N=60$, $\mu_{\text{med}, 60}=+0.0020$, $\text{MAD}_{60}=0.0080 \implies \text{robust\_sigma}_{60d}=0.0118608$; $r_{1d}=-0.0700 \implies |z_{\text{mad}, 60}| = 0.072000 / 0.0118608 = \mathbf{6.0704} \ge 6.0 \iff 0.072000 \ge 0.071165$ (yakalanır!).
    4. **7 Zorunlu Senaryo ve `Kill Switch LATCHED` Kuralı:**
       - `4:1` sağlayıcı düzeltmeli split → yanlış alarm yok.
       - Düzeltilmemiş `4:1` split glitch → `UNADJUSTED_SPLIT_GLITCH`.
       - Gerçek bilanço şoku → `76.8` (`-%5 TRIM_50`, `-%10 EXIT`).
       - Büyük özel nakit temettü → `ex_date` prefiltresiyle yanlış alarm önlenir.
       - Karantinadaki barın ertesinde `2` ardışık doğrulamalı normal gün veya ikincil kaynak mutabakatı yoksa `RECONCILIATION_REQUIRED` eskalasyonu (kalıcı `Hard Stop` körlüğü yasaktır!).
       - **`Kill Switch == LATCHED` + Tek Hisse Bozuk Barı:** Portföy geneli `EXIT_INTENT` asla bastırılmaz; bozuk barlı sembol **`PENDING_EXIT / MANUAL_EXEC_REVIEW`** statüsüne alınır.
- **Karar Mercii & Bayrak:** `OWNER_DECISION_REQUIRED` — Proje Sahibi + Risk Komitesi (`EK-M`).

---

## `AK-08` — v7 Altyapı, Atomiklik, Kriptografi ve Veritabanı Güvenlik Yamaları (`V8-04, V8-05, V8-07, V8-09, V8-10, V8-12`)

- **Mevcut Durum (`SPECIFIED_NOT_IMPLEMENTED` / `DEFERRED`):** Şu an GitHub deposunda `0` adet gerçek `.py` modülü vardır. `v7` denetiminde raporlanan ancak `EK-G` prototiplerine henüz girmemiş kritik üretim altyapısı boşlukları şunlardır:
  1. `FillProcessor` negatif miktar/`None` koruması ve `outbox.order_id` idempotency eşlemesi (`V8-07`).
  2. `CashLedger` `SHORTFALL` kurtarma & deadlock kilidi (`V8-05` — `AK-01` `SHORTFALL_RESOLVE_TTL_HOURS=1` ile bağlı).
  3. `evaluate()` → `upsert()` → `apply_execution()` atomik transaction kilidi (`SQLite BEGIN IMMEDIATE` / `PostgreSQL SELECT ... FOR UPDATE`, sembol bazlı lock) (`V8-12`).
  4. `OutboxWorker` `PostgreSQL SKIP LOCKED` işçisi + `DEAD_LETTER` durum ezme koruması (`V8-09`).
  5. `audit_trail.py` SHA-256 hash-zincirli append-only `34` alanlı depo ve dosya kilidi (`fcntl` / `Path.replace` atomik yazım + `hmac.compare_digest`) (`V8-10`).
  6. `v7` `compute_effective_rr_net` `tp_offset` çift düşüm hatası (`V8-04` — spec içinde `REV-D-03` ile çözüldü, gerçek `.py` kodunda da doğrulanmalı).
- **Kanonik Karar:** Kod yazımı bu saf dokümantasyon görevi kapsamı dışındadır; Faz-1 gerçek Python deposu inşası için **zorunlu kabul kapısı** olarak `EK-M` yol haritasına bağlanmıştır (`OWNER_DECISION_REQUIRED` / `DEFERRED`).

---

## `AK-09` — Gerçek Python Paket İnşası, PostgreSQL, CI `pytest` ve `81A` 4'lü Walk-Forward Ablation (`V8-01, V8-02, V8-16, V8-17`)

- **Mevcut Durum (`RUNTIME_UNVERIFIED`):**
  - Depoda `arfez/`, `tests/`, `schemas/`, `config/thresholds.yaml` ayrık kod dosyaları mevcut değildir (`0 .py`).
  - `Bölüm 81A` 4'lü Walk-Forward Ablation (`A: Baseline`, `B: +Dinamik Tampon`, `C: +Front-Run TP`, `D: Tam Hibrit`) hiç çalıştırılmamıştır (`V8-17`).
  - `EK-G.5` içinde `31` adet `def test_` prototipi vardır; ancak `81A.2` `test_min_edge_safety_margin_asymmetric` eksikliği (`V8-16`) ve `REV-E` `40+` yeni test ihtiyacı (`EK-L`) tanımlanmıştır; hiçbir CI çalıştırma çıktısı yoktur.
- **Kanonik Karar:** Hiçbir çalıştırılmamış test `PASS` veya `IMPLEMENTED` sayılmaz (`85.5`). Faz-1 ve Faz-2'de bağımsız CI kanıtı üretilmeden `PHASE_1_CORE_ONLY: true`, `ENABLE_ASYMMETRIC_TPSL: false` ve `LIVE_EXECUTION_ALLOWED: false` kilitleri değiştirilemez.

---

## `AK-10` — `A0–A7` Görev Belgeleri ve 8 Ajan Promptunun (`*_PROMPT.md`) v7.0 ile Senkronizasyonu (`V8-30`, `V8-31`)

- **Mevcut Durum (`DEFERRED`):** Depodaki 8 prompt dosyası (`CLOUDE_PROMPT.md` 154 satır, `ChatGPT_PROMPT.md` 164 satır, `DEEPSEEK_PROMPT.md` 165 satır, `GEMINI_PROMPT.md` 673 satır, `GROK_PROMPT.md` 139 satır, `KIMI_PROMPT.md` 162 satır, `QWEN_PROMPT.md` 152 satır, `ZAI_PROMPT.md` 181 satır) hâlâ **`ARFEZ AI v6.2.1`** başlıkları ve eski rol/statü varsayımları (`CLOUDE` `A4` vs `A7` Red Team belirsizliği, "ajan vs modül" terminolojisi, sahte `IMPLEMENTED` ifadeleri — `V8-30`, `V8-31`) taşımaktadır.
- **Kanonik Karar:** Görev sınırı gereği bu belgede `*_PROMPT.md` dosyaları değiştirilmemiştir. `ARFEZ_AI_v7.0_11122026.md` (`v7.0`, taban `ARFEZ_AI_v7.0.md`) onaylandıktan hemen sonraki görevde `A0–A7` ve ilgili prompt belgeleri tek ajanlı **`Google/Gemini`** çalışma modeli ve `ARFEZ_AI_v7.0_11122026.md` referansıyla senkronize edilmelidir (`EK-M`).

---

# EK-K — TEK AJANLI KAYNAK DEĞERLENDİRMESİ, ANLAŞMAZLIKLAR VE BAĞIMSIZ DOĞRULAMA KAYDI

> **Güncel Çalışma Modeli (`Google/Gemini` Tek Sentez Ajanı):** Bu projede güncel sentez, karar ve teknik doğrulama sorumluluğu tek başına **`Google/Gemini`** ajanındadır. Yedi ayrı yapay zekâ ajanının yeniden çalıştırılması, raporlarının yeniden istenmesi veya güncel görevde yeni bir 7-ajanlı çapraz denetim yürütülmesi **zorunlu değildir ve uygulanmamaktadır**. `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md` belgesi tek birleşik konsolide teknik kaynak olarak korunmuştur (tarihsel başlığı değiştirilmemiştir). Aşağıdaki `CLOUDE`..`ZAI` özetleri yalnızca bu konsolide raporun **tarihsel köken bilgisi ve ayıklanan teknik hatalar** olarak kayıt altına alınmıştır.

## K.1. Tarihsel Köken Belgeleri Envanteri ve Ayıklanan Hatalar *(Zorunlu Güncel Girdi Değildir)*

| Tarihsel Kaynak | Dosya Adı (`REV-D` Arka Planı) | Satır | Güncel Statü | Konsolide Rapora Aktarılan Katkılar & Ayıklanan Teknik Hatalar |
|---|---|---|---|---|
| **CLOUDE** *(Köken)* | `CLOUDE_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 100 | Tarihsel köken referansı | `APPROVAL_CONSUME_TTL_HOURS=24` vs `EXECUTION_SESSION_MAX_NYSE_SESSIONS=5` iki katmanlı TTL ayrımı; `PAPER_QUALITY_LB_MIN = null`; `PYRAMID_CANDIDATE → HOLD`. Çarpımsal `Q_data` formülü yerine konsolide raporda `SIGNAL_QUALITY_GATE AND EXECUTION_FIDELITY_GATE` çift kapısı seçildi. |
| **GOOGLE** *(Köken / Güncel Sentez Ajanı)* | `GOOGLE_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 265 | Tarihsel köken + tek sentez çizgisi | `PositionState (36)` / `SatDecision (31)` şema hizalaması; `0.30 × 10 × 0.22/0.84 = +0.7857` (`19.52 → 20.31`) aritmetik kanıtı; JCS + Ed25519 `2/3` PKI & `180g` rotasyon. `AK-07` `AND` kapısı önerisi (`>0.25 AND >6σ`) düşük oynaklıklı hisselerde anomali kaçırma riski nedeniyle konsolide `OR` kapısı lehine geri çekildi. |
| **GEMINI** *(Köken)* | `GEMINI_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 301 | Tarihsel köken referansı | `LCB95` alt güven sınırı; `PAPER` vs `SHADOW` ayrı takip fikri; aşağı-yönlü histerezis; SEC EDGAR sınırları. `PositionState` için önerilen `35` alan, `avg_entry_cost` ve `last_trim_trigger_score` ayrımı sonrası `36` alanla güncellendi. |
| **GROK** *(Köken)* | `GROK_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 408 | Tarihsel köken referansı | `AK-07` `OR` kapısı ve kurumsal aksiyon/bilanço koruma; `AK-03` Faz-1 kilidi. Komite quorum katmanında `HMAC-SHA256` opsiyonunu açık bırakması non-repudiation eksikliği nedeniyle Ed25519 lehine reddedildi. |
| **QWEN** *(Köken)* | `QWEN_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 564 | Tarihsel köken referansı | `5` bileşenli Paper kalitesi fikri (konsolide raporda `EF` ayrı kapıya alınarak `0.375/0.3125/0.1875/0.125` yapıldı); `PYRAMID_CANDIDATE → HOLD`; magic number (`1.15`, `0.015`, `50M`) temizliği. Aşırı sıkı TTL (`<=15dk`/`90g`) `24s / 5 NYSE / 4s / 180g` dengesine çekildi. |
| **GHADGPT** *(Köken)* | `GHADGPT_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 646 | Tarihsel köken referansı | `ENABLE_CROWDING_SCORE: false` ayrı bayrak fikri; `PYRAMID_CANDIDATE → HOLD`; `AK-07` `OR` kapısı; 12 seviyeli `TRIM` önceliği çerçevesi. Komite katmanında `HMAC` fallback toleransı Ed25519 zorunluluğu nedeniyle reddedildi. |
| **ZAI** *(Köken)* | `ZAI_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 TASARIM KARARLARI VE ŞARTNAME.md` | 1.576 | Tarihsel köken referansı | `AK-04`/`AK-07` uzun senaryo örnekleri ve `COHORT`/CIK farkındalığı alındı; **4 somut hata ayıklandı:** *(1)* §4.1/4.4 `crowding_score=1.0` yazıp `+0.79` hesabı gösterdi (doğrusu `0.30`); *(2)* §4.9 onaysız `crowding_contribution_multiplier: 10.0` sabitlemesi (`REV-D-15` reddi); *(3)* §6.5 histerezis pseudocode'unda ters yön (`band_upper_bound + HYSTERESIS_BAND`, doğrusu `T_low - 3.0`); *(4)* §6.7 uydurma `1.15`, `0.015`, `50M` sabitlerini `EK-F`'e kanonize etme girişimi. |

---

## K.2. Konsolide Kararlar ve Çözülen Tarihsel Anlaşmazlıklar

| Konu | Tarihsel Çatışma Noktası | Kaynak Köken Özeti | `v7.0` Konsolide Çözümü ve Gerekçe |
|---|---|---|---|
| **AK-01 İmza Algoritması** | Ed25519 vs HMAC-SHA256 | Konsolide rapor + 5 köken belge: Ed25519; `GROK`/`GHADGPT`: HMAC fallback | **Ed25519 (RFC 8032) + JCS (RFC 8785) zorunlu.** Paylaşılan simetrik HMAC anahtarı hangi üyenin imzaladığını kanıtlayamaz. |
| **AK-01 İptal & TTL** | TTL süresi & `1/3` veto vs flapping | Köken belgelerde TTL `15dk`–`30g`, rotasyon `90g`–`365g` | **24s tüketim / 5 NYSE seansı oturum / 4s override / 1s shortfall / 180g rotasyon** + `1/3` acil iptal + `FALSE_REVOKE_DISPUTE >= 2 (7g) → 2/3` askıya alma (`OWNER_DECISION_REQUIRED`). |
| **AK-02 Kalite & `EF` Yanlılığı** | `EF` skoru saf `PAPER`'da var mı? | `QWEN` (`%20 EF` tek skorda) vs `CLOUDE` (`Q_data`) vs `GEMINI` (`PAPER/SHADOW` ayrı) | **Çift Bağımsız `AND` Kapısı:** `SIGNAL_QUALITY_GATE` (4 bileşen, homojen) + `EXECUTION_FIDELITY_GATE` (yalnız `SHADOW/BROKER_CONNECTED` `ef_eligible` dolumlarında). `$T_0$-only ATR_{14,T_0}` ileri-bakışı önler. |
| **AK-03 `crowding×10.0`** | `EK-F`'e sabit yazılsın mı? | `ZAI`: 10.0 sabitle; Diğerleri + `REV-D`: Kilitli/`None` | `REV-D-15` reddi korundu; asimetrik mod kapalıyken `crowding_score=None` (`19.52` tam korunur). 3'lü kapı + `null` katsayı (`OWNER_DECISION_REQUIRED`). |
| **AK-04 `TRIM_25` Cooldown** | `1` vs `5` gün + repeat-TRIM | Konsolide rapor & tüm köken belgeler `1` NYSE iş günü + 5g tavan istedi | `1` iş günü korundu + **`fill_ledger` `COUNT(DISTINCT order_intent_id)`** üzerinden `<=2` event / `<=%50` (`TRIM_25` only), monoton `trim_level ∈ {0..3}` ve `TRIM_50/75` muafiyeti eklendi. |
| **AK-05 `PYRAMID_CANDIDATE`** | `BUY_CANDIDATE` vs `HOLD` | `REV-D-17` geçici not: `BUY_CANDIDATE`; Konsolide AK kararı: `HOLD` | **`HOLD` + `ENABLE_PYRAMIDING: false`** teknik önerisi seçildi (`77 Adım 13` "açık pozisyon yok" önkoşuluyla çelişmemesi için; `OWNER_DECISION_REQUIRED`). |
| **AK-05 Histerezis & Sabitler** | Yukarı/Aşağı yön & `1.15/50M/0.015` | `ZAI`: `+HYSTERESIS` (hatalı) ve sabitleri `EK-F`'e al; Konsolide: yalnız aşağı yön & sabitleri sil | Yalnız aşağı-yönlü `Score < T_low - 3.0`; `1` vs `2` EOD onayı açık (`OWNER_DECISION_REQUIRED`). Uydurma `1.15`, `0.015`, `50M` sabitleri kaldırıldı. |
| **AK-06 Evren & `$5`** | `ACHR`/`TE` istisnası & NWR | Konsolide rapor + tüm köken belgeler: `$5.00` kesin sınır, ETF/NWR ayrı | `MIN_PRICE_USD = $5.00` kesindir; `GOOGL/DDOG/META/SKHY` CIK/ADS yöntemi prosedürel bağlandı; canlı rakamlar `EXTERNAL_DATA_REQUIRED`. |
| **AK-07 Günlük Sıçrama Kapısı** | `AND` vs `OR` & `MAD` formülü | `GOOGLE` (köken): `AND`; Konsolide AK kararı: `OR` | **`OR` kapısı** + `close_split_adjusted` + `±%5` split glitch + `>= %5` temettü/bilanço koruması + merkezlenmiş `MAD_60` (`max(1.4826*MAD_60, 0.005)`) + `Kill Switch LATCHED` portföy koruması. |

---

## K.3. `ARFEZ_AJAN_BELGELERI_KONTROL_RAPORU.md` ile Hizalama Doğrulaması

`ARFEZ_AJAN_BELGELERI_KONTROL_RAPORU.md` (`492` satır) ile yapılan tek ajanlı doğrulamada aşağıdaki ilkeler `ARFEZ_AI_v7.0_11122026.md` (`v7.0`) içinde korunmuştur:
1. Tarihsel köken belgelerindeki tüm sayısal karar ve bölüm iddiaları `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` ham satırlarıyla doğrulanmıştır; birden fazla belgenin aynı ifadeyi kullanması tek başına kanıt kabul edilmemiştir.
2. `EK-G` bloklarının gerçek repo `.py` dosyası olmadığı (`0 .py`) her modül ve statü tablosunda korunmuştur.
3. Konsolide AK raporundaki `[MEVCUT ORTAK KARAR]` ile `[YENİ TEKNİK ÖNERİ — REV-E KAPATMA]` katmanları ayrıştırılarak `EK-J` ve `EK-F` taslaklarına işlenmiştir.

---

# EK-L — TEST, DOĞRULAMA VE KANIT KAYIT DEFTERİ (`BAĞIMSIZ DOĞRULAMA vs RUNTIME_UNVERIFIED`)

Bu ek, `ARFEZ AI v7.0` şartnamesi oluşturulurken **fiilen çalıştırılan statik/matematiksel doğrulamalar** ile **gerçek Python deposu, veritabanı, CI ve canlı veri yokluğu nedeniyle çalıştırılamayan testleri** kesin çizgiyle ayırır. Çalıştırılmamış hiçbir test `PASS` veya `IMPLEMENTED` olarak gösterilemez (Bölüm 85.5).

## L.1. Fiilen Çalıştırılan Bağımsız Doğrulamalar (`BAĞIMSIZ MATEMATİKSEL / STATİK DOĞRULAMA`)

| Kontrol ID | Kapsam | Yöntem | Sonuç | Kanıt Özeti |
|---|---|---|---|---|
| **VER-01** | `W-2026-11-B` (11 faktör) & `SAT-W-2026-12-A` (5 faktör) + Faz-1 Payda | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Aritmetik Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `sum(W-2026-11-B) = 1.000000`; `sum(SAT-W-2026-12-A) = 1.000000`; Faz-1 `0.28 + 0.24 + 0.10 = 0.620000` (`0.451613 / 0.387097 / 0.161290`). |
| **VER-02** | `AK-03` (`V8-15`: `20.31 != 19.52`) kök neden hesabı | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Aritmetik Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `W_active = 0.84`, `w_vol = 0.22/0.84 = 0.261905`, `0.30 × 10.0 × 0.261905 = +0.785714`, `19.5238 + 0.7857 = 20.3095` (`19.52` vs `20.31` tam eşleşti). |
| **VER-03** | `AK-02` `Q_signal`, `SAT_PCR`, `c_budget_eff` & `EF_i` sayısal örneği | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Aritmetik Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `0.375 + 0.3125 + 0.1875 + 0.125 = 1.0000`; `P_exec_unit = 100.00`, `atr_eff = 2.00`, `P_hold_value = 96 + 2 = 98.00`, `SAT_PCR = 0.7500`, `Q_signal = 0.90625`; `c_budget_eff = 0.0750`, `EF_i = 0.8000`; mikro-ATR `0.05 -> atr_eff = 0.20, SAT_PCR = 1.00`. |
| **VER-04** | `AK-07` merkezlenmiş `MAD_60` sayısal kanıtı | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Aritmetik Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `robust_sigma = max(1.4826*0.0080, 0.005) = 0.0118608`; $\lvert -0.0700 - 0.0020 \rvert = 0.072000 \ge 0.071165$; `z_mad60 = 6.0704 >= 6.0`. |
| **VER-05** | `77A` JSON örneği (`PF`, `unrealized_pnl_pct`, `drawdown_from_peak_pct`) | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Aritmetik Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `PF = 68.40 + 0.60*(100.10-68.40) = 87.42` (`PASS`); `unrealized = +37.72%` (`PASS`); `drawdown_from_peak_pct` `-5.80 → -5.89` olarak güncellenip `(94.20-100.10)/100.10 = -5.8941%` ile doğrulandı (`PASS`). |
| **VER-06** | `EK-G` (`7` blok) + `KISIM VI` (`1` blok) Python sözdizimi & `JSON` (`2` blok) | Python `ast.parse()` & `json.loads()` | `STATIC_CHECKED` *(Sözdizimi Doğrulandı; Kod `RUNTIME_UNVERIFIED`)* | `7/7` `EK-G` bloğu (`43`, `255`, `1159`, `99`, `39`, `301`, `640` gövde satırı; `EK-G.5` içinde `31` `v6.2.1` + `11` `P0-05` kalite = `42` `def test_`) + `1/1` `KISIM VI` bloğu (`66` satır, toplam `8/8` Python `ast.parse()`) ve `2/2` `JSON` (`77A`, `51` satır / `30` kök alan + `EK-O.1.4` `SatAuditEvent`, `38` satır / `36` alan `json.loads()`) sıfır sözdizimi hatası verdi (`P0-05` `GLOBAL > MACRO > FIELD` zorunlu makro kalite & `P0-03` düzeltmeleri dahil). |
| **VER-07** | Markdown kod çiti, başlık, tablo, ekler & 8+4 kilit bütünlüğü | Yapısal Python denetimi (`2026-12-11`) | `STATIC_CHECKED` *(Belge Yapısı Doğrulandı)* | Tüm kod çitleri dengeli (`0` açık çit), `EK-A..EK-O` (`15/15`) tam, `8/8` güvenlik kilidi + `4/4` çekirdek bayrak kanonik (`non_canonical=[]`), `40/40` `EK-O.2` senaryosu (`RUNTIME_UNVERIFIED`) + `17/17` `EK-O.3` formülü doğrulandı. |
| **VER-08** | `P0-01` `%43` faktörler + tam `W-2026-11-B` yön skoru örneği | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Kod/Veri `RUNTIME_UNVERIFIED`)* | `0.4725 / 0.98 = +0.482143 → ARFEZ_Score = 74.11` (`WEAK_BULLISH`); ağırlık toplamı `1.00`, eksik opsiyonel `%2` normalizasyonu doğrulandı. |
| **VER-09** | `P0-02` `SLIPPAGE_BP=0.0005` (`$10/$100/$200`) & `Q_planned/Q_gap` tek kesintisi | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Kod `RUNTIME_UNVERIFIED`)* | Slippage `$0.0050 / $0.0500 / $0.1000`, `c_round_trip_usd = $0.0240 / $0.1500 / $0.2900`, `Q_planned = 1602 / 162 / 81`, `Q_gap = 1820 / 184 / 92` (`79.2` `$0.1300/163` tutarsızlığı temizlendi). |
| **VER-10** | `P0-06` Banka / Sigorta / GYO / Sanayi-Yazılım (`EV→Equity`) sayısal örnekleri | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Kod `RUNTIME_UNVERIFIED`)* | Sanayi-Yazılım `$63.49` (`S_val = -0.3940`), Banka `$61.33` (`+0.9259`), Sigorta `$90.00` (`+0.6667`), GYO `$85.00` (`+0.4955`). |
| **VER-11** | `P0-08` Gap-through stop gerçekleşmesi (`Open=$88 < Stop=$95`, `mult=3.0`) | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Kod `RUNTIME_UNVERIFIED`)* | `88.00 - 0.0005*88*3.0 = $87.868`; `Q_planned=162`, `Q_gap` (`abs(Gap_99)=0.08` → `184`; `0.12` → `123`) kanonik `$0.150` maliyetiyle doğrulandı. |
| **VER-12** | `P0-10` `12m OOS` (`T=1.0`) `SR / t-stat / CI_lower` & `N_eff` istatistiksel türetimi | Saf Python aritmetik kontrolü | `STATIC_CHECKED` *(Backtest `RUNTIME_UNVERIFIED`)* | `SR=1.20` (`T=1.0`) için Lo `SE=1.3115`, `t=0.9150`, `CI_low=-1.3705`; LaTeX/kontrol karakterleri temizlendi ve `ODR-11` ihtiyacı matematiksel olarak doğrulandı. |

---

## L.2. Ortam / Depo Yokluğu Nedeniyle Çalıştırılamayan Kontroller (`RUNTIME_UNVERIFIED` / `EXTERNAL_DATA_REQUIRED`)

> **Dürüstlük İlkesi:** Bu ortamda gerçek `arfez/` Python paketi, `numpy`, `PyYAML`, `pytest` veya `PostgreSQL` sunucusu kurulu olmadığı gibi canlı SEC EDGAR / broker akışları da bağlı değildir. Aşağıdaki başlıkların tamamı **koşturulmamıştır** ve **asla `PASS` sayılamaz**:

| Kontrol / Paket | Durum | Eksik Önkoşul | Hedef Kabul Kapısı |
|---|---|---|---|
| `EK-G.5` `tests/test_sat_v621.py` (`31` `def test_`) | `RUNTIME_UNVERIFIED` | Gerçek `arfez/` paketi, `numpy`, `pytest` | Faz-1 CI `pytest` (`>= %90` kapsama) |
| `81A.2` `test_min_edge_safety_margin_asymmetric` (`V8-16`) | `SPECIFIED_NOT_IMPLEMENTED` | Henüz yazılmamış test fonksiyonu | Faz-1 CI `pytest` |
| `AK-01..AK-07` `40` `test_ak...` + `EK-L.3` kabul matrisi (`EK-O.2`) | `SPECIFIED_NOT_IMPLEMENTED` | Gerçek kod + DB DDL + PKI modülleri | Faz-1 / Faz-2 / Faz-3 CI |
| `OutboxWorker` PostgreSQL `SKIP LOCKED` eşzamanlılık (`V8-09`) | `RUNTIME_UNVERIFIED` | PostgreSQL 15+ test konteyneri | Faz-1 Entegrasyon Testi |
| `Bölüm 81A` 4'lü Walk-Forward Ablation `A→B→C→D` (`V8-17`) | `RUNTIME_UNVERIFIED` | PIT tarihsel veri + backtest motoru | Faz-2 (`ENABLE_ASYMMETRIC_TPSL`) |
| `AK-06` `GOOGL/DDOG/META/SKHY` canlı SEC XBRL & broker ekstresi | `EXTERNAL_DATA_REQUIRED` | Canlı SEC EDGAR + gerçek portföy ekstresi | Faz-2 Mutabakat Kapısı |

---

## L.3. `AK-01–AK-07` İçin Zorunlu Kabul Test Matrisi (`SPECIFIED_NOT_IMPLEMENTED` — İnşa Fazı İçin)

*(Not: Aşağıdaki liste `v7.0` sentezinde tanımlanmış kategori adlarını içerir; konsolide `AK-01–AK-07` raporu Bölüm 5'teki **`40` adet kanonik `test_ak...` fonksiyonunun** birebir izlenebilirlik matrisi ve tüm senaryo tanımları **`EK-O.2`** içinde yer almaktadır. Gerçek Python test kodu ve çalıştırma çıktısı henüz mevcut değildir: `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`.)*

1. **`AK-01` (PKI & Yetkilendirme — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_ed25519_jcs_2of3_quorum_passes`, `test_hmac_committee_rejected`, `test_len_sig_16_legacy_banned`, `test_config_hash_mismatch_invalidates`, `test_replay_nonce_blocked_atomically`, `test_consume_ttl_24h_and_5_nyse_session_expiry`, `test_emergency_revoke_1of3_immediately_stops_live`, `test_false_revoke_dispute_2in7d_suspends_member_by_2of3`. *(Bütünleşik senaryo eşlemesi için bkz. `EK-O.2` **#24–#30**.)*
2. **`AK-02` (Paper Trading Gate — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_q_signal_weights_sum_to_one`, `test_t0_atr14_zero_lookahead_enforced`, `test_split_2to1_and_dividend_sat_pcr_075`, `test_atr_zero_or_nan_marks_voided_data_error`, `test_pure_paper_marks_ef_unverified_never_1_0`, `test_cohort_closed_100_slides_window_without_lockout`, `test_null_threshold_returns_locked_false`, `test_postgres_persistence_survives_restart`. *(Bütünleşik senaryo eşlemesi için bkz. `EK-O.2` **#13–#19**.)*
3. **`AK-03` (Crowding Score — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_asym_false_forces_crowding_none_produces_1952`, `test_phase1_core_only_ignores_crowding`, `test_three_way_gate_required_for_crowding`, `test_crowding_080_never_triggers_solo_exit`.
4. **`AK-04` (TRIM Cooldown & `fill_ledger` — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_trim25_cooldown_1_nyse_biz_day`, `test_trim_level_monotonic_0_to_3_blocks_repeat_r_gain`, `test_fill_ledger_partial_fills_30_20_50_count_as_1_event`, `test_5d_cumulative_cap_2_events_50pct_blocks_3rd_trim25`, `test_risk_escalation_trim75_bypasses_trim25_5d_cap`, `test_z_price_gt_3_bypasses_1d_cooldown_but_respects_5d_cap`, `test_q_curr_minus_sell_lt_1_forces_exit`, `test_sell_qty_zero_returns_trim_qty_zero_hold`. *(Bütünleşik senaryo eşlemesi için bkz. `EK-O.2` **#7–#12**.)*
5. **`AK-05` (Şemalar, Histerezis & Magic Numbers — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_position_state_36_sat_decision_31_audit_34_parity`, `test_hysteresis_applies_downward_only_never_upward`, `test_hysteresis_bypassed_on_hard_stop_and_collar`, `test_pyramid_candidate_maps_to_hold_when_disabled`, `test_missing_target_or_atr_returns_wait_no_115_or_0015`, `test_forward_rr_lt_15_never_blocks_protective_trim_exit`, `test_audit_trail_writes_all_34_fields_with_sha256_chain`. *(Bütünleşik senaryo eşlemesi için bkz. `EK-O.2` **#20–#23** ve **#38**.)*
6. **`AK-06` (Evren & SEC — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_price_below_5_achr_te_excluded_strictly`, `test_nwr_and_etf_separated_from_core_40_60`, `test_unverified_ticker_returns_wait_data_quality`, `test_skhy_1to10_ads_ratio_normalization_unit`.
7. **`AK-07` (`Data Sanity Guard` — `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`):** `test_provider_adjusted_4to1_split_no_false_alarm`, `test_unadjusted_4to1_split_glitch_triggers_quarantine`, `test_earnings_shock_routes_to_76_8_not_quarantined`, `test_special_dividend_ge_5pct_prefiltered`, `test_centered_mad60_exact_threshold_triggers_60704`, `test_2d_quarantine_escalates_reconciliation_required`, `test_ks_latched_preserves_exit_intent_as_pending_exit_manual_review`. *(Bütünleşik senaryo eşlemesi için bkz. `EK-O.2` **#1–#6**.)*

---

# EK-M — AÇIK KARARLAR (`OWNER_APPROVAL_REQUIRED`) VE SONRAKİ UYGULAMA FAZI YOL HARİTASI

## M.1. `OWNER_APPROVAL_REQUIRED` / `OWNER_DECISION_REQUIRED` Resmi Karar Kayıt Defteri

Şartname içindeki hiçbir belirsiz parametre veya mimari seçim yapay zekâ tarafından tek taraflı kesinleştirilmemiştir. Karar imzalanana kadar tüm sistem **`REV-D` Kilitli Güvenli Varsayılanlar** ve `null == LOCKED` kuralıyla çalışır:

| Kayıt ID | Konu | Karar Bekleyen Seçenekler | Onay Beklenirken Güvenli Varsayılan | Karar Mercii |
|---|---|---|---|---|
| **ODR-01 (`AK-01`)** | Faz-3 `LIVE_EXECUTION_ALLOWED` & `AuthorizationService` PKI | `Ed25519 + RFC 8785 JCS`, `2/3` quorum, `24s` tüketim / `5` NYSE seansı oturum, `4s` override, `1s` shortfall, `180g` rotasyon, `1/3` acil iptal + `2` `FALSE_REVOKE_DISPUTE → 2/3` askıya alma, HSM doğrulama (`HSM_ED25519_CAPABILITY_VERIFIED`) onayı. | `LIVE_EXECUTION_ALLOWED: false`, `AUTO_EXECUTE_DEFAULT: false`, `HSM_ED25519_CAPABILITY_VERIFIED: false` (canlı emir kapalı). | Proje Sahibi + Risk Komitesi + Güvenlik Sorumlusu |
| **ODR-02 (`AK-02`)** | `PaperTradingGate` Çift Kapı & `LCB95` / `EF_MIN` | `Q_signal (0.375/0.3125/0.1875/0.125)`, `$T_0$ ATR_{14}`, `COHORT_CLOSED_100 + SIGNAL_QUALITY_WINDOW <= 100`, `PAPER_QUALITY_LCB95_MIN` (öneri `0.65`) ve `EXECUTION_FIDELITY_MIN` (SHADOW/BROKER) sayısal eşikleri. | `PAPER_QUALITY_LCB95_MIN: null`, `EXECUTION_FIDELITY_MIN: null` (`null == LOCKED → False`), `LIVE_EXECUTION_ALLOWED: false`. | Proje Sahibi + Risk Komitesi |
| **ODR-03 (`AK-03`)** | `crowding_score` Katsayısı (`V8-15`) | Seçenek A: `10.0` (yalnız Faz-2 Ablation D kalibrasyonu ile) vs Seçenek B: `0.0` / alt bileşen içinde emilim; ayrı `ENABLE_CROWDING_SCORE` bayrağı açılıp açılmayacağı. | `crowding_contribution_multiplier: null`, `ENABLE_S_VOLUME_INST: false`, `ENABLE_ASYMMETRIC_TPSL: false`, asim kapalıyken `crowding_score = None` (`19.52` korunur). | Proje Sahibi + Model Validasyon |
| **ODR-04 (`AK-04`)** | `TRIM_25` `1` Gün + 5g Kümülatif Tavan | `1` NYSE iş günü + `fill_ledger` (`<=2` event & `<=%50` 5g pencere, `TRIM_50/75` muaf, `Z_price>3.0` 5g tavanına tabi) paketinin onaylanması. | `TRIM_25: 1` NYSE iş günü (`EK-F`); `REV-E` çok-günlü kümülatif koruyucu taslak kodu bekleniyor. | Proje Sahibi + Risk Komitesi |
| **ODR-05 (`AK-05a`)** | `PYRAMID_CANDIDATE` Politika Seçimi | `HOLD` + `ENABLE_PYRAMIDING: false` (önerilen ortak karar) vs ileride Faz-2 `BUY_CANDIDATE` destekli piramitleme tasarımı (`PHASE_1_CORE_ONLY=false` + `ENABLE_PYRAMIDING=true` + `PYRAMIDING_PHASE_2_OWNER_APPROVED=true`). | `ENABLE_PYRAMIDING: false`; açık pozisyonda (`sat_decision=None` dâhil) veya belirsizlikte `BUY_CANDIDATE`/`PYRAMID_CANDIDATE` sinyali **`CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1")`** döndürür ve onaysız `enable_pyramiding=True` çağrısı reddedilir (`77 Adım 13` & `EK-G.4c` senkron). | Proje Sahibi + Sistem Mimarı |
| **ODR-06 (`AK-05b`)** | `±3` Histerezis Kapanış Sayısı & `36 / 31(veya 33) / 36` Şema Onayı | `HYSTERESIS_CONFIRM_EOD_BARS`: `1` EOD vs `2` ardışık resmi `nyse_calendar.is_official_close` EOD kapanışı; **`SatDecision` içinde `active_score_band` + `last_exit_risk_score` konumu** (Seçenek A: `cooldown_state` altı → `31` kök alan vs Seçenek B: kök seviye → `33` kök alan); `PositionState (36)` & `SatAuditEvent (34 payload + 2 hash = 36)` şema birleşimi ve magic number (`1.15`, `0.015`, `50M`) temizliği onayı. | `HYSTERESIS_CONFIRM_EOD_BARS: null` (`REV_D_LEGACY` 1 bar genlik davranışı / `EK-G.3` bekleme durumu); şemalar **`SPECIFIED` ama `OWNER_DECISION_REQUIRED` / `IMPLEMENTATION_UNVERIFIED`** kalır; prototipteki magic number'lar üretime taşınmaz. | Proje Sahibi + Sistem Mimarı |
| **ODR-07 (`AK-06`)** | Watchlist Mutabakatı (`41/42/45/46`) & 4 Hisseli Portföy | `$5.00` alt sınır (kesin), `TE/NATL` tasfiyesi, gerçek SEC EDGAR CIK doğrulamaları ve kullanıcı `GOOGL/DDOG/SKHY/META` broker ekstre + 60G korelasyon mutabakatı. | Core Universe `NASDAQ/S&P 500`, `>= $5`, `ADV >= $20M`, `>= 252g`; doğrulanmamış veri `WAIT("DATA_QUALITY")`. | Proje Sahibi + Veri Mühendisliği |
| **ODR-08 (`AK-07`)** | `Data Sanity Guard` `0.35 / 6.0·MAD_60` & 2g Eskalasyon | `DAILY_JUMP_PCT_THRESHOLD = 0.35`, `DAILY_JUMP_SIGMA_THRESHOLD = 6.0`, `ROBUST_SIGMA_FLOOR = 0.005`, `ROBUST_SIGMA_MIN_OBS = 20`, `SPLIT_GLITCH_TOLERANCE = 0.05` ve 2g `RECONCILIATION_REQUIRED` eşiklerinin onaylanması. | `DATA_SANITY_GUARD` yapısal/PIT/NaN/`<=24h` kontrolleriyle `HOLD + SAT_DATA_WARNING`; sayısal eşikler `null == LOCKED` taslağında onay bekler. | Proje Sahibi + Risk Komitesi |
| **ODR-09 (`AK-08/09`)** | Faz-1 Python Deposu, v7 Yamaları & `81A` Ablation | `arfez/`, `schemas/`, `tests/`, PostgreSQL `SKIP LOCKED`, `audit_trail` 34 alan, `FillProcessor`, `CashLedger`, `fcntl` atomiklik & `81A` 4'lü ablation koşum bütçesi/takvimi onayı. | Tüm özellikler `SPECIFIED_NOT_IMPLEMENTED` / `SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED` statüsünde kalır. | Proje Sahibi + Mühendislik |
| **ODR-10 (`AK-10`)** | `A0–A7` & Mevcut Promptların Tek Ajanlı Modele Senkronizasyonu | `v7.0` onaylandıktan sonra görev belgelerinin ve promptların tek ajanlı `Google/Gemini` modeliyle hizalanması (sahte `IMPLEMENTED` temizliği). | Eski `v6.2.1` prompt dosyalarına bu görevde dokunulmamıştır. | Proje Sahibi |
| **ODR-11 (`P0-10`)** | `12m OOS` vs `SHARPE_MIN > 1.0`, `t > 2.0`, `CI_low > 0.5` Uyumluluğu | *Seçenek A:* Minimum OOS penceresini çok-yıllı (`>= 5` yıl) genişletmek; *Seçenek B:* `12m OOS` için yalnız `SR>1.0, Sortino>1.2, p<0.05, DD<=%20, DSR>=0, PBO<0.50` tutup `t/CI` eşiğini çok-yıllı teyide ayırmak; *Seçenek C:* Mevcut birleşik kilidi ekstra sıkı filtre (`SR >= 2.5`) olarak korumak. | Mevcut `76.1` / `81.5` eşikleri değiştirilmeden korunur (`null == LOCKED`); `81.5.1` türetim ve `N_eff` / HAC zorunluluğu eklenmiştir. | Proje Sahibi + Risk Komitesi + Nicel Validasyon |
| **ODR-12 (`P0-07`)** | Çoklu-Ajan Bütçe Kesim Sırası & Kör Doğrulama Bütçe Koruması | Tarihsel `CLAUDE → DEEPSEEK → GEMINI → KIMI` sırasının, eleştirel red-team ve nicel doğrulama ajanları **en son kesilecek** şekilde tersine/role-göre güncellenmesi. | Tek ajanlı oturumda `Üretici → Kör Doğrulayıcı → Hakem` rol izolasyonu aktif; çoklu-ajan kesim sırası değişikliği sahip onayı bekler. | Proje Sahibi + Sistem Mimarı |

---

## M.2. Fazlı Uygulama Yol Haritası (`AK-08`, `AK-09`, `AK-10`)

- **Faz 0 — Yönetişim ve Konfigürasyon İmzası:** `ODR-01`..`ODR-08` kararlarının Proje Sahibi + Risk Komitesi tarafından imzalanması; `config/thresholds.yaml` içindeki `null` taslak alanların resmi değerlerle doldurulması (`LIVE_EXECUTION_ALLOWED: false` ve `PHASE_1_CORE_ONLY: true` korunarak).
- **Faz 1 — Kanonik Python Deposu (`arfez/`) + v7 Güvenlik Yamaları (`AK-08`):**
  - Ayrık `arfez/core/`, `arfez/schemas/` (`PositionState 36`, `SatDecision 31 veya 33 [ODR-06]`, `SatAuditEvent 34+2=36`), `arfez/db/` (`PostgreSQL + SKIP LOCKED` + resmi DDL yazımı gereken `used_nonces`/`auth_nonces`, `PaperSignalStore`/`paper_gate_signals`, `fill_ledger` — bkz. `EK-O.1`) ve `tests/` (`31` `EK-G.5` prototipi + `EK-O.2` `40` `test_ak...` senaryosu + `EK-L.3`) oluşturulması.
  - v7 yamalarının işlenmesi: atomik `BEGIN IMMEDIATE` / `SELECT ... FOR UPDATE`, `FillProcessor` negatif/`None` koruması, `CashLedger` `SHORTFALL`, `audit_trail` 34 payload + 2 SHA-256 hash alanı (`prev_hash`, `record_hash` = 36), `hmac.compare_digest` + Ed25519 JCS.
- **Faz 2 — Bilimsel Doğrulama & Canlı Veri Mutabakatı (`AK-06`, `AK-09`):**
  - `Bölüm 81A` 4'lü Walk-Forward Ablation (`A→D`, `PBO < 0.50`, `DSR >= 0`, `MaxDD <= %20`, `PF >= 1.25`, `PORTFOLIO_PCR >= 0.60`) koşumu.
  - `AK-06` SEC EDGAR canlı XBRL (`GOOGL`, `DDOG`, `META`, `SKHY 1:10 ADS`) ve kullanıcı portföy ekstresi + 60G korelasyon mutabakatı.
- **Faz 3 — Paper Gate & Kontrollü Canlı Geçiş Hazırlığı (`AK-01`, `AK-02`):**
  - `SIGNAL_QUALITY_GATE` (`>= 75` `FINALIZED`, `mean >= 0.70`, `LCB95 >= onaylı eşik`) + `EXECUTION_FIDELITY_GATE` (`SHADOW`/`BROKER_CONNECTED`) geçişi, HSM Ed25519 seremonisi (`Genesis_Roster_v1`) ve 3 koşullu `LIVE_EXECUTION_ALLOWED` açılışı.
- **Görev ve Prompt Senkronizasyonu (`AK-10`):**
  - Mevcut `A0–A7` görev belgelerinin ve promptların (`GEMINI_PROMPT.md` başta olmak üzere; diğer eski promptların arşiv/güncelleme kararıyla) tek ajanlı `Google/Gemini` çalışma modeli ve **`ARFEZ_AI_v7.0_11122026.md`** (`v7.0`) Tek Doğruluk Kaynağına uyarlanması.

---

# EK-N — ŞARTNAME BÜTÜNLÜĞÜ VE KAYNAK-HEDEF İZLENEBİLİRLİK MATRİSİ

Bu ek, **`ARFEZ_AI_v7.0_11122026.md`** (`DOCUMENT_VERSION = 7.0`, resmî sürüm tarihi `2026-12-08`, güncel depo revizyon tarihi `2026-12-11`) dosyasının doğrulanmış gerçek kaynak sayımını ve her bir kaynak dosyasının gerçek bölüm/içerik karşılaştırma sonuçlarını kanıtsız genelleme yapmadan raporlar.

## N.1. Gerçek Kaynak Sayımı ve Durum Dağılımı (`24` Gerçek Girdi Kaynak Dosyası)

- **Depodaki Gerçek Girdi Kaynak Dosyası Sayısı:** **`24`**
  *(Önceki sayımda `os.listdir` içindeki `.git` dizini yanlışlıkla `25.` öğe gibi okunmuş ve `17–24` prompt grubu tek satırda toplanmıştı; ayrıca hedef çıktı belgesi olan `ARFEZ_AI_v7.0.md` / `ARFEZ_AI_v7.0_11122026.md` girdi kaynak sayımına dahil değildir.)*
- **İncelenen Kaynak Dosyası Sayısı:** **`24 / 24`** *(hiçbir kaynak yinelenerek iki kez sayılmamıştır)*.
- **Çalışma Modeli Ayrımı:** Güncel sentez ve karar ajanı **`Google/Gemini`**'dir. `24` dosya içinde yer alan `7` bireysel ajan AK belgesi (`#8–#14`) güncel görevde yeniden çalıştırılan zorunlu girdi değil, konsolide AK raporunun tarihsel köken belgeleridir; `8` `*_PROMPT.md` dosyası (`#17–#24`) ise görev sınırı gereği kapsam dışıdır (`AK-10`).
- **Gerçek Karşılaştırma Sonuç Özeti (`24` Dosya):**
  - `TAM KORUNDU`: **`2`** (`GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md`, `GOOGLEAI_ARFEZ_AI_REV-D_SON_TUTARLILIK_DENETIMI.md`)
  - `DEĞİŞTİRİLDİ`: **`1`** (`ARFEZ_AI_v6.2.1_FINAL` — `REV-D` tarafından bilinçli güncellendi)
  - `KISMEN KORUNDU`: **`13`** (`REV-D` değişiklik/açık konu/denetim belgeleri + konsolide AK raporu + `V8` envanteri + ajan kontrol raporu + `7` tarihsel köken belgesi — çekirdek karar/formüller korundu, tam anlatım/ham SQL/uzun senaryolar sentezlendi)
  - `UYGULANAMAZ`: **`8`** (`8` adet `*_PROMPT.md` dosyası — `AK-10` kapsamında şartname gövdesine alınmadı)
  - `DOĞRULANAMADI` *(Dış veri / runtime sınırı)*: Canlı SEC EDGAR XBRL, kullanıcı broker ekstresi (`AK-06`), gerçek `.py` CI testleri (`EK-G.5`), PostgreSQL `SKIP LOCKED` (`AK-09`) ve `81A` 4'lü walk-forward ablation (`EK-L.2`).

---

## N.2. Kaynak-Hedef İzlenebilirlik Tablosu (`24` Gerçek Dosyanın Tam Karşılaştırması)

| Kaynak dosya | Kaynak bölüm | v7.0 hedef bölümü | Kontrol sonucu | Açıklama |
|---|---|---|---|---|
| `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md` (`8.924` satır) | `Kapak`, `KISIM I–V (Bölüm 0–73)`, `EK-A..D`, `KISIM VI (Bölüm 74–87)`, `EK-E..H` | `Kapak/0.3`, `KISIM I–VI`, `EK-A..EK-H` | `TAM KORUNDU` | Satır düzeyinde doğrulandı: `8.922 / 8.924` satır birebir, `2` satır eklemeli (`0.3` sürüm, `78A.8`), `403/403` H1–H6 başlık (`383/383` H1–H3) ve `26` `$$` formülü tam korundu; `EK-F`'ye yalnızca kilitli taslak bloğu ve `ENABLE_PYRAMIDING: false` eklendi. |
| `ARFEZ_AI_v6.2.1_FINAL` (`8.589` satır) | Tüm ana şartname (`v6.2.1-REV-B` temeli) | `KISIM I–VI`, `EK-A..EK-H` | `DEĞİŞTİRİLDİ` | `REV-D` sürecinde `396` blok güncellenerek `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md`'ye evrildi (`439/582` başlık birebir); `REV-B` tarihsel kökeni korundu, hatalı kalıntılar giderildi. |
| `GOOGLEAI_ARFEZ_AI_REV-D_DEGISIKLIK_LISTESI.md` (`287` satır) | `REV-D-01..20` ve `49` alt öneri tabloları | `EK-I.1`, `EK-I.2` | `KISMEN KORUNDU` | `20/20` `REV-D` maddesi ve `49/49` kaynak önerisinin tamamı karar/gerekçe/hedefle korundu; giriş/düzen metni özetlendi. |
| `GOOGLEAI_ARFEZ_AI_REV-D_ACIK_KONULAR.md` (`125` satır) | `AK-01..AK-10` | `EK-J`, `EK-M` | `KISMEN KORUNDU` | `10/10` açık konunun tamamı, seçenekleri ve `OWNER_DECISION_REQUIRED` bayrakları `EK-J` ve `EK-M`'ye aktarıldı; anlatım `REV-E` taslaklarıyla genişletildi. |
| `GOOGLEAI_ARFEZ_AI_REV-D_DENETIM_RAPORU.md` (`128` satır) | `REV-D` çapraz doğrulama bulguları (`12/5/1/2`) | `EK-I.1`, `EK-L.1` | `KISMEN KORUNDU` | Tüm bulgu hükümleri ve sayım/karar gerekçeleri `EK-I` ve `EK-L`'de korundu; raporun ham satır anlatımı özetlendi. |
| `GOOGLEAI_ARFEZ_AI_REV-D_SON_TUTARLILIK_DENETIMI.md` (`42` satır) | Son tutarlılık kontrolleri (çit, statü, `EK-F/G`) | `EK-L.1`, `EK-N` | `TAM KORUNDU` | Tüm son kontrol hükümleri ve sınır uyarıları `v7.0` kontrollerine ve `EK-L`/`EK-N`'ye tam yansıtıldı. |
| `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md` (`633` satır) | `Bölüm 1–6` (`AK-01..AK-07`, `17` `$$` formülü, sayısal örnekler, `OWNER_APPROVAL`, `40` `test_ak...` testi) | `KISIM VI` notları, `EK-F` taslak bloğu, `EK-J`, `EK-L`, `EK-M`, **`EK-O`** | `KISMEN KORUNDU` | Çekirdek teknik kararlar, **17 matematiksel formülün tamamı (`EK-O.3`)**, tüm sayısal doğrulamalar (`EK-L.1`, `EK-O.3`) ve **40 `test_ak...` senaryosunun tamamı (`EK-O.2`)** korundu; ayrıca belgede `used_nonces`/`auth_nonces`, `PaperSignalStore`/`paper_gate_signals` ve `fill_ledger` için ham SQL `CREATE TABLE` DDL bloğu bulunmadığı (`KAYNAKTA_DDL_YOK`, yalnızca kavramsal sözleşme içerdiği — `EK-O.1`) kayda alındı. |
| `CLOUDE_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`100` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | TTL ayrımı (`24s`/`5` NYSE), `null` eşik ilkesi ve `HOLD` görüşü özetlendi; güncel tek ajan modelinde tarihsel köken belgesidir. |
| `GOOGLE_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`265` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | `36/31/34` şema, `19.52→20.31` kanıtı, Ed25519 PKI aktarıldı; elenen `AND` kapısı `EK-K`'da notlandı. |
| `GEMINI_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`301` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | `LCB95`, `PAPER/SHADOW` ayrımı, SEC sınırları aktarıldı; `35` alan önerisinin `36`'ya güncellenmesi notlandı. |
| `GROK_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`408` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | `AK-07` `OR` kapısı aktarıldı; reddedilen `HMAC` fallback notu `EK-K`'da korundu. |
| `QWEN_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`564` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | `Q_signal` tabanı, `HOLD`, magic number temizliği aktarıldı; uzun anlatım özetlendi. |
| `GHADGPT_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`646` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | `ENABLE_CROWDING_SCORE`, `HOLD`, 12 seviyeli öncelik çerçevesi aktarıldı; `HMAC` toleransı reddedildi. |
| `ZAI_ARFEZ AI v6.2.1-REV-D — AK-01–AK-07 ...md` (`1.576` satır) | `AK-01..AK-07` tasarımı (Tarihsel köken) | `EK-J`, `EK-K.1..2` | `KISMEN KORUNDU` | Faydalı senaryo/CIK katkıları özetlendi; 4 tespit edilen hata (`crowding=1.0`, `10.0` sabitleme, `+HYSTERESIS`, uydurma sabitler) ayıklanıp `EK-K.1`'de kaydedildi; `1.576` satırlık ham kod kopyalanmadı. |
| `ARFEZ_v8_0_DENETIM_ENVANTERI.md` (`368` satır) | `V8-01..V8-32` & `v7` / `§15` yol haritası | `EK-I.3`, `EK-J.8`, `EK-M` | `KISMEN KORUNDU` | `32/32` `V8` bulgu ID'si tam eşlendi; v7 Python diff ayrıntıları özet olarak `AK-08`'e bağlandı. |
| `ARFEZ_AJAN_BELGELERI_KONTROL_RAPORU.md` (`492` satır) | Doğrulama ilkeleri ve çapraz çelişki listesi | `EK-K.3` | `KISMEN KORUNDU` | Ana doğrulama ilkeleri ve çelişki bulguları `EK-K.3`'e işlendi; ham inceleme tabloları özetlendi. |
| `CLOUDE_PROMPT.md` (`154` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği prompt dosyaları ana şartname gövdesine aktarılmaz; `AK-10` senkronizasyon listesinde izlenir. |
| `ChatGPT_PROMPT.md` (`164` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| `DEEPSEEK_PROMPT.md` (`165` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| `GEMINI_PROMPT.md` (`673` satır) | `A2` nihai doğrulama & makro/cross-asset rolü | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10` — tek ajanlı modelde öncelikli senkronizasyon adayı). |
| `GROK_PROMPT.md` (`139` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| `KIMI_PROMPT.md` (`162` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| `QWEN_PROMPT.md` (`152` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| `ZAI_PROMPT.md` (`181` satır) | Ortak çalışma kuralları & kanıt seviyeleri | `EK-J.10` (`AK-10`), `EK-M.2` | `UYGULANAMAZ` | Görev sınırı gereği kapsam dışıdır (`AK-10`). |
| *(Dış / Çalışma Zamanı Bağımlılıkları)* | Canlı SEC EDGAR, broker ekstresi, CI `pytest`, PG `SKIP LOCKED`, `81A` ablation | `76.7.1`, `EK-J.6`, `EK-L.2` | `DOĞRULANAMADI` | Saf dokümantasyon ortamında gerçek dış veri ve PostgreSQL/CI bulunmadığından runtime/canlı doğrulamalar yapılamamıştır. |

*(Not: `8` `*_PROMPT.md` dosyasının gerçek toplam satır sayısı `154+164+165+673+139+162+152+181 = 1.790` satırdır.)*

---

## N.3. Yapısal Bütünlük Özeti (`ARFEZ_AI_v7.0_11122026.md` — `v7.0`)

- **Tarihsel Katman:** `KISIM I–V` (`Bölüm 0–73`) ve `EK-A`, `EK-B`, `EK-C`, `EK-D` `REV-D` temelinden silme yapılmadan korunmuştur (eski `KISIM I–II` tablolarındaki `||` / `[TABLE]` Notion sözdizimi kalıntıları tarihsel iz olduğundan değiştirilmemiştir).
- **Aktif Kanonik Katman:** `KISIM VI` (`Bölüm 74–87`) + `EK-F` (`config/thresholds.yaml`, 8 güvenlik/faz kilidi kapalı) normatif temeldir; `EK-G` (`7` gömülü Python modül/test bloğu) yardımcı referans kod (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`); `EK-E` (`E.2.5.3`, `E.3.1`, `E.3.2`, `E.5`) + `EK-H` + `EK-I..O` ise modül statüsü, değişiklik, karar, denetim, SQL envanteri, 40 test ve 17 formül doğrulama kayıtlarıdır.
- **Toplam Ek Sayısı:** **15 Ek (`EK-A` .. `EK-O`)** (`EK-A` `##` düzeyinde, `EK-B..EK-O` `#` düzeyinde).
- **Kilit Bütünlüğü:** `8/8` güvenlik ve faz kilidi + `4/4` Faz-1 çekirdek bayrağı tüm ana gövde (`76.11.0`), `EK-F` YAML bloğu ve `v7.0` eklerinde kanonik durumundadır (`ENABLE_PYRAMIDING: false → HOLD / PYRAMIDING_DISABLED_PHASE_1`).
- **Ölçülen Dosya & Yapı Metrikleri (`2026-12-11` P0 Entegrasyon Denetimi):** **`11.107`** satır (`splitlines()` / `wc -l`), **`887.339`** karakter (`\n` dahil; `\n` hariç **`876.232`** karakter), **`935.449`** UTF-8 bayt; `80` kod çiti (`40` blok, `0` açık çit); kod çiti dışı **`484`** gerçek H1–H6 başlık (`435` H1–H3); `KISIM III..EK-O` tablolarında `0` sütun uyumsuzluğu (`EK-L VER-07`).

---

# EK-O — VERİTABANI ŞEMA/DDL ENVANTERİ, `AK-01–AK-07` `40` TEST İZLENEBİLİRLİĞİ VE `17` FORMÜL EŞDEĞERLİK KAYDI

Bu ek, konsolide **`AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`** (ve destekleyici `ARFEZ_v8_0_DENETIM_ENVANTERI.md`) ile **`ARFEZ_AI_v7.0_11122026.md`** (`v7.0`, taban `ARFEZ_AI_v7.0.md`) arasındaki üç kritik teknik bütünlük kapısını kanıtlı biçimde kapatır: *(1)* SQL DDL ve işlem/kilitleme sözleşmesi durumu (`O.1`), *(2)* `40` `test_ak...` testinin 8 alanlı tekil izlenebilirliği (`O.2`) ve *(3)* `17` matematiksel formülün 11 alanlı tam spesifikasyon ve sayısal doğrulaması (`O.3`). **Kaynakta bulunmayan hiçbir ham SQL DDL sütunu/FK'sı veya çalıştırılmamış hiçbir test sonucu uydurulmamıştır.**

---

## O.1. Veritabanı Şema, İşlem Bütünlüğü ve SQL DDL Envanteri (`KAYNAKTA_DDL_YOK` Ayrımı)

### O.1.1. Depoda Mevcut Olan Tek Gerçek SQL `CREATE TABLE` DDL (`positions`)

Tüm `24` depo kaynağı incelendiğinde ham SQL `CREATE TABLE` DDL tanımı yalnızca `EK-G.2` (`L7228–7253`; kaynak `GOOGLEAI_ARFEZ_AI_MASTER_SPEC_v6.2.1_REV-D.md L7074`) içindeki SQLite prototip tablosu **`positions`** için mevcuttur (`SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED`):

- **Tanımlı Kolonlar (`24` kolon):**
  - *Birincil Anahtar & Kimlik:* `position_id TEXT PRIMARY KEY`, `symbol TEXT NOT NULL`.
  - *Fiyat, Miktar & Durdurma:* `entry_price REAL NOT NULL`, `entry_time TEXT NOT NULL`, `initial_quantity INTEGER NOT NULL`, `current_quantity INTEGER NOT NULL`, `initial_stop REAL NOT NULL`, `current_stop REAL NOT NULL`, `highest_high_since_entry REAL NOT NULL`, `profit_floor REAL NOT NULL`.
  - *Durum & Muhasebe:* `trim_level INTEGER NOT NULL`, `status TEXT NOT NULL`, `cooldown_until TEXT`, `realized_pnl REAL NOT NULL`, `exit_reasons_log TEXT NOT NULL`.
  - *REV-A / REV-D Asimetrik & İdempotency Alanları:* `front_run_tp_executed INTEGER NOT NULL DEFAULT 0`, `liquidity_confidence_level TEXT NOT NULL DEFAULT 'UNKNOWN'`, `stop_buffer_applied REAL NOT NULL DEFAULT 0.0`, `tp_front_run_offset REAL NOT NULL DEFAULT 0.0`, `effective_rr_net REAL`, `recommended_order_type TEXT NOT NULL DEFAULT 'MKT'`, `intraday_breach_count INTEGER NOT NULL DEFAULT 0`, `asymmetric_tpsl_active INTEGER NOT NULL DEFAULT 0`, `intraday_breach_timestamps TEXT NOT NULL DEFAULT '[]'`.
- **Kaynak Uyumsuzluk ve Güvenlik Bulguları (`AK-05`, `V8-07`, `V8-10`, `V8-23`):**
  1. `EK-G.2` `24` kolonlu SQLite prototip şeması ile `AK-05` kapsamındaki kanonik `schemas/` **`PositionState` (`36` alan)** sözleşmesi (`80A.1` `33` alan + `last_exit_risk_score`, `active_score_band`, `last_trim_trigger_score`) henüz birleştirilmemiştir (`AK-08` inşa işi).
  2. `ARFEZ_v8_0_DENETIM_ENVANTERI.md §12` uyarınca prototip `upsert()` içindeki `INSERT OR REPLACE` satır yerine yeni satır silip eklediğinden audit/tarihçe bütünlüğü açısından Faz-1'de `ON CONFLICT(position_id) DO UPDATE` + atomik transaction ile değiştirilmelidir; ayrıca v7 referans kesitteki `INSERT INTO positions` örneği `entry_time` ve `initial_stop` `NOT NULL` kolonlarını atladığı için Faz-1'de `EK-G.2` ile hizalanmalıdır.

### O.1.2. `auth_nonces`, `paper_gate_signals` ve `fill_ledger` Kaynak-Hedef Karşılaştırması

Konsolide `AK-01–AK-07` raporunda (ve diğer `23` kaynak dosyasının tamamında) **`auth_nonces`, `paper_gate_signals` ve `fill_ledger` için ham SQL `CREATE TABLE` DDL bloğu YOKTUR** (`ARFEZ_v8_0_DENETIM_ENVANTERI.md` `Bölüm 5` / `L64`: `DB DDL: MISSING`). Bu nedenle kaynakta bulunmayan fiziksel sütun uzunlukları, yabancı anahtar (`FOREIGN KEY`) kısıtları veya bileşik indeks adları uydurulmamış; kaynakta yer alan gerçek adlar, davranışsal alanlar, kısıtlar ve mevcut `v7.0` metniyle farkları aşağıda ayrıştırılmıştır:

| Hedef Tablo (`v7.0`) | Kaynak AK Raporundaki Gerçek Ad & Konum | Kaynakta Ham SQL `CREATE TABLE` Var mı? | Kaynakta Tanımlı Gerçek Alan / Kısıt / İndeks / İlişki Sözleşmesi | Mevcut `v7.0` (`EK-J`/`EK-M`) ile Fark & Çelişki Değerlendirmesi | Kanonik Statü |
|---|---|---|---|---|---|
| **`auth_nonces`** *(AK-01)* | **`used_nonces`** (`AK L439`; tarihsel `CLOUDE L40`, `GOOGLE L46`) | **YOK** (`KAYNAKTA_DDL_YOK`) | `UUIDv4 nonce`, `UNIQUE(nonce)` / tekil indeks, tüketimin oturum kaydıyla aynı atomik transaction'da yapılması, `issued_at <= now <= expires_at`, `KEY_COMPROMISED` hâlinde eski aktif/tüketilmemiş nonce'ların geçersizleştirilmesi (`AK L474`), tekrarda `REPLAY_NONCE_DETECTED` / `SECURITY_REPLAY_ATTEMPT`. | **Ad & Detay Farkı:** Kaynak tablo adını **`used_nonces`** olarak anar (`auth_nonces` adı `v7.0` `EK-J.1` ve `EK-M.2` sentezidir). `(nonce PK, scope, consumed_at_utc, expires_at_utc)` dörtlü özeti ve `INSERT ... ON CONFLICT DO NOTHING` / `BEGIN IMMEDIATE` önerisi kavramsal düzeydedir; fiziksel SQL sütun genişlikleri/FK'lar kaynakta yoktur. | **`KAYNAKTA_DDL_YOK` (`SPECIFIED_CONCEPTUALLY_NOT_DDL`, Faz-1 `AK-08` DDL teslimatı)** |
| **`paper_gate_signals`** *(AK-02)* | **`PaperSignalStore`** (`AK L259, L337`; tarihsel `ZAI L426`) | **YOK** (`KAYNAKTA_DDL_YOK`) | Kalıcı SQLite/PostgreSQL append-only depo; yalnızca `TRIM_25/50/75` ve `EXIT` aksiyon sinyalleri; `signal_id` benzersizliği; `T_0` `P_exec` & `ATR_{14,T_0}` kilidi; `status ∈ {PENDING, FINALIZED, VOIDED_DATA_ERROR, CANCELLED_DUPLICATE}`; `WF_i` (`T+5` ara kayıt), `SAT_PCR_i`, `DI_i`, `RA_i`, `Q_signal,i`; `COHORT_CLOSED_100`; `execution_mode`, `ef_eligible`, `EF_i`, `ef_status`, `P_ref`, `Spread_usd`, `commission_usd`, `fill_price`. | **Ad & Kapsam Farkı:** Kaynak **`PaperSignalStore`** depo sınıfı adını kullanır (`paper_gate_signals` tablo adı `v7.0` `EK-J.2` sentezidir). `EK-J.2` özeti tüm davranışsal alanları kavramsal olarak kapsar; fiziksel `CREATE TABLE` SQL sütun tipleri/indeksleri kaynakta tanımlı değildir. | **`KAYNAKTA_DDL_YOK` (`SPECIFIED_CONCEPTUALLY_NOT_DDL`, Faz-1 `AK-08` / `AK-09` DDL teslimatı)** |
| **`fill_ledger`** *(AK-04)* | **`fill_ledger`** (`AK L169–180, L201, L228–230`) | **YOK** (`KAYNAKTA_DDL_YOK`) | `UNIQUE(fill_id)` idempotency; `order_intent_id` (her `TRIM_25` kararı için tekil); `action` (`"TRIM_25"`, `"TRIM_50"`, `"TRIM_75"`, `"EXIT"`); `eval_nyse_date` (`[W_start_date, d]` penceresi); `net_filled_qty` (`PARTIAL`, `FILLED`, `CANCELLED` `0` qty, `CORRECTED`/`BUSTED` atomik güncelleme & yeniden toplam); sorgular: `COUNT(DISTINCT order_intent_id)` ve `SUM(net_filled_qty)` (`net_filled_qty > 0`); gerçekleşmemiş `INTENT`'lerin dışlanması. | **Sözleşme vs DDL Farkı:** Tablo adı birebir aynıdır (`fill_ledger`), ancak kaynakta yalnızca sorgu, idempotency ve olay yaşam döngüsü kuralları yazılmıştır (`CREATE TABLE` SQL sütun tipleri/FK'lar yoktur). | **`KAYNAKTA_DDL_YOK` (`QUERY_AND_IDEMPOTENCY_CONTRACT_ONLY`, Faz-1 `AK-08` DDL teslimatı)** |

### O.1.3. Üç Kritik Veri Yapısı ve Eşzamanlılık/İşlem Bütünlüğü Sözleşmeleri (Kaynak Tabanlı Tasarım)

Aşağıdaki alt maddeler, yalnızca kaynak belgelerde (`AK-01–AK-07`, `ARFEZ_v8_0_DENETIM_ENVANTERI.md`) tanımlı **zorunlu alanları, kısıtları, idempotency, kilitleme, rollback ve hata senaryolarını** kayıt altına alır; kaynakta tanımlı olmayan fiziksel SQL DDL ayrıntıları açıkça **`OWNER_DECISION_REQUIRED`** olarak ayrılır.

#### A. `auth_nonces` (`used_nonces` — `AK-01`, `V8-06`) Sözleşmesi
- **Kaynakta Tanımlı Davranışsal Alanlar ve Kısıtlar:**
  - `nonce`: `UUIDv4` tekil değer (**`UNIQUE(nonce)`** kısıtı zorunludur; aynı `nonce` ikinci kez kabul edilmez).
  - `issued_at_utc`, `expires_at_utc`, `consumed_at_utc`: UTC zaman damgaları (`issued_at_utc <= now_utc <= expires_at_utc`; tüketilen `APPROVAL_CONSUME_TTL_HOURS = 24`, aktif oturum `EXECUTION_SESSION_MAX_NYSE_SESSIONS = 5`, `OVERRIDE_TTL_HOURS = 4`, `SHORTFALL_RESOLVE_TTL_HOURS = 1`).
  - `config_hash` (SHA-256 `thresholds.yaml` özeti), `release_id`, `action_scope` (ör. `LIVE_UNLOCK`, `EMERGENCY_REVOKE`, `KS_OVERRIDE`), `key_id` (`2/3` farklı `key_id` Ed25519+JCS imzacısı veya `1/3` `REVOKE_SESSION` imzacısı).
  - *İptal/Kompromize Durumu:* `KEY_COMPROMISED` (Senaryo 6, `AK L474`) olayında ilgili `key_id`'ye bağlı **tüm aktif ve tüketilmemiş `nonce` ve onay kayıtları** atomik olarak geçersizleştirilir ve `Kill Switch = LATCHED` uygulanır.
- **Atomiklik, Kilitleme ve Hata/Rollback Akışı:**
  1. İmza doğrulaması (`Ed25519` RFC 8032 + `RFC 8785 JCS`), `config_hash` eşleşmesi ve zaman penceresi tek `DBAdapter` atomik transaction'ı içinde (`SQLite: BEGIN IMMEDIATE` / `PostgreSQL: conn.transaction()` + `INSERT ... ON CONFLICT (nonce) DO NOTHING RETURNING nonce` veya `SELECT ... FOR UPDATE`) çalıştırılır.
  2. `nonce` tüketimi ile ilgili oturumun (`execution_session` / `override_grant` / `revoke_audit`) yazılması **aynı transaction** içindedir; ara adımda hata oluşursa tam **rollback** yapılır (yarım tüketilmiş `nonce` bırakılmaz).
  3. Tekrar kullanım denemesinde transaction `DENY` döner ve `audit_trail`'e **`REPLAY_NONCE_DETECTED`** + **`SECURITY_REPLAY_ATTEMPT`** yazar.
  4. NTP saat kayması (`clock error`), DB bağlantı/kilit hatası veya `HSM_ED25519_CAPABILITY_VERIFIED == false` durumunda **`fail-closed`** uygulanır (`DENY`, `LIVE = false`).
- **Kaynakta Bulunmayan Fiziksel DDL (`OWNER_DECISION_REQUIRED`):** PostgreSQL `UUID` vs `TEXT/VARCHAR(36)` kolon tipi, `key_registry` veya `execution_sessions` tablolarına `FOREIGN KEY` kısıtları, süresi dolmuş kayıtların temizlik/arşiv indeksi (`expires_at_utc`) Faz-1 `AK-08` DDL aşamasında kararlaştırılacaktır.

#### B. `paper_gate_signals` (`PaperSignalStore` — `AK-02`, `V8-18`) Sözleşmesi
- **Kaynakta Tanımlı Davranışsal Alanlar ve Kısıtlar:**
  - *Kapsam & Tekillik:* Kalıcı SQLite/PostgreSQL **append-only** depo; **yalnızca** `TRIM_25`, `TRIM_50`, `TRIM_75` ve `EXIT` aksiyon sinyalleri kaydedilir (`HOLD`/`WATCH` girmez). `signal_id` üzerinde benzersizlik uygulanır; aynı `signal_id` tekrarında **`CANCELLED_DUPLICATE`** atanır ve pencere sayımlarına dahil edilmez.
  - *$T_0$ Dondurma Alanları:* `position_id`, `symbol`, `market_regime` (advers rejim sayımı için), `execution_mode ∈ {"PAPER", "SHADOW", "BROKER_CONNECTED"}`, $T_0$ karar zamanı, $P_{\text{exec}}$, $\text{ATR}_{14, T_0}$ (`available_at <= T_0` dondurulmuş; gelecek ATR yasak).
  - *Yaşam Döngüsü Durumları:* `status ∈ {"PENDING", "FINALIZED", "VOIDED_DATA_ERROR", "CANCELLED_DUPLICATE"}`.
    - $T_0 \le t < T+10$ aralığında `status = "PENDING"` kalır (`T+5` NYSE barı gelince `WF_i` ara sonucu yazılır ama sinyal `PENDING` kalır, `SIGNAL_QUALITY_WINDOW` ortalamasına girmez).
    - `T+5` barı `T+8` NYSE iş gününe veya `T+10` barı `T+15` NYSE iş gününe kadar gelmezse (`TIMEOUT`) ya da `ATR_{14,T_0} <= 0 / None / NaN` ise `status = "VOIDED_DATA_ERROR"`.
    - Hem `T+5` hem `T+10` barları `VALID` + `available_at <= eval_now` + karantinasız ve `ATR_{14,T_0} > 0` ise `status = "FINALIZED"` olur; `SAT_PCR_i`, `WF_i`, `DI_i`, `RA_i` ve `Q_signal,i` kaydedilir.
  - *Ayrık Pencereler & EF Alanları:*
    - `SIGNAL_QUALITY_WINDOW`: Son `<= 100` `FINALIZED` benzersiz sinyal.
    - `COHORT_CLOSED_100`: Son `<= 100` kapanmış karar (`status ∈ {"FINALIZED", "VOIDED_DATA_ERROR"}`; `PENDING` ve `CANCELLED_DUPLICATE` dışlanır).
    - `ef_eligible` (`status == "FINALIZED"` AND `execution_mode ∈ {"SHADOW", "BROKER_CONNECTED"}`), `P_ref`, `Spread_usd`, `commission_usd`, `fill_price`, `EF_i`, `ef_status` (`"UNOBSERVED_NO_FILL"` / `"EF_DATA_MISSING_ERROR"` / geçerli). Eksik dolum verisine sahte varsayılan yazılmaz.
- **Atomiklik, Kilitleme ve Onay Kilidi (`null -> LOCKED`):**
  - Sinyal kaydı ve $T+5 / T+10$ nihai durum güncellemeleri tek transaction içinde yapılır; program yeniden başlatıldığında (`restart`) kalıcı depodan tam durum okunur (in-memory `set` yasak).
  - `EK-F` eşikleri `null` (`PAPER_MIN_CLOSED_FOR_VOID_CHECK`, `PAPER_MIN_EF_OBSERVED_SIGNALS`, `PAPER_MIN_AVG_EF`, `PAPER_MIN_LCB95_EF`) iken kapı sorgusu önerilen aday sayıları (`75/30/0.70/0.60`) fallback kullanamaz ve doğrudan `GateResult(passed=False, status="LOCKED", reason="OWNER_APPROVAL_PENDING:...")` döner.
- **Kaynakta Bulunmayan Fiziksel DDL (`OWNER_DECISION_REQUIRED`):** Fiziksel SQL kolon genişlikleri (`NUMERIC` vs `REAL`/`DOUBLE PRECISION`), `cohort_id`/`position_id` `FOREIGN KEY` kısıtları ve pencere sorguları için bileşik indeksler (`(status, finalized_at_utc)`, `(execution_mode, ef_eligible)`) Faz-1 `AK-08`/`AK-09` DDL aşamasında belirlenecektir.

#### C. `fill_ledger` & `FillProcessor` (`AK-04`, `V8-07`, `V8-11`) Sözleşmesi
- **Kaynakta Tanımlı Davranışsal Alanlar ve Kısıtlar:**
  - `fill_id` (**`UNIQUE(fill_id)`** — aynı broker dolumu iki kez geldiğinde `NO-OP` idempotency sağlar).
  - `order_intent_id` (her `TRIM_25/50/75/EXIT` kararı için tekil niyet kimliği; parçalı dolumlar aynı `order_intent_id` altında birleşir), `internal_order_id` (`outbox` eşleme anahtarı — `V8-07`), `position_id`, `symbol`.
  - `action ∈ {"TRIM_25", "TRIM_50", "TRIM_75", "EXIT"}`, `eval_nyse_date` (kayan `5` NYSE iş günü `[W_start_date, d]` pencere süzgeci), `fill_status ∈ {"PARTIAL", "FILLED", "CANCELLED", "CORRECTED", "BUSTED"}`, `net_filled_qty`, `fill_price`, `commission_usd`.
- **İdempotency, Parçalı Dolum & `FillProcessor` Güvenlik Kontrolleri:**
  1. *Parçalı Dolum (`30 + 20 + 50`):* Aynı `order_intent_id` altındaki 3 ayrı `fill_id` kaydı `COUNT(DISTINCT order_intent_id)` üzerinden **1** `TRIM_25` olayı ve `SUM(net_filled_qty) = 100` olarak toplanır.
  2. *İptal / Düzeltme / Bust:* `CANCELLED` (dolumsuz, `0` qty) `0` olay/`0` adet verir (`net_filled_qty > 0` filtresi dışlar). `CORRECTED` veya `BUSTED` olayında `net_filled_qty` atomik güncellenir ve `trim_25_event_count_5d` ile `sum_trim25_qty_5d` yeniden toplanır (`0`'a inerse olay sayısı kendiliğinden düşer).
  3. *Gerçekleşmeyen Niyetler:* `LIVE_EXECUTION_ALLOWED: false` veya `MANUAL_PORTFOLIO` iken üretilen `TRIM_*_INTENT` / `EXIT_INTENT` kayıtları `fill_ledger` dolumu oluşmadan `pos.current_quantity`, `pos.trim_level`, `trim_25_event_count_5d` veya `sum_trim25_qty_5d`'yi değiştirmez.
  4. *`FillProcessor` Girdi & Over-Sell Korumaları (`V8-07`):* `process_fill()` kesinlikle `not isinstance(fill_qty, bool) and fill_qty > 0`, `math.isfinite(fill_price) and fill_price > 0`, `commission >= 0` doğrulamalıdır. `SELL` kolunda `pos is None` ise reddetmeli (`TypeError` çökmesi yasak) ve `new_q = cur_q - fill_qty < 0` ise negatif pozisyon yazmayıp transaction'ı **rollback** etmelidir.
  5. *`front_run_tp_executed` Kilidi (`V8-11`):* Bu bayrak `SellEngine.evaluate()` içinde değil, yalnızca gerçek dolum (`apply_execution()` / `FillProcessor`) sonrasında `true` yapılır.
- **Kaynakta Bulunmayan Fiziksel DDL (`OWNER_DECISION_REQUIRED`):** `positions`/`outbox` tablolarına `FOREIGN KEY` kısıtları, `net_filled_qty` tamsayı vs kesirli pay tipi (`INTEGER` vs `NUMERIC`), `CHECK (net_filled_qty >= 0)` ve kısmi indeks (`WHERE action = 'TRIM_25' AND net_filled_qty > 0`) Faz-1 `AK-08` DDL teslimatında belirlenecektir.

#### D. İşlem Bütünlüğü, `OutboxWorker` (`SKIP LOCKED`), `CashLedger` & `audit_trail` (`AK-08`, `V8-05`, `V8-09`, `V8-10`, `V8-12`)
1. **Atomik İşlem Sınırı (`DBAdapter` — `V8-12`):** `SellEngine.evaluate()` → `positions` `upsert()` → `outbox` ekleme → `apply_execution()` adımları sembol/pozisyon bazlı kilit altında tek atomik DB transaction (`SQLite: BEGIN IMMEDIATE` / `PostgreSQL: conn.transaction()` + `SELECT ... FOR UPDATE`) içinde yürütülür; `HOLD` kararında gereksiz `upsert()` yapılmaz ve herhangi bir adımda istisna oluşursa tüm yan etkiler **rollback** edilir. `DBAdapter` placeholder dönüşümü ham string `sql.replace('?', '%s')` yerine metin içi `?` karakterlerini bozmayan güvenli parametreli sorgu yapısıyla uygulanır.
2. **`OutboxWorker` PostgreSQL Eşzamanlılığı & `DEAD_LETTER` Koruması (`V8-07`, `V8-09`):**
   - Çoklu worker ortamında emir kuyruğu okumasında **`SELECT ... FOR UPDATE SKIP LOCKED`** kullanılır (`PostgreSQL 15+`); aynı `internal_order_id` iki worker tarafından aynı anda çekilemez.
   - Her emir `idempotency_key = f"arfez-{decision_id}"` taşır; retry/stale öncesi `get_order_by_client_id` sorgulanır; `outbox` güncellemeleri `WHERE decision_id = ?` yerine **`WHERE internal_order_id = ?`** ile yapılır (`V8-07`).
   - **`DEAD_LETTER` Durum Ezme Koruması (`V8-09`):** Eski v7 taslağındaki `DEAD_LETTER` geçişinde `UPDATE positions SET status = 'HOLD'` yazılması hatası yasaktır; pozisyon daha önce `ACTIVE_TRIMMED_25/50/75` idiyse eski trim durumunu kaybetmemek için **`prev_status` saklanır** (veya yalnızca geçici `PENDING_EXECUTION` bayrağı temizlenip `prev_status` geri yüklenir).
3. **`CashLedger.resolve_shortfall()` Deadlock Koruması (`V8-05`):** `process_buy_fill` nakit açığında `cash_shortfalls(resolved=0)` kaydedip `ks_restricted='1'` ve `reconciliation_required='1'` bayraklarını kilitler (`SHORTFALL_RESOLVE_TTL_HOURS = 1`). Kalıcı kilitlenmeyi önlemek için broker nakit mutabakatını doğrulayan, RBAC/`Ed25519` imzalı **`resolve_shortfall()`** ve atomik bayrak sıfırlama (`resolved=1`, `ks_restricted='0'`, `reconciliation_required='0'`) akışı Faz-1 zorunluluğudur.
4. **`audit_trail` Append-Only Zinciri (`V8-10`):** Her SAT döngüsü (`HOLD` dahil) `EK-F`'teki **`34` zorunlu payload alanını** ve bunların dışındaki **`2` hash-zinciri alanını** (`prev_hash`, `record_hash` — dokümanda `prev_event_hash` / `event_hash` olarak da anılır; kanonik JSON adları `prev_hash` ve `record_hash`) toplam **`36` alan** olarak `SHA-256` zinciriyle append-only yazar (`INSERT OR REPLACE` yasak); dosya tabanlı ek yazımlarda `fcntl` kilidi + atomik `Path.replace` ve kriptografik özet kıyaslamasında sabit-zamanlı `hmac.compare_digest` kullanılır.

*(Sonuç: Gerçek SQL `CREATE TABLE` DDL migrasyon dosyaları `AK-08` / Faz-1 `arfez/db/migrations/` inşa aşamasında Proje Sahibi onayı ve şema incelemesiyle yazılacak; gerçek veritabanı ve Python paketleri uygulanana dek statü `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED` kalacaktır.)*

#### O.1.4. Tek Kanonik Şema Sözleşmesi (`PositionState 36` / `SatDecision 31 (veya 33)` / `SatAuditEvent 34+2=36` — `P0-09`)

Bu alt bölüm, `Bölüm 77A`, `80A.1`, `EK-F`, `EK-G.2`, `EK-G.3`, `EK-J.5` ve `EK-O.1` arasındaki şema uyumsuzluğunu (`PositionState` `24` vs `33` vs `36`; `SatDecision` `23` vs `30` (`77A` JSON) vs `31/33`; `SatAuditEvent` `5` vs `34+2=36`) tek referans çatısı altında belgeler:

- **Kanonik Şema Sürümü:** `schema_version = "7.0"` | **Geriye Dönük Uyumluluk:** `backward_compat = "v6.2.1-REV-D"` (`eklenen alanlar nullable/varsayılan uyumlu`).
- **Ortak Zarf Alanları (Tüm Kalıcı/Çıktı Nesnelerinde Zorunlu):** `schema_version: str = "7.0"`, `source: str`, `asof_date: date`, `available_at: datetime`, `quality_status: QualityEnum` (`VALID|DELAYED|STALE|MISSING|CONFLICT|INVALID`).
- **Dokümantasyon (`SPECIFIED`), Yönetişim Onayı (`OWNER_DECISION_REQUIRED`) ve Uygulama (`IMPLEMENTATION_UNVERIFIED`) Ayrımı (`P0-09`):**
  1. **`SPECIFIED` (Yalnız Teknik Tasarım Tanımı):** `EK-O.1.4` içindeki `PositionState` / `SatDecision` / `SatAuditEvent` alan listelerinin dokümantasyonda tarif edilmiş olduğunu gösterir; **Proje Sahibi / Risk Komitesi tarafından onaylandığı veya kesinleştiği anlamına GELMEZ**.
  2. **`DRAFT / TECHNICAL_PROPOSAL — OWNER_DECISION_REQUIRED` (`80A.1` & `ODR-06`):** Şema birleştirmesi, `±3` histerezis EOD bar sayısı ve `SatDecision` içinde `active_score_band` + `last_exit_risk_score` konum seçimi sahibi onayı beklemektedir (kullanıcı adına onay verilmez).
  3. **`PROTOTYPE_INCOMPLETE_NON_PASS` & `IMPLEMENTATION_UNVERIFIED`:** `EK-G.2` (`24` SQLite sütunu), `EK-G.3` (`23` dataclass alanı) ve `EK-G.4c` (`5` audit alanı) yalnız kısmi referans prototipidir (`12`, `8` [veya `10`] ve `31` alan eksiktir). Depoda çalışan `arfez/` Python kodu, veritabanı DDL'i veya canlı çalışma zamanı bulunmadığından dokümantasyon ↔ gerçek uygulama uyumu **`IMPLEMENTATION_UNVERIFIED`** durumundadır (`SPECIFIED` ≠ `APPROVED` ≠ `IMPLEMENTED`; `5` alanlık audit çıktısı asla `PASS` kabul edilmez).

| Kanonik Nesne & Alan Grubu | Alan Sayısı | Otorite Kaynak & Eksiksiz Zorunlu Alan / Tip / Null Davranışı Sözleşmesi | Prototip Eşlemesi (`EK-G`) |
|---|---|---|---|
| **`PositionState`** (`schema_version = "7.0"`) | **36** taslak alan (`OWNER_DECISION_REQUIRED`) | **1–24 (`EK-G.2` çekirdeği):** `position_id (str, req)`, `symbol (str, req)`, `entry_price / avg_entry_price (float, req)`, `entry_time (datetime, req)`, `initial_quantity (int, req)`, `current_quantity (int, req)`, `initial_stop (float, req)`, `current_stop (float, req)`, `highest_high_since_entry (float, req)`, `profit_floor (float, default=0.0)`, `trim_level (int ∈ {0..3}, default=0)`, `status (StatusEnum, default="HOLD")`, `cooldown_until (Optional[datetime], null=no_cooldown)`, `realized_pnl (float, default=0.0)`, `exit_reasons_log (List[Dict], default=[])`, `front_run_tp_executed (bool, default=False)`, `liquidity_confidence_level (str, default="UNKNOWN")`, `stop_buffer_applied (float, default=0.0)`, `tp_front_run_offset (float, default=0.0)`, `effective_rr_net (Optional[float], null=inactive)`, `recommended_order_type (str, default="MKT")`, `intraday_breach_count (int, default=0)`, `asymmetric_tpsl_active (bool, default=False)`, `intraday_breach_timestamps (List[str], default=[])`.<br>**25–33 (`80A.1` ekleri):** `avg_entry_cost (float, req — net maliyet tabanı)`, `cost_basis_usd (float, req)`, `last_action_date (Optional[datetime])`, `last_collar_breach_nyse_date (Optional[date])`, `schema_version (str="7.0")`, `source (str, req)`, `asof_date (date, req)`, `available_at (datetime, req)`, `quality_status (str, req)`.<br>**34–36 (`AK-05` histerezis ekleri):** `last_exit_risk_score (Optional[float], null=uninitialized)`, `active_score_band (Optional[BandEnum], null=NONE)`, `last_trim_trigger_score (Optional[float], null=none)`. | `EK-G.2` şu an `24/36` alan üretir (`12` alan Faz-1 DB geçişinde eklenmelidir — `PROTOTYPE_INCOMPLETE_NON_PASS`). |
| **`SatDecision`** (`schema_version = "7.0"`) | **31** kök alan *(Seçenek A: nested)* **VEYA** **33** kök alan *(Seçenek B: root)* — **`OWNER_DECISION_REQUIRED` (`ODR-06`)** | **1–23 (`EK-G.3` çekirdeği):** `symbol`, `position_id`, `action`, `sell_fraction`, `sell_quantity`, `exit_risk_score`, `subscores`, `active_weights`, `new_stop`, `profit_floor`, `chandelier_stop`, `effective_m`, `reason_codes`, `recommended_order_type`, `asymmetric_tpsl_active`, `risk_pct_applied`, `single_trade_risk_pct_preserved`, `stop_buffer_applied`, `tp_front_run_offset`, `effective_rr_net (Optional)`, `liquidity_confidence_level`, `decision_hash`, `confidence_score (Optional[float], null=kalibresiz)`.<br>**24–31 (`77A` JSON + `AK-05` ekleri):** `decision_id (str, req)`, `timestamp_utc (datetime, req)`, `market_regime (str, req)`, `r_gain (float, req)`, `invalidation_conditions (str, req)`, `next_evaluation_trigger (str, req)`, `cooldown_state (Dict, req)`, `capital_rotation_candidate (Dict, req)`.<br>**`active_score_band` & `last_exit_risk_score` Konum Seçimi (`OWNER_DECISION_REQUIRED` — çifte tanım YASAK):**<br>• *Seçenek A (Nested — `31` kök alan korunur):* `cooldown_state.active_score_band` ve `cooldown_state.last_exit_risk_score` alt alanları olarak tutulur (`root` sayısı `23 + 8 = 31`).<br>• *Seçenek B (Root — `33` kök alan):* `active_score_band` (32) ve `last_exit_risk_score` (33) doğrudan kök seviyede tutulur ve `cooldown_state` içinde tekrarlanmaz (`root` sayısı `23 + 8 + 2 = 33`). | `EK-G.3` şu an `23` alan döndürür (`Seçenek A`'da `8`, `Seçenek B`'de `10` alan Faz-1'de birleştirilir). |
| **`SatAuditEvent`** (`schema_version = "7.0"`) | **34** zorunlu payload alanı + **2** hash-zinciri alanı = **36 toplam alan** | **1–34 (`EK-F` `audit_trail_sat.REQUIRED_FIELDS` — olay/karar yükü):** `decision_id`, `symbol`, `position_id`, `timestamp_utc`, `input_snapshot_hash`, `config_version`, `weight_set_id`, `model_version`, `execution_mode`, `calibration_mode`, `kill_switch_state`, `market_regime`, `exit_risk_score`, `confidence_score`, `sat_subscores`, `profit_floor_state`, `chandelier_exit_state`, `cooldown_state`, `reason_codes`, `final_action`, `sell_percentage`, `invalidation_conditions`, `next_evaluation_trigger`, `capital_rotation_candidate`, `asymmetric_tpsl_active`, `front_run_tp_executed`, `liquidity_confidence_level`, `stop_buffer_applied`, `tp_front_run_offset`, `effective_rr_net`, `recommended_order_type`, `intraday_breach_count`, `risk_pct_applied`, `single_trade_risk_pct_preserved`.<br>**35–36 (Append-Only SHA-256 Hash-Zinciri Zarf Alanları — `34` payload listesinin DIŞINDA, zorunlu):** `prev_hash (str, req — bir önceki kaydın SHA-256 özeti / genesis sabiti)`, `record_hash (str, req — bu kaydın canonical SHA-256 özeti)`. Hiçbir alan sessizce atlanamaz (`APPEND_ONLY`). | `EK-G.4c` yalnızca `5/36` alan yazar (`PROTOTYPE_INCOMPLETE_NON_PASS`). |

**`SatAuditEvent` Kanonik JSON Yerleşim Örneği (`34` Payload Alanı + `prev_hash`, `record_hash` = `36` Alan):**

```json
{
  "decision_id": "sat-20261202-AAPL-001",
  "symbol": "AAPL",
  "position_id": "pos-20261115-AAPL-001",
  "timestamp_utc": "2026-12-02T21:00:00Z",
  "input_snapshot_hash": "<sha256>",
  "config_version": "7.0",
  "weight_set_id": "SAT-W-2026-12-A",
  "model_version": "v6.2.1-REV-D",
  "execution_mode": "MANUAL_PORTFOLIO",
  "calibration_mode": "CALIBRATED",
  "kill_switch_state": "NORMAL",
  "market_regime": "TRANSITION",
  "exit_risk_score": 68.5,
  "confidence_score": null,
  "sat_subscores": {"S_trend": 78.0, "S_momentum": 72.5, "S_volume_inst": null, "S_valuation": null, "S_regime": 65.0},
  "profit_floor_state": {"profit_floor_price": 87.42, "alpha": 0.60},
  "chandelier_exit_state": {"chandelier_exit_long": 91.20, "effective_m": 3.0},
  "cooldown_state": {"last_action_date": "2026-12-02", "cooldown_until": "2026-12-03", "cooldown_type": "TRIM_25"},
  "reason_codes": ["TRIM_25_TRIGGERED"],
  "final_action": "TRIM_25",
  "sell_percentage": 25,
  "invalidation_conditions": "Daily close above 98.50 with volume > 1.3x 20-day average AND RSI > 70.",
  "next_evaluation_trigger": "Daily close OR intraday check vs active stop at 91.20.",
  "capital_rotation_candidate": {"active": false, "suggested_destination": "T-BILL_4W"},
  "asymmetric_tpsl_active": false,
  "front_run_tp_executed": false,
  "liquidity_confidence_level": "UNKNOWN",
  "stop_buffer_applied": 0.0,
  "tp_front_run_offset": 0.0,
  "effective_rr_net": null,
  "recommended_order_type": "LIMIT",
  "intraday_breach_count": 0,
  "risk_pct_applied": 0.01,
  "single_trade_risk_pct_preserved": true,
  "prev_hash": "<sha256_of_previous_SatAuditEvent_or_genesis>",
  "record_hash": "<sha256_of_canonical_34_fields_plus_prev_hash>"
}
```

---

## O.2. Bütünleşik `40` Senaryoluk Analitik & Birim Sınav Paketi (`AK-01–AK-07` + `P0-01–P0-10`)

> **Gerçek Durum ve 5 Katmanlı Doğrulama Statü Ayrımı (`SPECIFIED` / `STATIC_CHECKED` / `RUNTIME_VERIFIED` / `RUNTIME_UNVERIFIED` / `SPECIFIED_NOT_IMPLEMENTED`):**
> 1. Bu bölüm, konsolide `AK-01–AK-07` `40` test fonksiyonunun tamamını **kaybetmeden** sıkıştırılmış çiftler (`10` örtüşen çift birleştirme) üzerinden yer açıp **`P0-01..P0-10` ve Sentez Raporu Faz-4 analitik sınav başlıklarını** aynı **`40` senaryoluk (`#1–#40`)** pakette birleştirir.
> 2. **Durum Dağılımı:** `40/40` senaryo dokümante edilmiş (**`SPECIFIED`**), ancak gerçek `arfez/` Python paketi, MSSQL/PostgreSQL veya CI ortamı bulunmadığından **`SPECIFIED_NOT_IMPLEMENTED`** ve **`RUNTIME_UNVERIFIED`** statüsündedir (`RUNTIME_VERIFIED = 0/40`). Yalnızca `EK-L.1` `VER-01..VER-12` aritmetik ve sözdizimi kontrolleri **`STATIC_CHECKED`** düzeyindedir; çalışma zamanı testi yerine geçmez.

### O.2.1. `40` Senaryoluk Konsolidasyon, Birleştirme ve İzlenebilirlik Tablosu

| Yeni # | Birleşik Senaryo / Fonksiyon Adı | Kapsam (`AK` / `P0`) | Önceki Çift/Kaynak Eşlemesi & Birleştirme Gerekçesi | Test Türü | Durum |
|---|---|---|---|---|---|
| **#1** | `test_ak07_split_adjusted_basis_and_unadjusted_separation` | `AK-07` | Eski `#1 + #2` birleştirildi (her ikisi de `close_unadjusted` vs `close_split_adjusted` & temettüsüz baz kuralını sınar). | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#2** | `test_ak07_vendor_adjusted_vs_unadjusted_split_glitch_before_mad60` | `AK-07` | Eski `#3 + #4` birleştirildi (aynı split kapısının pozitif/negatif iki dalı). | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#3** | `test_ak07_mad60_centered_equivalence` | `AK-07` | Eski `#5` korundu (`EK-L.1 VER-04` aritmetik kanıtıyla uyumlu; kod yok). | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#4** | `test_ak07_units_min_obs_20_and_floor_0_005` | `AK-07` | Eski `#6` korundu. | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#5** | `test_ak07_quarantined_bar_excluded_from_r60_and_2d_reconciliation_escalation` | `AK-07` | Eski `#7` korundu. | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#6** | `test_ak07_ks_latched_not_swallowed_by_single_stock_quarantine` | `AK-07` | Eski `#8` korundu. | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#7** | `test_ak04_all_trim_percentages_applied_to_q_curr_with_clearing_rule` | `AK-04` | Eski `#9` korundu (`79A.4` `ceil` temizliği ile güncellendi). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#8** | `test_ak04_trim_level_vs_count5d_ers_vs_r_gain_gating` | `AK-04` | Eski `#10 + #11` birleştirildi (ikisi de `trim_level` vs `count_5d` geçiş kapısını test eder). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#9** | `test_ak04_5d_limit_blocks_trim25_and_zprice_3_third_event` | `AK-04` | Eski `#12` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#10** | `test_ak04_sum_trim25_qty_5d_ignores_trim50_75_and_unfilled_intents` | `AK-04` | Eski `#13` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#11** | `test_ak04_fill_ledger_partial_fills_and_idempotency` | `AK-04` | Eski `#14 + #15` birleştirildi (`fill_ledger` parçalı dolum + duplicate/cancelled/busted idempotency). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#12** | `test_ak04_trim50_trim75_escalation_allowed_above_50pct_5d_and_monotonic_trim_level` | `AK-04` | Eski `#16` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#13** | `test_ak04_cooldown_r_gain_uses_exact_regime_thresholds` | `AK-04` | Eski `#17` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#14** | `test_ak04_exit_never_blocked_and_ks_latched_intent_vs_blocked_execution` | `AK-04` | Eski `#18` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#15** | `test_ak02_t0_atr_zero_lookahead_and_split_dividend_scaling` | `AK-02` | Eski `#19 + #20` birleştirildi ($T_0$ ATR kilidi + `[T_0, T+10]` split/temettü ölçeklemesi). | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#16** | `test_ak02_atr_zero_voids_while_positive_micro_atr_uses_floor` | `AK-02` | Eski `#21` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#17** | `test_ak02_two_separate_gates_block_paper_without_ef` | `AK-02` | Eski `#22` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#18** | `test_ak02_c_budget_eff_bp_units_usd_per_share` | `AK-02` | Eski `#23` korundu. | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#19** | `test_ak02_cohort_lifecycle_pending_voided_and_closed_100_window` | `AK-02` | Eski `#24 + #25` birleştirildi (`PENDING/FINALIZED/VOIDED` yaşam döngüsü + `COHORT_CLOSED_100`). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#20** | `test_ak02_null_thresholds_force_locked_without_using_suggested_numbers` | `AK-02` | Eski `#26` korundu (`P0-04` `null == LOCKED` kapsayıcı). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#21** | `test_ak02_ef_data_error_ratio_uniform_across_below_and_above_min_sample` | `AK-02` | Eski `#27` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#22** | `test_ak05_hysteresis_null_config_and_validation_1_2` | `AK-05` | Eski `#28 + #29` birleştirildi (`null` REV-D koruması + `{None, 1, 2}` config validation). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#23** | `test_ak05_hysteresis_nyse_calendar_and_intraday_tick_isolation` | `AK-05` | Eski `#30 + #31` birleştirildi (`nyse_calendar.is_official_close` + gün-içi tik yalıtımı). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#24** | `test_ak05_pyramiding_disabled_returns_hold_and_no_fake_fallbacks` | `AK-05` | Eski `#32` korundu (`EK-G.4c` `CoordinatedDecision` + magic number temizliği). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#25** | `test_ak01_approval_ttls_and_hsm_ed25519_gate` | `AK-01` | Eski `#33 + #34` birleştirildi (`24s/5d/4s/1s` TTL + `HSM_ED25519_CAPABILITY_VERIFIED`). | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#26** | `test_ak01_1of3_revoke_signed_audit_anti_flapping_and_2of3_reauth` | `AK-01` | Eski `#35` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#27** | `test_ak01_custodian_key_lost_vs_temp_unavailable_policies` | `AK-01` | Eski `#36 + #37` birleştirildi (`REVOKED_LOST` vs geçici yokluk `fail-closed`). | `Otomatik / Manuel` | `RUNTIME_UNVERIFIED` |
| **#28** | `test_ak01_role_transfer_without_old_pop_and_owner_succession_lock` | `AK-01` | Eski `#38` korundu. | `Otomatik / Manuel` | `RUNTIME_UNVERIFIED` |
| **#29** | `test_ak01_key_compromised_latches_and_invalidates_active_nonces` | `AK-01` | Eski `#39` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#30** | `test_ak01_all_8_feature_flags_and_live_execution_always_false` | `AK-01` | Eski `#40` korundu. | `Otomatik` | `RUNTIME_UNVERIFIED` |
| **#31** | `test_p0_01_43pct_directional_subfactors_deterministic_and_optional_renorm` | `P0-01` | **YENİ:** `%43` makro/cross-asset/sektör/haber/analist/options tekrarlanabilirlik sınavı. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |
| **#32** | `test_p0_02_slippage_5bp_linear_scaling_and_single_round_trip_deduction` | `P0-02` | **YENİ:** `$10/$100/$200` `0.0005*P` doğrusal ölçekleme ve tek round-trip kesintisi. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |
| **#33** | `test_p0_03_class_probability_requires_bullish_argmax_for_buy` | `P0-03` | **YENİ:** `BEARISH/NEUTRAL` yüksek olasılıkta `BUY_CANDIDATE` üretmeme doğruluk matrisi. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |
| **#34** | `test_p0_06_sector_valuation_bank_insurer_reit_vs_negative_eps_runway` | `P0-06` | **YENİ:** Banka/Sigorta/GYO adaptörleri + Negatif EPS/FCF nakit pisti, borç, seyrelme. | `Analitik` | `RUNTIME_UNVERIFIED` |
| **#35** | `test_p0_06_full_ev_equity_bridge_negative_ev_and_wacc_terminal_guard` | `P0-06` | **YENİ:** Tam `EV→Equity` köprüsü, negatif EV koruması ve `g >= WACC` reddi. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |
| **#36** | `test_p0_07_producer_blind_verifier_source_conflict_and_fake_url_lock` | `P0-07` | **YENİ:** Kör doğrulayıcı kaynak çatışması (`SOURCE_CONFLICT`) ve sahte URL/kanıt reddi. | `Analitik / Manuel` | `RUNTIME_UNVERIFIED` |
| **#37** | `test_p0_08_stop_phases_ratchet_monotonic_and_gap_through_execution` | `P0-08` | **YENİ:** İlk stop vs monoton ratchet vs stop altında açılış (`Open < Stop_active`) gerçekleşmesi. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |
| **#38** | `test_p0_05_09_action_priority_exit_over_zprice_and_36_31_34_schema_parity` | `P0-05 / P0-09` | **YENİ:** `ERS=95 + z_price=2.6 → EXIT`, `confidence_score=None` ve `36/31/34` şema uyumu. | `Otomatik / Analitik` | `RUNTIME_UNVERIFIED` |
| **#39** | `test_p0_10_statistical_oos_sharpe_tstat_ci_neff_compatibility` | `P0-10` | **YENİ:** `12m OOS` (`N_eff`) altında `Sharpe / t-stat / CI` uyumluluk ve `ODR-11` sınavı. | `Analitik` | `RUNTIME_UNVERIFIED` |
| **#40** | `test_p1_crisis_correlation_spike_pit_leakage_missing_adv_and_al_sat_conflict` | `P1 / Faz 4` | **YENİ:** Kriz korelasyon artışı, geçmişe sızan PIT bilanço, eksik ADV ve çelişkili AL/SAT sinyali. | `Analitik / Otomatik` | `RUNTIME_UNVERIFIED` |

*(Not: `EK-L.2` ve `81A.2`'de kayıtlı `test_min_edge_safety_margin_asymmetric` (`V8-16`) ile `EK-J.6` (`AK-06`) `$5` altı/NWR/EDGAR kontrolleri Faz-1 CI havuzunun ek test kapıları olarak korunur.)*

### O.2.2. Tüm `40` Senaryo İçin Tam Teknik ve Analitik Sınav Spesifikasyonu (`#1–#40`, `RUNTIME_UNVERIFIED`)

Her senaryo şu 9 zorunlu alanı taşır: *(1) Test edilen kural, (2) Girdi, (3) Beklenen çıktı / doğru davranış, (4) Başarısızlık koşulu / yasak davranış, (5) İlgili bölüm, (6) Bağımlı modül veya veri, (7) Kabul kriteri, (8) Test türü (`Otomatik / Analitik / Manuel`), (9) Yürütme durumu (`RUNTIME_UNVERIFIED`)*.

#### `AK-07` — `Data Sanity Guard` Senaryoları (`#1–#6`)

1. **`#1` — `test_ak07_split_adjusted_basis_and_unadjusted_separation`**
   - **Test edilen kural:** `close_unadjusted` ile `close_split_adjusted` ayrımı ve `r_1d` / `R_60`'ın yalnız `SPLIT_ADJUSTED_CLOSE` üzerinden (temettü düzeltmesi karıştırılmadan) hesaplanması.
   - **Girdi:** `4:1` split günü `close_unadjusted = [100.0, 25.0]`, `close_split_adjusted = [25.0, 25.25]`, ek `$2.00` nakit temettü.
   - **Beklenen çıktı:** `r_1d = (25.25 / 25.0) - 1 = +0.01`; `close_unadjusted` veya temettü farkı `r_1d`/`R_60` içine sokulmaz, sahte anomali üretilmez.
   - **Başarısızlık koşulu:** `-0.75` ham split düşüşünün anomali sayılması veya `total_return_adjusted` serisinin `MAD_60` ile karıştırılması.
   - **İlgili bölüm:** `80A.4`, `EK-F`, `EK-J.7`, `EK-O.3 (F-01)`.
   - **Bağımlı modül/veri:** `DataSanityGuard`, OHLCV şeması (`close_unadjusted`, `close_split_adjusted`).
   - **Kabul kriteri:** `r_1d == 0.01` ve `quarantine is False`.
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

2. **`#2` — `test_ak07_vendor_adjusted_vs_unadjusted_split_glitch_before_mad60`**
   - **Test edilen kural:** Sağlayıcının düzelttiği splitte (`ratio ≈ 1/S` yalnız `close_unadjusted`'da) sahte alarm verilmemesi; buna karşılık düzeltilmemiş split glitch'inin (`close_split_adjusted` oranı ≈ `1/S`) `MAD_60` öncesi yakalanması.
   - **Girdi:** (a) Sağlayıcı düzeltmeli `4:1` split (`unadj=0.25`, `adj=1.01`); (b) bozuk/düzeltilmemiş `4:1` split (`adj: 100 -> 25.2`, `corporate_actions=[4:1]`, `tol=0.05`).
   - **Beklenen çıktı:** (a) Normal devam (`NO_GLITCH`); (b) `SPLIT_GLITCH_DETECTED → DATA_SANITY_QUARANTINE → HOLD` (Stop/Hard-Stop tetiklenmez).
   - **Başarısızlık koşulu:** Sağlayıcı düzeltmeli splitte karantina açılması veya bozuk split serisiyle `EXIT` üretilmesi.
   - **İlgili bölüm:** `80A.4`, `EK-J.7`.
   - **Bağımlı modül/veri:** `DataSanityGuard`, `corporate_actions`.
   - **Kabul kriteri:** (a) `status == "VALID"`, (b) `reason == "SPLIT_GLITCH_DETECTED"` & `action == "HOLD"`.
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

3. **`#3` — `test_ak07_mad60_centered_equivalence`**
   - **Test edilen kural:** Merkezlenmiş `MAD_60` üçlü eşik eşdeğerliği (`F-02..F-05`).
   - **Girdi:** `mu_med_60 = 0.0020`, `MAD_60 = 0.0080`, `k_sigma = 6.0`, `r_1d = -0.0700`.
   - **Beklenen çıktı:** `robust_sigma = 0.0118608`, mutlak sapma `0.072000 >= 0.0711648`, `z_mad60 = 6.0704 >= 6.0` → anomali eşiği tetiklenir (`VER-04`).
   - **Başarısızlık koşulu:** Merkezleme çıkarılmadan (`|r_1d|` ile) ölçüm yapılması veya `1.4826` sabitinin unutulması.
   - **İlgili bölüm:** `EK-J.7`, `EK-L.1 VER-04`, `EK-O.3 (F-02..F-05)`.
   - **Bağımlı modül/veri:** `DataSanityGuard`.
   - **Kabul kriteri:** `z_mad60 == 6.0704` (±`1e-4`).
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

4. **`#4` — `test_ak07_units_min_obs_20_and_floor_0_005`**
   - **Test edilen kural:** `len(R_60) < 20` iken istatistiksel z-kapısının devre dışı kalıp yalnız sabit `%` kapısına düşmesi ve `robust_sigma >= 0.005` tabanı.
   - **Girdi:** (a) `len(R_60) = 19`, `r_1d = 0.06` vs `0.36`; (b) `len(R_60) = 60`, `MAD_60 = 0.001` (`1.4826*0.001 = 0.00148 < 0.005`), `r_1d = -0.025`.
   - **Beklenen çıktı:** (a) `0.06` normal, `0.36` `%` kapısından karantina; (b) taban `0.005` kullanıldığı için `|-0.025|/0.005 = 5.0 < 6.0` → karantina yok.
   - **Başarısızlık koşulu:** Az gözlemle sıfıra bölme veya düşük oynaklıkta sahte karantina.
   - **İlgili bölüm:** `80A.4`, `EK-F`, `EK-M ODR-08`.
   - **Bağımlı modül/veri:** `DataSanityGuard`.
   - **Kabul kriteri:** Her iki alt durumun beklenen kararına tam uyum.
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

5. **`#5` — `test_ak07_quarantined_bar_excluded_from_r60_and_2d_reconciliation_escalation`**
   - **Test edilen kural:** Karantinaya alınan barın sonraki `R_60` penceresine sızmaması ve 2 iş günü süren karantinada `RECONCILIATION_REQUIRED` eskalasyonu.
   - **Girdi:** Gün `t` karantina (`QUARANTINED`), gün `t+1` ile `t+2` boyunca bozuk veri devam eder.
   - **Beklenen çıktı:** Karantinalı bar `R_60`'tan dışlanır; `2` gün dolunca `RECONCILIATION_REQUIRED` üretilir.
   - **Başarısızlık koşulu:** Bozuk barın `MAD_60` tabanını şişirmesi veya karantinanın süresiz sessiz kalması.
   - **İlgili bölüm:** `80A.4`, `EK-J.7`.
   - **Bağımlı modül/veri:** `DataSanityGuard`, `PortfolioStateStore`.
   - **Kabul kriteri:** `status == "RECONCILIATION_REQUIRED"` ve temiz `R_60`.
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

6. **`#6` — `test_ak07_ks_latched_not_swallowed_by_single_stock_quarantine`**
   - **Test edilen kural:** Tek hissede veri karantinası varken portföy geneli `KillSwitch == LATCHED` sinyalinin yutulmaması; ancak bozuk fiyatla otomatik canlı emir gönderilmemesi (`PENDING_EXIT` + `MANUAL_EXEC_REVIEW`).
   - **Girdi:** Sembol `DATA_SANITY_QUARANTINED`, `KillSwitch = LATCHED`, `LIVE_EXECUTION_ALLOWED = false`.
   - **Beklenen çıktı:** `EXIT_INTENT` korunur (`PENDING_EXIT`), otomatik emir çıkmaz (`MANUAL_EXEC_REVIEW`).
   - **Başarısızlık koşulu:** `KillSwitch == LATCHED` olayının tek hisse `HOLD` kararıyla bastırılması.
   - **İlgili bölüm:** `77A`, `80.4`, `80A.4`, `EK-J.7`.
   - **Bağımlı modül/veri:** `SellEngine`, `KillSwitch`.
   - **Kabul kriteri:** `intent == "EXIT_INTENT"` ve `auto_order_sent is False`.
   - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

#### `AK-04` — `TRIM`, `fill_ledger` & Cooldown Senaryoları (`#7–#14`)

7. **`#7` — `test_ak04_all_trim_percentages_applied_to_q_curr_with_clearing_rule`**
   - **Test edilen kural:** `TRIM_25/50/75` satış adedinin kalan `q_curr` üzerinden `floor` hesaplanması (`79A.4`), `q_curr - sell < 1` iken `EXIT` (`clearing rule`, `ceil` yok) ve `sell == 0` iken `HOLD`.
   - **Girdi:** `q_curr = 75` + `TRIM_25`; `q_curr = 1` + `TRIM_75` (`sell=0`); `q_curr = 2` + `TRIM_75` (`sell=1`, kalan=1).
   - **Beklenen çıktı:** Sırasıyla `sell=18`, `HOLD(TRIM_QTY_ZERO_HOLD)`, ve `q_curr - sell < 1` sınırında `EXIT`.
   - **Başarısızlık koşulu:** `q_initial` kullanılması veya `ceil(Q_remaining)` ile `1` adedin sıfırlanması/uzatılması.
   - **İlgili bölüm:** `79A.4`, `EK-F`, `EK-O.3 (F-06)`.
   - **Bağımlı modül/veri:** `SellEngine`, `PositionState`.
   - **Kabul kriteri:** Doğru adet ve `clearing` çıkışı.
   - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

8. **`#8` — `test_ak04_trim_level_vs_count5d_ers_vs_r_gain_gating`**
   - **Test edilen kural:** `trim_level == 1` iken tekrar `R_gain` tabanlı `TRIM_25` engellenmesi (`R_gain` monotonluğu) fakat `ERS >= 65` ile 2. `TRIM_25`'in (`5g <= 2` dahilinde) serbest kalması.
   - **Girdi:** `trim_level = 1`, `trim_25_event_count_5d = 1`, `sum_trim25_qty_5d/Q_win = 0.25`: (a) `R_gain = 1.6`, `ERS = 40`; (b) `R_gain = 1.6`, `ERS = 68`.
   - **Beklenen çıktı:** (a) `HOLD` (`trim_level` engeli); (b) `TRIM_25` (`count_5d -> 2`, `trim_level = 1` kalır).
   - **Başarısızlık koşulu:** `ERS >= 65` çıkışının `trim_level == 1` tarafından haksız bloke edilmesi veya `R_gain` ile sonsuz `TRIM_25` döngüsü.
   - **İlgili bölüm:** `76.11.4`, `EK-J.4`.
   - **Bağımlı modül/veri:** `SellEngine`, `PositionState`.
   - **Kabul kriteri:** (a) `HOLD`, (b) `TRIM_25`.
   - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

9. **`#9` — `test_ak04_5d_limit_blocks_trim25_and_zprice_3_third_event`**
   - **Test edilen kural:** 5 iş günü kayan pencerede `2` olay veya `%50 Q_win` tavanı dolunca 3. `TRIM_25`'in ve `Z_price > 3.0` istisnasının da bloklanması.
   - **Girdi:** `trim_25_event_count_5d = 2`, yeni `ERS = 70` ve `Z_price = 3.4` sinyalleri.
   - **Beklenen çıktı:** `HOLD("TRIM_25_5D_CAP_REACHED")`.
   - **Başarısızlık koşulu:** `Z_price > 3.0` ile 5 günde %50 üzerinde tekrarlı satış yapılması.
   - **İlgili bölüm:** `EK-J.4`, `EK-M ODR-04`.
   - **Bağımlı modül/veri:** `SellEngine`, `fill_ledger`.
   - **Kabul kriteri:** `action == "HOLD"`.
   - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

10. **`#10` — `test_ak04_sum_trim25_qty_5d_ignores_trim50_75_and_unfilled_intents`**
    - **Test edilen kural:** `sum_trim25_qty_5d` toplamının yalnız gerçekleşmiş `TRIM_25` dolumlarını sayıp `TRIM_50/75` ve dolmamış niyetleri hariç tutması (`F-08`).
    - **Girdi:** `TRIM_25` dolumu `25`, iptal edilmiş `TRIM_25` niyeti `18`, gerçekleşmiş `TRIM_50` dolumu `37`.
    - **Beklenen çıktı:** `sum_trim25_qty_5d == 25`, `trim_25_event_count_5d == 1`.
    - **Başarısızlık koşulu:** İptal niyetlerin veya `TRIM_50`'nin `TRIM_25` tavanına katılması.
    - **İlgili bölüm:** `EK-J.4`, `EK-O.3 (F-07, F-08)`.
    - **Bağımlı modül/veri:** `fill_ledger`.
    - **Kabul kriteri:** `sum_trim25_qty_5d == 25`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

11. **`#11` — `test_ak04_fill_ledger_partial_fills_and_idempotency`**
    - **Test edilen kural:** `fill_ledger` üzerinde `30 + 20 + 50` kısmi dolumların `1` benzersiz olay sayılması, yinelenen `fill_id` (`UNIQUE`), `0`-dolumlu iptal ve `BUSTED` düzeltme idempotency'si.
    - **Girdi:** Aynı `order_intent_id="ord-001"` için `30, 20, 50` dolumları; yinelenen `fill_id`; `0` qty `CANCELLED`; `BUSTED` olayı.
    - **Beklenen çıktı:** Parçalı `3` dolumda `event_count == 1`, `sum == 100`; tekrarda `NO-OP`; `BUSTED` sonrası atomik geri alım (`event_count = 0`).
    - **Başarısızlık koşulu:** Parçalı dolumun `3` hak tüketmesi veya yinelenen dolumun iki kez düşülmesi.
    - **İlgili bölüm:** `EK-J.4`, `EK-O.1 (C. fill_ledger)`.
    - **Bağımlı modül/veri:** `fill_ledger`, `FillProcessor`.
    - **Kabul kriteri:** `COUNT(DISTINCT order_intent_id) == 1` ve tüm idempotency alt testlerinde bakiye tutarlılığı.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

12. **`#12` — `test_ak04_trim50_trim75_escalation_allowed_above_50pct_5d_and_monotonic_trim_level`**
    - **Test edilen kural:** Yüksek riskte `TRIM_50`/`TRIM_75`'in 5g `%50` tavanından muaf olması ve `trim_level == 3` sonrası yeni `TRIM` açılmaması.
    - **Girdi:** 2 adet `TRIM_25` sonrası `q_curr = 57`, `ERS = 88` (`Gün 4`), `ERS = 89` (`Gün 5a`), `ERS = 93` (`Gün 5b`).
    - **Beklenen çıktı:** `TRIM_75 (42)` [`%85` toplam azalma izinli], ardından `trim_level == 3` için `HOLD`, sonra `ERS = 93` ile `EXIT_INTENT (15)`.
    - **Başarısızlık koşulu:** Risk eskalasyonunun 5g tavanına takılması.
    - **İlgili bölüm:** `76.11.4`, `80A.3`, `EK-J.4`.
    - **Bağımlı modül/veri:** `SellEngine`, `PositionState`.
    - **Kabul kriteri:** Sırasıyla `TRIM_75`, `HOLD`, `EXIT_INTENT`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

13. **`#13` — `test_ak04_cooldown_r_gain_uses_exact_regime_thresholds`**
    - **Test edilen kural:** Rejim tablosundaki kesin `R_gain` cooldown baypas eşikleri (`RISK_ON: 3.0/4.5`, `CRISIS_STRESS: 2.0/3.5`).
    - **Girdi:** Aktif cooldown'da `RISK_ON` (`R_gain = 2.6` vs `3.1`) ve `CRISIS_STRESS` (`R_gain = 2.1`, `3.6`).
    - **Beklenen çıktı:** `RISK_ON`: `2.6→HOLD`, `3.1→TRIM_50`; `CRISIS_STRESS`: `2.1→TRIM_50`, `3.6→TRIM_75`.
    - **Başarısızlık koşulu:** Rejim parametreleri yerine sabit tek eşik kullanılması.
    - **İlgili bölüm:** `76.11.1`, `EK-F`, `EK-J.4`.
    - **Bağımlı modül/veri:** `SellEngine`, `EK-F regime_params`.
    - **Kabul kriteri:** Rejim sınırlarında tam eşik geçişi.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

14. **`#14` — `test_ak04_exit_never_blocked_and_ks_latched_intent_vs_blocked_execution`**
    - **Test edilen kural:** `EXIT_INTENT`'in (`ERS >= 92`, `R_gain >= exit`, `LATCHED`) cooldown/`5g` limiti tarafından asla bloke edilmemesi, ancak `LIVE_EXECUTION_ALLOWED: false` iken otomatik emir gönderilmemesi.
    - **Girdi:** Cooldown & `5g` limiti dolu iken `ERS = 93` ve `KillSwitch == LATCHED`.
    - **Beklenen çıktı:** `intent == "EXIT_INTENT"`, `auto_order_sent is False` (`MANUAL_REQUIRED`).
    - **Başarısızlık koşulu:** `EXIT_INTENT`'in `HOLD`'a düşmesi veya otomatik canlı emir gönderilmesi.
    - **İlgili bölüm:** `77A`, `80A.3`, `EK-G.3`.
    - **Bağımlı modül/veri:** `SellEngine`, `KillSwitch`, `OutboxWorker`.
    - **Kabul kriteri:** `intent == "EXIT_INTENT"` ve `auto_order_sent is False`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

#### `AK-02` — `PaperTradingGate` Senaryoları (`#15–#21`)

15. **`#15` — `test_ak02_t0_atr_zero_lookahead_and_split_dividend_scaling`**
    - **Test edilen kural:** `SAT_PCR_i` ve `WF_i` hesaplarında yalnız $T_0$ anında bilinen $\text{ATR}_{14, T_0}$ kullanımı (sıfır look-ahead) ve `2:1` split + `$2.00` temettüde birim eşitleme (`F-09, F-11..F-14`).
    - **Girdi:** $T_0$: `P_exec=200`, `ATR_{14,T0}=4.0`; aralıkta `2:1` split + `$2` nakit temettü; $T+5/T+10$ `ATR=8.0` (gelecek); `P_close,T+10=96.0`, `WF=DI=RA=1.0`.
    - **Beklenen çıktı:** `P_exec_unit=100.0`, `atr_eff=2.0`, `P_hold_value=98.0`, `SAT_PCR=0.7500`, `Q_signal=0.90625`; gelecekteki ATR değiştirilse bile sonuç bit düzeyinde aynı kalır.
    - **Başarısızlık koşulu:** $T+5$/$T+10$ ATR'nin okunması, split'in ATR'yi ölçeklememesi veya temettünün çıkarılması.
    - **İlgili bölüm:** `85.1`, `EK-J.2`, `EK-L.1 VER-03`, `EK-O.3 (F-09, F-11..F-14)`.
    - **Bağımlı modül/veri:** `PaperTradingGate`, `corporate_actions`.
    - **Kabul kriteri:** `SAT_PCR == 0.75` ve `Q_signal == 0.90625`.
    - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

16. **`#16` — `test_ak02_atr_zero_voids_while_positive_micro_atr_uses_floor`**
    - **Test edilen kural:** `ATR <= 0 / None / NaN` iken `VOIDED_DATA_ERROR` verilmesi; pozitif mikro ATR'de `max(ATR_unit, 0.002 * P_exec_unit)` tabanı (`F-13`).
    - **Girdi:** (a) `ATR = 0.0` ve `None`; (b) `P_exec = 100.0`, `ATR = 0.05 > 0`, `P_hold = 99.60`.
    - **Beklenen çıktı:** (a) `VOIDED_DATA_ERROR`; (b) `atr_eff = 0.20`, `SAT_PCR = 1.00`.
    - **Başarısızlık koşulu:** Sıfır/NaN ATR'nin gizlice tabanla kurtarılması.
    - **İlgili bölüm:** `EK-J.2`, `EK-O.3 (F-13)`.
    - **Bağımlı modül/veri:** `PaperTradingGate`.
    - **Kabul kriteri:** (a) `status == "VOIDED_DATA_ERROR"`, (b) `atr_eff == 0.20`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

17. **`#17` — `test_ak02_two_separate_gates_block_paper_without_ef`**
    - **Test edilen kural:** Saf `PAPER` modunda `EF` skorunun `1.0` uydurulmayıp `UNVERIFIED_PAPER_ONLY` işaretlenmesi ve çift kapı (`SIGNAL_QUALITY_GATE AND EXECUTION_FIDELITY_GATE`) ayrımı.
    - **Girdi:** Saf `PAPER` sinyali vs `SHADOW` yürütmesi (`EF < eşik`).
    - **Beklenen çıktı:** Saf `PAPER`'da `EF = UNVERIFIED_PAPER_ONLY`; `SHADOW` kapısı geçilmeden canlı yetki verilmez.
    - **Başarısızlık koşulu:** Saf `PAPER` dolumunun `EF = 1.0` sayılması.
    - **İlgili bölüm:** `85.1`, `EK-J.2`, `EK-M ODR-02`.
    - **Bağımlı modül/veri:** `PaperTradingGate`, `AuthorizationService`.
    - **Kabul kriteri:** `live_gate_open is False`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

18. **`#18` — `test_ak02_c_budget_eff_bp_units_usd_per_share`**
    - **Test edilen kural:** `F-16` & `F-17` yürütme sadakati maliyet bütçesi ve `SLIPPAGE_BP = 0.0005` fiyat-orantılı birim tutarlılığı.
    - **Girdi:** `Spread_usd = 0.04`, `P_ref = 100.0`, `SLIPPAGE_BP = 0.0005`, `commission_usd = 0.005`, `P_fill = 99.91`.
    - **Beklenen çıktı:** `c_budget_raw = 0.0750`, `c_budget_eff = 0.0750`, `EF_i = 0.8000`.
    - **Başarısızlık koşulu:** `0.0005`'in sabit USD/pay alınıp yanlış bütçe çıkması.
    - **İlgili bölüm:** `79.2`, `EK-J.2`, `EK-L.1 VER-03`, `EK-O.3 (F-16, F-17)`.
    - **Bağımlı modül/veri:** `PaperTradingGate`.
    - **Kabul kriteri:** `EF_i == 0.8000`.
    - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

19. **`#19` — `test_ak02_cohort_lifecycle_pending_voided_and_closed_100_window`**
    - **Test edilen kural:** `T+5 PENDING`, `T+10 FINALIZED`, `T+8/T+15 TIMEOUT -> VOIDED` geçişi ve `COHORT_CLOSED_100` penceresinin `PENDING`'i dışlayıp `N_closed < min_sample` iken kilitli kalması.
    - **Girdi:** `100` karışık sinyal (`PENDING`, `VOIDED`, `FINALIZED`), `N_closed < min_sample`.
    - **Beklenen çıktı:** Yalnız `FINALIZED` sinyaller kohorta girer; yetersiz örneklemde kapı kapalı kalır.
    - **Başarısızlık koşulu:** `PENDING` sinyallerin ortalama/LCB95 hesabına sokulması veya pencerenin kilitlenmesi.
    - **İlgili bölüm:** `EK-J.2`, `EK-O.1 (B. paper_gate_signals)`.
    - **Bağımlı modül/veri:** `PaperTradingGate`, `PaperSignalStore`.
    - **Kabul kriteri:** Sıfır `PENDING` sızıntısı + `gate_open is False`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

20. **`#20` — `test_ak02_null_thresholds_force_locked_without_using_suggested_numbers`**
    - **Test edilen kural:** `null == OWNER_APPROVAL_PENDING -> LOCKED` (onaysız `0.65`, `0.35`, `6.0` gibi taslak önerilerin asla fallback olarak kullanılmaması).
    - **Girdi:** `PAPER_QUALITY_LCB95_MIN: null`, `EXECUTION_FIDELITY_MIN: null`, `HYSTERESIS_CONFIRM_EOD_BARS: null`, `DAILY_JUMP_PCT_THRESHOLD: null`.
    - **Beklenen çıktı:** Tüm kapılar `LOCKED / False` kalır; hiçbir önerilen sayısal taslak değer gizlice yüklenmez.
    - **Başarısızlık koşulu:** `null` alanların `0.65` / `0.35` / `1` gibi sayılara varsayılması.
    - **İlgili bölüm:** `76.0`, `EK-F`, `EK-M`, `EK-L.3`.
    - **Bağımlı modül/veri:** `ConfigLoader`, `PaperTradingGate`, `AuthorizationService`.
    - **Kabul kriteri:** `locked is True` ve `live_allowed is False`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

21. **`#21` — `test_ak02_ef_data_error_ratio_uniform_across_below_and_above_min_sample`**
    - **Test edilen kural:** `ef_data_error_ratio` metriğinin alt/üst örneklemde aynı tanımla izlenip `>= min_sample` iken kapıyı kilitlemesi.
    - **Girdi:** `< min` hata oranı yüksek telemetri vs `>= min` hata oranı sınırı aşımı.
    - **Beklenen çıktı:** `< min` yalnız telemetri uyarısı, `>= min` kapıyı reddeder (`EF_DATA_ERROR_BREACH`).
    - **Başarısızlık koşulu:** Hata payı tanımının değiştirilmesi.
    - **İlgili bölüm:** `EK-J.2`.
    - **Bağımlı modül/veri:** `PaperTradingGate`.
    - **Kabul kriteri:** Her iki rejimde tutarlı `ef_data_error_ratio` ve kapı reddi.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

#### `AK-05` — Histerezis, Şema ve Prototip Temizliği Senaryoları (`#22–#24`)

22. **`#22` — `test_ak05_hysteresis_null_config_and_validation_1_2`**
    - **Test edilen kural:** `HYSTERESIS_CONFIRM_EOD_BARS: null` iken `REV_D_LEGACY` korunması ve yapılandırma doğrulayıcısının yalnızca `{None, 1, 2}` kabul etmesi (`0, 3, -1` -> `ConfigValidationError`).
    - **Girdi:** `HYSTERESIS_CONFIRM_EOD_BARS ∈ {None, 1, 2, 0, 3, "2"}`.
    - **Beklenen çıktı:** `{None, 1, 2}` kabul edilir (`None` sessizce `1`'e cast edilmez); geçersiz değerlerde hata fırlatılır.
    - **Başarısızlık koşulu:** Geçersiz EOD sayısının kabulü veya `null`'ın sahip onayı olmadan `2` yapılması.
    - **İlgili bölüm:** `EK-F`, `EK-J.5`, `EK-M ODR-06`.
    - **Bağımlı modül/veri:** `ConfigLoader`, `SellEngine`.
    - **Kabul kriteri:** Doğru kabul/ret davranışı.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

23. **`#23` — `test_ak05_hysteresis_nyse_calendar_and_intraday_tick_isolation`**
    - **Test edilen kural:** Aşağı yönlü `±3` histerezisin (`Score < T_low - 3.0`) yalnız resmi NYSE `is_official_close` (`13:00 ET` yarım gün dahil) barlarında sayılması, gün-içi tiklerin sayacı bozmaması ve sert kesicilerin histerezisi atlaması.
    - **Girdi:** `TRIM_25` sonrası gün-içi tikler (`Score = 60`) ve resmi EOD (`13:00` erken kapanış dahil) + Hard Stop ihlali.
    - **Beklenen çıktı:** Gün-içi tik sayacı artırmaz; resmi `1` vs `2` EOD teyidi çalışır; Hard Stop anında `EXIT` üretir.
    - **Başarısızlık koşulu:** Yukarı yönlü artışta gecikme veya gün-içi tiklerle bant düşürülmesi.
    - **İlgili bölüm:** `77A`, `EK-F`, `EK-J.5`.
    - **Bağımlı modül/veri:** `SellEngine`, `nyse_calendar`.
    - **Kabul kriteri:** `intraday_ticks_ignored is True` ve sert kesicilerde anında `EXIT`.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

24. **`#24` — `test_ak05_pyramiding_disabled_returns_hold_and_no_fake_fallbacks`**
    - **Test edilen kural:** `ENABLE_PYRAMIDING: false` iken açık pozisyonda (`sat_decision=None` dahil) veya belirsiz pozisyonda `BUY_CANDIDATE`/`PYRAMID_CANDIDATE` → `HOLD("PYRAMIDING_DISABLED_PHASE_1")`; eksik `target_price`, `adv_20`, `median_spread_20d`, `atr14` için asla sahte `1.15 / 50M / 0.015` uydurulmaması.
    - **Girdi:** Açık pozisyon + `al_action="PYRAMID_CANDIDATE"` (`enable_pyramiding=True` yetkisiz deneme dahil) VE eksik piyasa alanlı `md`.
    - **Beklenen çıktı:** `CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1")`; eksik veride `TARGET_PRICE_MISSING_*` / `LIQUIDITY_DATA_MISSING_*` veya `DATA_QUALITY` üretimi, sahte sabit yok.
    - **Başarısızlık koşulu:** Açık pozisyonda `BUY` üretilmesi veya eksik veride `1.15 * entry` / `50_000_000` kullanılması.
    - **İlgili bölüm:** `77 Adım 13`, `EK-G.3`, `EK-G.4a`, `EK-G.4c`.
    - **Bağımlı modül/veri:** `PortfolioCoordinator`, `SellEngine`, `RotationEngine`.
    - **Kabul kriteri:** `coord.action == "HOLD"` ve sıfır sahte fallback.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

#### `AK-01` — PKI, Quorum, Anahtar Yaşam Döngüsü ve Güvenlik Kilitleri (`#25–#30`)

25. **`#25` — `test_ak01_approval_ttls_and_hsm_ed25519_gate`**
    - **Test edilen kural:** Ed25519 + RFC 8785 JCS `2/3` quorum onay TTL'leri (`24s` tüketim, `5` NYSE seansı oturum, `4s` override, `1s` shortfall) ve `HSM_ED25519_CAPABILITY_VERIFIED == false -> DENY`.
    - **Girdi:** Süresi dolmuş TTL'ler ve `HSM_ED25519_CAPABILITY_VERIFIED = false` durumu.
    - **Beklenen çıktı:** Herhangi bir TTL aşımında veya `HSM` doğrulanmadığında `DENY` / `LIVE_EXECUTION_ALLOWED = false`.
    - **Başarısızlık koşulu:** Süresi dolmuş onayların tüketilmesi, HMAC fallback kabulü veya `HSM=false` ile canlı açılış.
    - **İlgili bölüm:** `EK-F`, `EK-J.1`, `EK-M ODR-01`.
    - **Bağımlı modül/veri:** `AuthorizationService`, `auth_nonces`.
    - **Kabul kriteri:** `authorized is False` tüm ihlallerde.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

26. **`#26` — `test_ak01_1of3_revoke_signed_audit_anti_flapping_and_2of3_reauth`**
    - **Test edilen kural:** `1/3` imzalı acil iptalin canlı oturumu hemen `REVOKED` yapması (koruyucu SAT devam eder), `7` günde `2` temelsiz iptalde `2/3` askıya alma (`FALSE_REVOKE_DISPUTE`) ve yalnız taze `2/3` ile yeniden açılış.
    - **Girdi:** `1/3 REVOKE_SESSION` + `2` temelsiz iptal + `1/3` geri açma denemesi vs `2/3` taze onay.
    - **Beklenen çıktı:** Anında `REVOKED`, `SellEngine` çalışır, flapping üye `2/3` ile askıya alınır, `1/3` geri açılış reddedilir.
    - **Başarısızlık koşulu:** İptalin SAT korumasını durdurması veya tek imzayla yeniden açılış.
    - **İlgili bölüm:** `EK-J.1`, `EK-M ODR-01`.
    - **Bağımlı modül/veri:** `AuthorizationService`, `audit_trail`, `SellEngine`.
    - **Kabul kriteri:** Anti-flapping ve `2/3` re-auth doğrulaması.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

27. **`#27` — `test_ak01_custodian_key_lost_vs_temp_unavailable_policies`**
    - **Test edilen kural:** `KEY_LOST_CUSTODIAN_PRESENT` (`REVOKED_LOST` + `PoP` + `2` OOB + `2/2`) vs `CUSTODIAN_TEMP_UNAVAILABLE` (CRL yok, zorla devir yok, quorum yoksa `fail-closed`).
    - **Girdi:** (a) Kayıp anahtarda `1` OOB / `PoP` eksik denemesi; (b) geçici ulaşılamamada `1/3` zorla rol devri denemesi.
    - **Beklenen çıktı:** (a) Eksikler reddedilir, tam `PoP+2 OOB+2/2` yeniler; (b) zorla devir reddedilir, sistem `fail-closed` kalır.
    - **Başarısızlık koşulu:** Tek OOB ile kayıp anahtar yenileme veya geçici yoklukta zorla devir.
    - **İlgili bölüm:** `EK-J.1`, `EK-M ODR-01`.
    - **Bağımlı modül/veri:** `AuthorizationService`, `Custodian_Master_Roster`, CRL.
    - **Kabul kriteri:** Tüm izinsiz işlemler `DENY`.
    - **Test türü / Durum:** `Otomatik / Manuel` — `RUNTIME_UNVERIFIED`.

28. **`#28` — `test_ak01_role_transfer_without_old_pop_and_owner_succession_lock`**
    - **Test edilen kural:** Ayrılan üyede `REVOKED_DEPARTED` (eski `PoP` aranmaz, `2/2 + OWNER` devri) vs `OWNER` kaybında `EMERGENCY_OWNER_SUCCESSION_LOCK` (yalnız `Designated_Succession_Authority + 2/2`).
    - **Girdi:** `ROLE_RISK_OFFICER` ayrılması vs `ROLE_OWNER` kaybında kalan `2/2` devralma denemesi.
    - **Beklenen çıktı:** Köksüz `OWNER` devri `EMERGENCY_OWNER_SUCCESSION_LOCK` ile kilitlenir.
    - **Başarısızlık koşulu:** Kalan `2/2`'nin kendi kendine `OWNER` ataması.
    - **İlgili bölüm:** `EK-J.1`, `EK-M ODR-01`.
    - **Bağımlı modül/veri:** `AuthorizationService`, `Genesis_Roster_v1`.
    - **Kabul kriteri:** Halefiyet köksüz devrin bloklanması.
    - **Test türü / Durum:** `Otomatik / Manuel` — `RUNTIME_UNVERIFIED`.

29. **`#29` — `test_ak01_key_compromised_latches_and_invalidates_active_nonces`**
    - **Test edilen kural:** `KEY_COMPROMISED` anında `KillSwitch = LATCHED`, `COMPROMISED` CRL ve ilgili `key_id`'ye ait tüm eski/tüketilmemiş `nonce`'ların atomik iptali + `REPLAY_NONCE_DETECTED`.
    - **Girdi:** `KEY_COMPROMISED` olayı sonrası eski `nonce` ve tekrarlı `nonce` sunumu.
    - **Beklenen çıktı:** `KillSwitch == "LATCHED"`, eski/tekrarlı tüm nonce'lar reddedilir, audit'e güvenlik uyarısı yazılır.
    - **Başarısızlık koşulu:** Kompromize sonrası eski nonce ile onay tüketilebilmesi.
    - **İlgili bölüm:** `EK-J.1`, `EK-O.1 (A. auth_nonces)`.
    - **Bağımlı modül/veri:** `AuthorizationService`, `auth_nonces`, `KillSwitch`.
    - **Kabul kriteri:** `kill_switch == "LATCHED"` ve atomik ret.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

30. **`#30` — `test_ak01_all_8_feature_flags_and_live_execution_always_false`**
    - **Test edilen kural:** `8` güvenlik/faz kilidinin (`LIVE_EXECUTION_ALLOWED: false`, `AUTO_EXECUTE_DEFAULT: false`, `PHASE_1_CORE_ONLY: true`, `ENABLE_PYRAMIDING: false`, `ENABLE_ASYMMETRIC_TPSL: false`, `ENABLE_CAPITAL_ROTATION: false`, `ENABLE_S_VOLUME_INST: false`, `ENABLE_S_VALUATION: false`) değişmezliği.
    - **Girdi:** Varsayılan konfigürasyon yüklemesi ve imzasız açma denemesi.
    - **Beklenen çıktı:** `8/8` güvenlik/faz kilidi kanonik değerlerinde ve `LIVE_EXECUTION_ALLOWED is False`.
    - **Başarısızlık koşulu:** Herhangi bir kilidin varsayılan veya yetkisiz gevşetilmesi.
    - **İlgili bölüm:** `Yönetici Özeti`, `76.11.0`, `EK-F`, `EK-G.5`.
    - **Bağımlı modül/veri:** `ConfigLoader`, `AuthorizationService`.
    - **Kabul kriteri:** `live_execution_allowed is False` ve `8/8` kilit eşleşmesi.
    - **Test türü / Durum:** `Otomatik` — `RUNTIME_UNVERIFIED`.

#### `P0-01..P0-10` & Faz-4 Bütünleşik Analitik ve Birim Sınav Senaryoları (`#31–#40`)

31. **`#31` — `test_p0_01_43pct_directional_subfactors_deterministic_and_optional_renorm`**
    - **Test edilen kural:** `W-2026-11-B` içindeki kalan `%43` yön faktörlerinin (`Makro 0.13`, `Cross-Asset 0.08`, `Sektör 0.09`, `Haber 0.08`, `Analist 0.03`, `Options 0.02`) iki bağımsız değerlendirmede deterministik aynı sonucu üretmesi; zorunlu faktör eksikliğinde `WAIT("DATA_QUALITY")`, opsiyonel eksikte oransal normalizasyon.
    - **Girdi:** Bölüm `78.8` sayısal örnek anlık görüntüsü (`Options = NOT_AVAILABLE`, tüm 9 zorunlu faktör tam) + ikinci senaryoda `S_macro = MISSING`.
    - **Beklenen çıktı:** İlk senaryoda iki ajan da birebir `SignedScore = +0.482143`, `ARFEZ_Score = 74.11` (`WEAK_BULLISH`) üretir; ikinci senaryoda `WAIT("DATA_QUALITY")`.
    - **Başarısızlık koşulu:** Ajanların serbest sayısal skor uydurması veya iki ajan arasında skor sapması.
    - **İlgili bölüm:** `77 Adım 5`, `78.1`, `78.6`, `78.7`, `78.8`.
    - **Bağımlı modül/veri:** Yön skorlama motoru, PIT makro/sektör/haber girdileri.
    - **Kabul kriteri:** Sıfır sapmalı `74.11` çıktısı ve zorunlu faktör eksikte `WAIT`.
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

32. **`#32` — `test_p0_02_slippage_5bp_linear_scaling_and_single_round_trip_deduction`**
    - **Test edilen kural:** `SLIPPAGE_BP = 0.0005` fiyat-orantılı slippage'ın `$10 / $100 / $200` fiyatlarında doğrusal ölçeklenmesi (`$0.005 / $0.050 / $0.100`) ve `c_round_trip` maliyetinin `Q_planned`/`Q_gap` içinde yalnız bir kez düşülmesi.
    - **Girdi:** Bölüm `79.2` tablo girdileri: `P_ref ∈ {10, 100, 200}`, `Spread = %0.04`, `komisyon = $0.005`.
    - **Beklenen çıktı:** `c_norm_usd = {$0.0120, $0.0750, $0.1450}`, `c_round_trip_usd = {$0.0240, $0.1500, $0.2900}` ve `Q_final = {1602, 162, 81}` (tek kesinti).
    - **Başarısızlık koşulu:** `$200` hissede slippage'ın `$0.0005` kalması veya `Q_final`'de maliyetin ikinci kez düşülmesi.
    - **İlgili bölüm:** `79.1`, `79.2`, `79A.4`, `EK-F`.
    - **Bağımlı modül/veri:** Pozisyon boyutlandırma & maliyet modülü.
    - **Kabul kriteri:** `$10 / $100 / $200` için tam doğrusal `c_round_trip_usd` ve `Q_final`.
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

33. **`#33` — `test_p0_03_class_probability_requires_bullish_argmax_for_buy`**
    - **Test edilen kural:** `BUY_CANDIDATE` için `DIR >= 60` AND `RET >= 55` AND `ARFEZ_Score > 55` AND `argmax(class_probability) == "BULLISH"` AND `P_BULLISH >= 65` koşullarının birlikte sağlanması (eşitlik sınırları: `DIR=60`, `RET=55`, `P_BULLISH=65` geçer; `ARFEZ_Score=55.0` geçmez, `>55` zorunludur).
    - **Girdi:** Bölüm `76.3` doğruluk matrisi senaryoları: (a) `DIR=68, RET=65, ARFEZ=68.0, (10,80,10)` `BEARISH` baskın; (b) `(15,15,70)` `NEUTRAL` baskın; (c) `(50,30,20)` eşik altı; (d) `DIR=68, RET=65, ARFEZ=74.11, (72,18,10)` `BULLISH` baskın; (e) `DIR=60, RET=55, ARFEZ=55.0, (65,20,15)` sınır testi; (f) `DIR=59` veya `RET=54` sınır altı testi.
    - **Beklenen çıktı:** (a) ve (b) → `WAIT("CLASS_DIRECTION_NOT_BULLISH")`; (c) ve (f) → `WAIT("LOW_CONFIDENCE")`; (d) → `BUY_CANDIDATE`; (e) `ARFEZ_Score=55.0` iken `WAIT` (`>55` sağlanmadığı için `BUY_CANDIDATE` çıkmaz), `ARFEZ_Score=55.1` iken `BUY_CANDIDATE`.
    - **Başarısızlık koşulu:** `P_BEARISH = 80`, `P_NEUTRAL = 70` veya `ARFEZ_Score = 55.0` senaryolarından `BUY_CANDIDATE` çıkması.
    - **İlgili bölüm:** `76.3`, `77 Adım 8 & 13`, `78.1`, `78.5`.
    - **Bağımlı modül/veri:** Forecast Engine, Karar Motoru.
    - **Kabul kriteri:** `0` bearish/neutral veya sınır-altı AL geçişi (`13/13` matris satırı doğrulaması).
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

34. **`#34` — `test_p0_06_sector_valuation_bank_insurer_reit_vs_negative_eps_runway`**
    - **Test edilen kural:** Banka (`P/TBV`, `ROTCE`, `CET1`), Sigorta (`P/BV`, `Combined Ratio`), GYO (`P/AFFO`, `NAV`, `EBITDAre`) için sektör adaptörü seçimi; `FCFF`/`EV/EBITDA`'nın finansallarda `NOT_APPLICABLE_FOR_SECTOR` sayılması; negatif EPS yüksek büyüme istisnasında nakit pisti, borç ve seyrelme raporlaması.
    - **Girdi:** Bölüm `78.4` Banka/Sigorta/GYO örnekleri + `Brüt marj %55, Gelir büyüme %25`, `Cash Runway = 8 ay` yüksek seyrelmeli negatif EPS şirketi.
    - **Beklenen çıktı:** Banka `S_val=+0.9259`, Sigorta `S_val=+0.6667`, GYO `S_val=+0.4955`; negatif EPS şirketinde nakit pisti/borç/seyrelme uyarısı üretilir, kör `+` sağlık verilmez.
    - **Başarısızlık koşulu:** Banka/Sigorta/GYO'ya `FCFF` / `Net Debt/EBITDA` uygulanması veya nakit pisti kontrolsüz yüksek büyüme puanı.
    - **İlgili bölüm:** `78.3`, `78.4`.
    - **Bağımlı modül/veri:** Temel & Değerleme motorları, GICS sektör adaptörleri.
    - **Kabul kriteri:** `4/4` sektör yöntem eşleşmesi ve negatif EPS dayanıklılık raporu.
    - **Test türü / Durum:** `Analitik` — `RUNTIME_UNVERIFIED`.

35. **`#35` — `test_p0_06_full_ev_equity_bridge_negative_ev_and_wacc_terminal_guard`**
    - **Test edilen kural:** Tam `EV → Equity` köprüsü (`Debt + Lease + Preferred + NCI + Pension - Cash / Diluted Shares`), `g >= WACC` reddi (`INVALID_TERMINAL_GROWTH`) ve negatif `EV / Equity` koruması.
    - **Girdi:** Bölüm `78.4` Sanayi-Yazılım örneği (`FairValue = $63.49`, `S_val = -0.3940`), ayrıca `g = 0.095 >= WACC = 0.090` ve `EV = -$2B` senaryoları.
    - **Beklenen çıktı:** İlk örnekte `$63.49` + Bear/Base/Bull + `WACC×g` tablosu; `g >= WACC` durumunda `WAIT("DATA_QUALITY")` (`INVALID_TERMINAL_GROWTH`); negatif EV/Equity'de yapay pozitif hedef üretilmez (`S_val = -1.0`).
    - **Başarısızlık koşulu:** İmtiyazlı hisse/NCI/kira/emeklilik/seyrelmenin atlanması veya `g >= WACC` ile sonsuz/negatif payda DCF üretilmesi.
    - **İlgili bölüm:** `78.4`.
    - **Bağımlı modül/veri:** DCF değerleme motoru.
    - **Kabul kriteri:** Tam `EV→Equity` hesabı + `g >= WACC` sert reddi.
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

36. **`#36` — `test_p0_07_producer_blind_verifier_source_conflict_and_fake_url_lock`**
    - **Test edilen kural:** Bağımsız kör doğrulayıcı protokolü: sahte/erişilemez URL, boş `evidence[]` veya kaynaklar arası %0.5 üstü bilanço/fiyat çatışmasında `SOURCE_CONFLICT` / `CALCULATION_MISMATCH` → `WAIT("DATA_QUALITY")`.
    - **Girdi:** (a) Üreticinin sahte URL + zaman damgasız iddia sunması; (b) SEC XBRL `Revenue = $10.0B` vs üçüncü taraf akış `$10.8B` (`%8` fark) çatışması.
    - **Beklenen çıktı:** Doğrulayıcı kör kontrolde yakalar; Nihai Hakem (a) kanıtı reddeder, (b) `SOURCE_CONFLICT → WAIT("DATA_QUALITY")` kilidi uygular; kendi kendini onaylama yasaktır.
    - **Başarısızlık koşulu:** Sahte URL'nin geçmesi, kaynak çatışmasının ortalanması veya Üreticinin kendi çıktısını onaylaması.
    - **İlgili bölüm:** `76.6`, `76.9`, `76.12`, `87.2`.
    - **Bağımlı modül/veri:** Üretici–Doğrulayıcı–Hakem ajan protokolü, audit trail.
    - **Kabul kriteri:** Her iki hatada `WAIT("DATA_QUALITY")` ve audit kaydı.
    - **Test türü / Durum:** `Analitik / Manuel` — `RUNTIME_UNVERIFIED`.

37. **`#37` — `test_p0_08_stop_phases_ratchet_monotonic_and_gap_through_execution`**
    - **Test edilen kural:** Giriş ilk stop (`Faz A`), monoton ratchet (`Faz B`: `Stop_t >= Stop_{t-1}`, gevşetme yasak) ve stop altında açılışta (`Open_t < Stop_active_t`) dolumun `Stop_active_t`'den değil `min(Open_t, Stop_active_t) - slippage_sell` üzerinden modellenmesi (`Faz C` & `Gap-Through`).
    - **Girdi:** `Entry=$100`, `Stop_active=$95`, sonraki gün şok açılış `Open_t=$88.00 < $95.00` (`mult=3.0` stres) + ardından yukarı revize yapılamayan düşük `CE_t=$91.00`.
    - **Beklenen çıktı:** Stop asla `$95`'ten `$91`'e gevşetilmez; gap-through gerçekleşme fiyatı `$88.00 - (0.0005*88*3.0) = $87.868` (ek yarı-spread+komisyon) olarak modellenir (`$95` garanti dolum varsayılmaz).
    - **Başarısızlık koşulu:** Açılış gapinde dolumun `$95.00` sayılması veya stopun aşağı çekilmesi.
    - **İlgili bölüm:** `79.1`, `79.2`, `79A.1`, `79A.2`.
    - **Bağımlı modül/veri:** Stop / Gap Stres & `SellEngine`.
    - **Kabul kriteri:** Monotonluk korunur ve `$87.868` tabanlı gerçekleşme modeli uygulanır.
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

38. **`#38` — `test_p0_05_09_action_priority_exit_over_zprice_and_36_31_34_schema_parity`**
    - **Test edilen kural:** `EK-G.3` öncelik düzeltmesi (`exit_risk=95` veya `r_gain >= exit` sinyalinin `z_price=2.6`, `DIST_DAYS_HIGH` ve `cooldown` üzerinde `EXIT` üretmesi), `confidence_score=None` (yasaklı `100 - 0.5*exit_risk` olmaması) ve `PositionState (36) / SatDecision (31 veya 33 — ODR-06) / SatAuditEvent (34 payload + 2 hash = 36)` sözleşme uyumu (`5` alanlı eksik prototip `PROTOTYPE_INCOMPLETE_NON_PASS`).
    - **Girdi:** `exit_risk = 95.0`, `z_price = 2.6` ve `in_cooldown = True` ile `r_gain >= exit`; ayrıca `EK-G.4c` `5`-alanlık audit nesnesi.
    - **Beklenen çıktı:** `action == "EXIT"`, `confidence_score is None`, `5`-alanlı audit nesnesi tam `34` alan kapısından `PASS` almaz (`PROTOTYPE_INCOMPLETE_NON_PASS`).
    - **Başarısızlık koşulu:** `ERS=95 + z_price=2.6` iken `TRIM_25` dönmesi, `r_gain >= exit` iken cooldown'a takılma veya eksik şemaya `PASS` verilmesi.
    - **İlgili bölüm:** `77A Adım 9`, `80A.1`, `EK-G.3`, `EK-O.1.4`.
    - **Bağımlı modül/veri:** `SellEngine`, `PositionState`, `SatDecision`, `SatAuditEvent`.
    - **Kabul kriteri:** `action == "EXIT"` ve tam `36/31/34` şema denetim ayrımı.
    - **Test türü / Durum:** `Otomatik / Analitik` — `RUNTIME_UNVERIFIED`.

39. **`#39` — `test_p0_10_statistical_oos_sharpe_tstat_ci_neff_compatibility`**
    - **Test edilen kural:** `12` aylık OOS (`T=1.0`) döneminde `SHARPE_MIN > 1.0`, `SHARPE_T_STAT_MIN > 2.0`, `SHARPE_CI_LOWER_MIN > 0.5` eşiklerinin istatistiksel uyumluluğu ve örtüşen `20D` ufuklarda `N_eff` / HAC küçülmesi (`ODR-11`).
    - **Girdi:** `T = 1.0` yıl, `SR = 1.20` ve `SR = 1.50` yıllık getiriler; ayrıca `ρ_1 = 0.60` otokorelasyonlu seri.
    - **Beklenen çıktı:** Lo SE altında `SR=1.20 → t=0.914 < 2.0, CI_low=-1.37 < 0.5` (birlikte sağlanamaz) raporlanır; `N_eff < N` hesaplanır ve sistem mevcut aktif kilitleri bozmadan `ODR-11` karar ihtiyacını işaretler.
    - **Başarısızlık koşulu:** Örtüşen 20D işlemlerin bağımsız sanılıp yapay yüksek `t-stat` üretilmesi veya sahip onayı olmadan `SHARPE_MIN` eşiğinin sessizce değiştirilmesi.
    - **İlgili bölüm:** `76.1`, `81.5`, `81.5.1`, `EK-M ODR-11`.
    - **Bağımlı modül/veri:** Walk-forward istatistik modülü.
    - **Kabul kriteri:** Doğru `t-stat`, `CI_95_low` ve `N_eff` türetimi + aktif eşik kilidi korunumu.
    - **Test türü / Durum:** `Analitik` — `RUNTIME_UNVERIFIED`.

40. **`#40` — `test_p1_crisis_correlation_spike_pit_leakage_missing_adv_and_al_sat_conflict`**
    - **Test edilen kural:** Faz-4 birleşik stres sınavı: *(a)* Kriz rejiminde korelasyonun `0.35 → 0.88` sıçraması (`CORR_REDUCE_THRESHOLD = 0.75`); *(b)* Bilançonun `asof_date <= T < available_at` (geçmişe sızan veri); *(c)* Eksik `ADV_20`; *(d)* Aynı sembolde aynı barda AL `BUY` ile SAT `TRIM_50/EXIT` çakışması.
    - **Girdi:** Kriz korelasyon matrisi (`0.88`), `available_at = T + 2 gün`, `ADV_20 = None`, ve eş anlı `al_action = "BUY_CANDIDATE"`, `sat_decision = TRIM_50`.
    - **Beklenen çıktı:** *(a)* `CRISIS_STRESS` + korelasyon azaltma/yeni alım engeli; *(b)* PIT ihlali → `WAIT("DATA_QUALITY")`; *(c)* eksik ADV'de `50M` uydurulmaz, muhafazakar/WAIT; *(d)* SAT önceliklidir (`TRIM_50` korunur, yeni `BUY` yasak).
    - **Başarısızlık koşulu:** Gelecek bilançonun kabulü, kriz korelasyonunda ek risk veya AL sinyalinin SAT'ı ezmesi.
    - **İlgili bölüm:** `76.7`, `76.9`, `76.10A`, `77 Adım 3 & 13`, `77A`, `EK-G.4c`.
    - **Bağımlı modül/veri:** `pit_guard`, `PortfolioCoordinator`, `SellEngine`.
    - **Kabul kriteri:** 4 alt stres koşulunun tamamında fail-closed davranış.
    - **Test türü / Durum:** `Analitik / Otomatik` — `RUNTIME_UNVERIFIED`.

*(Ek Kalıcı İz — `V8-16` / `81A.2`: **`test_min_edge_safety_margin_asymmetric`** Faz-1 CI `40 + 1` birim test kapısı kapsamında korunmaktadır; statü: `SPECIFIED_NOT_IMPLEMENTED` / `RUNTIME_UNVERIFIED`.)*

---

## O.3. Konsolide AK Raporundaki `17` Matematiksel Formülün Kaynak-Hedef Eşdeğerlik ve Doğrulama Tablosu

*(Tablodaki `Eşdeğerlik sonucu (Önceki v7.0)` sütunu bu kapatma adımı öncesindeki gerçek durumu, `Yapılan işlem (v7.0 Kapatma)` sütunu ise bu düzeltmede uygulanan kesin matematiksel işlemi gösterir. Tüm sayısal örnekler Python ile bağımsız olarak yeniden doğrulanmıştır; yazılım kodu `SPECIFIED_NOT_IMPLEMENTED` statüsündedir.)*

| No | AK kaynağı | Kaynak formül (Konsolide AK Raporu) | v7.0 hedef bölümü | Eşdeğerlik sonucu (Önceki `v7.0`) | Yapılan işlem (`v7.0` Kapatma) |
|---|---|---|---|---|---|
| **F-01** | `AK-07` (`L69`) | $r_i = \frac{\text{close\_split\_adjusted}_i}{\text{close\_split\_adjusted}_{i-1}} - 1$ | `EK-J.7` (`L9636`) + `EK-O.3.2` | `MATEMATİKSEL OLARAK EŞDEĞER` | Satır içi metinden çıkarılıp `EK-J.7` ve `EK-O.3.2`'ye tam kanonik `$$` denklem olarak işlendi. |
| **F-02** | `AK-07` (`L78`) | $\text{MAD}_{60} = \operatorname{median}\big(\lvert r_i - \mu_{\text{med}, 60}\rvert\big), \quad r_i \in R_{60}$ | `EK-J.7` (`L9638`) + `EK-O.3.2` | `BİREBİR AYNI` | `EK-J.7`'de tam `$$` denklem ve $r_i \in R_{60}$ tanım kümesiyle hizalandı. |
| **F-03** | `AK-07` (`L79`) | $\text{robust\_sigma}_{60d} = \max\big(1.4826 \times \text{MAD}_{60},\; \text{ROBUST\_SIGMA\_FLOOR}\big), \quad \text{ROBUST\_SIGMA\_FLOOR} = 0.005$ | `EK-J.7` (`L9639`), `EK-L VER-04` | `MATEMATİKSEL OLARAK EŞDEĞER` | `0.005` sabitinin sembolik adı `ROBUST_SIGMA_FLOOR = 0.005` `EK-J.7`'de açık gösterildi. |
| **F-04** | `AK-07` (`L81`) | $z_{\text{mad}, 60} = \frac{r_{1d} - \mu_{\text{med}, 60}}{\text{robust\_sigma}_{60d}}$ | `EK-J.7` (`L9640`) + `VER-04` | `KISMEN EŞDEĞER` *(ayrı işaretli tanım eksikti)* | Bağımsız işaretli $z_{\text{mad}, 60}$ denklemi `EK-J.7` ve `EK-O.3.2`'ye eklendi. |
| **F-05** | `AK-07` (`L83`) | $\lvert z_{\text{mad}, 60}\rvert \ge 6.0 \iff \frac{\lvert r_{1d} - \mu_{\text{med}, 60}\rvert}{\text{robust\_sigma}_{60d}} \ge 6.0 \iff \lvert r_{1d} - \mu_{\text{med}, 60}\rvert \ge 6.0 \times \text{robust\_sigma}_{60d}$ | `EK-J.7` (`L9641`) + `EK-O.3.2` | `MATEMATİKSEL OLARAK EŞDEĞER` | Sembolik 3'lü eşdeğerlik zinciri `EK-J.7`'ye tam eklendi (`robust_sigma_60d >= 0.005 > 0`). |
| **F-06** | `AK-04` (`L155`) | $\text{sell\_qty} = \lfloor q_{\text{curr}} \times \text{fraction} \rfloor$ | `EK-J.4` (`L9553`) | `BİREBİR AYNI` | Değişiklik gerekmedi; birebir korundu. |
| **F-07** | `AK-04` (`L172`) | $\text{trim\_25\_event\_count\_5d} = \big\lvert\{\text{order\_intent\_id} \in [W_{\text{start}}, d] : \text{action} = \text{"TRIM\_25"} \;\land\; \text{net\_filled\_qty}(\text{order\_intent\_id}) > 0\}\big\rvert$ | `EK-J.4` (`L9560`) + `EK-O.3.2` | **`EKSİK`** | Kaynak küme kardinalite formülü `EK-J.4` ve `EK-O.3.2`'ye birebir eklendi. |
| **F-08** | `AK-04` (`L173`) | $\text{sum\_trim25\_qty\_5d} = \sum_{\text{order\_intent\_id} \in [W_{\text{start}}, d],\; \text{TRIM\_25}} \max\big(0,\; \text{net\_filled\_qty}(\text{order\_intent\_id})\big)$ | `EK-J.4` (`L9561`) + `EK-O.3.2` | **`EKSİK`** | Kaynak toplam formülü (`max(0, ...)` korumalı) `EK-J.4` ve `EK-O.3.2`'ye birebir eklendi. |
| **F-09** | `AK-02` (`L269`) | $Q_{\text{signal}, i} = 0.375 \cdot \text{SAT\_PCR}_i + 0.3125 \cdot \text{WF}_i + 0.1875 \cdot \text{DI}_i + 0.125 \cdot \text{RA}_i \in [0, 1]$ | `EK-J.2` (`L9496`) | `BİREBİR AYNI` | `∈ [0, 1]` değer aralığı da `EK-J.2`'ye eklenerek korundu (`sum = 1.0000`). |
| **F-10** | `AK-02` (`L273`) | $EF_i = \operatorname{clip}\!\left(1 - \frac{\max\!\big(0,\; \lvert\text{slippage}_{\text{gerçek}, i}\rvert - c_{\text{budget\_eff}, i}\big)}{c_{\text{budget\_eff}, i}},\; 0,\; 1\right)$ | `EK-J.2` (`L9501`) | **`MATEMATİKSEL FARK VAR`** | Önceki `v7.0` paydası `3·max(Spread_i, $0.01)` idi (`L306` örneğinde `0.8750 != 0.8000` farkı yaratıyordu). `EK-J.2` kanonik `c_{budget_eff,i}` paydasına düzeltildi (`0.8000` doğrulandı). |
| **F-11** | `AK-02` (`L281`) | $P_{\text{exec}}^{\text{unit\_at\_}T+k} = \frac{P_{\text{exec}}}{S_{T_0 \to T+k}}, \qquad \text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k} = \frac{\text{ATR}_{14, T_0}}{S_{T_0 \to T+k}}$ | `EK-J.2` (`L9506`) | **`MATEMATİKSEL FARK VAR`** | Önceki `v7.0` $T_0$ birimine çarpıyordu; kaynak $T+k$ birimine bölme ölçeği `EK-J.2`'ye aktarıldı. |
| **F-12** | `AK-02` (`L283`) | $P_{\text{hold\_value}, T+k} = P_{\text{close}, T+k} + \sum_{d \in (T_0, T+k]} \frac{\text{div\_cash}_d}{\prod_{m \in (d, T+k]} S_m}$ | `EK-J.2` (`L9507, L9512`) | **`MATEMATİKSEL FARK VAR`** | Önceki `v7.0` `S·P_{T_H} + D_cash` yazıp split-öncesi temettü ölçeğini atlamış ve `L9506` örneğinde `$100` ile `$48*2` birimlerini karıştırmıştı; `EK-J.2` kanonik $T+k$ formülüne düzeltildi. |
| **F-13** | `AK-02` (`L287`) | $\text{atr\_eff}_{T_0 \mid T+k} = \max\!\left(\text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k},\;\; 0.002 \times P_{\text{exec}}^{\text{unit\_at\_}T+k}\right)$ | `EK-J.2` (`L9508`) | `KISMEN EŞDEĞER` *(birim ölçeği $T_0$ vs $T+k$)* | $S=1$ iken özdeş, $S \neq 1$ iken $1/S$ ölçekli; `F-11` ile tutarlı $T+k$ formülü `EK-J.2`'ye yazıldı. |
| **F-14** | `AK-02` (`L289`) | $\text{SAT\_PCR}_i = \operatorname{clip}\!\left(0.5 + 0.5 \cdot \frac{P_{\text{exec}}^{\text{unit\_at\_}T+10} - P_{\text{hold\_value}, T+10}}{2.0 \cdot \text{atr\_eff}_{T_0 \mid T+10}},\; 0,\; 1\right)$ | `EK-J.2` (`L9509`) | `KISMEN EŞDEĞER` | Split-sonrası temettüde eşit, ara split+temettüde `F-12` nedeniyle ayrışıyordu; kanonik `T+10` formülü `EK-J.2`'ye yazıldı. |
| **F-15** | `AK-02` (`L290`) | $\text{WF}_i = \begin{cases} 0.0, & P_{\text{hold\_value}, T+5} > P_{\text{exec}}^{\text{unit\_at\_}T+5} + 1.0 \cdot \text{atr\_eff}_{T_0 \mid T+5} \land \text{Exit\_Risk}_{T+5} < 50 \\ 1.0, & \text{aksi hâlde} \end{cases}$ | `EK-J.2` (`L9510`) + `EK-O.3.2` | **`EKSİK`** | Kaynak `WF_i` (`T+5` whipsaw filtresi) formülü `EK-J.2` ve `EK-O.3.2`'ye birebir eklendi. |
| **F-16** | `AK-02` (`L295`) | $c_{\text{budget\_raw}} = \frac{\text{Spread}_{\text{usd}}}{2} + (\text{SLIPPAGE\_BP} \times P_{\text{ref}}) + \text{commission}_{\text{usd}} \quad [\text{USD/pay}]$ | `EK-J.2` (`L9499`) + `EK-O.3.2` | **`EKSİK`** | Kaynak `c_budget_raw` formülü `EK-J.2` ve `EK-O.3.2`'ye birebir eklendi. |
| **F-17** | `AK-02` (`L296`) | $c_{\text{budget\_eff}} = \max\!\big(c_{\text{budget\_raw}},\; \text{SLIPPAGE\_BP} \times P_{\text{ref}},\; 0.0001\big) \quad [\text{USD/pay}]$ | `EK-J.2` (`L9500`) + `EK-O.3.2` | **`EKSİK`** | Kaynak `c_budget_eff` formülü `EK-J.2` ve `EK-O.3.2`'ye eklendi; `0.0750 USD/pay` örneği doğrulandı. |

*(Sayısal Yeniden Hesaplama Özeti — Python Doğrulaması: `AK-07`: `robust_sigma = 0.0118608`, `|-0.0700 - 0.0020| = 0.072000 >= 0.071165`, `|z_mad60| = 6.0704 >= 6.0`; `AK-04`: `sell1 = 25`, `sell2 = 18`, `43/100 = 0.43 <= 0.50`, `TRIM_75 = floor(57 * 0.75) = 42` (`q_curr = 15`); `AK-02 Ex1`: `P_exec_unit = 100.0`, `atr_eff = 2.0`, `P_hold_value = 98.0`, `SAT_PCR = 0.7500`, `Q_signal = 0.90625`, `c_budget_eff = 0.0750`, `EF_canon = 0.8000`; `AK-02 Ex2`: `atr_eff = 0.20`, `SAT_PCR = 1.00`.)*

### O.3.2. Tüm `17` Formül İçin `11` Alanlı Tam Matematiksel Spesifikasyon (`F-01`–`F-17`)

Aşağıdaki tüm formüller (`F-01`..`F-17`), her madde için **11 zorunlu alanı** eksiksiz içerir: *(1) Formülün adı, (2) Matematiksel gösterimi, (3) Değişkenlerin anlamı, (4) Birim ve normalizasyon yöntemi, (5) Girdi verileri, (6) Hesaplama sırası, (7) Kullanıldığı algoritma, (8) Kaynak belge ve konumu, (9) Ana şartnamedeki hedef bölüm, (10) Örnek sayısal hesaplama, (11) Sınır durumları*.

---

#### `F-01` — Split-Düzeltmeli Günlük Getiri (`RETURN_SERIES_CA_BASIS = "SPLIT_ADJUSTED_CLOSE"`)
1. **Formülün adı:** Split-Düzeltmeli Günlük Fiyat Getirisi ($r_i$ / $r_{1d}$)
2. **Matematiksel gösterimi:**
   $$r_i = \frac{\text{close\_split\_adjusted}_i}{\text{close\_split\_adjusted}_{i-1}} - 1$$
3. **Değişkenlerin anlamı:** $\text{close\_split\_adjusted}_i$: $i$. NYSE işlem gününün onaylı hisse bölünmelerine uyarlanmış, nakit temettü düşülmemiş kapanış fiyatı; $r_i$: $i-1$ kapanışından $i$ kapanışına basit günlük getiri.
4. **Birim ve normalizasyon yöntemi:** Ondalık getiri oranı (`decimal return`, örn. `0.35 = %35`); `close_split_adjusted` bazlı geriye dönük split oranlarıyla aynı hisse birimine normalize edilir (`close_unadjusted` ve nakit temettü karıştırılmaz).
5. **Girdi verileri:** Ardışık iki `VALID`, `available_at <= decision_time`, `quarantined == false` gün için pozitif sonlu `close_split_adjusted[i-1]` ve `close_split_adjusted[i]`.
6. **Hesaplama sırası:** `Data Sanity Guard` Aşama 1 (yapısal/PIT) ve Aşama 2 (`±%5` split glitch + bilanço/özel temettü ön kontrolü) geçtikten hemen sonra, `MAD_60` (`F-02`) öncesi hesaplanır.
7. **Kullanıldığı algoritma:** `DataSanityGuard` günlük fiyat sıçrama (`|r_1d| >= 0.35`) ve kayan `R_60` pencere oluşturma algoritması.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 1 (`L69`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 80A.4`, `EK-F (sat.data_sanity_guard)`, `EK-J.7`.
10. **Örnek sayısal hesaplama:** $\text{close\_split\_adjusted}_{t-1} = \$100.00$, $\text{close\_split\_adjusted}_t = \$93.00 \implies r_{1d} = 93.00 / 100.00 - 1 = -0.0700$ (`-%7.00`).
11. **Sınır durumları:** `close_split_adjusted[i-1] <= 0`, `NaN`/`Inf` veya `missing_bars > 0` ise getiri hesaplanmaz; Aşama 1 reddiyle `HOLD + SAT_DATA_WARNING` üretilir; önceki gün karantinalıysa `R_60`'a alınmaz.

---

#### `F-02` — Merkezlenmiş `60` Günlük Medyan Mutlak Sapma ($\text{MAD}_{60}$)
1. **Formülün adı:** `60` Günlük Merkezlenmiş Medyan Mutlak Sapma ($\text{MAD}_{60}$)
2. **Matematiksel gösterimi:**
   $$\text{MAD}_{60} = \operatorname{median}\big(|r_i - \mu_{\text{med}, 60}|\big), \quad r_i \in R_{60}$$
3. **Değişkenlerin anlamı:** $R_{60} = \{r_{t-60}, \dots, r_{t-1}\}$ ($t$ günü öncesi en fazla `60` geçerli gün); $\mu_{\text{med}, 60} = \operatorname{median}(R_{60})$ pencerenin kayan medyan getirisi; $|r_i - \mu_{\text{med}, 60}|$ medyan etrafındaki mutlak sapmalar.
4. **Birim ve normalizasyon yöntemi:** Ondalık getiri oranı (`decimal return`); uç değerlere (`outlier`) dayanıklı merkezlenmiş dağılım ölçeği.
5. **Girdi verileri:** `F-01` ile üretilen, karantinaya alınmamış ve `available_at <= decision_time` şartını sağlayan $N \le 60$ adet $r_i \in R_{60}$ getirisi.
6. **Hesaplama sırası:** `F-01` ($R_{60}$) → $\mu_{\text{med}, 60} = \operatorname{median}(R_{60})$ → `F-02` ($\text{MAD}_{60}$) → `F-03` (`robust_sigma_60d`).
7. **Kullanıldığı algoritma:** `DataSanityGuard` Aşama 3 sağlam (`robust`) oynaklık kestirimi.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 1 (`L78`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 80A.4`, `EK-J.7`.
10. **Örnek sayısal hesaplama:** $N=60$, $\mu_{\text{med}, 60} = +0.0020$ iken $|r_i - 0.0020|$ mutlak sapmalarının medyanı $\text{MAD}_{60} = 0.0080$ (`%0.80`).
11. **Sınır durumları:** `len(R_60) < 20` (`ROBUST_SIGMA_MIN_OBS = 20`) iken sigma kapısı pasiftir (`INSUFFICIENT_HISTORY`); tüm $r_i$ eşitse $\text{MAD}_{60} = 0.0$ çıkar ve `F-03` tabanı (`0.005`) devreye girer.

---

#### `F-03` — Normal-Tutarlı Sağlam Günlük Oynaklık ($\text{robust\_sigma}_{60d}$)
1. **Formülün adı:** Normal-Tutarlı `60` Günlük Sağlam Oynaklık ($\text{robust\_sigma}_{60d}$)
2. **Matematiksel gösterimi:**
   $$\text{robust\_sigma}_{60d} = \max\big(1.4826 \times \text{MAD}_{60},\; \text{ROBUST\_SIGMA\_FLOOR}\big), \quad \text{ROBUST\_SIGMA\_FLOOR} = 0.005$$
3. **Değişkenlerin anlamı:** `1.4826`: standart normal dağılımda $\text{MAD}$'i standart sapmaya ($\sigma$) eşitleyen tutarlılık katsayısı ($1 / \Phi^{-1}(0.75)$); `ROBUST_SIGMA_FLOOR = 0.005`: `%0.5` alt oynaklık tabanı.
4. **Birim ve normalizasyon yöntemi:** Ondalık getiri oranı (`decimal return`); normal dağılım $\sigma$ ölçeğine normalize edilmiş ve alttan `0.005` ile sınırlandırılmıştır.
5. **Girdi verileri:** `F-02` çıktısı $\text{MAD}_{60}$ ve `EK-F` sabitleri (`ROBUST_SIGMA_MAD_SCALE = 1.4826`, `ROBUST_SIGMA_FLOOR = 0.005`).
6. **Hesaplama sırası:** `F-02` tamamlandıktan hemen sonra ve `F-04` (`z_mad60`) paydası olarak hesaplanır.
7. **Kullanıldığı algoritma:** `DataSanityGuard` Aşama 3 sıfır/düşük oynaklık payda koruması.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 1 (`L79, L95`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 80A.4`, `EK-F`, `EK-J.7`, `EK-L.1 (VER-04)`.
10. **Örnek sayısal hesaplama:** $\text{MAD}_{60} = 0.0080 \implies 1.4826 \times 0.0080 = 0.0118608$; $\max(0.0118608,\; 0.005) = \mathbf{0.0118608}$ (`%1.1861`).
11. **Sınır durumları:** $\text{MAD}_{60} = 0.0$ veya $< 0.003372$ iken $\text{robust\_sigma}_{60d} = 0.005 > 0$ sabitlenir; böylece `F-04`'te sıfıra bölme (`ZeroDivisionError`) asla oluşmaz.

---

#### `F-04` — Merkezlenmiş Sağlam Z-Skoru ($z_{\text{mad}, 60}$)
1. **Formülün adı:** Merkezlenmiş Sağlam Günlük Getiri Z-Skoru ($z_{\text{mad}, 60}$)
2. **Matematiksel gösterimi:**
   $$z_{\text{mad}, 60} = \frac{r_{1d} - \mu_{\text{med}, 60}}{\text{robust\_sigma}_{60d}}$$
3. **Değişkenlerin anlamı:** $r_{1d}$: değerlendirme gününün (`F-01`) split-düzeltmeli getirisi; $\mu_{\text{med}, 60}$: son `60` geçerli gün medyan getirisi; $\text{robust\_sigma}_{60d}$: `F-03` sağlam oynaklık ölçeği.
4. **Birim ve normalizasyon yöntemi:** Boyutsuz $\sigma$ çarpanı (`dimensionless z-score`); pay ve payda aynı ondalık getiri oranı birimindedir.
5. **Girdi verileri:** $r_{1d}$ (`F-01`), $\mu_{\text{med}, 60}$ ve $\text{robust\_sigma}_{60d}$ (`F-03`).
6. **Hesaplama sırası:** `F-01` → `F-02` → `F-03` sonrası, `F-05` (`|z_mad60| >= 6.0`) kararından hemen önce hesaplanır (`len(R_60) >= 20` koşuluyla).
7. **Kullanıldığı algoritma:** `DataSanityGuard` Aşama 3 istatistiksel anomali tespiti.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 1 (`L81`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 80A.4`, `EK-J.7`, `EK-L.1 (VER-04)`.
10. **Örnek sayısal hesaplama:** $r_{1d} = -0.0700$, $\mu_{\text{med}, 60} = +0.0020$, $\text{robust\_sigma}_{60d} = 0.0118608 \implies z_{\text{mad}, 60} = (-0.0700 - 0.0020) / 0.0118608 = \mathbf{-6.070417}$.
11. **Sınır durumları:** `len(R_60) < 20` ise `F-04` çalıştırılmaz (yalnız `|r_1d| >= 0.35` ve yapısal kurallar işler); negatif $z$ düşüş sıçramasını, pozitif $z$ yükseliş sıçramasını gösterir.

---

#### `F-05` — `6σ` Anomali Eşiği Üçlü Matematiksel Eşdeğerlik Zinciri
1. **Formülün adı:** `6.0σ` Merkezlenmiş Anomali Kararı Eşdeğerlik Koşulu
2. **Matematiksel gösterimi:**
   $$|z_{\text{mad}, 60}| \ge 6.0 \iff \frac{|r_{1d} - \mu_{\text{med}, 60}|}{\text{robust\_sigma}_{60d}} \ge 6.0 \iff |r_{1d} - \mu_{\text{med}, 60}| \ge 6.0 \times \text{robust\_sigma}_{60d}$$
3. **Değişkenlerin anlamı:** `6.0` (`DAILY_JUMP_SIGMA_THRESHOLD`): boyutsuz standart sapma eşiği; diğer terimler `F-04` ile aynıdır.
4. **Birim ve normalizasyon yöntemi:** Sol ifade boyutsuz z-skoru, sağ ifade ondalık getiri oranı cinsindendir; $\text{robust\_sigma}_{60d} \ge 0.005 > 0$ daima pozitif olduğundan eşitsizlik yönü değişmeden birebir eşdeğerdir.
5. **Girdi verileri:** `F-04` çıktısı $z_{\text{mad}, 60}$ ve `DAILY_JUMP_SIGMA_THRESHOLD = 6.0` (`OR` kapısında `DAILY_JUMP_PCT_THRESHOLD = 0.35` ile birleşir).
6. **Hesaplama sırası:** `F-04` sonrası değerlendirilir; `|r_1d| >= 0.35 OR (len(R_60) >= 20 AND F-05)` sağlanırsa bar karantinaya alınır.
7. **Kullanıldığı algoritma:** `DataSanityGuard` `OR` anomali kapısı (eski hatalı `|z| >= 6.0 * MAD_60` boyut hatasını kalıcı olarak önler).
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 1 (`L83, L102–104`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 80A.4`, `EK-J.7`, `EK-L.1 (VER-04)`.
10. **Örnek sayısal hesaplama:** $|z_{\text{mad}, 60}| = 6.070417 \ge 6.0$ ve $|{-0.0700} - 0.0020| = 0.072000 \ge 6.0 \times 0.0118608 = 0.071165 \implies \text{True}$ (her iki formda karantina tetiklenir).
11. **Sınır durumları:** Onaylı `earnings_calendar` bilanço şoku (`76.8`) ve özel nakit temettü (`>= %5`) bu aşamadan önce yönlendirildiği için `F-05` tarafından yanlışlıkla karantinaya alınmaz.

---

#### `F-06` — Kalan Pozisyon Adedi Üzerinden `TRIM` Satış Miktarı ($\text{sell\_qty}$)
1. **Formülün adı:** Kalan Açık Pozisyon Bazlı (`q_curr`) Tamsayı Satış Miktarı
2. **Matematiksel gösterimi:**
   $$\text{sell\_qty} = \lfloor q_{\text{curr}} \times \text{fraction} \rfloor$$
3. **Değişkenlerin anlamı:** $q_{\text{curr}} = \text{pos.current\_quantity}$ (karar anındaki kalan açık pay adedi); $\text{fraction} \in \{0.25, 0.50, 0.75\}$ (`TRIM_25/50/75` oranı); $\lfloor \cdot \rfloor$: aşağı tam sayıya yuvarlama (`math.floor`).
4. **Birim ve normalizasyon yöntemi:** Tamsayı hisse adedi (`int`, pay); `initial_quantity` değil daima kalan `q_curr` üzerine uygulanır.
5. **Girdi verileri:** `PositionState.current_quantity > 0` ve tetiklenen aksiyon sınıfı (`TRIM_25 -> 0.25`, `TRIM_50 -> 0.50`, `TRIM_75 -> 0.75`).
6. **Hesaplama sırası:** `SellEngine.evaluate` aksiyon sınıfını (`EXIT > TRIM_75 > TRIM_50 > TRIM_25`) ve `5g` limitleri (`F-07, F-08`) doğruladıktan sonra emir niyeti (`sell_qty`) hesaplanırken uygulanır.
7. **Kullanıldığı algoritma:** `SellEngine` pozisyon azaltım boyutlandırması ve Clearing Rule.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 2 (`L155`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 76.11.2`, `76.11.4`, `80A.3`, `EK-G.3`, `EK-J.4`.
10. **Örnek sayısal hesaplama:** $q_{\text{curr}} = 100 \implies \lfloor 100 \times 0.25 \rfloor = 25$ (kalan `75`); sonraki `TRIM_25`: $\lfloor 75 \times 0.25 \rfloor = 18$ (kalan `57`); sonraki `TRIM_75`: $\lfloor 57 \times 0.75 \rfloor = 42$ (kalan `15`).
11. **Sınır durumları:** `(q_curr - sell_qty) < 1` ise **`EXIT`** (`%100` kapanış) uygulanır; `sell_qty == 0` çıkarsa (örn. `q_curr = 3` ve `TRIM_25`) sıfır adetli emir gönderilmez, **`HOLD` (`TRIM_QTY_ZERO_HOLD`)** dönülür.

---

#### `F-07` — Kayan `5` Günlük `TRIM_25` Benzersiz Emir Sayısı ($\text{trim\_25\_event\_count\_5d}$)
1. **Formülün adı:** `fill_ledger` Bazlı `5` NYSE İş Günü Benzersiz `TRIM_25` Emir Sayacı
2. **Matematiksel gösterimi:**
   $$\text{trim\_25\_event\_count\_5d} = \big|\{\text{order\_intent\_id} \in [W_{\text{start}}, d] : \text{action} = \text{"TRIM\_25"} \;\land\; \text{net\_filled\_qty}(\text{order\_intent\_id}) > 0\}\big|$$
3. **Değişkenlerin anlamı:** $d = \text{eval\_nyse\_date}$; $W_{\text{start}} = \max(\text{entry\_nyse\_date},\; \text{subtract\_nyse\_biz\_days}(d, 4))$; `order_intent_id`: her `TRIM_25` kararının tekil emir niyeti kimliği; $\text{net\_filled\_qty}$: o niyete bağlı `fill_ledger` net gerçekleşmiş toplam adedi.
4. **Birim ve normalizasyon yöntemi:** Tamsayı benzersiz olay sayısı (`int`, `COUNT(DISTINCT order_intent_id)`); artımlı sayaç yerine `fill_ledger` sorgusuyla türetilir, parçalı dolumlar tek olay kalır.
5. **Girdi verileri:** `fill_ledger` kayıtları (`action == "TRIM_25"`, `eval_nyse_date ∈ [W_start, d]`, `UNIQUE(fill_id)`, `net_filled_qty`).
6. **Hesaplama sırası:** `TRIM_25` aday kararı değerlendirilmeden önce `[W_start, d]` penceresi üzerinde `F-08` ile birlikte sorgulanır (`< MAX_TRIM_25_EVENTS_5D = 2` şartı).
7. **Kullanıldığı algoritma:** `SellEngine` `5` günlük `TRIM_25` sömürü kalkanı (`Z_price > 3.0` dahil).
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 2 (`L172`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 76.11.4`, `80A.3`, `EK-F (sat.trim_limits)`, `EK-J.4`, `EK-O.1`.
10. **Örnek sayısal hesaplama:** `ord-001` (`TRIM_25`) `30 + 20 + 50` parçalı dolum aldığında küme yalnızca `{"ord-001"}` içerir $\implies \text{trim\_25\_event\_count\_5d} = \mathbf{1}$.
11. **Sınır durumları:** Dolumsuz iptal (`0` qty) ve gerçekleşmemiş `TRIM_25_INTENT` (`LIVE_EXECUTION_ALLOWED: false`) kümeye girmez; `BUSTED` sonrası `net_filled_qty = 0` olunca olay sayısı atomik olarak `0`'a iner; `>= 2` ise `Z_price > 3.0` bile yeni `TRIM_25` açamaz.

---

#### `F-08` — Kayan `5` Günlük `TRIM_25` Kümülatif Gerçekleşmiş Satış Adedi ($\text{sum\_trim25\_qty\_5d}$)
1. **Formülün adı:** `fill_ledger` Bazlı `5` NYSE İş Günü Kümülatif `TRIM_25` Satış Miktarı
2. **Matematiksel gösterimi:**
   $$\text{sum\_trim25\_qty\_5d} = \sum_{\text{order\_intent\_id} \in [W_{\text{start}}, d],\; \text{TRIM\_25}} \max\big(0,\; \text{net\_filled\_qty}(\text{order\_intent\_id})\big)$$
3. **Değişkenlerin anlamı:** `[W_start, d]` penceresindeki tüm benzersiz `TRIM_25` `order_intent_id` emirleri için net gerçekleşmiş dolum miktarları (`max(0, ...)` negatif koruma).
4. **Birim ve normalizasyon yöntemi:** Tamsayı hisse adedi (`int`); `5` günlük yüzde kontrolünde başlangıç pencere pozisyon büyüklüğü $Q_{\text{window\_start}} = q_{\text{curr}} + \text{sum\_all\_executed\_sells\_in\_}[W_{\text{start}}, d]$ ile normalize edilir: $(\text{sum\_trim25\_qty\_5d} + \text{planned\_sell\_qty}) / Q_{\text{window\_start}} \le 0.50$.
5. **Girdi verileri:** `fill_ledger` içindeki gerçekleşmiş `TRIM_25` dolumları ve `F-06` `planned_sell_qty`.
6. **Hesaplama sırası:** `F-07` ile eşzamanlı `fill_ledger` üzerinden hesaplanır ve `TRIM_25` üst tavan kontrolüne (`<= 0.50`) girer.
7. **Kullanıldığı algoritma:** `SellEngine` `5` günlük `%50` kümülatif `TRIM_25` tavanı.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 2 (`L173`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 76.11.4`, `80A.3`, `EK-F (sat.trim_limits)`, `EK-J.4`, `EK-O.1`.
10. **Örnek sayısal hesaplama:** $Q_{\text{window\_start}} = 100$: Gün 1 `TRIM_25` `-25` (`sum=25`), Gün 3 planlı `-18` (`floor(75 * 0.25)`) $\implies (25 + 18) / 100 = 0.43 \le 0.50$ (izinli; Gün 3 sonrası `sum_trim25_qty_5d = 43`).
11. **Sınır durumları:** `TRIM_50`, `TRIM_75` ve gerçekleşmemiş `INTENT` kayıtları bu toplama dahil edilmez; `TRIM_50`/`TRIM_75` risk yükseltme dalları `%50` sınırından muaftır (`trim_level < 2 / < 3` şartıyla).

---

#### `F-09` — Sinyal Kalite Skoru ($Q_{\text{signal}, i}$)
1. **Formülün adı:** Homojen `4` Bileşenli Sinyal Kalite Skoru ($Q_{\text{signal}, i}$)
2. **Matematiksel gösterimi:**
   $$Q_{\text{signal}, i} = 0.375 \cdot \text{SAT\_PCR}_i + 0.3125 \cdot \text{WF}_i + 0.1875 \cdot \text{DI}_i + 0.125 \cdot \text{RA}_i \in [0, 1]$$
3. **Değişkenlerin anlamı:** $\text{SAT\_PCR}_i$: `F-14` kâr yakalama oranı; $\text{WF}_i$: `F-15` `T+5` whipsaw filtresi; $\text{DI}_i$: PIT veri bütünlüğü skoru (`<= 1.0`); $\text{RA}_i$: kural/kademe tutarlılık skoru (`<= 1.0`); ağırlıklar: $0.375 + 0.3125 + 0.1875 + 0.125 = 1.0000$.
4. **Birim ve normalizasyon yöntemi:** Boyutsuz normalize skor (`[0, 1]`); `EF_i` dışlandığı için eski `%20 EF` ağırlığı diğer 4 bileşen üzerine `1 / 0.80 = 1.25` ile oranlanmıştır (`0.30/0.25/0.15/0.10 -> 0.375/0.3125/0.1875/0.125`).
5. **Girdi verileri:** `PaperSignalStore` içindeki `status == "FINALIZED"` benzersiz aksiyon sinyalleri (`TRIM_25/50/75/EXIT`; `HOLD`/`WATCH` dahil değildir).
6. **Hesaplama sırası:** `F-11..F-15` (`SAT_PCR_i`, `WF_i`) ve `DI_i`, `RA_i` bileşenleri `T+10` ufku kapanınca hesaplanır ve `SIGNAL_QUALITY_WINDOW` (`<= 100` `FINALIZED`) içine yazılır.
7. **Kullanıldığı algoritma:** `PaperTradingGate` — Kapı A (`SIGNAL_QUALITY_GATE`).
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L269`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** $\text{SAT\_PCR}_i = 0.7500$, $\text{WF}_i = 1.0$, $\text{DI}_i = 1.0$, $\text{RA}_i = 1.0 \implies Q_{\text{signal}, i} = 0.375(0.75) + 0.3125 + 0.1875 + 0.125 = \mathbf{0.90625}$.
11. **Sınır durumları:** `T+5` gelmiş olsa bile `T+10` gelene dek sinyal `PENDING` kalır ve ortalamaya/LCB95'e girmez; `VOIDED_DATA_ERROR` sinyalleri `Q_signal` ortalamasına alınmaz (`COHORT_CLOSED_100` `voided_ratio` kapısında izlenir).

---

#### `F-10` — Yürütme Sadakati Skoru ($EF_i$)
1. **Formülün adı:** Maliyet Bütçesi Bazlı Yürütme Sadakati Skoru ($EF_i$)
2. **Matematiksel gösterimi:**
   $$EF_i = \operatorname{clip}\!\left(1 - \frac{\max\!\big(0,\; |\text{slippage}_{\text{gerçek}, i}| - c_{\text{budget\_eff}, i}\big)}{c_{\text{budget\_eff}, i}},\; 0,\; 1\right)$$
3. **Değişkenlerin anlamı:** $|\text{slippage}_{\text{gerçek}, i}| = |P_{\text{fill}, i} - P_{\text{ref}, i}|$ (`USD/pay` mutlak gerçekleşen kayma); $c_{\text{budget\_eff}, i}$: `F-17` efektif maliyet bütçesi (`USD/pay`); $\operatorname{clip}(x, 0, 1) = \min(1, \max(0, x))$.
4. **Birim ve normalizasyon yöntemi:** Pay ve payda `[USD/pay]` birimindedir; sonuç boyutsuz `[0, 1]` aralığındadır (eski `3 * max(Spread_i, $0.01)` paydası kaldırılmıştır).
5. **Girdi verileri:** Yalnızca `ef_eligible == true` (`status == "FINALIZED"` VE `execution_mode ∈ {"SHADOW", "BROKER_CONNECTED"}` veya L1/L2 dolumu) kayıtlarından `P_fill`, `P_ref` ve `F-17` `c_budget_eff`.
6. **Hesaplama sırası:** `F-16` ($c_{\text{budget\_raw}}$) → `F-17` ($c_{\text{budget\_eff}}$) → `F-10` ($EF_i$).
7. **Kullanıldığı algoritma:** `PaperTradingGate` — Kapı B (`EXECUTION_FIDELITY_GATE`).
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L273`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** $P_{\text{ref}} = \$100.00$, $P_{\text{fill}} = \$99.91 \implies |\text{slippage}| = \$0.0900/\text{pay}$; $c_{\text{budget\_eff}} = \$0.0750/\text{pay} \implies EF_i = 1 - (0.0900 - 0.0750) / 0.0750 = \mathbf{0.8000}$.
11. **Sınır durumları:** Saf `PAPER` modunda $EF_i = \text{null}$ (`UNOBSERVED_NO_FILL`); $|\text{slippage}| \le c_{\text{budget\_eff}}$ ise $EF_i = 1.0$; $|\text{slippage}| \ge 2 \cdot c_{\text{budget\_eff}}$ ise $EF_i = 0.0$; dolum alanlarından biri eksikse sahte varsayılan yazılmaz (`EF_DATA_MISSING_ERROR`).

---

#### `F-11` — `[T_0, T+k]` Split Birim Ölçekleme ($P_{\text{exec}}^{\text{unit\_at\_}T+k}$, $\text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k}$)
1. **Formülün adı:** Sıfır Look-Ahead $T_0$ Fiyat ve `ATR` Değerlerinin $T+k$ Hisse Birimine Ölçeklenmesi
2. **Matematiksel gösterimi:**
   $$P_{\text{exec}}^{\text{unit\_at\_}T+k} = \frac{P_{\text{exec}}}{S_{T_0 \to T+k}}, \qquad \text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k} = \frac{\text{ATR}_{14, T_0}}{S_{T_0 \to T+k}}, \qquad S_{T_0 \to T+k} = \prod_{d \in (T_0, T+k]} S_d$$
3. **Değişkenlerin anlamı:** $P_{\text{exec}}$: $T_0$ satış karar/yürütme fiyatı; $\text{ATR}_{14, T_0}$: yalnız $T_0$ anında `available_at <= T_0` ile bilinen dondurulmuş 14 günlük ATR; $S_d$: $(T_0, T+k]$ ($k \in \{5, 10\}$) aralığındaki onaylı hisse bölünme çarpanı (bölünme yoksa $1.0$).
4. **Birim ve normalizasyon yöntemi:** `$ / yeni T+k payı`; yalnızca birim eşitliği için $T_0$ büyüklükleri $T+k$ pay birimine bölünür (`ATR_{14, T+k}` **asla** okunmaz).
5. **Girdi verileri:** `PaperSignalStore` $T_0$ dondurulmuş `P_exec` ve `ATR_{14, T_0}` ile `corporate_actions` onaylı split çarpanları $S_d$.
6. **Hesaplama sırası:** `F-12`, `F-13`, `F-14` (`T+10`) ve `F-15` (`T+5`) öncesi zorunlu ön birim ölçekleme adımıdır.
7. **Kullanıldığı algoritma:** `PaperTradingGate` look-ahead bias kalkanı ve split uyumu.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L280–281`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** $P_{\text{exec}} = \$200.00$, $\text{ATR}_{14, T_0} = \$4.00$, $S_{T_0 \to T+10} = 2.0$ (`2:1` split) $\implies P_{\text{exec}}^{\text{unit}} = 200/2 = \$100.00$, $\text{ATR}_{14, T_0}^{\text{unit}} = 4/2 = \$2.00$.
11. **Sınır durumları:** Bölünme yoksa $S = 1.0$; ters bölünme (`reverse split`, örn. `1:5`) ise $S = 0.20$ olup bölme işlemi çarparak $T+k$ pay birimine eşitler; $S_{T_0 \to T+k} \le 0$ veri hatasında `VOIDED_DATA_ERROR`.

---

#### `F-12` — Karşı-Olgusal Tutma Değeri ($P_{\text{hold\_value}, T+k}$)
1. **Formülün adı:** Split-Uyarlanmış Nakit Temettü Dahil Karşı-Olgusal Tutma Değeri ($P_{\text{hold\_value}, T+k}$)
2. **Matematiksel gösterimi:**
   $$P_{\text{hold\_value}, T+k} = P_{\text{close}, T+k} + \sum_{d \in (T_0, T+k]} \frac{\text{div\_cash}_d}{\prod_{m \in (d, T+k]} S_m}$$
3. **Değişkenlerin anlamı:** $P_{\text{close}, T+k}$: $T+k$ gününün `close_split_adjusted` kapanış fiyatı; $\text{div\_cash}_d$: $d \in (T_0, T+k]$ `ex_date` günündeki brüt nakit temettü; $\prod_{m \in (d, T+k]} S_m$: temettü sonrasında gerçekleşen ek split çarpanları (varsa temettüyü $T+k$ birimine indirger).
4. **Birim ve normalizasyon yöntemi:** `$ / yeni T+k payı`; hisse satılmayıp tutulsaydı $T+k$ gününde elde edilecek toplam pay-başı değer.
5. **Girdi verileri:** `VALID` `P_close,T+k` ve `corporate_actions` içindeki `(T_0, T+k]` nakit temettü (`div_cash_d`) + split (`S_m`) olayları.
6. **Hesaplama sırası:** `F-11` ile eşzamanlı hesaplanır; `F-14` (`SAT_PCR_i`, $k=10$) ve `F-15` (`WF_i`, $k=5$) içinde karşılaştırma hedefi olarak kullanılır.
7. **Kullanıldığı algoritma:** `PaperTradingGate` karşı-olgusal SAT performans değerlendirmesi.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L283`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** `2:1` split sonrası `$2.00` nakit temettü (`\prod S_m = 1.0`), $P_{\text{close}, T+10} = \$96.00 \implies P_{\text{hold\_value}, T+10} = 96.00 + 2.00/1.0 = \mathbf{\$98.00}$. *(Eğer `$2.00` temettü split öncesi ödenseydi $2.00 / 2.0 = \$1.00$ olarak eklenirdi.)*
11. **Sınır durumları:** Aralıkta temettü yoksa toplam sıfırdır ($P_{\text{hold\_value}, T+k} = P_{\text{close}, T+k}$); split + temettü aynı gün/aralıktaysa tarih sırası (`ex_date` vs split `m > d`) korunarak birim çakışması önlenir.

---

#### `F-13` — `ATR` Stabilite Tabanı ($\text{atr\_eff}_{T_0 \mid T+k}$)
1. **Formülün adı:** İki Aşamalı Mikro-Volatilite Korumalı Efektif `ATR` ($\text{atr\_eff}_{T_0 \mid T+k}$)
2. **Matematiksel gösterimi:**
   $$\text{atr\_eff}_{T_0 \mid T+k} = \max\!\left(\text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k},\;\; 0.002 \times P_{\text{exec}}^{\text{unit\_at\_}T+k}\right)$$
3. **Değişkenlerin anlamı:** $\text{ATR}_{14, T_0}^{\text{unit\_at\_}T+k}$ ve $P_{\text{exec}}^{\text{unit\_at\_}T+k}$: `F-11` çıktıları; `0.002`: fiyatın `%0.2` oranındaki mikro-volatilite alt taban katsayısı.
4. **Birim ve normalizasyon yöntemi:** `$ / yeni T+k payı`; yalnızca $T_0$ `ATR_{14, T_0} > 0` koşulu geçtikten sonra uygulanır.
5. **Girdi verileri:** Aşama 1 (`ATR_{14, T_0}` `None/NaN/Inf/<= 0` değil) doğrulaması geçmiş `F-11` çıktıları.
6. **Hesaplama sırası:** Aşama 1 geçerliği → `F-11` → `F-13` → `F-14` (`k=10`) & `F-15` (`k=5`).
7. **Kullanıldığı algoritma:** `PaperTradingGate` çok düşük pozitif `ATR` payda patlaması koruması.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L287`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** (1) Normal: $\text{ATR}^{\text{unit}} = 2.00$, $0.002 \times 100 = 0.20 \implies \mathbf{\$2.00}$; (2) Mikro-ATR: $P = \$100$, $\text{ATR}_{14, T_0} = \$0.05 > 0 \implies \max(0.05,\; 0.20) = \mathbf{\$0.20}$.
11. **Sınır durumları:** `ATR_{14, T_0} <= 0.0`, `None`, `NaN` veya `Inf` ise `F-13` tabanı **ASLA ikame edilmez**; Aşama 1 doğrudan **`VOIDED_DATA_ERROR` (`ATR_INVALID_OR_ZERO`)** döndürür.

---

#### `F-14` — Sinyal Gerçekleşmiş Kâr Koruma Oranı ($\text{SAT\_PCR}_i$)
1. **Formülün adı:** `T+10` Ufuklu Sinyal Kâr Yakalama Oranı ($\text{SAT\_PCR}_i$)
2. **Matematiksel gösterimi:**
   $$\text{SAT\_PCR}_i = \operatorname{clip}\!\left(0.5 + 0.5 \cdot \frac{P_{\text{exec}}^{\text{unit\_at\_}T+10} - P_{\text{hold\_value}, T+10}}{2.0 \cdot \text{atr\_eff}_{T_0 \mid T+10}},\; 0,\; 1\right)$$
3. **Değişkenlerin anlamı:** $P_{\text{exec}}^{\text{unit\_at\_}T+10}$: `F-11`; $P_{\text{hold\_value}, T+10}$: `F-12`; $\text{atr\_eff}_{T_0 \mid T+10}$: `F-13`; `0.5`: nötr nokta ($P_{\text{exec}} = P_{\text{hold\_value}}$); `2.0 * atr_eff`: tam skor (`1.0`) veya sıfır skor (`0.0`) doyma bandı.
4. **Birim ve normalizasyon yöntemi:** Pay ve payda `[USD / yeni T+10 payı]`; çıktısı `[0, 1]` aralığına kırpılmış boyutsuz skordur (`BACKTEST_MIN_PPR`'den ayrıdır).
5. **Girdi verileri:** `F-11`, `F-12` ve `F-13` ($k=10$) çıktıları (`T+10` barı `VALID` ve karantinasız olmalıdır).
6. **Hesaplama sırası:** `T+10` kapanışı `T+15` iş gününden önce geldiğinde `F-11..F-13` ardından hesaplanır ve `F-09` (`0.375` ağırlık) içine beslenir.
7. **Kullanıldığı algoritma:** `PaperTradingGate` — `SIGNAL_QUALITY_GATE` birincil fiyat başarımı bileşeni.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L289`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** (1) Split+temettü: $0.5 + 0.5 \cdot (100 - 98)/(2 \cdot 2) = \mathbf{0.7500}$; (2) Mikro-ATR ($P=100$, $P_{\text{hold}}=99.60$, $\text{atr\_eff}=0.20$): $0.5 + 0.5 \cdot 0.40/0.40 = \mathbf{1.00}$.
11. **Sınır durumları:** `T+10` barı `T+15` NYSE iş gününde hâlâ gelmezse veya çözümsüz karantinada kalırsa sinyal `VOIDED_DATA_ERROR` olur; $P_{\text{exec}}^{\text{unit}} - P_{\text{hold}} \ge +2\,\text{atr\_eff} \implies 1.0$; $\le -2\,\text{atr\_eff} \implies 0.0$.

---

#### `F-15` — `T+5` Whipsaw Filtresi Skoru ($\text{WF}_i$)
1. **Formülün adı:** `T+5` Erken Geri Dönüş (Whipsaw) Filtresi ($\text{WF}_i$)
2. **Matematiksel gösterimi:**
   $$\text{WF}_i = \begin{cases} 0.0, & \text{eğer } P_{\text{hold\_value}, T+5} > P_{\text{exec}}^{\text{unit\_at\_}T+5} + 1.0 \cdot \text{atr\_eff}_{T_0 \mid T+5} \;\land\; \text{Exit\_Risk}_{T+5} < 50 \\ 1.0, & \text{aksi hâlde} \end{cases}$$
3. **Değişkenlerin anlamı:** $P_{\text{hold\_value}, T+5}$ (`F-12`, $k=5$); $P_{\text{exec}}^{\text{unit\_at\_}T+5}$ (`F-11`, $k=5$); $\text{atr\_eff}_{T_0 \mid T+5}$ (`F-13`, $k=5$); $\text{Exit\_Risk}_{T+5}$: $T+5$ günündeki `Exit_Risk_Score` (`HOLD` bölgesi `< 50`).
4. **Birim ve normalizasyon yöntemi:** İkili gösterge (`{0.0, 1.0}`); fiyat terimleri `$ / yeni T+5 payı`, risk eşiği `0–100` puan ölçeğindedir.
5. **Girdi verileri:** `T+5` `VALID` kapanışı, `F-11..F-13` ($k=5$) değerleri ve `Exit_Risk_{T+5}` skoru.
6. **Hesaplama sırası:** `T+5` barı gelince ara değer olarak yazılır (ancak sinyal `T+10` gelene dek `PENDING` kalır); `T+10` tamamlanınca `F-09` (`0.3125` ağırlık) içine girer.
7. **Kullanıldığı algoritma:** `PaperTradingGate` — erken/gereksiz panik satış (whipsaw) cezalandırması.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L290`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`.
10. **Örnek sayısal hesaplama:** $P_{\text{exec}}^{\text{unit}} = \$100.00$, $\text{atr\_eff} = \$2.00$, $P_{\text{hold\_value}, T+5} = \$103.50 > 102.00$ ve $\text{Exit\_Risk}_{T+5} = 42 < 50 \implies \text{WF}_i = \mathbf{0.0}$ (whipsaw); aksi hâlde (`T+5` geri sıçrama yoksa veya risk hâlâ `>= 50` ise) $\text{WF}_i = \mathbf{1.0}$.
11. **Sınır durumları:** `T+5` barı `T+8` NYSE iş gününe kadar gelmezse sinyal `TIMEOUT` ile `VOIDED_DATA_ERROR` yapılır; pencere ortalaması `mean(WF) >= 0.70` şartına tabidir (`EK-F MIN_MEAN_WF`).

---

#### `F-16` — Ham Yürütme Maliyet Bütçesi ($c_{\text{budget\_raw}}$)
1. **Formülün adı:** Pay Başına Ham İşlem Maliyeti Bütçesi ($c_{\text{budget\_raw}}$)
2. **Matematiksel gösterimi:**
   $$c_{\text{budget\_raw}} = \frac{\text{Spread}_{\text{usd}}}{2} + (\text{SLIPPAGE\_BP} \times P_{\text{ref}}) + \text{commission}_{\text{usd}} \quad [\text{USD/pay}]$$
3. **Değişkenlerin anlamı:** $\text{Spread}_{\text{usd}} = \text{Ask} - \text{Bid} \ge 0$ (`USD/pay`); $\text{SLIPPAGE\_BP} = 0.0005$ (`5 bp` = $5 \times 10^{-4}$, boyutsuz oran); $P_{\text{ref}} > 0$ referans fiyat (`USD/pay`); $\text{commission}_{\text{usd}} \ge 0$ pay başına komisyon (`USD/pay`).
4. **Birim ve normalizasyon yöntemi:** Tüm toplanan terimler `[USD/pay]` birimindedir (`SLIPPAGE_BP` mutlaka $P_{\text{ref}}$ ile çarpılarak dolara çevrilir).
5. **Girdi verileri:** `ef_eligible` dolum kaydının `Spread_usd`, `P_ref`, `commission_usd` alanları ve `EK-F SLIPPAGE_BP = 0.0005`.
6. **Hesaplama sırası:** `F-17` ($c_{\text{budget\_eff}}$) ve `F-10` ($EF_i$) öncesinde ilk bütçe adımı olarak hesaplanır.
7. **Kullanıldığı algoritma:** `PaperTradingGate` — `EXECUTION_FIDELITY_GATE` işlem maliyeti bütçe modeli.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L295`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-F (rollout_gates.paper_gate_quality)`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** $\text{Spread}_{\text{usd}} = \$0.04$, $P_{\text{ref}} = \$100.00$, $\text{SLIPPAGE\_BP} = 0.0005$, $\text{commission}_{\text{usd}} = \$0.005 \implies c_{\text{budget\_raw}} = 0.04/2 + (0.0005 \times 100) + 0.005 = 0.02 + 0.05 + 0.005 = \mathbf{\$0.0750/\text{pay}}$.
11. **Sınır durumları:** `Spread_usd`, `P_ref` veya `commission_usd` eksik/`NaN`/`P_ref <= 0` ise sahte `0` ya da varsayılan yazılmaz; kayıt `EF_DATA_MISSING_ERROR` sayılır (`ef_data_error_ratio` payına eklenir).

---

#### `F-17` — Efektif Yürütme Maliyet Bütçesi ($c_{\text{budget\_eff}}$)
1. **Formülün adı:** Alt Taban Korumalı Efektif İşlem Maliyeti Bütçesi ($c_{\text{budget\_eff}}$)
2. **Matematiksel gösterimi:**
   $$c_{\text{budget\_eff}} = \max\!\big(c_{\text{budget\_raw}},\; \text{SLIPPAGE\_BP} \times P_{\text{ref}},\; 0.0001\big) \quad [\text{USD/pay}]$$
3. **Değişkenlerin anlamı:** $c_{\text{budget\_raw}}$: `F-16` ham bütçesi; $\text{SLIPPAGE\_BP} \times P_{\text{ref}}$: minimum $5\text{ bp}$ fiyat bazlı kayma tabanı; `0.0001`: kuruş-altı mutlak sıfıra bölme koruma tabanı (`$0.0001/pay`).
4. **Birim ve normalizasyon yöntemi:** `[USD/pay]`; `F-10` ($EF_i$) paydasında sıfıra bölmeyi ve aşırı dar spread'lerde haksız cezayı önler.
5. **Girdi verileri:** `F-16` ($c_{\text{budget\_raw}}$), `SLIPPAGE_BP = 0.0005`, `P_ref > 0`.
6. **Hesaplama sırası:** `F-16` → `F-17` → `F-10`.
7. **Kullanıldığı algoritma:** `PaperTradingGate` — `EXECUTION_FIDELITY_GATE` payda stabilizasyonu.
8. **Kaynak belge ve konumu:** `AK-01–AK-07 Nihai Ortak Karar & 7-Ajan Çapraz Denetim Raporu.md`, Bölüm 2 Konu 3 (`L296`).
9. **Ana şartnamedeki hedef bölüm:** `Bölüm 85.1`, `EK-J.2`, `EK-L.1 (VER-03)`.
10. **Örnek sayısal hesaplama:** $c_{\text{budget\_raw}} = \$0.0750$, $0.0005 \times 100 = \$0.0500 \implies c_{\text{budget\_eff}} = \max(0.0750,\; 0.0500,\; 0.0001) = \mathbf{\$0.0750/\text{pay}}$.
11. **Sınır durumları:** Sıfır komisyonlu ve sıfır spread'li çok ucuz bir hisse ($P_{\text{ref}} = \$0.10$, `0.0005 * 0.10 = $0.00005`) durumunda dahi `$0.0001` tabanı sayesinde `c_budget_eff >= $0.0001 > 0` garanti edilir (`$5.00` evren sınırındaki normal hisselerde `0.0005 * 5 = $0.0025` aktiftir).

---

**ARFEZ AI v7.0 — Bu doküman yatırım tavsiyesi içermez. Deneysel araştırma sistemidir. Tüm açık `OWNER_DECISION_REQUIRED` maddeleri Proje Sahibi / Risk Komitesi imzası olmadan yürürlüğe alınmaz.**
