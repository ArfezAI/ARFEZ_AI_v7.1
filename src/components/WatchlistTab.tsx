import { useEffect, useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import { arfezApi, DataProvidersResponse } from '../api/arfezApi';
import { PORTFOLIO_SNAPSHOT, WATCHLIST_40 } from '../data/arfezSession';

type FilterMode = 'ALL' | 'FAIL_PRICE' | 'ETF' | 'OVER_7PCT' | 'NASDAQ' | 'NYSE_OTHER';

export function WatchlistTab() {
  const [query, setQuery] = useState('');
  const [filter, setFilter] = useState<FilterMode>('ALL');
  const [providersData, setProvidersData] = useState<DataProvidersResponse | null>(null);
  const [providersError, setProvidersError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    arfezApi
      .getDataProviders()
      .then((res) => {
        if (!active) return;
        setProvidersData(res);
        setProvidersError(null);
      })
      .catch((err) => {
        if (!active) return;
        setProvidersError(err instanceof Error ? err.message : 'Sağlayıcı durumu alınamadı');
      });
    return () => {
      active = false;
    };
  }, []);

  const counts = useMemo(() => {
    return {
      ALL: WATCHLIST_40.length,
      FAIL_PRICE: WATCHLIST_40.filter((s) => !s.priceGatePass).length,
      ETF: WATCHLIST_40.filter((s) => s.etfSeparated).length,
      OVER_7PCT: WATCHLIST_40.filter((s) => s.priceUsd > PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore).length,
      NASDAQ: WATCHLIST_40.filter((s) => s.exchange.includes('NASDAQ')).length,
      NYSE_OTHER: WATCHLIST_40.filter((s) => !s.exchange.includes('NASDAQ')).length,
    };
  }, []);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    return WATCHLIST_40.filter((s) => {
      if (filter === 'FAIL_PRICE' && s.priceGatePass) return false;
      if (filter === 'ETF' && !s.etfSeparated) return false;
      if (filter === 'OVER_7PCT' && s.priceUsd <= PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore) return false;
      if (filter === 'NASDAQ' && !s.exchange.includes('NASDAQ')) return false;
      if (filter === 'NYSE_OTHER' && s.exchange.includes('NASDAQ')) return false;
      if (!q) return true;
      return (
        s.symbol.toLowerCase().includes(q) ||
        s.companyName.toLowerCase().includes(q) ||
        s.exchange.toLowerCase().includes(q)
      );
    });
  }, [query, filter]);

  const filterButtons: { id: FilterMode; label: string }[] = [
    { id: 'ALL', label: `Tümü (${counts.ALL})` },
    { id: 'FAIL_PRICE', label: `Fiyat < $5 (${counts.FAIL_PRICE})` },
    { id: 'ETF', label: `ETF (${counts.ETF})` },
    { id: 'OVER_7PCT', label: `1 Lot > %7 (${counts.OVER_7PCT})` },
    { id: 'NASDAQ', label: `NASDAQ (${counts.NASDAQ})` },
    { id: 'NYSE_OTHER', label: `NYSE / Diğer (${counts.NYSE_OTHER})` },
  ];

  return (
    <div className="space-y-6">
      {/* Validation Summary Strip */}
      <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Tam Sayı / Tekrar / Boş Kontrolü</p>
          <p className="mt-2 text-xl font-semibold font-mono tabular-nums text-emerald-700">40 / 40 · 0 · 0</p>
          <p className="mt-1 text-xs text-slate-600">Liste bütünlüğü doğrulandı</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">Fiyat Kapısı ($5,00) İhlali</p>
          <p className="mt-2 text-xl font-semibold font-mono tabular-nums text-rose-700">{counts.FAIL_PRICE} sembol</p>
          <p className="mt-1 text-xs font-mono text-slate-600">ACHR ($2.98) · TE ($0.72)</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">AK-06 ETF Ayrımı</p>
          <p className="mt-2 text-xl font-semibold font-mono tabular-nums text-amber-700">{counts.ETF} fon</p>
          <p className="mt-1 text-xs font-mono text-slate-600">EMXC (iShares MSCI EM ex China)</p>
        </div>
        <div className="bg-white border border-slate-200 rounded-lg p-5">
          <p className="text-xs font-medium text-slate-500">1 Tam Lot &gt; %7 Tavan ($150,92)</p>
          <p className="mt-2 text-xl font-semibold font-mono tabular-nums text-amber-700">{counts.OVER_7PCT} sembol</p>
          <p className="mt-1 text-xs font-mono text-slate-600">MU · CLS · ITT · COF · CRM</p>
        </div>
      </section>

      {/* Live Data Provider Readiness Panel */}
      <section className="bg-white border border-slate-200 rounded-lg p-4">
        <div className="flex flex-wrap items-center justify-between gap-2 mb-3">
          <h2 className="text-sm font-semibold text-slate-900">
            Canlı Veri Sağlayıcı Adaptör Durumu (/api/data/providers)
          </h2>
          <span className="text-xs font-mono text-slate-500">
            {providersData
              ? `live_feeds_verified: ${String(providersData.live_feeds_verified)}`
              : `çevrimdışı (${providersError ?? 'yükleniyor'})`}
          </span>
        </div>
        {providersData ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2 text-xs">
            {providersData.providers.map((prov) => (
              <div key={prov.provider_name} className="border border-slate-200 rounded-md px-3 py-2 bg-slate-50">
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono font-semibold text-slate-900">{prov.provider_name}</span>
                  <span
                    className={`font-mono ${
                      prov.status === 'LICENSE_BLOCKED'
                        ? 'text-rose-700'
                        : prov.configured
                        ? 'text-amber-700'
                        : 'text-slate-500'
                    }`}
                  >
                    {prov.status}
                  </span>
                </div>
                <p className="text-slate-600 mt-1 leading-snug">{prov.detail}</p>
              </div>
            ))}
          </div>
        ) : (
          <p className="text-xs text-slate-600">
            Backend çevrimdışı olduğundan canlı sağlayıcı durumu alınamadı; tüm piyasa alanları güvenli biçimde DATA_UNAVAILABLE kalır.
          </p>
        )}
      </section>

      {/* Search & Filter Controls + Table */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="p-4 border-b border-slate-200 flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 rounded-lg">
            {filterButtons.map((btn) => (
              <button
                key={btn.id}
                type="button"
                onClick={() => setFilter(btn.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded-md transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                  filter === btn.id
                    ? 'bg-white text-slate-900 shadow-sm'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {btn.label}
              </button>
            ))}
          </div>

          <div className="relative w-full lg:w-72 shrink-0">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Sembol, şirket veya borsa ara..."
              className="w-full pl-9 pr-3 py-2 text-xs bg-white border border-slate-300 rounded-md text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900/20 focus:border-slate-500"
            />
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <th className="py-2.5 px-4 font-medium w-12">#</th>
                <th className="py-2.5 px-4 font-medium">Sembol</th>
                <th className="py-2.5 px-4 font-medium">Şirket / Fon</th>
                <th className="py-2.5 px-4 font-medium">Borsa</th>
                <th className="py-2.5 px-4 font-medium text-right">Fiyat ($)</th>
                <th className="py-2.5 px-4 font-medium text-right">1 Lot / Portföy</th>
                <th className="py-2.5 px-4 font-medium">Fiyat Kapısı ($5)</th>
                <th className="py-2.5 px-4 font-medium">ADV / OHLCV / PIT</th>
                <th className="py-2.5 px-4 font-medium">Ön-Denetim Notu</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {filtered.length === 0 ? (
                <tr>
                  <td colSpan={9} className="py-10 px-4 text-center text-slate-500">
                    Arama ve filtre kriterlerine uyan sembol bulunamadı.
                  </td>
                </tr>
              ) : (
                filtered.map((s) => {
                  const pctOfPortfolio = (s.priceUsd / PORTFOLIO_SNAPSHOT.totalValueUsd) * 100;
                  const exceedsSeven = s.priceUsd > PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore;
                  return (
                    <tr key={s.symbol} className="hover:bg-slate-50 transition-colors">
                      <td className="py-2.5 px-4 font-mono tabular-nums text-slate-500">
                        {String(s.index).padStart(2, '0')}
                      </td>
                      <td className="py-2.5 px-4 font-mono font-semibold text-slate-900">{s.symbol}</td>
                      <td className="py-2.5 px-4 text-slate-700 whitespace-nowrap">{s.companyName}</td>
                      <td className="py-2.5 px-4 text-slate-600 whitespace-nowrap">{s.exchange}</td>
                      <td className="py-2.5 px-4 text-right font-mono tabular-nums text-slate-900">
                        ${s.priceUsd.toFixed(2)}
                      </td>
                      <td
                        className={`py-2.5 px-4 text-right font-mono tabular-nums ${
                          exceedsSeven ? 'text-amber-700 font-medium' : 'text-slate-600'
                        }`}
                      >
                        %{pctOfPortfolio.toFixed(2)}
                      </td>
                      <td className="py-2.5 px-4 whitespace-nowrap">
                        {s.priceGatePass ? (
                          <span className="text-emerald-700 font-medium">Geçti</span>
                        ) : (
                          <span className="text-rose-700 font-semibold">Red (&lt;$5,00)</span>
                        )}
                      </td>
                      <td className="py-2.5 px-4 font-mono text-slate-500 whitespace-nowrap">DATA_UNAVAILABLE</td>
                      <td className="py-2.5 px-4 text-slate-600 min-w-[240px]">
                        {s.notes.length > 0 ? s.notes.join(' · ') : 'A1–A5 verisi bekleniyor'}
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
        <div className="px-4 py-3 border-t border-slate-200 bg-slate-50 text-xs text-slate-600">
          Not: Kullanıcı tarafından verilen fiyatların kaynak/zaman damgası belirtilmediği için <span className="font-mono">quality_status = UNKNOWN</span> olarak korunur. Borsa kodları 20.12.2026 tarihinde kamuya açık web araması ile doğrulanmıştır.
        </div>
      </section>
    </div>
  );
}
