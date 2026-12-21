export type AgentId = 'A1' | 'A2' | 'A3' | 'A4' | 'A5' | 'A-GITHUB' | 'GITHUB_2';

export interface WatchlistSymbol {
  index: number;
  symbol: string;
  companyName: string;
  priceUsd: number;
  exchange: 'NASDAQ' | 'NYSE' | 'TSX/NYSE' | 'TSX/NASDAQ' | 'ETF (Cboe/NYSE Arca)';
  instrumentType: 'EQUITY' | 'ETF';
  sourceNote: string;
  priceGatePass: boolean; // MIN_PRICE_USD = 5.00
  etfSeparated: boolean; // AK-06 SEPARATE_NWR_AND_ETF_FROM_CORE
  notes: string[];
}

export interface LockRow {
  param: string;
  group: '8 Güvenlik Kilidi (§2.1-A)' | '4 Faz-1 Bayrağı (§2.1-B)' | 'Ayrı Risk Parametresi (§2.1-C)';
  specValue: string;
  staticReview: string;
  runtimeEvidence: string;
  description: string;
}

export interface AnomalyItem {
  id: string;
  code: string;
  severity: 'HIGH' | 'MEDIUM' | 'LOW';
  title: string;
  detail: string;
  specRef: string;
}

export const SESSION_MANIFEST = {
  workflow_mode: 'MOD 2 — INVESTMENT_ANALYSIS',
  phase: 'Faz 1 — GÖREV DAĞITIMI',
  analysis_id: 'MOD2-INVEST-20261220T211200Z',
  session_id: 'ARFEZ-V71-MOD2-21122026-0012',
  report_date_trt: '21122026',
  report_timestamp_trt: '21.12.2026 00:12 TRT (UTC+3)',
  decision_time_utc: '2026-12-20T21:12:00Z',
  asof_date: '2026-12-20',
  last_nyse_close_note: '2026-12-20 Pazar günüdür; son açık NYSE kapanışı 2026-12-18 Cuma (canlı OHLCV doğrulanmadı: DATA_UNAVAILABLE)',
  execution_mode: 'MANUAL_PORTFOLIO / DISABLED',
  data_mode: 'USER_SNAPSHOT + PUBLIC_WEB_EXCHANGE_CHECK (NO_LIVE_OHLCV)',
  calibration_mode: 'INSUFFICIENT_CALIBRATION_DATA',
  portfolio_input_status: 'PROVIDED_WITH_ANOMALIES',
  canonical_spec_version: 'ARFEZ_AI_v7.1.md',
  canonical_spec_sha256: 'b56e3056d91be2bf9e5c5dd9de6962ce29c0ca4bba8257ed3645aa3dc9c70e2d',
  thresholds_yaml_sha256: '034f8d6cae5fa937096c5ea8f2eb16ae628eb553c2bebb2f316f0aec89471e21',
  prompt_github_url: 'https://github.com/ArfezAI/ARFEZ_AI_v6.2.1_FINAL/blob/main/PROMPT_GOOGLE_AI_3.md',
  prompt_github_lines: 534,
  prompt_github_sha256: '476de1e84fba68e7b5082f1e2bb8b549ddb0adda875cba4471d60ab5839cf831',
  prompt_local_lines: 378,
  prompt_local_sha256: '65848b7b1fc60bb86ac778a1fb38767fc3ad532dcdf844e5f69645a4bd4f6c8b',
  workflow_status: 'TASKS_NOT_ASSIGNED',
  source_verification_status: 'SOURCE_CONSISTENCY_REVIEW',
  model_independence_status: 'NOT_INDEPENDENTLY_VERIFIED',
  target_report_file: '21122026_GOOGLE_AI_3.md',
} as const;

