import { useState } from 'react';
import { CANONICAL_SCHEMAS } from '../data/arfezSpecData';
import { SimulatorKey } from '../types/spec';

interface SimulatorProps {
  simulatorKey: SimulatorKey;
}

export function CriticalSimulator({ simulatorKey }: SimulatorProps) {
  switch (simulatorKey) {
    case 'decision_fill_separation':
      return <DecisionFillSeparationSimulator />;
    case 'live_security_gate':
      return <LiveSecurityGateSimulator />;
    case 'pit_guard':
      return <PitGuardSimulator />;
    case 'spread_segregation':
      return <SpreadSegregationSimulator />;
    case 'trim_ledger':
      return <TrimLedgerSimulator />;
    case 'schema_integrity':
      return <SchemaIntegrityExplorer />;
    case 'paper_gate_null_lock':
      return <PaperGateNullLockSimulator />;
  }
}

function DecisionFillSeparationSimulator() {
  const [executionMode, setExecutionMode] = useState<'MANUAL_PORTFOLIO' | 'BROKER_CONNECTED'>('MANUAL_PORTFOLIO');
  const [liveAllowed, setLiveAllowed] = useState(false);
  const [currentQty, setCurrentQty] = useState(200);
  const [decisionCount, setDecisionCount] = useState(0);
  const [intents, setIntents] = useState<string[]>([]);
  const [filledIds, setFilledIds] = useState<string[]>([]);
  const [distinctTrimIntents, setDistinctTrimIntents] = useState<string[]>([]);
  const [frontRunExecuted, setFrontRunExecuted] = useState(false);
  const [log, setLog] = useState<string[]>([
    'Başlangıç durumu: PositionState(AAPL, current_quantity=200, trim_25_event_count_5d=0)',
  ]);

  const appendLog = (entry: string) => {
    setLog((prev) => [entry, ...prev].slice(0, 6));
  };

  const handleProduceDecision = () => {
    const next = decisionCount + 1;
    setDecisionCount(next);
    appendLog(
      `SatDecision #${next}: TRIM_25 (50 lot) üretildi. PositionState.current_quantity değişmedi (${currentQty} lot).`
    );
  };

  const handleCreateIntent = () => {
    const id = `intent_${String(intents.length + 1).padStart(2, '0')}`;
    setIntents((prev) => [...prev, id]);
    appendLog(
      `OrderIntent(${id}) kaydedildi [${executionMode}]. Gerçek dolum olmadığı için miktar ve sayaçlar sabit kaldı.`
    );
  };

  const handleProcessFill = (fillId: string, intentId: string, qty: number) => {
    if (executionMode === 'MANUAL_PORTFOLIO' || !liveAllowed) {
      appendLog(
        `ENGEL: ${executionMode} / LIVE_EXECUTION_ALLOWED=${String(liveAllowed)} iken otomatik dolum işlenemez. Yalnızca niyet kaydı tutulur.`
      );
      return;
    }
    if (filledIds.includes(fillId)) {
      appendLog(`IDEMPOTENT NO-OP: fill_id="${fillId}" zaten fill_ledger içinde kayıtlı; çift düşüm engellendi.`);
      return;
    }
    if (currentQty - qty < 0) {
      appendLog(`ROLLBACK: Over-sell koruması (${currentQty} - ${qty} < 0). İşlem geri alındı.`);
      return;
    }
    setFilledIds((prev) => [...prev, fillId]);
    setCurrentQty((prev) => prev - qty);
    if (!distinctTrimIntents.includes(intentId)) {
      setDistinctTrimIntents((prev) => [...prev, intentId]);
    }
    setFrontRunExecuted(true);
    appendLog(
      `FillLedger(${fillId} -> ${intentId}): +${qty} lot dolum işlendi. Kalan: ${currentQty - qty}, front_run_tp_executed=true.`
    );
  };

  const handleBustFill = () => {
    if (filledIds.length === 0) {
      appendLog('BUSTED/CANCELLED: Geri alınacak gerçekleşmiş dolum bulunmuyor; sayaç 0 kalır.');
      return;
    }
    setCurrentQty(200);
    setFilledIds([]);
    setDistinctTrimIntents([]);
    setFrontRunExecuted(false);
    appendLog(
      'BUSTED atomik düzeltme: fill_ledger net_filled_qty=0 güncellendi, trim_25_event_count_5d=0 olarak yeniden hesaplandı.'
    );
  };

  const handleReset = () => {
    setCurrentQty(200);
    setDecisionCount(0);
    setIntents([]);
    setFilledIds([]);
    setDistinctTrimIntents([]);
    setFrontRunExecuted(false);
    setLog(['Durum sıfırlandı: PositionState(AAPL, current_quantity=200, trim_25_event_count_5d=0)']);
  };

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            Karar — Emir Niyeti — Dolum Ayrımı Doğrulama Simülatörü
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            Karar veya niyet üretiminin pozisyon adedini değiştirmediğini, yalnız FillLedger dolumlarının muhasebeyi güncellediğini test edin.
          </p>
        </div>
        <button
          type="button"
          onClick={handleReset}
          className="px-3 py-1.5 text-xs font-medium text-slate-700 bg-white border border-slate-200 rounded-md hover:bg-slate-100 whitespace-nowrap shrink-0"
        >
          Simülatörü Sıfırla
        </button>
      </div>

      <div className="flex flex-wrap items-center gap-4 border-t border-slate-200 pt-3">
        <div className="flex items-center gap-1 p-1 bg-slate-200/70 rounded-md">
          {(['MANUAL_PORTFOLIO', 'BROKER_CONNECTED'] as const).map((mode) => (
            <button
              key={mode}
              type="button"
              onClick={() => setExecutionMode(mode)}
              className={`px-2.5 py-1 text-xs font-mono rounded transition-colors whitespace-nowrap shrink-0 ${
                executionMode === mode
                  ? 'bg-white text-slate-900 font-semibold shadow-xs'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {mode}
            </button>
          ))}
        </div>

        <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer select-none">
          <input
            type="checkbox"
            checked={liveAllowed}
            onChange={(e) => setLiveAllowed(e.target.checked)}
            className="rounded border-slate-300 text-blue-700 focus:ring-blue-600"
          />
          <span className="font-mono">LIVE_EXECUTION_ALLOWED = {String(liveAllowed)}</span>
        </label>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 bg-white border border-slate-200 rounded-md p-3">
        <div>
          <div className="text-[11px] text-slate-500">SatDecision Sayısı</div>
          <div className="text-base font-mono font-semibold text-slate-900 tabular-nums">{decisionCount}</div>
        </div>
        <div>
          <div className="text-[11px] text-slate-500">OrderIntent Kaydı</div>
          <div className="text-base font-mono font-semibold text-slate-900 tabular-nums">{intents.length}</div>
        </div>
        <div>
          <div className="text-[11px] text-slate-500">current_quantity</div>
          <div className="text-base font-mono font-semibold text-slate-900 tabular-nums">{currentQty} lot</div>
        </div>
        <div>
          <div className="text-[11px] text-slate-500">trim_25_event_count_5d</div>
          <div className="text-base font-mono font-semibold text-slate-900 tabular-nums">
            {distinctTrimIntents.length} <span className="text-xs font-normal text-slate-500">(front_run={String(frontRunExecuted)})</span>
          </div>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <button
          type="button"
          onClick={handleProduceDecision}
          className="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 whitespace-nowrap shrink-0"
        >
          1. SatDecision Üret (TRIM_25)
        </button>
        <button
          type="button"
          onClick={handleCreateIntent}
          className="px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 whitespace-nowrap shrink-0"
        >
          2. OrderIntent Oluştur
        </button>
        <button
          type="button"
          onClick={() => handleProcessFill('fill_01', intents[0] || 'intent_01', 30)}
          className="px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 whitespace-nowrap shrink-0"
        >
          3a. Kısmi Dolum (+30 lot, fill_01)
        </button>
        <button
          type="button"
          onClick={() => handleProcessFill('fill_02', intents[0] || 'intent_01', 20)}
          className="px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 whitespace-nowrap shrink-0"
        >
          3b. Kısmi Dolum (+20 lot, Aynı Intent)
        </button>
        <button
          type="button"
          onClick={() => handleProcessFill('fill_01', intents[0] || 'intent_01', 30)}
          className="px-3 py-1.5 text-xs font-medium bg-white border border-amber-300 text-amber-800 rounded-md hover:bg-amber-50 whitespace-nowrap shrink-0"
        >
          3c. Tekrar fill_01 Testi
        </button>
        <button
          type="button"
          onClick={handleBustFill}
          className="px-3 py-1.5 text-xs font-medium bg-white border border-red-300 text-red-700 rounded-md hover:bg-red-50 whitespace-nowrap shrink-0"
        >
          3d. BUSTED Düzeltmesi
        </button>
      </div>

      <div className="bg-slate-900 text-slate-100 rounded-md p-3 font-mono text-xs space-y-1">
        {log.map((item, idx) => (
          <div key={idx} className={idx === 0 ? 'text-emerald-300' : 'text-slate-400'}>
            {item}
          </div>
        ))}
      </div>
    </div>
  );
}

function LiveSecurityGateSimulator() {
  const [paperGatePassed, setPaperGatePassed] = useState(true);
  const [liveConfigFlag, setLiveConfigFlag] = useState(false);
  const [autoExecuteFlag, setAutoExecuteFlag] = useState(false);
  const [ed25519Quorum, setEd25519Quorum] = useState(false);
  const [configHashMatched, setConfigHashMatched] = useState(false);
  const [nonceUnused, setNonceUnused] = useState(true);
  const [hsmVerified, setHsmVerified] = useState(false);
  const [killSwitchNormal, setKillSwitchNormal] = useState(true);
  const [emergencyRevoke, setEmergencyRevoke] = useState(false);

  const blockers: string[] = [];
  if (!liveConfigFlag) blockers.push('LIVE_EXECUTION_ALLOWED=false');
  if (!autoExecuteFlag) blockers.push('AUTO_EXECUTE_DEFAULT=false');
  if (!paperGatePassed) blockers.push('PaperTradingGate=LOCKED');
  if (!ed25519Quorum) blockers.push('ED25519_2_OF_3_QUORUM_MISSING');
  if (!configHashMatched) blockers.push('CONFIG_HASH_MISMATCH');
  if (!nonceUnused) blockers.push('REPLAY_NONCE_DETECTED');
  if (!hsmVerified) blockers.push('HSM_ED25519_CAPABILITY_VERIFIED=false');
  if (!killSwitchNormal) blockers.push('KILL_SWITCH_NOT_NORMAL');
  if (emergencyRevoke) blockers.push('EMERGENCY_REVOKE_1_OF_3_ACTIVE');

  const unlocked = blockers.length === 0;

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            Canlı İşlem Çoklu Kilit Denetçisi (76.11.0 / 85.1 / EK-J.1)
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            PaperTradingGate tek başına TRUE olsa bile canlı işlemin neden kapalı kaldığını doğrulayın.
          </p>
        </div>
        <div
          className={`px-3 py-1.5 rounded-md font-mono text-xs font-semibold border ${
            unlocked
              ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
              : 'bg-red-50 text-red-800 border-red-200'
          }`}
        >
          effective_live_execution: {unlocked ? 'UNLOCKED (TRUE)' : 'LOCKED (FALSE)'}
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-2.5 text-xs">
        {[
          {
            label: 'PaperTradingGate.can_unlock_live()',
            val: paperGatePassed,
            set: setPaperGatePassed,
          },
          { label: 'config: LIVE_EXECUTION_ALLOWED', val: liveConfigFlag, set: setLiveConfigFlag },
          { label: 'config: AUTO_EXECUTE_DEFAULT', val: autoExecuteFlag, set: setAutoExecuteFlag },
          { label: 'Ed25519 + RFC 8785 JCS (2/3 Quorum)', val: ed25519Quorum, set: setEd25519Quorum },
          { label: 'config_hash == SHA-256(thresholds.yaml)', val: configHashMatched, set: setConfigHashMatched },
          { label: 'used_nonces: UUIDv4 Kullanılmamış', val: nonceUnused, set: setNonceUnused },
          { label: 'HSM_ED25519_CAPABILITY_VERIFIED', val: hsmVerified, set: setHsmVerified },
          { label: 'Kill Switch == NORMAL', val: killSwitchNormal, set: setKillSwitchNormal },
        ].map((item) => (
          <label
            key={item.label}
            className="flex items-center gap-2 bg-white border border-slate-200 rounded-md px-3 py-2 cursor-pointer hover:bg-slate-50"
          >
            <input
              type="checkbox"
              checked={item.val}
              onChange={(e) => item.set(e.target.checked)}
              className="rounded border-slate-300 text-blue-700"
            />
            <span className="font-mono text-[11px] text-slate-800">{item.label}</span>
          </label>
        ))}

        <label className="flex items-center gap-2 bg-white border border-red-200 rounded-md px-3 py-2 cursor-pointer hover:bg-red-50/40">
          <input
            type="checkbox"
            checked={emergencyRevoke}
            onChange={(e) => setEmergencyRevoke(e.target.checked)}
            className="rounded border-red-300 text-red-700"
          />
          <span className="font-mono text-[11px] text-red-800">1/3 Üye EMERGENCY_REVOKE Tetikle</span>
        </label>
      </div>

      <div className="bg-white border border-slate-200 rounded-md p-3 text-xs space-y-1">
        <div className="font-medium text-slate-700">
          {unlocked
            ? 'Tüm kriptografik, yapılandırma ve risk kapıları doğrulandı.'
            : `Aktif Engeller (${blockers.length}):`}
        </div>
        {!unlocked && (
          <div className="font-mono text-red-700 text-[11px] leading-relaxed">
            {blockers.join(' · ')}
          </div>
        )}
        <div className="text-[11px] text-slate-500 pt-1">
          Yasaklı Yöntemler: len(signature) &gt;= 16 ve komite oylamasında HMAC-SHA256 kesin olarak reddedilir.
        </div>
      </div>
    </div>
  );
}

function PitGuardSimulator() {
  const scenarios = [
    {
      id: 'valid',
      label: 'Geçerli PIT Kaydı',
      symbol: 'GOOGL',
      asofDate: '2026-12-01',
      publishedAt: '2026-12-01T21:05:00Z',
      availableAt: '2026-12-01T21:10:00Z',
      decisionTime: '2026-12-02T14:30:00Z',
      ageHours: 17.3,
      qualityStatus: 'VALID',
      hasAllFields: true,
    },
    {
      id: 'lookahead',
      label: 'İleri Bakış Sızıntısı (available_at > decision_time)',
      symbol: 'DDOG',
      asofDate: '2026-11-30',
      publishedAt: '2026-12-05T12:00:00Z',
      availableAt: '2026-12-05T13:00:00Z',
      decisionTime: '2026-12-02T14:30:00Z',
      ageHours: 12.0,
      qualityStatus: 'VALID',
      hasAllFields: true,
    },
    {
      id: 'stale',
      label: 'Bayat Veri (>24 Saat)',
      symbol: 'META',
      asofDate: '2026-11-29',
      publishedAt: '2026-11-29T21:00:00Z',
      availableAt: '2026-11-29T21:05:00Z',
      decisionTime: '2026-12-02T14:30:00Z',
      ageHours: 65.4,
      qualityStatus: 'STALE',
      hasAllFields: true,
    },
    {
      id: 'missing',
      label: 'Eksik Zorunlu Veri Alanı (Bölüm 89.3)',
      symbol: 'SKHY',
      asofDate: '2026-12-01',
      publishedAt: '2026-12-01T06:00:00Z',
      availableAt: '',
      decisionTime: '2026-12-02T14:30:00Z',
      ageHours: 8.0,
      qualityStatus: 'UNKNOWN',
      hasAllFields: false,
    },
  ];

  const [selectedId, setSelectedId] = useState('lookahead');
  const active = scenarios.find((s) => s.id === selectedId) ?? scenarios[0];

  const isPitViolation =
    !active.availableAt || new Date(active.availableAt).getTime() > new Date(active.decisionTime).getTime();
  const isStale = active.ageHours > 24;
  const isInvalid = !active.hasAllFields || active.qualityStatus !== 'VALID';

  let verdict = 'PASS · PIT_VERIFIED';
  let action = 'Hesaplama ve Sinyal Değerlendirmesi İzinli';
  if (!active.hasAllFields) {
    verdict = 'DATA_UNAVAILABLE';
    action = 'WAIT("DATA_MISSING") / HOLD + SAT_DATA_WARNING (Kesin AL/SAT yasak)';
  } else if (isPitViolation) {
    verdict = 'PIT_VIOLATION_BLOCKED';
    action = 'HOLD + DATA_SANITY_GUARD_ACTIVATED (Gelecek veri karantinada, Hard Stop baskılandı)';
  } else if (isStale || isInvalid) {
    verdict = 'STALE_OR_INVALID_BLOCKED';
    action = 'HOLD + DATA_SANITY_GUARD_ACTIVATED (24s tazelik sınırı aşıldı)';
  }

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div>
        <h4 className="text-sm font-semibold text-slate-900">
          PIT Zaman Uyumu ve Bölüm 89 Veri Kapısı Denetçisi
        </h4>
        <p className="text-xs text-slate-600 mt-0.5">
          Fiyat tarihi (asof_date), yayın tarihi (published_at) ve erişim tarihinin (available_at) karar anı ile karşılaştırması.
        </p>
      </div>

      <div className="flex flex-wrap gap-1.5">
        {scenarios.map((s) => (
          <button
            key={s.id}
            type="button"
            onClick={() => setSelectedId(s.id)}
            className={`px-3 py-1.5 text-xs rounded-md border transition-colors whitespace-nowrap shrink-0 ${
              selectedId === s.id
                ? 'bg-slate-900 text-white border-slate-900 font-medium'
                : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-100'
            }`}
          >
            {s.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 bg-white border border-slate-200 rounded-md p-3 font-mono text-xs">
        <div>
          <span className="text-slate-500">symbol / asof_date: </span>
          <span className="text-slate-900 font-medium">{active.symbol} / {active.asofDate}</span>
        </div>
        <div>
          <span className="text-slate-500">decision_time: </span>
          <span className="text-slate-900 font-medium">{active.decisionTime}</span>
        </div>
        <div>
          <span className="text-slate-500">published_at: </span>
          <span className="text-slate-900">{active.publishedAt}</span>
        </div>
        <div>
          <span className="text-slate-500">available_at: </span>
          <span className={isPitViolation ? 'text-red-700 font-semibold' : 'text-emerald-700 font-semibold'}>
            {active.availableAt || 'NULL (Eksik)'}
          </span>
        </div>
        <div>
          <span className="text-slate-500">veri yaşı (saat): </span>
          <span className={isStale ? 'text-amber-700 font-semibold' : 'text-slate-900'}>
            {active.ageHours.toFixed(1)}s (sınır ≤ 24.0s)
          </span>
        </div>
        <div>
          <span className="text-slate-500">quality_status: </span>
          <span className="text-slate-900">{active.qualityStatus}</span>
        </div>
      </div>

      <div
        className={`rounded-md border p-3 text-xs space-y-1 ${
          verdict.startsWith('PASS')
            ? 'bg-emerald-50 border-emerald-200 text-emerald-900'
            : 'bg-red-50 border-red-200 text-red-900'
        }`}
      >
        <div className="font-mono font-semibold">Durum: {verdict}</div>
        <div>Zorunlu Sistem Davranışı: {action}</div>
      </div>
    </div>
  );
}

function SpreadSegregationSimulator() {
  const [dataMode, setDataMode] = useState<'INTRADAY_NBBO' | 'EOD_NO_INTRADAY'>('EOD_NO_INTRADAY');
  const [bid, setBid] = useState(99.95);
  const [ask, setAsk] = useState(100.05);
  const [high, setHigh] = useState(102.4);
  const [low, setLow] = useState(98.8);
  const [close, setClose] = useState(100.0);

  const nbboSpreadPct = close > 0 ? ((ask - bid) / close) * 100 : 0;
  const rangeProxyPct = close > 0 ? ((high - low) / close) * 100 : 0;

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            BidAskSpread vs RangeProxy Ayrım Denetçisi (79.1 / 79B.1 / ODR-16)
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            NBBO alış-satış makası ile OHLC fiyat aralığı vekilinin karıştırılmasını önler.
          </p>
        </div>
        <div className="flex items-center gap-1 p-1 bg-slate-200/70 rounded-md">
          {(['INTRADAY_NBBO', 'EOD_NO_INTRADAY'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setDataMode(m)}
              className={`px-2.5 py-1 text-xs font-mono rounded whitespace-nowrap shrink-0 ${
                dataMode === m ? 'bg-white text-slate-900 font-semibold' : 'text-slate-600'
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2.5">
        {[
          { label: 'NBBO Bid', val: bid, set: setBid },
          { label: 'NBBO Ask', val: ask, set: setAsk },
          { label: 'OHLC High', val: high, set: setHigh },
          { label: 'OHLC Low', val: low, set: setLow },
          { label: 'Close', val: close, set: setClose },
        ].map((f) => (
          <label key={f.label} className="bg-white border border-slate-200 rounded-md p-2 text-xs">
            <span className="block text-[11px] text-slate-500 mb-1">{f.label}</span>
            <input
              type="number"
              step="0.05"
              value={f.val}
              onChange={(e) => f.set(Number(e.target.value) || 0)}
              className="w-full font-mono text-slate-900 border border-slate-200 rounded px-2 py-1 text-xs"
            />
          </label>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-white border border-slate-200 rounded-md p-3 text-xs">
        <div>
          <div className="text-slate-500">Gerçek NBBO Spread</div>
          <div className="font-mono font-semibold text-slate-900 text-sm tabular-nums mt-0.5">
            {dataMode === 'INTRADAY_NBBO' ? `%${nbboSpreadPct.toFixed(3)}` : 'N/A (EOD modunda yok)'}
          </div>
        </div>
        <div>
          <div className="text-slate-500">OHLC RangeProxy (Vekil)</div>
          <div className="font-mono font-semibold text-amber-700 text-sm tabular-nums mt-0.5">
            %{rangeProxyPct.toFixed(3)}
          </div>
        </div>
        <div>
          <div className="text-slate-500">liquidity_confidence_level</div>
          <div className="font-mono font-semibold text-slate-900 text-sm mt-0.5">
            {dataMode === 'EOD_NO_INTRADAY' ? 'UNKNOWN (Zorunlu)' : 'NBBO_VERIFIED'}
          </div>
        </div>
      </div>

      <div className="text-xs bg-amber-50 border border-amber-200 text-amber-900 rounded-md p-3">
        Kural: NBBO Spread (%{nbboSpreadPct.toFixed(3)}) ile RangeProxy (%{rangeProxyPct.toFixed(3)}) arası büyüklük farkı ({(rangeProxyPct / Math.max(nbboSpreadPct, 0.001)).toFixed(1)}×) nedeniyle tek MEDIAN_SPREAD_20D eşiğinde kıyaslanamaz. SPREAD_PROXY_MODE: <span className="font-mono font-semibold">null == LOCKED (ODR-16)</span>.
      </div>
    </div>
  );
}

function TrimLedgerSimulator() {
  const [qCurr, setQCurr] = useState(105);
  const [ratio, setRatio] = useState<0.25 | 0.5 | 0.75 | 1.0>(0.25);
  const [fractionalPreview, setFractionalPreview] = useState(false);
  const [lotStep, setLotStep] = useState(0.1);
  const [priorTrim25Events, setPriorTrim25Events] = useState(1);

  const safeLotStep = lotStep > 0 ? lotStep : 0.1;
  const rawSell = qCurr * ratio;
  const sellQty = fractionalPreview
    ? Number((Math.floor(rawSell / safeLotStep + 1e-9) * safeLotStep).toFixed(4))
    : Math.floor(rawSell);
  const remaining = Number((qCurr - sellQty).toFixed(4));

  let outcome = fractionalPreview ? 'DAL B TRIM (ODR-04 ONAYI GEREKLİ)' : 'DAL A TRIM_EXECUTED';
  let finalSell = sellQty;
  let finalRemaining = remaining;
  if (sellQty <= 0) {
    outcome = 'HOLD (Q_sell == 0 · SAT_TRIM_INFEASIBLE)';
  } else if (remaining < 1 && remaining > 0) {
    outcome = 'EXIT (Clearing Rule: 0 < Q_remaining < 1)';
    finalSell = qCurr;
    finalRemaining = 0;
  } else if (remaining === 0) {
    outcome = 'EXIT (Tam Çıkış)';
  }

  const capExceeded = ratio === 0.25 && priorTrim25Events >= 2;

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            TRIM Lot (79A.4 Dal A / Dal B) & 5 Günlük Tavan Hesaplayıcı
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            Faz-1 Tam Sayı Lot (Dal A) aktif; Kesirli Lot lot_step Dal B (P7-T05b) ise TRIM_FRACTIONAL_LOTS_ENABLED=null nedeniyle LOCKED (ODR-04) durumundadır.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            type="button"
            onClick={() => {
              setFractionalPreview(false);
              setQCurr(75);
              setRatio(0.25);
            }}
            className="px-2.5 py-1 text-[11px] font-mono bg-white border border-slate-300 rounded hover:bg-slate-100"
          >
            P7-T05 (75 · %25)
          </button>
          <button
            type="button"
            onClick={() => {
              setFractionalPreview(true);
              setQCurr(1.4);
              setRatio(0.5);
              setLotStep(0.1);
            }}
            className="px-2.5 py-1 text-[11px] font-mono bg-white border border-slate-300 rounded hover:bg-slate-100"
          >
            P7-T05b-A (1.4 · %50)
          </button>
          <button
            type="button"
            onClick={() => {
              setFractionalPreview(true);
              setQCurr(2.4);
              setRatio(0.75);
              setLotStep(0.1);
            }}
            className="px-2.5 py-1 text-[11px] font-mono bg-white border border-slate-300 rounded hover:bg-slate-100"
          >
            P7-T05b-B (2.4 · %75)
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
        <label className="bg-white border border-slate-200 rounded-md p-2.5 text-xs">
          <span className="block text-slate-500 mb-1">Q_current</span>
          <input
            type="number"
            step="0.1"
            min="0"
            value={qCurr}
            onChange={(e) => setQCurr(Math.max(0, Number(e.target.value) || 0))}
            className="w-full font-mono border border-slate-200 rounded px-2 py-1 text-xs"
          />
        </label>

        <div className="bg-white border border-slate-200 rounded-md p-2.5 text-xs">
          <span className="block text-slate-500 mb-1">TRIM Oranı</span>
          <div className="flex gap-1">
            {([0.25, 0.5, 0.75, 1.0] as const).map((r) => (
              <button
                key={r}
                type="button"
                onClick={() => setRatio(r)}
                className={`flex-1 py-1 font-mono text-xs rounded border ${
                  ratio === r ? 'bg-slate-900 text-white border-slate-900' : 'bg-slate-50 text-slate-700 border-slate-200'
                }`}
              >
                {r * 100}%
              </button>
            ))}
          </div>
        </div>

        <label className="bg-white border border-slate-200 rounded-md p-2.5 text-xs">
          <span className="block text-slate-500 mb-1">lot_step (Test Girdisi)</span>
          <input
            type="number"
            step="0.05"
            min="0.01"
            disabled={!fractionalPreview}
            value={fractionalPreview ? lotStep : 1}
            onChange={(e) => setLotStep(Math.max(0.01, Number(e.target.value) || 0.1))}
            className="w-full font-mono border border-slate-200 rounded px-2 py-1 text-xs disabled:bg-slate-100 disabled:text-slate-500"
          />
        </label>

        <label className="bg-white border border-slate-200 rounded-md p-2.5 text-xs">
          <span className="block text-slate-500 mb-1">5g Benzersiz TRIM_25</span>
          <input
            type="number"
            min="0"
            max="5"
            value={priorTrim25Events}
            onChange={(e) => setPriorTrim25Events(Math.max(0, Number(e.target.value) || 0))}
            className="w-full font-mono border border-slate-200 rounded px-2 py-1 text-xs"
          />
        </label>
      </div>

      <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
        <input
          type="checkbox"
          checked={fractionalPreview}
          onChange={(e) => setFractionalPreview(e.target.checked)}
          className="rounded border-slate-300 text-blue-700"
        />
        <span>Dal B Kesirli Lot Önizleme (P7-T05b — TRIM_FRACTIONAL_LOTS_ENABLED: null == LOCKED / ODR-04)</span>
      </label>

      <div className="grid grid-cols-1 sm:grid-cols-4 gap-3 bg-white border border-slate-200 rounded-md p-3 text-xs font-mono">
        <div>
          <div className="text-slate-500 font-sans">Ön Kesim (sell / rem)</div>
          <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
            {sellQty} / {remaining}
          </div>
        </div>
        <div>
          <div className="text-slate-500 font-sans">Nihai Emir (Q_sell / Q_rem)</div>
          <div className="text-sm font-semibold text-slate-900 tabular-nums mt-0.5">
            {finalSell} / {finalRemaining}
          </div>
        </div>
        <div>
          <div className="text-slate-500 font-sans">Karar / Clearing</div>
          <div className={`text-xs font-semibold mt-0.5 ${capExceeded ? 'text-red-700' : 'text-slate-900'}`}>
            {capExceeded ? '5G_CAP_BLOCKED (>=2 TRIM_25)' : outcome}
          </div>
        </div>
        <div>
          <div className="text-slate-500 font-sans">Üretim Kilidi</div>
          <div className={`text-xs font-semibold mt-0.5 ${fractionalPreview ? 'text-amber-700' : 'text-emerald-700'}`}>
            {fractionalPreview ? 'LOCKED (ODR-04 Bekler)' : 'AKTİF (Dal A Tam Lot)'}
          </div>
        </div>
      </div>
    </div>
  );
}

function SchemaIntegrityExplorer() {
  const [selectedEntity, setSelectedEntity] = useState<'PositionState' | 'SatDecision' | 'SatAuditEvent'>('PositionState');
  const [odr06Option, setOdr06Option] = useState<'A_31' | 'B_33'>('A_31');

  const schema = CANONICAL_SCHEMAS.find((s) => s.entityName === selectedEntity) ?? CANONICAL_SCHEMAS[0];

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            Kanonik Şema Sözleşmesi Denetçisi (80A.1 / EK-J.5 / EK-O.1.4)
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            EK-G prototipindeki eksik alanlar ile hedef tek kanonik şema farklarını inceleyin.
          </p>
        </div>

        <div className="flex items-center gap-1 p-1 bg-slate-200/70 rounded-md">
          {CANONICAL_SCHEMAS.map((s) => (
            <button
              key={s.entityName}
              type="button"
              onClick={() => setSelectedEntity(s.entityName as 'PositionState' | 'SatDecision' | 'SatAuditEvent')}
              className={`px-2.5 py-1 text-xs font-mono rounded whitespace-nowrap shrink-0 ${
                selectedEntity === s.entityName ? 'bg-white text-slate-900 font-semibold' : 'text-slate-600'
              }`}
            >
              {s.entityName}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 bg-white border border-slate-200 rounded-md p-3 text-xs">
        <div>
          <div className="text-slate-500">EK-G Prototip Alanı</div>
          <div className="font-mono font-semibold text-red-700 text-sm tabular-nums mt-0.5">
            {schema.prototypeCount} alan (Eksik)
          </div>
        </div>
        <div>
          <div className="text-slate-500">Hedef Kanonik Sözleşme</div>
          <div className="font-mono font-semibold text-slate-900 text-xs mt-0.5">{schema.targetCountLabel}</div>
        </div>
        <div>
          <div className="text-slate-500">Yönetişim Kilidi</div>
          <div className="font-mono font-semibold text-indigo-700 text-xs mt-0.5">{schema.odrLock}</div>
        </div>
      </div>

      {selectedEntity === 'SatDecision' && (
        <div className="flex flex-wrap items-center justify-between gap-2 bg-white border border-indigo-200 rounded-md p-3 text-xs">
          <span className="text-slate-700 font-medium">ODR-06 Alan Konumu Önizlemesi (Çifte Tanım Yasak):</span>
          <div className="flex gap-1">
            <button
              type="button"
              onClick={() => setOdr06Option('A_31')}
              className={`px-2.5 py-1 font-mono rounded border ${
                odr06Option === 'A_31' ? 'bg-indigo-700 text-white border-indigo-700' : 'bg-slate-50 text-slate-700 border-slate-200'
              }`}
            >
              Seçenek A: Nested (31 Kök)
            </button>
            <button
              type="button"
              onClick={() => setOdr06Option('B_33')}
              className={`px-2.5 py-1 font-mono rounded border ${
                odr06Option === 'B_33' ? 'bg-indigo-700 text-white border-indigo-700' : 'bg-slate-50 text-slate-700 border-slate-200'
              }`}
            >
              Seçenek B: Root (33 Kök)
            </button>
          </div>
        </div>
      )}

      <div className="max-h-56 overflow-y-auto border border-slate-200 rounded-md bg-white divide-y divide-slate-100">
        {schema.fields.map((f) => (
          <div key={f.name} className="px-3 py-2 flex flex-wrap items-center justify-between gap-2 text-xs">
            <div>
              <span className="font-mono font-medium text-slate-900">{f.name}</span>
              <span className="text-slate-400 mx-1.5">·</span>
              <span className="font-mono text-[11px] text-slate-600">{f.type}</span>
            </div>
            <div className="text-[11px] text-slate-500">
              {f.origin} · <span className="font-mono text-slate-700">{f.nullPolicy}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

function PaperGateNullLockSimulator() {
  const [satPcr, setSatPcr] = useState(0.75);
  const [wf, setWf] = useState(1.0);
  const [di, setDi] = useState(1.0);
  const [ra, setRa] = useState(1.0);
  const [mode, setMode] = useState<'PAPER' | 'SHADOW'>('PAPER');
  const [lcb95ThresholdNull, setLcb95ThresholdNull] = useState(true);
  const [efThresholdNull, setEfThresholdNull] = useState(true);
  const [voidThresholdNull, setVoidThresholdNull] = useState(true);

  const qSignal = 0.375 * satPcr + 0.3125 * wf + 0.1875 * di + 0.125 * ra;
  const legacyBrokenScore = 1 - 72 / 200; // ERS=72 => 0.64 < 0.70

  const pendingNulls: string[] = [];
  if (lcb95ThresholdNull) pendingNulls.push('PAPER_QUALITY_LCB95_MIN=null');
  if (efThresholdNull) pendingNulls.push('EXECUTION_FIDELITY_MIN=null');
  if (voidThresholdNull) pendingNulls.push('PAPER_MIN_CLOSED_FOR_VOID_CHECK=null');

  const isLocked = pendingNulls.length > 0;
  const qualityPass = !isLocked && qSignal >= 0.7 && mode === 'SHADOW';

  return (
    <div className="border border-slate-200 bg-slate-50/70 rounded-lg p-5 space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h4 className="text-sm font-semibold text-slate-900">
            PaperTradingGate Null-Fail-Closed Denetçisi (85.1 / EK-J.2 / ODR-02)
          </h4>
          <p className="text-xs text-slate-600 mt-0.5">
            Onaylanmamış eşikler null iken sistemin fallback değer kullanmadan LOCKED döndürdüğünü doğrular.
          </p>
        </div>
        <div className="flex items-center gap-1 p-1 bg-slate-200/70 rounded-md">
          {(['PAPER', 'SHADOW'] as const).map((m) => (
            <button
              key={m}
              type="button"
              onClick={() => setMode(m)}
              className={`px-2.5 py-1 text-xs font-mono rounded ${
                mode === m ? 'bg-white text-slate-900 font-semibold' : 'text-slate-600'
              }`}
            >
              {m}
            </button>
          ))}
        </div>
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5 text-xs">
        {[
          { label: 'SAT_PCR_i (0.375)', val: satPcr, set: setSatPcr },
          { label: 'WF_i (0.3125)', val: wf, set: setWf },
          { label: 'DI_i (0.1875)', val: di, set: setDi },
          { label: 'RA_i (0.125)', val: ra, set: setRa },
        ].map((c) => (
          <label key={c.label} className="bg-white border border-slate-200 rounded-md p-2">
            <span className="block text-[11px] text-slate-500 mb-1">{c.label}</span>
            <input
              type="number"
              step="0.05"
              min="0"
              max="1"
              value={c.val}
              onChange={(e) => c.set(Math.min(1, Math.max(0, Number(e.target.value) || 0)))}
              className="w-full font-mono border border-slate-200 rounded px-2 py-1 text-xs"
            />
          </label>
        ))}
      </div>

      <div className="flex flex-wrap gap-3 text-xs">
        <label className="flex items-center gap-2 bg-white border border-slate-200 rounded-md px-3 py-1.5 cursor-pointer">
          <input
            type="checkbox"
            checked={lcb95ThresholdNull}
            onChange={(e) => setLcb95ThresholdNull(e.target.checked)}
          />
          <span className="font-mono text-[11px]">PAPER_QUALITY_LCB95_MIN = null</span>
        </label>
        <label className="flex items-center gap-2 bg-white border border-slate-200 rounded-md px-3 py-1.5 cursor-pointer">
          <input
            type="checkbox"
            checked={efThresholdNull}
            onChange={(e) => setEfThresholdNull(e.target.checked)}
          />
          <span className="font-mono text-[11px]">EXECUTION_FIDELITY_MIN = null</span>
        </label>
        <label className="flex items-center gap-2 bg-white border border-slate-200 rounded-md px-3 py-1.5 cursor-pointer">
          <input
            type="checkbox"
            checked={voidThresholdNull}
            onChange={(e) => setVoidThresholdNull(e.target.checked)}
          />
          <span className="font-mono text-[11px]">PAPER_MIN_CLOSED_FOR_VOID_CHECK = null</span>
        </label>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-white border border-slate-200 rounded-md p-3 text-xs">
        <div>
          <div className="text-slate-500">Eski Hatalı Formül (1 - 72/200)</div>
          <div className="font-mono font-semibold text-red-700 tabular-nums mt-0.5">
            {legacyBrokenScore.toFixed(3)} (Reddedildi: Geçerli TRIM cezalandırır)
          </div>
        </div>
        <div>
          <div className="text-slate-500">Yeni Kanonik Q_signal</div>
          <div className="font-mono font-semibold text-slate-900 tabular-nums mt-0.5">
            {qSignal.toFixed(5)} (Eşik ≥ 0.70000)
          </div>
        </div>
        <div>
          <div className="text-slate-500">Kapı Sonucu (GateResult)</div>
          <div
            className={`font-mono font-semibold mt-0.5 ${
              isLocked || !qualityPass ? 'text-red-700' : 'text-emerald-700'
            }`}
          >
            {isLocked
              ? `LOCKED (passed=False, OWNER_APPROVAL_PENDING)`
              : mode === 'PAPER'
              ? 'BLOCKED (EXECUTION_FIDELITY_UNVERIFIED)'
              : qualityPass
              ? 'ELIGIBLE (Tüm eşikler onaylı ve sağlandı)'
              : 'FAILED (Q_signal < 0.70)'}
          </div>
        </div>
      </div>
    </div>
  );
}
