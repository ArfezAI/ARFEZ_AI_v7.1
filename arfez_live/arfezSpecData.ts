import {
  AgentRoleOwnership,
  CriticalSpecIssue,
  ImplementationStatusRow,
  OdrRecord,
  OperationalRule,
  SchemaEntitySummary,
} from '../types/spec';

export const CLASSIFICATION_META = {
  HATA: {
    label: 'HATA',
    description:
      'Şartnamenin kendi içinde çelişen veya teknik olarak yanlış davranışa yol açabilecek hükümler.',
  },
  EKSİK: {
    label: 'EKSİK',
    description:
      'Çalışır bir sistem için tanımlanmamış veya yeterince ayrıntılandırılmamış konular.',
  },
  'KARAR BEKLİYOR': {
    label: 'KARAR BEKLİYOR',
    description:
      'Proje Sahibi veya yetkili karar merciinin onayı olmadan değiştirilmemesi gereken hükümler.',
  },
  DOĞRULANAMADI: {
    label: 'DOĞRULANAMADI',
    description:
      'Şartnamede formül veya tasarım tanımlı olsa da çalışan Python paketi / CI testi olmadığı için çalışma zamanı doğrulanamayan konular.',
  },
} as const;

export const CRITICAL_ISSUES: CriticalSpecIssue[] = [
  {
    id: 'P0-01',
    priority: 'P0',
    title: 'Karar, emir niyeti ve gerçek dolum ayrımı',
    sections: ['79A.4', '80A.2', 'EK-G.2', 'EK-G.4c', 'EK-O.1'],
    classifications: ['HATA', 'EKSİK'],
    auditEvidenceStatus: 'arfez/core Python 3.11 + SQLite Mock OK (AK-08 & 46/47) / Canlı Broker & PG Açık',
    relatedOdrs: ['ODR-04', 'ODR-09'],
    summary:
      'AL/SAT kararı, kalıcı OrderIntent kaydı (INITIAL_ORDER_INTENT_STATUSES + reject_order_intent), ORDER_INTENT kapsamlı broker_event_seq, ON CONFLICT DO UPDATE yazımı, staged-copy rollback koruması ve AK-08 BUSTED/CORRECTED ters kayıt motoru birlikte ayrıştırılmalıdır.',
    currentSpecProblem:
      'Yerel Python 3.11 paketinde (arfez/core/portfolio_state_store.py & pipeline.py) OrderIntent ayrımı, ON CONFLICT DO UPDATE ve AK-08 BUSTED/CORRECTED mutabakatı tamamlanmıştır; ancak canlı broker, donanım HSM ve gerçek PostgreSQL SKIP LOCKED katmanı dış ortamda henüz doğrulanmamıştır.',
    normativeFix:
      'arfez/core/portfolio_state_store.py ve pipeline.py içinde apply_fill_adjustment() (parent_fill_id, çift-bust engeli, CLOSED yeniden açma, atomik net yeniden toplam), INITIAL_ORDER_INTENT_STATUSES, reject_order_intent(), BROKER_EVENT_SEQ_SCOPE="ORDER_INTENT" ve ON CONFLICT DO UPDATE çalıştırıldı ve 5/5 AK-08/SSOT + 46/47 EK-G.5 + 40/40 AK-40 testlerinde doğrulandı; canlı broker ve PG DDL açıktır.',
    acceptanceTestRef: '80A.2, 80A.6, EK-G.5 (46/47), SSOT/AK-08 (5/5), AK-40 (#7–#14)',
    simulatorKey: 'decision_fill_separation',
    blocksPhaseTransition: true,
  },
  {
    id: 'P0-02',
    priority: 'P0',
    title: 'Canlı işlem güvenliği ve Ed25519 yetkilendirmesi',
    sections: ['76.11.0', '85.1', 'EK-J.1'],
    classifications: ['HATA', 'EKSİK', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: 'arfez/core/auth_service.py Simüle Ed25519 OK (#25–#30) / Donanım HSM=false & ODR-01',
    relatedOdrs: ['ODR-01', 'ODR-02'],
    summary:
      'PaperTradingGate tek başına canlı işlem kilidini açamamalı; statik config kilidi, Ed25519 + RFC 8785 JCS 2/3 komite quorumu, nonce ve Kill Switch birlikte doğrulanmalıdır.',
    currentSpecProblem:
      'Simüle AuthorizationService (Ed25519/JCS, 2/3 quorum, atomic nonce, 1/3 revoke) yerel Python testlerinde geçmiştir; ancak gerçek donanım HSM (HSM_ED25519_CAPABILITY_VERIFIED=false), canlı broker ve ODR-01 PROJECT_OWNER imzası hâlâ kilitlidir.',
    normativeFix:
      'arfez/core/auth_service.py ve gates.py içinde PaperTradingGate + Ed25519/JCS 2/3 quorum, 24s/5-seans TTL, replay nonce ve revoke akışları AK-40 (#25–#30) ile doğrulandı; LIVE_EXECUTION_ALLOWED=false ve AUTO_EXECUTE_DEFAULT=false kilitleri HSM + ODR-01 olmadan açılamaz.',
    acceptanceTestRef: 'EK-J.1 (AK-01), EK-O.2 (#25–#30 PASS_LOCAL_SIM)',
    simulatorKey: 'live_security_gate',
    blocksPhaseTransition: true,
  },
  {
    id: 'P0-03',
    priority: 'P0',
    title: 'PIT (Point-in-Time) veri güvenliği ve available_at kilidi',
    sections: ['Bölüm 89', 'EK-G.1', 'EK-G.3'],
    classifications: ['HATA', 'EKSİK'],
    auditEvidenceStatus: 'arfez/core/pit_guard.py + CentralDataPacket 5/5 PASS / Canlı Veri EXTERNAL_DATA_REQUIRED',
    relatedOdrs: ['ODR-07', 'ODR-08', 'ODR-18'],
    summary:
      'Geçmişte henüz yayımlanmamış veya available_at alanı eksik/gelecekte olan verinin analizde ve SAT değerlendirmesinde kullanılması kesin olarak engellenmelidir.',
    currentSpecProblem:
      'Yerel Python katmanında arfez/core/pit_guard.py (strict=True, UTC TZ normalize, monoton zaman sırası ve Bölüm 89 CentralDataPacket doğrulaması) tamamlandı; gerçek canlı SEC EDGAR / OHLCV veri ambarı bağlantısı ise dış veri bekler.',
    normativeFix:
      'pit_guard.py (strict=True, TZ & monoton sıra + CentralDataPacket) ve SellEngine PIT_AVAILABLE_AT_MISSING → HOLD kontrolü tests/test_thresholds_ssot_and_pit.py (5/5 PASS) ve AK-40 (#40 PASS) ile doğrulandı.',
    acceptanceTestRef: 'Bölüm 89.3–89.6, SSOT/PIT Suite (5/5 PASS), EK-O.2 (#40)',
    simulatorKey: 'pit_guard',
    blocksPhaseTransition: true,
  },
  {
    id: 'P0-04',
    priority: 'P0',
    title: 'Tek Doğruluk Kaynağı (SSOT) ve config/thresholds.yaml',
    sections: ['EK-F', 'EK-G', 'ODR-01..18'],
    classifications: ['EKSİK'],
    auditEvidenceStatus: 'config/thresholds.yaml + Parity Testi 5/5 PASS / ODR Null Kilitleri Korunur',
    relatedOdrs: ['ODR-01', 'ODR-02', 'ODR-03', 'ODR-08'],
    summary:
      'Her parametre için tek sahip bölüm, tek YAML anahtarı, null == LOCKED davranışı ve gerçek kod-YAML eşitlik testi teknik olarak zorunlu tutulmalıdır.',
    currentSpecProblem:
      'Bağımsız config/thresholds.yaml (530 satır) ve config_loader.py oluşturulup parity testleri çalıştırıldı; açık ODR-01..18 karar alanları ise PROJECT_OWNER imzası beklediği için bilinçli olarak null == LOCKED bırakılmıştır.',
    normativeFix:
      'config/thresholds.yaml tek kaynak olarak ayrıldı, 8/8 güvenlik kilidi + ODR null == LOCKED zorlaması arfez/core/config_loader.py ve test_thresholds_ssot_and_pit.py (5/5 PASS) + AK-40 #20 ile doğrulandı.',
    acceptanceTestRef: 'EK-F SSOT Başlığı, test_thresholds_ssot_and_pit.py (5/5 PASS), EK-O.2 (#20)',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-05',
    priority: 'P0',
    title: 'SAT karar önceliği, yan etkisizlik ve veri kalitesi',
    sections: ['77A', '79A.2', '80A.4', 'EK-G.3'],
    classifications: ['HATA', 'EKSİK'],
    auditEvidenceStatus: 'SellEngine Yan Etkisiz + Bölüm 77A Öncelik Parity Testi PASS',
    relatedOdrs: ['ODR-05', 'ODR-06', 'ODR-08'],
    summary:
      'SAT değerlendirmesi ve Profit Ratchet kuralı saf/deterministik olmalı; pozisyon nesnesini doğrudan değiştirmemeli ve Bölüm 77A karar öncelik sırası ile birebir örtüşmelidir.',
    currentSpecProblem:
      'Yerel Python paketinde 79A.2 Profit Ratchet, SellEngine.evaluate() yan etkisizliği ve Bölüm 77A öncelik parity testi tamamlanmıştır; ODR-03/04/05/06 normatif kararları PROJECT_OWNER onayı bekler.',
    normativeFix:
      'arfez/core/sell_engine.py yan etkisiz (new_highest_high + apply_decision_state_transition()) olarak ayrıldı ve test_section_77a_priority_parity_matrix + AK-40 #38 (ERS=95 + z_price=2.6 → EXIT) ile doğrulandı.',
    acceptanceTestRef: 'Bölüm 77A, 79A.2, test_thresholds_ssot_and_pit.py (77A parity PASS), EK-O.2 (#38)',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-06',
    priority: 'P0',
    title: 'Temel analiz, değerleme ve DCF/WACC motor doğrulaması',
    sections: ['78.3', '78.4', 'EK-E'],
    classifications: ['DOĞRULANAMADI'],
    auditEvidenceStatus: 'arfez/core/financial_engines.py Lokal PASS (#31–#35) / Canlı SEC EXTERNAL_DATA_REQUIRED',
    relatedOdrs: ['ODR-07', 'ODR-09', 'ODR-18'],
    summary:
      'Sektör adaptörleri, negatif EPS/FCF mantığı, borç/nakit pisti, EV→Equity ve DCF/WACC hesapları gerçek çalışan motor ve birim testleriyle kanıtlanmalıdır.',
    currentSpecProblem:
      'Çalışan Python motoru arfez/core/financial_engines.py oluşturularak sentetik/referans testlerde doğrulandı; ancak canlı SEC EDGAR XBRL veri akışı ve gerçek bilanço mutabakatı dış ortam sınırında (EXTERNAL_DATA_REQUIRED) kalmaktadır.',
    normativeFix:
      'W-2026-11-B (+%43 alt faktörler), BULLISH argmax kapısı, Banka/Sigorta/GYO/Standard EV→Equity köprüsü, negatif EPS runway ve g>=WACC reddi financial_engines.py içinde çalıştırılıp AK-40 #31–#35 ile test edildi; canlı SEC mutabakatı Faz-2 bekler.',
    acceptanceTestRef: 'Bölüm 78.1/78.3–78.4, EK-O.2 (#31–#35 PASS_LOCAL_SIM)',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-07',
    priority: 'P0',
    title: 'Çoklu ajan bağımsız doğrulaması ve bütçe kesim sırası',
    sections: ['87.2', '88.4', 'EK-K'],
    classifications: ['KARAR BEKLİYOR'],
    auditEvidenceStatus: 'agent_governance.py + Rapor Üretildi (NOT_INDEPENDENT_PROVIDER) / ODR-12 Açık',
    relatedOdrs: ['ODR-10', 'ODR-12'],
    summary:
      'Rol ve hesaplama sahipliği ayrımı kesinleştirilmeli; aynı sağlayıcı içi oturumlar bağımsız doğrulama sayılmamalı ve yeni ajan bütçe kesim sırası onaylanmalıdır.',
    currentSpecProblem:
      'A0–A5, A-GITHUB, GITHUB_2 sentez ve BlindVerifierArbiter çapraz denetimi (SOURCE_CONFLICT & sahte URL reddi) arfez/core/agent_governance.py + reports/AGENT_CROSS_AUDIT_REPORT.md ile doğrulandı; ancak çoklu-sağlayıcı zorunluluğu ve bütçe sırası ODR-12’de açık bekler.',
    normativeFix:
      'Tek oturum içi çapraz denetim raporu açıkça NOT_INDEPENDENT_PROVIDER etiketiyle üretilir ve AK-40 #36 testiyle doğrulanır; gerçek çoklu-sağlayıcı politikası ODR-12 ile PROJECT_OWNER onayına bağlanır.',
    acceptanceTestRef: 'Bölüm 88.2–88.4, EK-O.2 (#36 PASS), reports/AGENT_CROSS_AUDIT_REPORT.md',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-08',
    priority: 'P0',
    title: 'Stop hesaplama ve yaşam döngüsü alt tanımları',
    sections: ['79.1', '79B', '91.1'],
    classifications: ['KARAR BEKLİYOR'],
    auditEvidenceStatus: 'risk_math_engines.py::StopEngine + P7-T01/02/09/10 & #37 PASS / ODR-13 Açık',
    relatedOdrs: ['ODR-13', 'ODR-15'],
    summary:
      'ATR(14) smoothing (Wilder vs SMA/EMA), split-adjusted vs ham OHLC, Higher Low pivot teyidi ve geçersiz ATR davranışı tek kararla bağlanmalıdır.',
    currentSpecProblem:
      'StopEngine (Stop_ATR, Stop_struct, Chandelier, ProfitFloor, monoton ratchet ve gap-through Open < Stop_active) yerel Python’da geçmiştir; normatif smoothing/pivot/OHLC alt kararları ODR-13 altında null == LOCKED bekler.',
    normativeFix:
      'arfez/core/risk_math_engines.py::StopEngine çalıştırılıp P7-T01/T02/T09/T10 ve AK-40 #37 ile test edildi; STOP_ATR_SMOOTHING_METHOD ve HIGHER_LOW_PIVOT_CONFIRM_BARS ODR-13 onayına kadar kilitli kalır.',
    acceptanceTestRef: 'Bölüm 79.1, Priority 7 (P7-T01/02/09/10 PASS), EK-O.2 (#37 PASS), ODR-13',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-09',
    priority: 'P0',
    title: 'Veri şemaları sözleşme bütünlüğü (36 / 31–33 / 36)',
    sections: ['80A.1', 'EK-J.5', 'EK-O.1.4'],
    classifications: ['EKSİK', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: '36/31(33)/36 SQLite & Schema Parity PASS / ODR-06 & Real PG DDL Açık',
    relatedOdrs: ['ODR-06', 'ODR-09'],
    summary:
      'PositionState (36 alan), SatDecision (31 veya 33 kök alan) ve SatAuditEvent (34+2=36 alan) sözleşmeleri kod, SQLite ve PostgreSQL DDL ile birebir eşitlenmelidir.',
    currentSpecProblem:
      'Yerel Python + SQLite içinde 36 alan/sütun PositionState, 31/33 SatDecision ve 34+2=36 SHA-256 SatAuditEvent zinciri parity testlerinden geçmiştir; ancak ODR-06 Seçenek A/B ve gerçek PostgreSQL 15+ DDL sunucu kurulumu açıktır.',
    normativeFix:
      'arfez/core/portfolio_state_store.py, sell_engine.py ve pipeline.py 36/31(33)/36 şemasıyla EK-G.5 ve AK-40 #38 testlerini geçti; ODR-06 kararı sonrası PostgreSQL migration paketi kesinleştirilir.',
    acceptanceTestRef: 'EK-O.1.4, EK-G.5 (schema_parity PASS), EK-O.2 (#38 PASS), ODR-06',
    simulatorKey: 'schema_integrity',
    blocksPhaseTransition: false,
  },
  {
    id: 'P0-10',
    priority: 'P0',
    title: 'İstatistiksel kabul (12 aylık OOS vs Sharpe t > 2.0 gerilimi)',
    sections: ['76.1', '81.5', '81.5.1'],
    classifications: ['HATA', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: 'StatisticalAcceptanceAnalyzer (#39 + VER-12 PASS) / ODR-11 Kararı Açık',
    relatedOdrs: ['ODR-11'],
    summary:
      '12 aylık OOS penceresinde Lo Sharpe yaklaşımına göre teorik üst sınır sqrt(2) ≈ 1.414 kaldığından SHARPE_MIN > 1.0, t > 2.0 ve CI_low > 0.50 eşikleriyle yaşanan çelişki çözülmelidir.',
    currentSpecProblem:
      'StatisticalAcceptanceAnalyzer.analyze_window() 12m OOS altında t_stat=0.9150 ve CI_low=-1.3705 sonucunu deterministik kanıtlamıştır; normatif seçim (çok-yıllı OOS vs ayrık t/CI kapısı) ODR-11 altında açıktır.',
    normativeFix:
      'arfez/core/risk_math_engines.py::StatisticalAcceptanceAnalyzer AK-40 #39 ile doğrulandı; ODR-11 kararı PROJECT_OWNER tarafından imzalanana kadar sıkı eşikler değiştirilmez.',
    acceptanceTestRef: 'Bölüm 76.1, 81.5, 81.5.1, EK-O.2 (#39 PASS), ODR-11',
    blocksPhaseTransition: false,
  },
  {
    id: 'P1-01',
    priority: 'P1',
    title: 'Veri kalitesi, NBBO spread ve OHLC vekil spread ayrımı',
    sections: ['79.1', '79B.1', 'EK-G.3', 'ODR-16'],
    classifications: ['HATA', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: 'allow_range_proxy=False + P7-T09/T10 PASS / ODR-16 & Canlı NBBO Açık',
    relatedOdrs: ['ODR-16'],
    summary:
      'Gerçek alış-satış makası (BidAskSpread / NBBO) ile OHLC fiyat aralığından türetilen vekil spread (RangeProxy) birbirine karıştırılmamalıdır.',
    currentSpecProblem:
      'compute_spread_avg() allow_range_proxy=False ve EOD liquidity_confidence_level="UNKNOWN" koruması Priority 7 P7-T09/T10 testlerinde geçmiştir; gerçek L1 NBBO veri bağlantısı ve SPREAD_PROXY_MODE ODR-16 kararı beklenir.',
    normativeFix:
      'NBBO ve RangeProxy ayrımı sell_engine.py & risk_math_engines.py içinde uygulanıp P7-T09/T10 testlerinden geçti; SPREAD_PROXY_MODE ODR-16 onayına kadar null == LOCKED kalır.',
    acceptanceTestRef: 'Bölüm 79.1, 79B.1, Priority 7 (P7-T09/T10 PASS), ODR-16',
    simulatorKey: 'spread_segregation',
    blocksPhaseTransition: false,
  },
  {
    id: 'P1-02',
    priority: 'P1',
    title: 'TRIM, kesirli lot dalı (79A.4) ve kısmi dolum muhasebesi',
    sections: ['79A.4', 'EK-G.2', 'EK-G.6 (P7-T05b)', 'EK-O.1.3'],
    classifications: ['EKSİK', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: 'AK-04 (#7–#14) + AK-08 (5/5) + P7-T05/T05b PASS / ODR-04 & Canlı Açık',
    relatedOdrs: ['ODR-04'],
    summary:
      '79A.4 Faz-1 tam sayı lot hesabı ile kesirli lot (lot_step) dalı ayrılmalı; INITIAL_ORDER_INTENT_STATUSES, BROKER_EVENT_SEQ_SCOPE="ORDER_INTENT", ON CONFLICT DO UPDATE, staged-copy rollback koruması, kısmi EXIT ve AK-08 BUSTED/CORRECTED ters kayıt motoru birlikte uygulanmalıdır.',
    currentSpecProblem:
      'Tam lot TRIM, P7-T05b kesirli/artık dalı, ORDER_INTENT seq, ON CONFLICT DO UPDATE ve AK-08 BUSTED/CORRECTED mutabakatı lokal Python 3.11 + SQLite testlerinden 100% geçti; ancak ODR-04 (TRIM_FRACTIONAL_LOTS_ENABLED=null), canlı broker ve gerçek PostgreSQL SKIP LOCKED hâlâ açıktır.',
    normativeFix:
      'arfez/core/portfolio_state_store.py, sell_engine.py ve pipeline.py AK-40 #7–#14, P7-T05/T05b/T06 ve test_ak08_busted_corrected_cancel_and_cash_pnl_reconciliation testlerinde doğrulandı; kesirli lot ODR-04 onayına kadar kilitlidir.',
    acceptanceTestRef: '79A.4, SSOT/AK-08 (5/5), AK-40 (#7–#14), Priority 7 (P7-T05/05b/06 PASS)',
    simulatorKey: 'trim_ledger',
    blocksPhaseTransition: false,
  },
  {
    id: 'P1-03',
    priority: 'P1',
    title: 'Şema bütünlüğü, migration ve 36 alanlı SatAuditEvent',
    sections: ['80A.1', 'EK-G.2', 'EK-G.4c', 'EK-O.1.4'],
    classifications: ['EKSİK', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: '36-Alan Audit Zinciri + SQLite 36 Kolon PASS / ODR-06 & PG DDL Açık',
    relatedOdrs: ['ODR-06', 'ODR-09'],
    summary:
      'EK-G.2/G.3/G.4c prototipleri 36 alanlı PositionState, 31/33 alanlı SatDecision ve 34 payload + 2 SHA-256 hash-zinciri (36 alan) üretecek şekilde hizalanmalı ve PostgreSQL DDL migration dosyaları kurulmalıdır.',
    currentSpecProblem:
      'SQLite katmanında build_sat_audit_event() (36 alan) ve append-only audit_trail hash zinciri çalışır durumdadır; ODR-06 (31 vs 33 kök yerleşim) kararı ve gerçek PostgreSQL 15+ migration dosyaları henüz dış ortamda çalıştırılmamıştır.',
    normativeFix:
      'SatAuditEvent 36 alan + prev_hash/record_hash zinciri ve 36 sütunlu positions (ON CONFLICT DO UPDATE) arfez/core içinde uygulanıp EK-G.5 ve AK-40 #38 testlerinde doğrulandı.',
    acceptanceTestRef: 'EK-O.1.4, EK-G.5 (schema_parity PASS), EK-O.2 (#38), ODR-06',
    simulatorKey: 'schema_integrity',
    blocksPhaseTransition: false,
  },
  {
    id: 'P1-04',
    priority: 'P1',
    title: 'Paper Trading kabul kapısında null-fail-closed güvencesi',
    sections: ['85.1', 'EK-G.4b', 'EK-J.2'],
    classifications: ['HATA', 'KARAR BEKLİYOR'],
    auditEvidenceStatus: 'arfez/core/gates.py null==LOCKED PASS (#15–#21) / Kalıcı PG DB & ODR-02 Açık',
    relatedOdrs: ['ODR-02'],
    summary:
      'Onaylanmamış eşikler null iken sistemin yanlışlıkla PASS vermesi kesin engellenmeli ve bellek içi set yerine kalıcı PaperSignalStore kurulmalıdır.',
    currentSpecProblem:
      'PaperTradingGate.can_unlock_live() tüm 6 null == LOCKED eşik ve persistent_store_verified kontrollerini yerel Python testlerinde (#15–#21) geçmiştir; gerçek PostgreSQL PaperSignalStore ve ODR-02 eşik imzaları beklenir.',
    normativeFix:
      'arfez/core/gates.py 6 null == LOCKED eşik kontrolü ve PERSISTENT_SIGNAL_STORE_REQUIRED kapısı AK-40 (#15–#21) ile test edildi; gerçek kalıcı PG DB uygulaması ODR-02 ile birlikte tamamlanır.',
    acceptanceTestRef: 'EK-J.2 (AK-02), EK-O.2 (#15–#21 PASS), ODR-02',
    simulatorKey: 'paper_gate_null_lock',
    blocksPhaseTransition: false,
  },
];

export const GENERAL_IMPLEMENTATION_STATUS: ImplementationStatusRow[] = [
  {
    layer: 'Teknik ve temel analiz',
    specStatus: 'arfez/core/financial_engines.py (W-2026-11-B + %43, Banka/Sigorta/GYO/EV→Equity/DCF) uygulandı',
    actualImplementationStatus: 'AK-40 #31–#35 PASS (LOCAL_SIM); canlı SEC EDGAR XBRL & piyasa akışı EXTERNAL_DATA_REQUIRED',
    relatedRefs: 'P0-06, Bölüm 78.1–78.4',
  },
  {
    layer: 'SAT motoru',
    specStatus: 'arfez/core/sell_engine.py (yan etkisiz, Bölüm 77A parity, 31/33 alan)',
    actualImplementationStatus: 'Yerel Python 3.11 geçti (46/47 + 77A parity OK, ODR-03 hariç); canlı/ODR-03,04,06 kilitli',
    relatedRefs: 'P0-01, P0-05, arfez/core/sell_engine.py',
  },
  {
    layer: 'PIT veri kontrolü',
    specStatus: 'arfez/core/pit_guard.py (strict=True, UTC TZ, monoton, CentralDataPacket)',
    actualImplementationStatus: 'SSOT/PIT 5/5 + #40 PASS (LOCAL_SIM); merkezi canlı veri ambarı EXTERNAL_DATA_REQUIRED',
    relatedRefs: 'P0-03, Bölüm 89, arfez/core/pit_guard.py',
  },
  {
    layer: 'Stop ve TP/SL',
    specStatus: 'arfez/core/risk_math_engines.py::StopEngine + CostAndEdgeEngine',
    actualImplementationStatus: 'P7-T01/02/07..10 + #37 PASS (LOCAL_SIM); ODR-13/15/16 kararları açık',
    relatedRefs: 'P0-08, P1-01, Bölüm 91.1',
  },
  {
    layer: 'VaR / ES & Kill Switch',
    specStatus: 'arfez/core/risk_math_engines.py::VarEsEngine + KillSwitchEngine',
    actualImplementationStatus: 'P7-T03/04/11/12 PASS (LOCAL_SIM); alt metodoloji & eşikler ODR-14/17’de kilitli',
    relatedRefs: 'Bölüm 76.4–76.5, ODR-14, ODR-17',
  },
  {
    layer: 'Paper Trading',
    specStatus: 'arfez/core/gates.py (6 null==LOCKED eşik + persistent_store_verified)',
    actualImplementationStatus: 'AK-40 #15–#21 PASS (LOCAL_SIM); gerçek PostgreSQL PaperSignalStore & ODR-02 açık',
    relatedRefs: 'P1-04, ODR-02, arfez/core/gates.py',
  },
  {
    layer: 'Fill Ledger',
    specStatus: 'arfez/core/portfolio_state_store.py + pipeline.py (ORDER_INTENT seq, ON CONFLICT, AK-08 BUSTED/CORRECTED)',
    actualImplementationStatus: 'SQLite + Python 3.11 tam PASS (AK-08 & #7–#14); canlı broker, ODR-04 ve gerçek PG SKIP LOCKED açık',
    relatedRefs: 'P0-01, P1-02, ODR-04',
  },
  {
    layer: 'Canlı işlem yetkilendirme',
    specStatus: 'arfez/core/auth_service.py (Ed25519 + JCS 2/3 quorum, nonce, 1/3 revoke)',
    actualImplementationStatus: 'Simüle PKI testleri (#25–#30) PASS; donanım HSM=false (NOT_VERIFIED_ON_LIVE_PG_HSM, ODR-01)',
    relatedRefs: 'P0-02, 76.11.0, ODR-01',
  },
  {
    layer: 'SSOT & Veritabanı / DDL',
    specStatus: 'config/thresholds.yaml (530 satır) + SQLite 36 kolon ON CONFLICT',
    actualImplementationStatus: 'YAML parity & SQLite 5/5 PASS; gerçek PostgreSQL 15+ SKIP LOCKED DDL NOT_VERIFIED_ON_LIVE_PG_HSM',
    relatedRefs: 'P0-04, P0-09, EK-O.1, ODR-09',
  },
  {
    layer: 'Audit Trail',
    specStatus: '34 + 2 = 36 alanlı build_sat_audit_event() & append-only SHA-256 zinciri',
    actualImplementationStatus: 'SQLite testlerinde doğrulandı; ODR-06 (31 vs 33) ve PostgreSQL kalıcı denetim zinciri açık',
    relatedRefs: 'P0-09, P1-03, arfez/core/pipeline.py',
  },
  {
    layer: 'Otomatik Test Paketi (CLI)',
    specStatus: 'python3 -m tests.run_all_tests (4 paket: EK-G.5, SSOT/PIT/AK-08, AK-40, Priority 7)',
    actualImplementationStatus: '104/105 PASSED (46/47 + 5/5 + 40/40 + 13/13; 1 beklenen ODR-03); canlı PG/broker/81A EXTERNAL_DATA_REQUIRED',
    relatedRefs: 'EK-L.4, EK-O.2, tests/run_all_tests.py',
  },
  {
    layer: 'Çoklu ajan yönetişimi',
    specStatus: 'arfez/core/agent_governance.py (A0–A5, A-GITHUB, GITHUB_2, BlindVerifierArbiter)',
    actualImplementationStatus: 'reports/AGENT_CROSS_AUDIT_REPORT.md üretildi (NOT_INDEPENDENT_PROVIDER; ODR-12 açık)',
    relatedRefs: 'P0-07, Bölüm 88–90, ODR-12',
  },
];

export const ODR_RECORDS: OdrRecord[] = [
  {
    id: 'ODR-01',
    tag: 'AK-01',
    title: 'Faz-3 Canlı İşlem Yetkilendirmesi ve Kriptografik PKI Mimarisi',
    category: 'core_safety',
    specSections: ['76.11.0', '76.12', '85.1', 'EK-J.1'],
    pendingQuestion:
      'Ed25519 + RFC 8785 JCS, 2/3 quorum, 24s tüketim / 5 NYSE seansı oturum, 4s override, 1s shortfall, 180g anahtar rotasyonu, 1/3 acil iptal + 2 FALSE_REVOKE_DISPUTE → 2/3 askıya alma ve HSM doğrulama politikasının onaylanması.',
    options: [
      {
        id: 'ODR-01-A',
        label: 'Hibrit Statik YAML + Ed25519/JCS 2/3 Quorum (Önerilen REV-E)',
        description:
          'LIVE_EXECUTION_ALLOWED + AUTO_EXECUTE_DEFAULT + PaperTradingGate + AuthorizationService (Ed25519/JCS, 2/3 quorum, tek kullanımlık nonce, 1/3 emergency revoke).',
      },
      {
        id: 'ODR-01-B',
        label: 'Sadece Faz-1/2 Kısıtlı Mod (Canlı Geçiş Ertelenir)',
        description:
          'Faz-3 canlı açılış mekanizması dondurulur; sistem süresiz olarak MANUAL_PORTFOLIO / PAPER modunda kalır.',
      },
    ],
    safeDefault: 'LIVE_EXECUTION_ALLOWED: false, AUTO_EXECUTE_DEFAULT: false, HSM_ED25519_CAPABILITY_VERIFIED: false',
    lockedNullFields: ['LIVE_AUTH_SIGNING_SCHEME_APPROVED', 'GENESIS_ROSTER_V1_ROOT_HASH'],
    decisionAuthority: 'Proje Sahibi + Risk Komitesi + Güvenlik Sorumlusu',
    highlightInBrief: true,
  },
  {
    id: 'ODR-02',
    tag: 'AK-02',
    title: 'Paper Trading Çift Kapısı, LCB95 ve Execution Fidelity Eşikleri',
    category: 'core_safety',
    specSections: ['85.1', 'EK-F', 'EK-J.2'],
    pendingQuestion:
      'SIGNAL_QUALITY_GATE (Q_signal >= 0.70, LCB95 alt güven sınırı) ve EXECUTION_FIDELITY_GATE (SHADOW/BROKER dolum sadakati) için sayısal eşiklerin ve COHORT_CLOSED_100 kurallarının onaylanması.',
    options: [
      {
        id: 'ODR-02-A',
        label: 'Önerilen Çift Kapı Eşikleri (LCB95 >= 0.65, EF_min >= 0.70)',
        description:
          'n_finalized >= 75 (son 100 pencere), mean(Q_signal) >= 0.70, LCB95 >= 0.65, voided_ratio <= 0.05 ve SHADOW/BROKER modunda EF kapısı aktif.',
      },
      {
        id: 'ODR-02-B',
        label: 'Daha Sıkı İstatistiksel Eşikler (Owner Özel Değeri)',
        description:
          'LCB95 veya minimum örneklem sayısı Risk Komitesi tarafından daha yüksek bir seviyeye ayarlanır.',
      },
    ],
    safeDefault: 'PAPER_QUALITY_LCB95_MIN: null, EXECUTION_FIDELITY_MIN: null (null == LOCKED → False), LIVE_EXECUTION_ALLOWED: false',
    lockedNullFields: [
      'PAPER_QUALITY_LCB95_MIN',
      'EXECUTION_FIDELITY_MIN',
      'PAPER_MIN_CLOSED_FOR_VOID_CHECK',
      'PAPER_MIN_EF_OBSERVED_SIGNALS',
      'PAPER_MIN_AVG_EF',
      'PAPER_MIN_LCB95_EF',
    ],
    decisionAuthority: 'Proje Sahibi + Risk Komitesi',
    highlightInBrief: true,
  },
  {
    id: 'ODR-03',
    tag: 'AK-03',
    title: 'Crowding Score Katsayısı ve Aktiflik Politikası',
    category: 'core_safety',
    specSections: ['78A.2', 'EK-F', 'EK-J.3'],
    pendingQuestion:
      'V8-15 test sapmasına (20.31 vs 19.52) yol açan crowding_score katsayısının (10.0 vs 0.0) ve ayrı ENABLE_CROWDING_SCORE bayrağının kararlaştırılması.',
    options: [
      {
        id: 'ODR-03-A',
        label: 'Seçenek A: Katsayı 10.0 (Yalnız Faz-2 Ablation D ile)',
        description:
          'Ablation D kalibrasyonu tamamlanana kadar pasif kalır; kalibrasyon sonrası 10.0 çarpanı ile devreye alınır.',
      },
      {
        id: 'ODR-03-B',
        label: 'Seçenek B: Katsayı 0.0 / Alt Bileşen İçinde Emilim',
        description:
          'Ayrı crowding_score çarpanı kaldırılır ve S_Volume/Inst alt bileşeni içinde normalize edilir.',
      },
    ],
    safeDefault: 'crowding_contribution_multiplier: null, ENABLE_S_VOLUME_INST: false, ENABLE_ASYMMETRIC_TPSL: false',
    lockedNullFields: ['crowding_contribution_multiplier', 'ENABLE_CROWDING_SCORE'],
    decisionAuthority: 'Proje Sahibi + Model Validasyon',
    highlightInBrief: true,
  },
  {
    id: 'ODR-04',
    tag: 'AK-04 + P7-03',
    title: 'TRIM Kısmi Dolum, 5 Günlük Tavan ve Lot Politikası',
    category: 'core_safety',
    specSections: ['76.11.4', '79A.4', '80A.3', 'EK-J.4', 'EK-O'],
    pendingQuestion:
      'TRIM_25 5 günlük tavanı (<= 2 benzersiz order_intent_id ve <= %50 miktar), parçalı dolum sayımı, Faz-1 tam sayı lot vs gelecekte kesirli lot (P7-T05b clearing rule) ve fill_ledger tip seçimi (INTEGER vs NUMERIC).',
    options: [
      {
        id: 'ODR-04-A',
        label: 'Faz-1 Tam Lot (INTEGER) + Parçalı Dolum order_intent_id Birleştirme',
        description:
          'Q_sell = floor(Q_curr * ratio), fill_ledger INTEGER lot, 5g <=2 olay ve <=%50 kuralı, Z_price>3.0 tavan dahil, TRIM_50/75 muaf.',
      },
      {
        id: 'ODR-04-B',
        label: 'Kesirli Lot Destekli (NUMERIC) + Clearing Rule Aktif',
        description:
          'fill_ledger NUMERIC(18,6) ile kesirli pay desteği açılır ve Q_remaining < 1 -> EXIT kuralı aktif kullanılır.',
      },
    ],
    safeDefault: 'Q_sell = floor(Q_current * ratio), TRIM_25: 1 NYSE günü cooldown, REPEAT_TRIM25_5D_* & TRIM_FRACTIONAL_LOTS_ENABLED: null',
    lockedNullFields: [
      'REPEAT_TRIM25_5D_MAX_EVENTS',
      'REPEAT_TRIM25_5D_MAX_CUMULATIVE_PCT',
      'TRIM_FRACTIONAL_LOTS_ENABLED',
      'TRIM_FRACTIONAL_LOT_STEP',
      'TRIM_MIN_ORDER_QTY',
    ],
    decisionAuthority: 'PROJECT_OWNER (Proje Sahibi + Risk Komitesi)',
    highlightInBrief: true,
  },
  {
    id: 'ODR-05',
    tag: 'AK-05a',
    title: 'PYRAMID_CANDIDATE ve Açık Pozisyonda Alım Politikası',
    category: 'core_safety',
    specSections: ['77 Adım 13', 'EK-G.4c', 'EK-J.5'],
    pendingQuestion:
      'Açık pozisyon varken BUY_CANDIDATE / PYRAMID_CANDIDATE sinyali geldiğinde kalıcı HOLD politikasının veya Faz-2 istisnalı piramitlemenin seçilmesi.',
    options: [
      {
        id: 'ODR-05-A',
        label: 'Kalıcı HOLD + ENABLE_PYRAMIDING: false (Önerilen)',
        description:
          'Açık pozisyonda yeni alım/piramitleme sinyalleri CoordinatedDecision(action="HOLD", reason_code="PYRAMIDING_DISABLED_PHASE_1") döner.',
      },
      {
        id: 'ODR-05-B',
        label: 'Faz-2 Kontrollü Piramitleme Tasarımı (Ek İmza Şartlı)',
        description:
          'PHASE_1_CORE_ONLY=false ve PYRAMIDING_PHASE_2_OWNER_APPROVED=true ile risk bütçesi dahilinde ekleme izni tanımlanır.',
      },
    ],
    safeDefault: 'ENABLE_PYRAMIDING: false (PYRAMIDING_DISABLED_PHASE_1)',
    lockedNullFields: ['PYRAMIDING_PHASE_2_OWNER_APPROVED'],
    decisionAuthority: 'Proje Sahibi + Sistem Mimarı',
    highlightInBrief: false,
  },
  {
    id: 'ODR-06',
    tag: 'AK-05b',
    title: 'Histerezis Kapanış Sayısı ve 36 / 31(33) / 36 Şema Sözleşmesi',
    category: 'core_safety',
    specSections: ['80A.1', 'EK-J.5', 'EK-O.1.4'],
    pendingQuestion:
      'HYSTERESIS_CONFIRM_EOD_BARS (1 vs 2 ardışık NYSE kapanışı) ve SatDecision içinde active_score_band + last_exit_risk_score konumu (31 kök alan vs 33 kök alan) seçimi.',
    options: [
      {
        id: 'ODR-06-A',
        label: 'Seçenek A: Nested (31 Kök Alan) + 2 Ardışık EOD Barı',
        description:
          'active_score_band ve last_exit_risk_score yalnızca cooldown_state altında tutulur (31 kök alan); aşağı yönlü ±3 histereziste 2 resmi NYSE kapanışı aranır.',
      },
      {
        id: 'ODR-06-B',
        label: 'Seçenek B: Root (33 Kök Alan) + 1 veya 2 EOD Barı',
        description:
          'active_score_band (32) ve last_exit_risk_score (33) doğrudan kök seviyede tutulur; cooldown_state içinde tekrarlanmaz.',
      },
    ],
    safeDefault: 'HYSTERESIS_CONFIRM_EOD_BARS: null (REV_D_LEGACY genlik davranışı); şemalar SPECIFIED / IMPLEMENTATION_UNVERIFIED',
    lockedNullFields: ['HYSTERESIS_CONFIRM_EOD_BARS', 'SAT_DECISION_SCHEMA_LAYOUT_CHOICE'],
    decisionAuthority: 'Proje Sahibi + Sistem Mimarı',
    highlightInBrief: true,
  },
  {
    id: 'ODR-07',
    tag: 'AK-06',
    title: 'Watchlist Mutabakatı (41/42/45/46) ve 4 Hisseli Portföy',
    category: 'governance_data',
    specSections: ['76.7.1', 'EK-J.6'],
    pendingQuestion:
      '$5.00 alt sınırının kesinleştirilmesi, TE/NATL tasfiyesi, SEC EDGAR CIK doğrulamaları ve kullanıcı GOOGL/DDOG/SKHY/META broker ekstre + 60G korelasyon mutabakatı.',
    options: [
      {
        id: 'ODR-07-A',
        label: 'Kesin $5.00 Sınırı + Canlı Ekstre/SEC Mutabakatı (Önerilen)',
        description:
          'ACHR/TE muafiyetsiz elenir; canlı SEC EDGAR CIK + kullanıcı ekstresi bağlanana kadar dış veri gerektiren hesaplar EXTERNAL_DATA_REQUIRED kalır.',
      },
    ],
    safeDefault: 'Core Universe >= $5.00, ADV >= $20M, HISTORY >= 252g; doğrulanmamış veri WAIT("DATA_QUALITY")',
    lockedNullFields: ['USER_PORTFOLIO_STATEMENT_VERIFIED'],
    decisionAuthority: 'Proje Sahibi + Veri Mühendisliği',
    highlightInBrief: false,
  },
  {
    id: 'ODR-08',
    tag: 'AK-07',
    title: 'Data Sanity Guard Günlük Sıçrama Eşiği ve 2g Eskalasyon',
    category: 'governance_data',
    specSections: ['80A.4', 'EK-F', 'EK-J.7'],
    pendingQuestion:
      'DAILY_JUMP_PCT_THRESHOLD (0.35), DAILY_JUMP_SIGMA_THRESHOLD (6.0·MAD_60), ROBUST_SIGMA_FLOOR (0.005) ve 2 günlük RECONCILIATION_REQUIRED eskalasyonunun onaylanması.',
    options: [
      {
        id: 'ODR-08-A',
        label: 'OR Kapısı (|r_1d| >= 0.35 OR |z_mad,60| >= 6.0) + 2g Eskalasyon',
        description:
          'Split ön kontrolü ve bilanço ayrımıyla sağlam MAD_60 tabanlı anomali koruması onaylanır.',
      },
      {
        id: 'ODR-08-B',
        label: 'Özel Volatilite Eşiği Belirle',
        description:
          'Risk Komitesi farklı sıçrama yüzdesi veya sigma çarpanı tanımlar.',
      },
    ],
    safeDefault: 'Yapısal/PIT/NaN/<=24h kontrolleriyle HOLD + SAT_DATA_WARNING; sayısal eşikler null == LOCKED',
    lockedNullFields: [
      'DAILY_JUMP_PCT_THRESHOLD',
      'DAILY_JUMP_SIGMA_THRESHOLD',
      'ROBUST_SIGMA_FLOOR',
      'SPLIT_GLITCH_TOLERANCE',
    ],
    decisionAuthority: 'Proje Sahibi + Risk Komitesi',
    highlightInBrief: false,
  },
  {
    id: 'ODR-09',
    tag: 'AK-08 / AK-09',
    title: 'Faz-1 Python Deposu, v7 Güvenlik Yamaları ve 81A Ablation',
    category: 'governance_data',
    specSections: ['81A', 'EK-E.5', 'EK-M.2', 'EK-O'],
    pendingQuestion:
      'arfez/, schemas/, PostgreSQL SKIP LOCKED DDL, 34+2 alanlı audit_trail, FillProcessor/CashLedger yamaları ve 81A 4-aşamalı walk-forward ablation bütçe/takviminin onaylanması.',
    options: [
      {
        id: 'ODR-09-A',
        label: 'Faz-1 Depo İnşası + Faz-2 Ablation A→D Planını Onayla',
        description:
          'AK-08 çekirdek depo & PostgreSQL DDL inşası başlatılır, ardından AK-09 canlı ablation koşulur.',
      },
    ],
    safeDefault: 'SPECIFIED_NOT_IMPLEMENTED / SPECIFIED_WITH_PROTOTYPE_CODE_UNVERIFIED (çalışma zamanı yok)',
    lockedNullFields: ['PHASE_1_REPO_BUILD_BUDGET', 'ABLATION_81A_RUN_APPROVAL'],
    decisionAuthority: 'Proje Sahibi + Mühendislik',
    highlightInBrief: false,
  },
  {
    id: 'ODR-10',
    tag: 'AK-10 — v7.1',
    title: 'Promptların Çoklu Ajan Modeli ile Senkronizasyonu',
    category: 'governance_data',
    specSections: ['Bölüm 88', 'Bölüm 89–90', 'EK-N'],
    pendingQuestion:
      'Eski *_PROMPT.md dosyalarının silinmeden arşiv/sınıflandırma statüsüne alınması ve aktif görev promptlarının ARFEZ_AI_v7.1.md + MULTI_AGENT_SPECIALIST_MODEL uyumuyla güncellenmesi.',
    options: [
      {
        id: 'ODR-10-A',
        label: 'Eski Promptları Arşivle + A0..A5/GITHUB Promptlarını v7.1 ile Hizala',
        description:
          'Dosya silme yapılmaz; arşiv etiketi verilir ve tüm aktif promptlar Bölüm 89–90 standartlarına bağlanır.',
      },
    ],
    safeDefault: 'Eski promptlar silinmez; yeni atamalar PROJECT_OWNER onayına tabidir.',
    lockedNullFields: ['PROMPT_ARCHIVE_MANIFEST_APPROVED'],
    decisionAuthority: 'PROJECT_OWNER',
    highlightInBrief: false,
  },
  {
    id: 'ODR-11',
    tag: 'P0-10',
    title: 'OOS Penceresi ve Sharpe İstatistiksel Kabul Koşulları',
    category: 'governance_data',
    specSections: ['76.1', '81.5', '81.5.1'],
    pendingQuestion:
      '12 aylık OOS penceresi ile SHARPE_MIN > 1.0, t > 2.0 ve CI_low > 0.50 arasındaki istatistiksel gerilimin çözülmesi.',
    options: [
      {
        id: 'ODR-11-A',
        label: 'Seçenek A: Minimum OOS Penceresini Çok-Yıllı (>= 5 Yıl) Genişlet',
        description:
          't > 2.0 ve CI_low > 0.50 istatistiksel gücünü doğal olarak sağlamak için >= 5 yıllık OOS penceresi zorunlu tutulur.',
      },
      {
        id: 'ODR-11-B',
        label: 'Seçenek B: 12m OOS + Çok-Yıllı t/CI Ayrımı',
        description:
          '12m OOS için SR>1.0, Sortino>1.2, p<0.05, DD<=%20, DSR>=0, PBO<0.50 korunur; t/CI eşiği çok-yıllı teyide ayrılır.',
      },
      {
        id: 'ODR-11-C',
        label: 'Seçenek C: Birleşik Sıkı Kilidi Koru (SR >= 2.5 Etkisi)',
        description:
          'Mevcut birleşik kilit ek sıkı filtre olarak değiştirilmeden korunur.',
      },
    ],
    safeDefault: 'Mevcut 76.1 / 81.5 eşikleri korunur; N_eff / HAC türetimi zorunludur (null == LOCKED).',
    lockedNullFields: ['OOS_SHARPE_POLICY_CHOICE'],
    decisionAuthority: 'Proje Sahibi + Risk Komitesi + Nicel Validasyon',
    highlightInBrief: true,
  },
  {
    id: 'ODR-12',
    tag: 'v7.1 Yönetişim',
    title: 'Sağlayıcı Bağımsızlığı ve Ajan Bütçe Kesim Sırası',
    category: 'governance_data',
    specSections: ['87.2', '88', 'EK-K'],
    pendingQuestion:
      'Farklı model/sağlayıcı zorunluluğu, eski bütçe kesim sırasının kaldırılması, risk/matematik ajanlarının (A0, A2, A4) korunması ve tırmandırma hakemlik protokolü.',
    options: [
      {
        id: 'ODR-12-A',
        label: 'Çoklu Sağlayıcı Zorunlu + A0/A2/A4 Korumalı Yeni Bütçe Sırası',
        description:
          'Aynı sağlayıcı içi oturumlar bağımsız sayılmaz; bütçe daralmasında A0/A2/A4 en son kesilir.',
      },
      {
        id: 'ODR-12-B',
        label: 'Tek Sağlayıcıda Çapraz Denetim + PROJECT_OWNER Hakemliği',
        description:
          'Dış sağlayıcı bulunmayan fazlarda açık NOT_INDEPENDENT_PROVIDER etiketi basılarak A0 + PROJECT_OWNER kararıyla ilerlenir.',
      },
    ],
    safeDefault: 'Aynı sağlayıcı oturum ayrımı bağımsız doğrulama sayılmaz; MULTI_AGENT_BUDGET_CUT_ORDER: null == LOCKED',
    lockedNullFields: ['MULTI_AGENT_BUDGET_CUT_ORDER', 'CROSS_PROVIDER_REQUIRED_FOR_LIVE'],
    decisionAuthority: 'PROJECT_OWNER + Sistem Mimarı',
    highlightInBrief: false,
  },
  {
    id: 'ODR-13',
    tag: 'P7-01',
    title: 'Stop_ATR Smoothing, Pivot ve Trailing Stop Kuralları',
    category: 'priority_7',
    specSections: ['79.1', '91.1'],
    pendingQuestion:
      'ATR(14) smoothing yöntemi (Wilder vs SMA/EMA), ham vs split-adjusted OHLC, Higher Low pivot teyidi, PIT bar seçimi ve geçersiz ATR davranışı.',
    options: [
      {
        id: 'ODR-13-A',
        label: 'Wilder RMA (14) + Split-Adjusted OHLC + Onaylı Pivot',
        description:
          'Kanonik Wilder smoothing, split-adjusted PIT barları ve monotonluk kuralı ile birleşik yaşam döngüsü.',
      },
      {
        id: 'ODR-13-B',
        label: 'SMA/EMA Alternatifi (A2/A3 Teknik Karşılaştırmalı)',
        description:
          'A3 teknik analiz ve A2 matematik karşılaştırması sonrası alternatif smoothing seçimi.',
      },
    ],
    safeDefault: 'Stop_ATR = Entry - k*ATR(14) (1.5/2.0/2.5), Stop_active = max(...), STOP_ATR_SMOOTHING_METHOD: null == LOCKED',
    lockedNullFields: ['STOP_ATR_SMOOTHING_METHOD', 'HIGHER_LOW_PIVOT_CONFIRM_BARS'],
    decisionAuthority: 'PROJECT_OWNER + A3/A2/A4',
    highlightInBrief: true,
  },
  {
    id: 'ODR-14',
    tag: 'P7-02',
    title: 'VaR / ES Getiri İşareti, Hesaplama ve Portföy Segmentleri',
    category: 'priority_7',
    specSections: ['76.4', '91.1'],
    pendingQuestion:
      'Log vs basit getiri, ampirik yüzdelik interpolasyonu, V-04 kayıp işareti konvansiyonu, V-07 Core/Satellite/Active Trade segmentasyonu ve 252 günde %99 küçük örneklem bildirimi.',
    options: [
      {
        id: 'ODR-14-A',
        label: 'Basit Getiri + Pozitif Kayıp Konvansiyonu + Kitap Bazlı Segmentasyon',
        description:
          'Tarihsel simülasyon 252g, ayrık ES ortalaması, V-04 pozitif kayıp işareti ve V-07 Core/Satellite/Active Trade ayrı VaR/ES.',
      },
      {
        id: 'ODR-14-B',
        label: 'Toplam Portföy Tek VaR/ES + Log Getiri',
        description:
          'Tek birleşik portföy VaR/ES hesabı; segment kırılımı yalnızca telemetri olarak raporlanır.',
      },
    ],
    safeDefault: '252 iş günü, %2.5 / %4.0, Tarihsel Simülasyon korunur; VAR_* alt alanları null == LOCKED',
    lockedNullFields: [
      'VAR_RETURN_METHOD',
      'VAR_QUANTILE_METHOD',
      'VAR_LOSS_SIGN_CONVENTION',
      'VAR_SEGMENTED_BY_BOOK',
    ],
    decisionAuthority: 'PROJECT_OWNER + A2/A4',
    highlightInBrief: true,
  },
  {
    id: 'ODR-15',
    tag: 'P7-04',
    title: 'EDGE Klasik ve Asimetrik Mod Ortak Hesaplama Akışı',
    category: 'priority_7',
    specSections: ['77 Adım 10', '79B.2', '91.1'],
    pendingQuestion:
      'Target_raw / Target_effective / Target_blended, c_round_trip birim uyumu, %0 vs %0.2 net marj eşiği ve EDGE_INSUFFICIENT vs ASYMMETRIC_EDGE_INSUFFICIENT öncelik sırası.',
    options: [
      {
        id: 'ODR-15-A',
        label: 'Birleşik %0.2 Net Marj Eşiği (MIN_EDGE_SAFETY_MARGIN = 0.002)',
        description:
          'Hem klasik hem asimetrik modda aynı %0.2 net marj güvenlik eşiği ve tek c_round_trip birim sözleşmesi uygulanır.',
      },
      {
        id: 'ODR-15-B',
        label: 'Klasik %0 / Asimetrik %0.2 İkili Eşik',
        description:
          'Klasik mod mevcut %0 eşiğinde bırakılır, asimetrik mod %0.2 güvenlik marjını korur.',
      },
    ],
    safeDefault: 'ENABLE_ASYMMETRIC_TPSL: false, MIN_EDGE_SAFETY_MARGIN = 0.002, EDGE_CLASSIC_THRESHOLD_POLICY: null == LOCKED',
    lockedNullFields: ['EDGE_CLASSIC_THRESHOLD_POLICY'],
    decisionAuthority: 'PROJECT_OWNER + A2/A3/A4',
    highlightInBrief: true,
  },
  {
    id: 'ODR-16',
    tag: 'P7-05',
    title: 'Spread Ölçüm Yöntemi ve Likidite Ayrımı',
    category: 'priority_7',
    specSections: ['79.1', '79B.1', '91.1'],
    pendingQuestion:
      'NBBO erişilebilirliği, Spread_avg ile MEDIAN_SPREAD_20D metrik ailesi tutarlılığı (BidAskSpread vs RangeProxy), Front-Run TP eşiği ve EOD UNKNOWN davranışı.',
    options: [
      {
        id: 'ODR-16-A',
        label: 'Katı Aile Ayrımı: NBBO Yoksa RangeProxy Sadece Vekil Kolunda Kalır',
        description:
          'NBBO Spread_avg ile OHLC RangeProxy asla aynı MEDIAN_SPREAD_20D eşiğinde karıştırılmaz; EOD modda UNKNOWN zorunludur.',
      },
      {
        id: 'ODR-16-B',
        label: 'Ayrı Kalibre Edilmiş RangeProxy Eşikleri (A-GITHUB + A3)',
        description:
          'OHLC RangeProxy için bağımsız 20 günlük medyan ve kalibrasyon tablosu oluşturulur.',
      },
    ],
    safeDefault: 'MIN_ADV_USD=$20M, MAX_ADV_PARTICIPATION=0.05 korunur; NBBO/RangeProxy karıştırılmaz; SPREAD_PROXY_MODE: null == LOCKED',
    lockedNullFields: ['SPREAD_PROXY_MODE'],
    decisionAuthority: 'PROJECT_OWNER + A-GITHUB/A3',
    highlightInBrief: true,
  },
  {
    id: 'ODR-17',
    tag: 'P7-06',
    title: 'Haftalık Kill Switch Zarar ve Equity Hesaplama Esası',
    category: 'priority_7',
    specSections: ['76.5', '80', '91.1'],
    pendingQuestion:
      'Pencere türü (rolling 5g vs takvim haftası), KS-02 başlangıç equity değeri, KS-06 nakit akışı/temettü düzeltmesi ve takvim haftası değişiminin kilidi sıfırlamaması (CALENDAR_RESET: false).',
    options: [
      {
        id: 'ODR-17-A',
        label: 'Rolling 5 NYSE Günü + Nakit Akışı Düzeltmeli TWR Equity',
        description:
          'Dış nakit giriş/çıkışları çıkarılır, gerçekleşmiş + gerçekleşmemiş PnL ölçülür, kilit yalnızca manuel mutabakatla açılır.',
      },
      {
        id: 'ODR-17-B',
        label: 'Takvim Haftası Penceresi + CALENDAR_RESET: false',
        description:
          'Hafta başı equity referans alınır ancak hafta dönümü TRIGGERED/RESTRICTED kilidini asla temizlemez.',
      },
    ],
    safeDefault: 'WEEKLY_LOSS_STRUCTURAL = -0.10, Bölüm 80 tek durum makinesi, CALENDAR_RESET: false; WEEKLY_LOSS_* alanları null == LOCKED',
    lockedNullFields: [
      'WEEKLY_LOSS_WINDOW_MODE',
      'WEEKLY_LOSS_EQUITY_BASIS',
      'WEEKLY_LOSS_CASHFLOW_DIVIDEND_POLICY',
    ],
    decisionAuthority: 'PROJECT_OWNER + A4/A2',
    highlightInBrief: true,
  },
  {
    id: 'ODR-18',
    tag: 'v7.1 Veri & Çıktı',
    title: 'Merkezi Veri Paketi ve Bölüm 89–90 Operasyonel Kabulü',
    category: 'priority_7',
    specSections: ['Bölüm 89', 'Bölüm 90', '91.2'],
    pendingQuestion:
      'Ortak hesaplamalarda zorunlu merkezi veri paketi şablonunun (cutoff, sources, symbols, timestamps, currency, quality_status) ve 13 bölümlü uzman çıktı zorunluluğunun kabulü.',
    options: [
      {
        id: 'ODR-18-A',
        label: 'Bölüm 89–90 Merkezi Veri Paketi & 13 Maddeli Teslimat Zorunlu (Önerilen)',
        description:
          'Tüm uzman ajanlar ortak cutoff/paket üzerinde çalışır; eksik veri/kod halinde DATA_UNAVAILABLE / TEST_NOT_RUN / RUNTIME_UNVERIFIED bildirir.',
      },
    ],
    safeDefault: 'Eksik veri veya testte zorunlu DATA_UNAVAILABLE / TEST_NOT_RUN / RUNTIME_UNVERIFIED bildirimi aktiftir.',
    lockedNullFields: ['CENTRAL_DATA_PACKET_ENFORCEMENT_SIGN'],
    decisionAuthority: 'PROJECT_OWNER + A0',
    highlightInBrief: true,
  },
];

export const OPERATIONAL_RULES: OperationalRule[] = [
  {
    id: 'OP-01',
    number: 1,
    title: 'Tek veri sözleşmesi',
    specRef: 'Bölüm 89.3 & 89.5',
    classification: 'EKSİK',
    ruleStatement:
      'Bütün ajanlar aynı analiz zamanını (decision_time), veri kesim tarihini (asof_date / cutoff), kaynakları (source, source_url), zaman damgalarını (published_at, available_at, retrieved_at), para birimini ve kalite durumunu (quality_status) paylaşan tek merkezi veri paketini kullanmalıdır.',
    enforcementCheck:
      'Farklı cutoff tarihleri veya farklı kaynaklardan üretilmiş uzman sonuçları karşılaştırılabilir kabul edilmez.',
    antiPattern: 'Ajanların kendi oturumunda farklı tarihli veya kaynaksız fiyat/bilanço varsayması.',
  },
  {
    id: 'OP-02',
    number: 2,
    title: 'Hesaplama sahipliği',
    specRef: 'Bölüm 88.2 & 88.3',
    classification: 'HATA',
    ruleStatement:
      'Hangi ajanın hangi matematiksel hesabın birincil sahibi olduğu ve hangi ajanın yalnızca denetçi (auditor) olduğu kesin olarak ayrılmalıdır. Hiçbir ajan tek başına kanonik formül veya normatif eşik değiştiremez.',
    enforcementCheck:
      'A2 matematiksel metodoloji sahibi, A4 portföy/risk denetçisi; A3 teknik fiyat/stop sahibi, A2 matematik denetçisi; A0 koordinatör ve nihai denetçi; nihai karar PROJECT_OWNER.',
    antiPattern: 'Koordinatör ajanın (A0) veya makro ajanın (A5) tek taraflı eşik ya da strateji onaylaması.',
  },
  {
    id: 'OP-03',
    number: 3,
    title: 'Bağımsız doğrulama',
    specRef: 'ODR-12 & EK-K',
    classification: 'KARAR BEKLİYOR',
    ruleStatement:
      'Aynı sağlayıcının (ör. Google AI Studio / Gemini) farklı oturumları hiçbir koşulda bağımsız çoklu-sağlayıcı doğrulaması olarak gösterilmemelidir.',
    enforcementCheck:
      'Aynı sağlayıcı içi çapraz denetimler açıkça oturum-içi denetim olarak etiketlenir; gerçek bağımsız doğrulama farklı model/sağlayıcı gerektirir.',
    antiPattern: 'Aynı model ailesinden açılan iki oturumu "bağımsız 2. sağlayıcı onayı" gibi raporlamak.',
  },
  {
    id: 'OP-04',
    number: 4,
    title: 'Kanıt standardı',
    specRef: 'Bölüm 90 & EK-L',
    classification: 'HATA',
    ruleStatement:
      'Bir özelliğin şartnamede tanımlanmış olması (SPECIFIED), kodlanmış (IMPLEMENTED), onaylanmış (APPROVED) veya çalışma zamanında test edilmiş (RUNTIME_VERIFIED) olduğu anlamına gelmez.',
    enforcementCheck:
      'Gerçek Python deposu ve CI pytest koşumu olmadan her test ve modül TEST_NOT_RUN / RUNTIME_UNVERIFIED / SPECIFIED_NOT_IMPLEMENTED olarak işaretlenir.',
    antiPattern: 'Dokümanda formül veya prototip sınıf bulunduğu için modülün "PASS" veya "IMPLEMENTED" yazılması.',
  },
  {
    id: 'OP-05',
    number: 5,
    title: 'GitHub raporlama',
    specRef: 'Bölüm 88.2 (GITHUB_2) & EK-N',
    classification: 'EKSİK',
    ruleStatement:
      'Her ajan kendi raporunu Bölüm 90 13 bölümlü formatta belirlenmiş dosyaya yazmalı; GitHub deposuna veya dosyaya yazma/okuma erişimi yoksa bunu gizlemeden açıkça bildirmelidir.',
    enforcementCheck:
      'Erişim olmadığında erişim varmış gibi davranmak kesin yasaktır; teslimat statüsü RUNTIME_UNVERIFIED / EXTERNAL_DATA_REQUIRED olarak verilir.',
    antiPattern: 'Depo commit veya dosya içeriğini görmeden uydurma dosya yolu ya da test çıktısı raporlamak.',
  },
  {
    id: 'OP-06',
    number: 6,
    title: 'Hata ve veri eksikliği davranışı',
    specRef: 'Bölüm 89.2 & 80A.4',
    classification: 'HATA',
    ruleStatement:
      'Eksik, eski (>24s), çelişkili veya kaynağı doğrulanamayan veriyle kesin AL/SAT kararı üretilmemeli; sahte varsayılan sabit (1.15, 0.015, 50M) ikamesi yapılmamalıdır.',
    enforcementCheck:
      'Hesaplama girdisi yetersizse DATA_UNAVAILABLE, açık pozisyon korumada ise HOLD + DATA_SANITY_GUARD_ACTIVATED, yeni girişte WAIT("DATA_MISSING") üretilir.',
    antiPattern: 'Eksik target_price veya ATR14 değerini yakın bir sabit katsayı ile doldurup AL/SAT sinyali üretmek.',
  },
];

export const AGENT_OWNERSHIP_MATRIX: AgentRoleOwnership[] = [
  {
    code: 'PROJECT_OWNER',
    roleTitle: 'Nihai Yetkili Karar Mercii',
    ownsCalculations: ['Tüm ODR-01..18 karar imzaları', 'Kanonik eşik ve formül onayı', 'Canlı işlem kilit açılışı'],
    auditsOnly: ['A0 nihai çapraz denetim raporu'],
    prohibitedActions: ['Otomatik ajan onayına devredilemez'],
  },
  {
    code: 'A0',
    roleTitle: 'Koordinatör ve Nihai Denetçi',
    ownsCalculations: ['Görev dağıtımı ve kapsam kontrolü', 'Çapraz çelişki ve karar matrisi sentezi'],
    auditsOnly: ['A1–A5, A-GITHUB, GITHUB_2 çıktıları', 'Şartname Bölüm 90 uyum denetimi'],
    prohibitedActions: ['Yatırım stratejisi/matematik hesabı üretmez', 'PROJECT_OWNER yerine onay veremez'],
  },
  {
    code: 'A1',
    roleTitle: 'Şirket ve Veri Analizi',
    ownsCalculations: ['Finansal tablo ve bilanço analizi', 'SEC/KAP/SPK kaynak ve yayın tarihi doğrulaması'],
    auditsOnly: ['Şirket haberleri ve temel veri tazeliği'],
    prohibitedActions: ['Fiyat hedefi, teknik stop, VaR veya portföy ağırlığı belirlemez'],
  },
  {
    code: 'A2',
    roleTitle: 'Nicel Analiz ve Matematik',
    ownsCalculations: ['VaR / ES metodolojisi', 'EDGE ve net getiri matematiği', 'İstatistiksel validasyon (DSR, PBO, LCB95)'],
    auditsOnly: ['A3 teknik formül matematiği', 'A4 lot/risk hesaplarının matematiksel kontrolü'],
    prohibitedActions: ['Tek başına normatif eşik değiştiremez'],
  },
  {
    code: 'A3',
    roleTitle: 'Teknik Analiz',
    ownsCalculations: ['ATR(14) ve volatilite hesapları', 'Stop-loss / Higher Low pivot yapıları', 'Teknik TP/SL ve spread değerlendirmesi'],
    auditsOnly: ['Fiyat yapısı ve teknik sinyal tutarlılığı'],
    prohibitedActions: ['Tek başına normatif katsayı veya risk limiti değiştiremez'],
  },
  {
    code: 'A4',
    roleTitle: 'Portföy ve Risk Yönetimi',
    ownsCalculations: ['Pozisyon boyutlandırma', 'TRIM / EXIT ve Kill Switch akışları', 'Drawdown, korelasyon ve konsantrasyon limitleri'],
    auditsOnly: ['A2 VaR/ES/EDGE hesaplarının portföy risk uyumu'],
    prohibitedActions: ['Güvenlik kilidi kaldıramaz'],
  },
  {
    code: 'A-GITHUB',
    roleTitle: 'Veri Kaynakları ve Altyapı Araştırması',
    ownsCalculations: ['Tarihsel OHLCV, NBBO/spread ve PIT veri sağlayıcı araştırması', 'API, lisans ve kapsam sınırlama raporu'],
    auditsOnly: ['Veri erişilebilirliği ve maliyet kısıtları'],
    prohibitedActions: ['Yatırım eşikleri veya normatif formüller belirleyemez'],
  },
  {
    code: 'GITHUB_2',
    roleTitle: 'Kod, Veri Bağlantısı ve Teknik Kanıt',
    ownsCalculations: ['Depo/şema/DDL uyumluluk analizi', 'Prototip ve test kanıt envanteri'],
    auditsOnly: ['Gerçekleşen test kanıtları (EK-L / EK-O)'],
    prohibitedActions: ['Erişim yoksa erişim varmış gibi davranamaz (TEST_NOT_RUN zorunlu)'],
  },
  {
    code: 'A5',
    roleTitle: 'Makroekonomi, Sektör ve Dünya Ekonomisi',
    ownsCalculations: ['Makro rejim, faiz, enflasyon, likidite ve sektör zinciri analizi'],
    auditsOnly: ['A1–A4 bulgularının makroekonomik bağlamda değerlendirilmesi'],
    prohibitedActions: ['Platform adı veya nihai karar mercii değildir; sentez A0 üzerinden geçer'],
  },
];

export const CANONICAL_SCHEMAS: SchemaEntitySummary[] = [
  {
    entityName: 'PositionState',
    prototypeCount: 36,
    targetCountLabel: '36 alan (24 çekirdek + 9 80A.1 + 3 AK-05)',
    specSections: '80A.1, EK-G.2, EK-O.1.4',
    odrLock: 'SQLite 36/36 Hizalı / ODR-06 & PG DDL Açık',
    fields: [
      { name: 'position_id', type: 'str', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu (PK)' },
      { name: 'symbol', type: 'str', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu' },
      { name: 'avg_entry_price', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu' },
      { name: 'entry_time', type: 'datetime', origin: 'EK-G Prototip', required: true, nullPolicy: 'UTC zorunlu' },
      { name: 'initial_quantity', type: 'int', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu (>0)' },
      { name: 'current_quantity', type: 'int', origin: 'EK-G Prototip', required: true, nullPolicy: 'Yalnız FillLedger mutasyonu' },
      { name: 'initial_stop', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu' },
      { name: 'current_stop', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'Monoton (gevşetilemez)' },
      { name: 'highest_high_since_entry', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'HWM izleme' },
      { name: 'profit_floor', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0.0' },
      { name: 'trim_level', type: 'int ∈ {0..3}', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0' },
      { name: 'status', type: 'StatusEnum', origin: 'EK-G Prototip', required: true, nullPolicy: 'default="HOLD"' },
      { name: 'cooldown_until', type: 'Optional[datetime]', origin: 'EK-G Prototip', required: false, nullPolicy: 'null=no_cooldown' },
      { name: 'realized_pnl', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0.0' },
      { name: 'exit_reasons_log', type: 'List[Dict]', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=[]' },
      { name: 'front_run_tp_executed', type: 'bool', origin: 'EK-G Prototip', required: true, nullPolicy: 'Yalnız gerçek dolumda true (V8-11)' },
      { name: 'liquidity_confidence_level', type: 'str', origin: 'EK-G Prototip', required: true, nullPolicy: 'default="UNKNOWN"' },
      { name: 'stop_buffer_applied', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0.0' },
      { name: 'tp_front_run_offset', type: 'float', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0.0' },
      { name: 'effective_rr_net', type: 'Optional[float]', origin: 'EK-G Prototip', required: false, nullPolicy: 'null=inactive' },
      { name: 'recommended_order_type', type: 'str', origin: 'EK-G Prototip', required: true, nullPolicy: 'default="MKT"' },
      { name: 'intraday_breach_count', type: 'int', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=0' },
      { name: 'asymmetric_tpsl_active', type: 'bool', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=False' },
      { name: 'intraday_breach_timestamps', type: 'List[str]', origin: 'EK-G Prototip', required: true, nullPolicy: 'default=[]' },
      { name: 'avg_entry_cost', type: 'float', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Net maliyet tabanı' },
      { name: 'cost_basis_usd', type: 'float', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Zorunlu' },
      { name: 'last_action_date', type: 'Optional[datetime]', origin: '80A.1 / 77A Eki', required: false, nullPolicy: 'null=yok' },
      { name: 'last_collar_breach_nyse_date', type: 'Optional[date]', origin: '80A.1 / 77A Eki', required: false, nullPolicy: 'null=yok' },
      { name: 'schema_version', type: 'str', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'default="7.0"' },
      { name: 'source', type: 'str', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'PIT kaynak zorunlu' },
      { name: 'asof_date', type: 'date', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'PIT tarih zorunlu' },
      { name: 'available_at', type: 'datetime', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'available_at <= decision_time' },
      { name: 'quality_status', type: 'str', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'VALID kontrolü' },
      { name: 'last_exit_risk_score', type: 'Optional[float]', origin: 'AK-05 Histerezis', required: false, nullPolicy: 'null=uninitialized' },
      { name: 'active_score_band', type: 'Optional[BandEnum]', origin: 'AK-05 Histerezis', required: false, nullPolicy: 'null=NONE' },
      { name: 'last_trim_trigger_score', type: 'Optional[float]', origin: 'AK-05 Histerezis', required: false, nullPolicy: 'null=none' },
    ],
  },
  {
    entityName: 'SatDecision',
    prototypeCount: 33,
    targetCountLabel: '31 kök alan (Seçenek A) VEYA 33 kök alan (Seçenek B)',
    specSections: '77A, EK-G.3, EK-J.5, EK-O.1.4',
    odrLock: 'ODR-06 (Seçenek A vs B — OWNER_DECISION_REQUIRED)',
    fields: [
      { name: 'symbol, position_id, action, sell_fraction, sell_quantity', type: 'Core (5)', origin: 'EK-G Prototip', required: true, nullPolicy: 'sell_percentage birleştirildi' },
      { name: 'exit_risk_score, subscores, active_weights, new_stop, profit_floor', type: 'Risk (5)', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu' },
      { name: 'chandelier_stop, effective_m, reason_codes, recommended_order_type, asymmetric_tpsl_active', type: 'Stop (5)', origin: 'EK-G Prototip', required: true, nullPolicy: 'Zorunlu' },
      { name: 'risk_pct_applied, single_trade_risk_pct_preserved, stop_buffer_applied, tp_front_run_offset, effective_rr_net', type: 'Asim (5)', origin: 'EK-G Prototip', required: true, nullPolicy: 'effective_rr_net Optional' },
      { name: 'liquidity_confidence_level, decision_hash, confidence_score', type: 'Meta (3)', origin: 'EK-G Prototip', required: true, nullPolicy: 'confidence_score=null (kalibresiz)' },
      { name: 'decision_id, timestamp_utc, market_regime, r_gain', type: '77A (4)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Zorunlu' },
      { name: 'invalidation_conditions, next_evaluation_trigger, cooldown_state, capital_rotation_candidate', type: '77A (4)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Seçenek A: band/score burada nested' },
      { name: 'active_score_band, last_exit_risk_score', type: 'Optional/Root (2)', origin: 'AK-05 Histerezis', required: false, nullPolicy: 'Seçenek B seçilirse kök (32-33); çifte tanım YASAK' },
    ],
  },
  {
    entityName: 'SatAuditEvent',
    prototypeCount: 36,
    targetCountLabel: '36 alan (34 zorunlu payload + 2 SHA-256 hash)',
    specSections: 'EK-F, EK-G.4c, EK-O.1.4',
    odrLock: 'SQLite Prototipi 36/36 SHA-256 Zinciri OK / PG DDL Açık',
    fields: [
      { name: 'decision_id, symbol, position_id, timestamp_utc, input_snapshot_hash', type: 'Kimlik (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Sessiz atlama yasak' },
      { name: 'config_version, weight_set_id, model_version, execution_mode, calibration_mode', type: 'Sürüm (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Zorunlu' },
      { name: 'kill_switch_state, market_regime, exit_risk_score, confidence_score, sat_subscores', type: 'Durum (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'confidence_score kalibresizse null' },
      { name: 'profit_floor_state, chandelier_exit_state, cooldown_state, reason_codes, final_action', type: 'Karar (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'HOLD dahil her döngüde yazılır' },
      { name: 'sell_percentage, invalidation_conditions, next_evaluation_trigger, capital_rotation_candidate', type: 'Çıktı (4)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Zorunlu' },
      { name: 'asymmetric_tpsl_active, front_run_tp_executed, liquidity_confidence_level, stop_buffer_applied, tp_front_run_offset', type: 'Asim (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Zorunlu' },
      { name: 'effective_rr_net, recommended_order_type, intraday_breach_count, risk_pct_applied, single_trade_risk_pct_preserved', type: 'Risk (5)', origin: '80A.1 / 77A Eki', required: true, nullPolicy: 'Toplam 34 payload alanı tamamlanır' },
      { name: 'prev_hash, record_hash', type: 'SHA-256 (2)', origin: 'Hash Zarfı (Append-Only)', required: true, nullPolicy: 'Append-only zincir; INSERT OR REPLACE yasak' },
    ],
  },
];