export const PORTFOLIO_SNAPSHOT = {
  dataDateLabel: '21.12.2026 TR 00:12',
  totalValueUsd: 2156.05,
  weeklyPnlUsd: 54.23,
  weeklyPnlPct: 2.58,
  cashUsd: 1600.35,
  cashTry: 0.43,
  googl: {
    symbol: 'GOOGL',
    totalValueUsd: 286.99,
    unitPriceUsd: 284.38,
    impliedShares: 286.99 / 284.38,
    strayLabel: '16.11',
    avgCostUsd: null as number | null,
    bookLabel: 'BELİRTİLMEDİ',
  },
  asels: {
    symbol: 'ASELS',
    market: 'BIST',
    currency: 'TRY',
    shares: 39,
    purchaseDate: '23.07.2026',
    totalCostTry: 14673.75,
    avgCostTry: 14673.75 / 39,
    unitPriceTry: 352.75,
    totalValueTry: 13757.25,
    reportedPnlTry: -897.23,
    reportedPnlPct: -6.12,
    computedPnlTry: 13757.25 - 14673.75,
    computedPnlPct: ((13757.25 - 14673.75) / 14673.75) * 100,
    pnlDiffTry: -897.23 - (13757.25 - 14673.75),
    residualUsdInTotal: 2156.05 - 1600.35 - 286.99,
    impliedUsdTryRate: (13757.25 + 0.43) / (2156.05 - 1600.35 - 286.99),
    bookLabel: 'OUT_OF_UNIVERSE (BIST/TRY)',
  },
  // config/thresholds.yaml risk caps derived from $2,156.05
  caps: {
    maxPositionWeightNonCore: 0.07,
    maxPositionUsdNonCore: 2156.05 * 0.07, // $150.92
    maxPositionWeightCore: 0.10,
    maxPositionUsdCore: 2156.05 * 0.10, // $215.61
    singleTradeRiskPct: 0.01,
    singleTradeRiskUsd: 2156.05 * 0.01, // $21.56
    coldStartRiskPct: 0.005,
    coldStartRiskUsd: 2156.05 * 0.005, // $10.78
    minPriceUsd: 5.0,
    minAdvUsd: 20_000_000,
    maxSectorWeight: 0.25,
    maxSectorUsd: 2156.05 * 0.25, // $539.01
    maxActivePositions: 12,
    weeklyLossStructural: -0.10,
  },
} as const;

export const PORTFOLIO_ANOMALIES: AnomalyItem[] = [
  {
    id: 'ANO-01',
    code: 'UNIVERSE_EXCLUDED',
    severity: 'HIGH',
    title: 'ASELS (BIST / TRY) aktif ARFEZ evreni dışındadır',
    detail:
      'config/thresholds.yaml uyarınca UNIVERSE_EXCLUDED = ["BIST", "TRY", "OTC", "warrant", "options"]. ASELS (₺13.757,25 / ~%12,46) ve ₺0,43 nakit yalnızca A4 toplam portföy risk/maruziyet raporunda izlenir; yeni alım veya sinyal evrenine dahil edilmez.',
    specRef: 'config/thresholds.yaml · universe.UNIVERSE_EXCLUDED',
  },
  {
    id: 'ANO-02',
    code: 'CALCULATION_MISMATCH',
    severity: 'HIGH',
    title: 'GOOGL pozisyon ağırlığı %13,31 ile tavan üstünde & adet/maliyet belirsiz',
    detail:
      'GOOGL ($286,99) toplam portföyün ($2.156,05) %13,31’idir; hem %7 standart hem %10 Core tekil hisse tavanını aşar. Ayrıca $286,99 / $284,38 = 1,0092 adet çıkar; alt satırdaki “16.11” etiketi açıklanmamıştır ve ortalama maliyet / Core-Non-Core sınıfı NOT_PROVIDED durumundadır.',
    specRef: 'config/thresholds.yaml · risk.MAX_POSITION_WEIGHT_CORE (0.10)',
  },
  {
    id: 'ANO-03',
    code: 'CALCULATION_MISMATCH',
    severity: 'MEDIUM',
    title: 'ASELS raporlanan K/Z (-₺897,23) ile alış-güncel fark (-₺916,50) uyumsuz',
    detail:
      '39 × ₺352,75 = ₺13.757,25 doğrudur. Ancak ₺13.757,25 − ₺14.673,75 = −₺916,50 (−%6,25) iken kullanıcı ekranında −₺897,23 (−%6,12) görünüyor; fark ₺19,27 (komisyon/kur/zaman damgası farkı olabilir). A0 bu farkı düzeltmeden A4 incelemesine aktarır.',
    specRef: 'Bölüm 88.1-B · Aritmetik Tutarsızlık Tespiti',
  },
  {
    id: 'ANO-04',
    code: 'DATA_UNAVAILABLE',
    severity: 'MEDIUM',
    title: 'Dolaylı USD/TRY kuru (≈ 51,199) resmî FX kaynağı değildir',
    detail:
      'Toplam portföy ($2.156,05) eksi USD nakit ($1.600,35) eksi GOOGL ($286,99) = $268,71 kalır. Bunun ₺13.757,68 toplam TL varlığa oranı ≈ 51,199 USD/TRY verir; bu değer INFERRED olup doğrulanmış piyasa kuru değildir.',
    specRef: 'Bölüm 89.2 & 89.3 · currency / source / quality_status',
  },
  {
    id: 'ANO-05',
    code: 'PROMPT_VERSION_MISMATCH',
    severity: 'MEDIUM',
    title: 'GitHub PROMPT_GOOGLE_AI_3.md (534 satır) ile yerel kopya (378 satır) farklı',
    detail:
      'Kullanıcının ilettiği GitHub sürümü (SHA: 476de1e8...) MOD 2 7-adımlı zincir, gömülü veri aktarım kuralı ve §8 girdi bloğunu içeriyor. Bu oturumda GitHub güncel sürümü esas alınmıştır; arfez_live/PROMPT_GOOGLE_AI_3.md eskidir.',
    specRef: 'PROMPT_GOOGLE_AI_3.md §5.3 & ODR-10',
  },
  {
    id: 'ANO-06',
    code: 'DATA_UNAVAILABLE',
    severity: 'HIGH',
    title: 'Canlı OHLCV, 20G ADV, NBBO/Spread, ATR(14) ve SEC PIT verisi yok',
    detail:
      'Kullanıcı yalnızca tek nokta fiyat listesi sağlamıştır. Gerçek zamanlı/gün sonu 252G OHLCV, $20M ADV kapısı, NBBO spread, bilanço takvimi ve A1–A5 uzman raporları gelmeden hiçbir AL/SAT sinyali üretilemez.',
    specRef: 'Bölüm 89.1–89.5 · WAIT("DATA_QUALITY")',
  },
];

