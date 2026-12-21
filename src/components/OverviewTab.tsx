import { useEffect, useState } from 'react';
import { arfezApi, HealthResponse, PaperGateResponse, PortfolioSummaryResponse } from '../api/arfezApi';
import { PORTFOLIO_ANOMALIES, PORTFOLIO_SNAPSHOT, SESSION_MANIFEST, WATCHLIST_40 } from '../data/arfezSession';

interface OverviewTabProps {
  onOpenWatchlist: () => void;
  onOpenDispatch: () => void;
}

export function OverviewTab({ onOpenWatchlist, onOpenDispatch }: OverviewTabProps) {
  const [livePortfolio, setLivePortfolio] = useState<PortfolioSummaryResponse | null>(null);
  const [livePaperGate, setLivePaperGate] = useState<PaperGateResponse | null>(null);
  const [liveHealth, setLiveHealth] = useState<HealthResponse | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([arfezApi.getPortfolio(), arfezApi.getPaperGate(), arfezApi.getHealth()])
      .then(([port, gate, health]) => {
        if (!active) return;
        setLivePortfolio(port);
        setLivePaperGate(gate);
        setLiveHealth(health);
        setApiError(null);
      })
      .catch((err) => {
        if (!active) return;
        setApiError(err instanceof Error ? err.message : 'Backend API erişilemiyor');
      });
    return () => {
      active = false;
    };
  }, []);

  const p = PORTFOLIO_SNAPSHOT;
  const cashPct = (p.cashUsd / p.totalValueUsd) * 100;
  const googlPct = (p.googl.totalValueUsd / p.totalValueUsd) * 100;
  const aselsUsdPct = (p.asels.residualUsdInTotal / p.totalValueUsd) * 100;
  const failedPriceCount = WATCHLIST_40.filter((s) => !s.priceGatePass).length;
  const overSevenPctCount = WATCHLIST_40.filter((s) => s.priceUsd > p.caps.maxPositionUsdNonCore).length;

  return (
    <div className="space-y-8">
      {/* Live Backend Ledger Connection Summary */}
      <section className="bg-white border border-slate-200 rounded-lg px-5 py-4">
        {livePortfolio && liveHealth && livePaperGate ? (
          <div className="flex flex-wrap items-center justify-between gap-4 text-xs">
            <div className="space-y-0.5">
              <p className="font-semibold text-emerald-700">
                Canlı Backend Bağlı · {liveHealth.stage}
              </p>
              <p className="text-slate-600 font-mono">
                Defter: {livePortfolio.position_count} pozisyon · ${livePortfolio.cash_ledger_balance_usd.toFixed(2)} nakit ·{' '}
                {livePortfolio.table_counts.order_intents ?? 0} niyet · {livePortfolio.table_counts.fill_ledger ?? 0} dolum ·{' '}
                Audit Zinciri: {livePortfolio.audit_chain.valid ? 'GEÇERLİ' : 'HATALI'}
              </p>
            </div>
            <div className="text-right font-mono text-slate-600">
              <p>
                Paper Gate: {livePaperGate.signal_count}/{livePaperGate.target_signals} sinyal
              </p>
              <p className="text-amber-700">
                can_unlock_live: {String(livePaperGate.can_unlock_live)}
              </p>
            </div>
          </div>
        ) : (
          <p className="text-xs text-slate-600">
            Canlı backend API bağlantısı yok ({apiError ?? 'yükleniyor'}). Aşağıdaki değerler yerel oturum referans verisidir; canlı fiyat veya emir üretilmez.
          </p>
        )}
      </section>
      {/* Authority & Gate Decision Notice */}
      <section className="bg-white border border-slate-200 rounded-lg p-6">
        <div className="flex flex-col lg:flex-row lg:items-start lg:justify-between gap-6">
          <div className="space-y-2 max-w-3xl">
            <p className="text-xs font-medium text-slate-500">
              {SESSION_MANIFEST.workflow_mode} · {SESSION_MANIFEST.phase} · {SESSION_MANIFEST.report_timestamp_trt}
            </p>
            <h1 className="text-2xl font-semibold tracking-tight text-slate-900 text-balance">
              Bu oturumda doğrudan alım emri üretilmez — önce A1–A5 uzman zinciri ve veri kapıları tamamlanmalıdır.
            </h1>
            <p className="text-sm text-slate-600 leading-relaxed">
              ARFEZ AI v7.1 şartnamesi (<span className="font-mono text-slate-800">Bölüm 88.1</span>) uyarınca{' '}
              <span className="font-mono text-slate-900">LIVE_EXECUTION_ALLOWED = false</span> ve{' '}
              <span className="font-mono text-slate-900">AUTO_EXECUTE_DEFAULT = false</span> kilitlidir. A0 tek başına{' '}
              <span className="font-mono text-slate-800">AL / SAT / HOLD</span> kararı vermez. Sağlanan 40 sembollü listede canlı 252G OHLCV, 20G ADV ($20M kapısı), NBBO spread ve bilanço takvimi bulunmadığından{' '}
              <span className="font-mono text-slate-900">WAIT(&quot;DATA_QUALITY&quot;)</span> geçerlidir.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-3 shrink-0">
            <button
              type="button"
              onClick={onOpenDispatch}
              className="px-4 py-2 text-sm font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              A1 Görev Zarfını Aç
            </button>
            <button
              type="button"
              onClick={onOpenWatchlist}
              className="px-4 py-2 text-sm font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
            >
              40 Hisse Kapı Denetimi
            </button>
          </div>
        </div>
      </section>

      {/* Portfolio KPI Strip */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Toplam Portföy Değeri</p>
          <p className="mt-2 text-2xl font-semibold font-mono tabular-nums text-slate-900">
            ${p.totalValueUsd.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
          <p className="mt-1 text-xs font-mono tabular-nums text-emerald-700">
            +${p.weeklyPnlUsd.toFixed(2)} (+%{p.weeklyPnlPct.toFixed(2)} haftalık)
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Kullanılabilir Nakit (USD)</p>
          <p className="mt-2 text-2xl font-semibold font-mono tabular-nums text-slate-900">
            ${p.cashUsd.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
          <p className="mt-1 text-xs font-mono tabular-nums text-slate-600">
            %{cashPct.toFixed(2)} ağırlık · TL nakit: ₺{p.cashTry.toFixed(2)}
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Amerikan Hisseleri (GOOGL)</p>
          <p className="mt-2 text-2xl font-semibold font-mono tabular-nums text-slate-900">
            ${p.googl.totalValueUsd.toFixed(2)}
          </p>
          <p className="mt-1 text-xs font-mono tabular-nums text-amber-700">
            %{googlPct.toFixed(2)} ağırlık · %10 Core tavanını aşıyor
          </p>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">BIST / Evren Dışı (ASELS)</p>
          <p className="mt-2 text-2xl font-semibold font-mono tabular-nums text-slate-900">
            ₺{p.asels.totalValueTry.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
          </p>
          <p className="mt-1 text-xs font-mono tabular-nums text-rose-700">
            ~${p.asels.residualUsdInTotal.toFixed(2)} (~%{aselsUsdPct.toFixed(2)}) · BIST/TRY hariç
          </p>
        </div>
      </section>

      {/* Holdings & ARFEZ Risk Sizing Caps */}
      <section className="grid grid-cols-1 xl:grid-cols-3 gap-6 items-stretch">
        <div className="xl:col-span-2 bg-white border border-slate-200 rounded-lg overflow-hidden">
          <div className="px-5 py-4 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="text-base font-semibold text-slate-900">Mevcut Pozisyonlar ve Aritmetik Denetim</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Kaynak: Kullanıcı portföy bildirimi ({p.dataDateLabel}) · Kesim: {SESSION_MANIFEST.decision_time_utc}
              </p>
            </div>
            <span className="text-xs font-mono text-amber-700">PORTFOLIO_INPUT: PROVIDED_WITH_ANOMALIES</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-sm">
              <thead>
                <tr className="border-b border-slate-200 bg-slate-50 text-xs text-slate-600">
                  <th className="py-2.5 px-4 font-medium">Varlık</th>
                  <th className="py-2.5 px-4 font-medium">Piyasa / Döviz</th>
                  <th className="py-2.5 px-4 font-medium text-right">Adet</th>
                  <th className="py-2.5 px-4 font-medium text-right">Güncel Fiyat</th>
                  <th className="py-2.5 px-4 font-medium text-right">Toplam Tutar</th>
                  <th className="py-2.5 px-4 font-medium text-right">Ağırlık</th>
                  <th className="py-2.5 px-4 font-medium">Denetim Notu</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 text-xs">
                <tr className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-mono font-semibold text-slate-900">USD Nakit</td>
                  <td className="py-3 px-4 text-slate-600">Nakit · USD</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-500">—</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-500">$1.00</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">${p.cashUsd.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-700">%{cashPct.toFixed(2)}</td>
                  <td className="py-3 px-4 text-emerald-700 font-medium">Kullanılabilir nakit</td>
                </tr>
                <tr className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-mono font-semibold text-slate-900">GOOGL</td>
                  <td className="py-3 px-4 text-slate-600">US · USD</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-amber-700">~{p.googl.impliedShares.toFixed(4)}*</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">${p.googl.unitPriceUsd.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">${p.googl.totalValueUsd.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-amber-700 font-medium">%{googlPct.toFixed(2)}</td>
                  <td className="py-3 px-4 text-amber-700">&gt;%10 tavan · maliyet yok · “{p.googl.strayLabel}” belirsiz</td>
                </tr>
                <tr className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-mono font-semibold text-slate-900">ASELS</td>
                  <td className="py-3 px-4 text-rose-700">BIST · TRY</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">{p.asels.shares}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">₺{p.asels.unitPriceTry.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">₺{p.asels.totalValueTry.toLocaleString('tr-TR', { minimumFractionDigits: 2 })}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-700">~%{aselsUsdPct.toFixed(2)}</td>
                  <td className="py-3 px-4 text-rose-700">UNIVERSE_EXCLUDED · K/Z farkı ₺{p.asels.pnlDiffTry.toFixed(2)}</td>
                </tr>
                <tr className="hover:bg-slate-50">
                  <td className="py-3 px-4 font-mono font-semibold text-slate-900">TRY Nakit</td>
                  <td className="py-3 px-4 text-rose-700">Nakit · TRY</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-500">—</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-500">₺1.00</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-900">₺{p.cashTry.toFixed(2)}</td>
                  <td className="py-3 px-4 text-right font-mono tabular-nums text-slate-500">~%0.00</td>
                  <td className="py-3 px-4 text-slate-500">Evren dışı para birimi</td>
                </tr>
              </tbody>
            </table>
          </div>
          <div className="px-5 py-3 border-t border-slate-200 bg-slate-50 text-xs text-slate-600 flex flex-wrap gap-x-6 gap-y-1">
            <span>ASELS alış ({p.asels.purchaseDate}): ₺{p.asels.totalCostTry.toLocaleString('tr-TR', { minimumFractionDigits: 2 })} (ort. ₺{p.asels.avgCostTry.toFixed(2)})</span>
            <span>Raporlanan K/Z: -₺897,23 (-%6,12) vs Hesaplanan: ₺{p.asels.computedPnlTry.toFixed(2)} ({p.asels.computedPnlPct.toFixed(2)}%)</span>
            <span>Dolaylı USD/TRY (INFERRED): ~{p.asels.impliedUsdTryRate.toFixed(3)}</span>
          </div>
        </div>

        {/* thresholds.yaml Sizing Guardrails */}
        <div className="bg-white border border-slate-200 rounded-lg p-5 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">ARFEZ Risk & Boyutlandırma Limitleri</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              <span className="font-mono">config/thresholds.yaml</span> · $2.156,05 referansı (A4 için bilgi amaçlı)
            </p>
            <dl className="mt-4 divide-y divide-slate-200 text-xs">
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">Non-Core Tekil Tavan (%7)</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">${p.caps.maxPositionUsdNonCore.toFixed(2)}</dd>
              </div>
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">Core Tekil Tavan (%10)</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">${p.caps.maxPositionUsdCore.toFixed(2)}</dd>
              </div>
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">İşlem Başı Maks. Risk (%1)</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">${p.caps.singleTradeRiskUsd.toFixed(2)}</dd>
              </div>
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">Cold Start İşlem Riski (%0,5)</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">${p.caps.coldStartRiskUsd.toFixed(2)}</dd>
              </div>
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">Sektör Tavanı (%25)</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">${p.caps.maxSectorUsd.toFixed(2)}</dd>
              </div>
              <div className="py-2.5 flex items-center justify-between gap-4">
                <dt className="text-slate-600">Asgari Fiyat / 20G ADV Kapısı</dt>
                <dd className="font-mono tabular-nums font-semibold text-slate-900">$5.00 / $20M</dd>
              </div>
            </dl>
          </div>
          <p className="mt-4 pt-3 border-t border-slate-200 text-xs text-slate-600 leading-relaxed">
            40 sembolden <span className="font-mono font-semibold text-rose-700">{failedPriceCount} tanesi</span> ($5 altı) fiyat kapısından geçemez;{' '}
            <span className="font-mono font-semibold text-amber-700">{overSevenPctCount} tanesinin</span> ise 1 tam lot fiyatı %7 Non-Core tavanını ($150,92) aşar (ODR-04 kesirli lot <span className="font-mono">null == LOCKED</span>).
          </p>
        </div>
      </section>

      {/* Anomalies & Conflicts */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">Tespit Edilen Çelişkiler, Kapı İhlalleri ve Veri Eksiklikleri</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            A0 bu bulguları düzeltmeden veya varsayım üretmeden doğrudan uzman zarflarına ve PROJECT_OWNER özetine aktarır.
          </p>
        </div>
        <div className="divide-y divide-slate-200">
          {PORTFOLIO_ANOMALIES.map((item) => (
            <div key={item.id} className="px-5 py-4 flex flex-col md:flex-row md:items-start gap-3">
              <div className="md:w-52 shrink-0">
                <p className="font-mono text-xs font-semibold text-slate-900">
                  {item.id} · {item.code}
                </p>
                <p
                  className={`text-xs font-medium mt-0.5 ${
                    item.severity === 'HIGH' ? 'text-rose-700' : 'text-amber-700'
                  }`}
                >
                  Önem: {item.severity === 'HIGH' ? 'Yüksek' : 'Orta'}
                </p>
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="text-sm font-semibold text-slate-900">{item.title}</h3>
                <p className="text-xs text-slate-600 mt-1 leading-relaxed">{item.detail}</p>
                <p className="text-xs font-mono text-slate-500 mt-1">{item.specRef}</p>
              </div>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}