interface RawSymbol {
  symbol: string;
  priceUsd: number;
  companyName: string;
  exchange: WatchlistSymbol['exchange'];
  instrumentType?: 'EQUITY' | 'ETF';
  sourceNote: string;
}

const RAW_SYMBOLS: RawSymbol[] = [
  { symbol: 'MU', priceUsd: 804.22, companyName: 'Micron Technology, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'CRM', priceUsd: 158.40, companyName: 'Salesforce, Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'COF', priceUsd: 171.65, companyName: 'Capital One Financial Corp.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'ETR', priceUsd: 103.16, companyName: 'Entergy Corporation', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'SUNB', priceUsd: 80.90, companyName: 'Sunbelt Rentals Holdings Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'CCJ', priceUsd: 67.77, companyName: 'Cameco Corporation', exchange: 'TSX/NYSE', sourceNote: 'Web doğrulaması (NYSE/TSX)' },
  { symbol: 'CRWV', priceUsd: 56.47, companyName: 'CoreWeave, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'ITT', priceUsd: 229.15, companyName: 'ITT Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'LNT', priceUsd: 69.33, companyName: 'Alliant Energy Corporation', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'CG', priceUsd: 37.27, companyName: 'The Carlyle Group Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'BWA', priceUsd: 49.22, companyName: 'BorgWarner Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'TTMI', priceUsd: 75.70, companyName: 'TTM Technologies, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'BGC', priceUsd: 10.69, companyName: 'BGC Group, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'ALH', priceUsd: 26.98, companyName: 'Alliance Laundry Holdings Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'GLXY', priceUsd: 11.00, companyName: 'Galaxy Digital Holdings Ltd.', exchange: 'TSX/NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ/TSX)' },
  { symbol: 'NATL', priceUsd: 49.95, companyName: 'NCR Atleos Corporation', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'CENX', priceUsd: 26.87, companyName: 'Century Aluminum Company', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'ACCV', priceUsd: 14.14, companyName: 'Accelevation Holdings Corp.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'SONO', priceUsd: 20.00, companyName: 'Sonos, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'RUN', priceUsd: 8.16, companyName: 'Sunrun Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'YARW', priceUsd: 15.68, companyName: 'Yarrow Bioscience, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'INTC', priceUsd: 58.86, companyName: 'Intel Corporation', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'XEL', priceUsd: 78.04, companyName: 'Xcel Energy Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'MCHP', priceUsd: 64.84, companyName: 'Microchip Technology Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'AEE', priceUsd: 106.72, companyName: 'Ameren Corporation', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'CLS', priceUsd: 245.42, companyName: 'Celestica Inc.', exchange: 'TSX/NYSE', sourceNote: 'Web doğrulaması (TSX/NYSE)' },
  { symbol: 'EMXC', priceUsd: 83.54, companyName: 'iShares MSCI EM ex China ETF', exchange: 'ETF (Cboe/NYSE Arca)', instrumentType: 'ETF', sourceNote: 'iShares ürün bilgisi (ETF)' },
  { symbol: 'TPG', priceUsd: 45.95, companyName: 'TPG Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'CRBG', priceUsd: 31.09, companyName: 'Corebridge Financial, Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'OGE', priceUsd: 49.40, companyName: 'OGE Energy Corp.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'AA', priceUsd: 36.34, companyName: 'Alcoa Corporation', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'VRNS', priceUsd: 49.71, companyName: 'Varonis Systems, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'DPC', priceUsd: 36.11, companyName: 'DPC Holdings PLC (Doncasters)', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'SYNA', priceUsd: 118.15, companyName: 'Synaptics Incorporated', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'ABCL', priceUsd: 11.78, companyName: 'AbCellera Biologics Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'ACHR', priceUsd: 2.98, companyName: 'Archer Aviation Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'PAYO', priceUsd: 7.15, companyName: 'Payoneer Global Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
  { symbol: 'BXMT', priceUsd: 10.73, companyName: 'Blackstone Mortgage Trust, Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'TE', priceUsd: 0.72, companyName: 'T1 Energy Inc.', exchange: 'NYSE', sourceNote: 'Web doğrulaması (NYSE)' },
  { symbol: 'BCBP', priceUsd: 8.04, companyName: 'BCB Bancorp, Inc.', exchange: 'NASDAQ', sourceNote: 'Web doğrulaması (NASDAQ)' },
];

export const WATCHLIST_40: WatchlistSymbol[] = RAW_SYMBOLS.map((item, i) => {
  const isEtf = item.instrumentType === 'ETF';
  const priceGatePass = item.priceUsd >= PORTFOLIO_SNAPSHOT.caps.minPriceUsd;
  const notes: string[] = [];

  if (!priceGatePass) {
    notes.push(`MIN_PRICE_USD ($5,00) altında: $${item.priceUsd.toFixed(2)}`);
  }
  if (isEtf) {
    notes.push('AK-06: ETF çekirdek hisse evreninden ayrılmalı');
  }
  if (item.priceUsd > PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore) {
    notes.push(`1 tam lot ($${item.priceUsd.toFixed(2)}) > %7 tavan ($${PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore.toFixed(2)})`);
  }
  if (item.exchange === 'TSX/NYSE' || item.exchange === 'TSX/NASDAQ') {
    notes.push('Çift kotasyon (TSX/ABD) — S&P 500/NASDAQ üyeliği A1/A-GITHUB kontrolü');
  }
  if (item.symbol === 'TE') {
    notes.push('Kamuya açık haberlerde özkaynak ihracı / muhasebe incelemesi mevcut (A1 doğrulamalı)');
  }

  return {
    index: i + 1,
    symbol: item.symbol,
    companyName: item.companyName,
    priceUsd: item.priceUsd,
    exchange: item.exchange,
    instrumentType: item.instrumentType ?? 'EQUITY',
    sourceNote: item.sourceNote,
    priceGatePass,
    etfSeparated: isEtf,
    notes,
  };
});

export const LOCK_ROWS: LockRow[] = [
  { param: 'LIVE_EXECUTION_ALLOWED', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · LIVE_RUNTIME_UNVERIFIED', description: 'Canlı emir gönderimi kapalı' },
  { param: 'AUTO_EXECUTE_DEFAULT', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Otomatik işlem varsayılanı kapalı' },
  { param: 'PHASE_1_CORE_ONLY', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'true', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Sadece Faz-1 çekirdek modülleri etkin' },
  { param: 'ENABLE_PYRAMIDING', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Açık pozisyona ekleme kapalı' },
  { param: 'ENABLE_ASYMMETRIC_TPSL', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: '1 ODR-03 farkı (test_sat_v621) · RUNTIME_UNVERIFIED', description: 'Asimetrik TP/SL Faz-2 kapısında' },
  { param: 'ENABLE_CAPITAL_ROTATION', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Sermaye rotasyonu kapalı' },
  { param: 'ENABLE_S_VOLUME_INST', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Kurumsal hacim alt skoru kapalı' },
  { param: 'ENABLE_S_VALUATION', group: '8 Güvenlik Kilidi (§2.1-A)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Değerleme alt skoru kapalı' },
  { param: 'ENABLE_PORTFOLIO_STATE_STORE', group: '4 Faz-1 Bayrağı (§2.1-B)', specValue: 'true', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (SQLite) · PG_NOT_VERIFIED', description: 'Durum deposu aktif (canlı PG erteli)' },
  { param: 'ENABLE_CHANDELIER_EXIT', group: '4 Faz-1 Bayrağı (§2.1-B)', specValue: 'true', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Chandelier Exit takip stopu aktif' },
  { param: 'ENABLE_PROFIT_FLOOR', group: '4 Faz-1 Bayrağı (§2.1-B)', specValue: 'true', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Kâr tabanı kilit kuralı aktif' },
  { param: 'ENABLE_TRIM_COOLDOWN', group: '4 Faz-1 Bayrağı (§2.1-B)', specValue: 'true', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'TRIM soğuma süresi kuralı aktif' },
  { param: 'KELLY_ENABLED', group: 'Ayrı Risk Parametresi (§2.1-C)', specValue: 'false', staticReview: 'STATIC_REVIEWED (thresholds.yaml)', runtimeEvidence: 'TEST_EXECUTION_VERIFIED (Mock) · RUNTIME_UNVERIFIED', description: 'Kelly boyutlandırma devre dışı' },
];

export const TEST_EVIDENCE_SUMMARY = {
  command: 'python3 -m tests.run_all_tests',
  timestampUtc: '2026-12-19T14:38:35.204748+00:00',
  scope: 'LOCAL_PYTHON_3_11_SQLITE_MOCK_SIMULATION',
  passed: 104,
  total: 105,
  knownOdrVariance: 1,
  unexpectedFailed: 0,
  suites: [
    { name: 'EK-G.5 Prototype Suite (test_sat_v621)', passed: 46, total: 47, note: '1 bilinen ODR-03 kalibrasyon farkı (20.31 vs 19.52)' },
    { name: 'SSOT, PIT, 77A Parity & AK-08', passed: 5, total: 5, note: '0 hata' },
    { name: 'AK-40 Integrated Suite (EK-O.2 #1-#40)', passed: 40, total: 40, note: '0 hata' },
    { name: 'Priority 7 Suite (EK-G.6 P7-T01..T12 + T05b)', passed: 13, total: 13, note: '0 hata' },
  ],
  deferredExternal: [
    'Canlı broker emir iletimi (LIVE_EXECUTION_ALLOWED = false)',
    'Donanım HSM Ed25519 anahtar töreni (HSM_ED25519_CAPABILITY_VERIFIED = false)',
    'Gerçek PostgreSQL 15+ SKIP LOCKED eşzamanlılık ortamı',
    'Canlı SEC EDGAR XBRL & L1 NBBO piyasa veri akışları',
  ],
};

export interface AgentMeta {
  id: AgentId;
  order: number;
  role: string;
  targetFile: string;
  requiredPriorReports: AgentId[];
  optional: boolean;
  summary: string;
  forbidden: string;
}

export const AGENT_PIPELINE: AgentMeta[] = [
  {
    id: 'A1',
    order: 1,
    role: 'Şirket ve Temel Veri Analizi',
    targetFile: '21122026_GOOGLE.md',
    requiredPriorReports: [],
    optional: false,
    summary: '40 şirketin iş modeli, SEC EDGAR / IR / resmi haberleri, bilanço ve split takvimi (76.8), temel finansallar ve 1D/5D/20D olay desteği.',
    forbidden: 'Fiyat hedefi, teknik stop, VaR, portföy ağırlığı veya AL/SAT kararı üretmez.',
  },
  {
    id: 'A2',
    order: 2,
    role: 'Nicel Analiz ve Matematik',
    targetFile: '21122026_GOOGLE_2.md',
    requiredPriorReports: ['A1'],
    optional: false,
    summary: '40 hisse nicel skorlama, VaR/ES birincil metodoloji (252G tarihsel simülasyon), c_round_trip, EDGE (P50_net), 1D/5D/20D kalibrasyon ve yeterlilik kontrolü.',
    forbidden: 'Teknik indikatör/stop (A3), portföy aksiyonu/Kill Switch (A4), makro sentez veya AL/SAT kararı üretmez.',
  },
  {
    id: 'A3',
    order: 3,
    role: 'Teknik Analiz',
    targetFile: '21122026_GOOGLE_AI_4.md',
    requiredPriorReports: ['A1', 'A2'],
    optional: false,
    summary: '40 hisse ATR(14), volatilite, Stop_ATR/Stop_struct/trailing stop, Higher Low/Lower High, trend/momentum, spread/20D ADV teknik değerlendirme ve 1D/5D/20D desteği.',
    forbidden: 'A2 VaR/ES veya DCF değerleme formülü koymaz, A4 portföy ağırlığı/KS belirlemez, AL/SAT kararı vermez.',
  },
  {
    id: 'A4',
    order: 4,
    role: 'Portföy ve Risk Yönetimi',
    targetFile: '21122026_GOOGLE_AI_5.md',
    requiredPriorReports: ['A1', 'A2', 'A3'],
    optional: false,
    summary: 'Mevcut GOOGL + ASELS (out-of-universe) + $1.600,35 nakit risk analizi, %7/%10 tavan ihlali, 60G korelasyon, VaR/ES denetimi, Kill Switch (Bölüm 80) ve tam lot sizing.',
    forbidden: 'Teknik stop veya fiyat hedefi icat etmez, tek başına nihai yatırım kararı ilan etmez.',
  },
  {
    id: 'A5',
    order: 5,
    role: 'Makroekonomi, Sektör & Dünya Ekonomisi',
    targetFile: '21122026_GEMINI.md',
    requiredPriorReports: ['A1', 'A2', 'A3', 'A4'],
    optional: false,
    summary: 'Merkez bankaları/faiz, enflasyon/büyüme/likidite, GICS sektör etkileri (40 hisse bağlamı), 1D/5D/20D makro etki desteği ve 3M nitel senaryo notu (NON_CANONICAL_HORIZON).',
    forbidden: 'Kendini nihai otorite ilan etmez, A4 risk vetosunu aşmaz, diğer ajanların yerine çapraz denetim yapmaz.',
  },
  {
    id: 'A-GITHUB',
    order: 6,
    role: 'Veri Kaynakları & Altyapı Araştırması (Koşullu)',
    targetFile: '21122026_A_GITHUB.md',
    requiredPriorReports: [],
    optional: true,
    summary: '40 sembolün birincil OHLCV, 20D ADV, NBBO/spread, kurumsal aksiyon (split/temettü) ve PIT uyumlu kaynak/lisans erişim araştırması.',
    forbidden: 'Yatırım eşiği, alım/satım kuralı veya normatif formül belirlemez.',
  },
  {
    id: 'GITHUB_2',
    order: 7,
    role: 'Kod, Veri Bağlantısı & Teknik Kanıt (Koşullu)',
    targetFile: '21122026_GITHUB_2.md',
    requiredPriorReports: [],
    optional: true,
    summary: 'Depodaki arfez/core modülleri, config/thresholds.yaml ve tests/ üzerinde veri bağlantısı uygulanabilirliği ve gerçek test koşum kanıtı (TEST_NOT_RUN koruması).',
    forbidden: 'Erişilmeyen canlı ortamı (PG/HSM/SEC/broker) çalışıyor gibi göstermez.',
  },
];
