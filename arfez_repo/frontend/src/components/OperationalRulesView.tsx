import { useState } from 'react';
import { AGENT_OWNERSHIP_MATRIX, OPERATIONAL_RULES } from '../data/arfezSpecData';

export function OperationalRulesView() {
  const [cutoffDate, setCutoffDate] = useState('2026-12-02');
  const [sourceUrl, setSourceUrl] = useState('https://data.sec.gov/api/xbrl/companyfacts/CIK0001652044.json');
  const [availableAt, setAvailableAt] = useState('2026-12-02T14:00:00Z');
  const [decisionTime, setDecisionTime] = useState('2026-12-02T21:00:00Z');
  const [qualityStatus, setQualityStatus] = useState<'VALID' | 'STALE' | 'CONFLICTING' | 'MISSING'>('VALID');
  const [sameProviderOnly, setSameProviderOnly] = useState(true);

  const missingFields: string[] = [];
  if (!cutoffDate.trim()) missingFields.push('asof_date / cutoff');
  if (!sourceUrl.trim()) missingFields.push('source_url');
  if (!availableAt.trim()) missingFields.push('available_at');

  const pitBlocked =
    Boolean(availableAt && decisionTime) &&
    new Date(availableAt).getTime() > new Date(decisionTime).getTime();

  const packetValid =
    missingFields.length === 0 && !pitBlocked && qualityStatus === 'VALID';

  return (
    <div className="space-y-6">
      {/* 6 Operational Rules Grid */}
      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-5">
        <div className="pb-4 border-b border-slate-200">
          <h1 className="text-xl font-semibold text-slate-900 tracking-tight">
            Ana Şartnameye Eklenecek Operasyonel Kurallar (Bölüm 88–90)
          </h1>
          <p className="text-sm text-slate-600 mt-1 max-w-3xl">
            Çoklu ajan koordinasyonu, tek veri sözleşmesi, bağımsız sağlayıcı doğrulaması, kanıt standardı, GitHub raporlama disiplini ve veri eksikliğinde fail-closed davranış kuralları.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {OPERATIONAL_RULES.map((rule) => (
            <div key={rule.id} className="border border-slate-200 rounded-md p-4 space-y-2.5">
              <div className="flex items-center justify-between gap-2 text-xs">
                <span className="font-mono font-semibold text-slate-900">
                  0{rule.number}. {rule.title}
                </span>
                <span className="font-mono text-[11px] text-slate-500">
                  {rule.specRef} · {rule.classification}
                </span>
              </div>
              <p className="text-xs text-slate-700 leading-relaxed">{rule.ruleStatement}</p>
              <div className="pt-2 border-t border-slate-100 text-[11px] space-y-1">
                <div className="text-slate-800">
                  <span className="font-semibold">Denetim Şartı: </span>
                  {rule.enforcementCheck}
                </div>
                <div className="text-red-700">
                  <span className="font-semibold">Yasaklanan Hata: </span>
                  {rule.antiPattern}
                </div>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Interactive Central Data Packet & Provider Independence Checker */}
      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
        <div className="pb-3 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">
            Merkezi Veri Paketi & Bağımsız Doğrulama Kontrolü (Kural 1, 3, 6)
          </h2>
          <p className="text-xs text-slate-600 mt-0.5">
            Tüm ajanların aynı kesim tarihi, zaman damgaları ve kaynak üzerinde çalışıp çalışmadığını ve sağlayıcı bağımsızlığı etiketini doğrulayın.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-5 gap-3 text-xs">
          <label className="space-y-1">
            <span className="block text-slate-600 font-medium">Veri Kesim (asof_date)</span>
            <input
              type="text"
              value={cutoffDate}
              onChange={(e) => setCutoffDate(e.target.value)}
              className="w-full font-mono border border-slate-200 rounded px-2.5 py-1.5"
            />
          </label>
          <label className="space-y-1 md:col-span-2">
            <span className="block text-slate-600 font-medium">Kaynak URL (source_url)</span>
            <input
              type="text"
              value={sourceUrl}
              onChange={(e) => setSourceUrl(e.target.value)}
              className="w-full font-mono border border-slate-200 rounded px-2.5 py-1.5"
            />
          </label>
          <label className="space-y-1">
            <span className="block text-slate-600 font-medium">available_at (UTC)</span>
            <input
              type="text"
              value={availableAt}
              onChange={(e) => setAvailableAt(e.target.value)}
              className="w-full font-mono border border-slate-200 rounded px-2.5 py-1.5"
            />
          </label>
          <label className="space-y-1">
            <span className="block text-slate-600 font-medium">quality_status</span>
            <select
              value={qualityStatus}
              onChange={(e) => setQualityStatus(e.target.value as 'VALID' | 'STALE' | 'CONFLICTING' | 'MISSING')}
              className="w-full font-mono border border-slate-200 rounded px-2.5 py-1.5 bg-white"
            >
              <option value="VALID">VALID</option>
              <option value="STALE">STALE (&gt;24s)</option>
              <option value="CONFLICTING">CONFLICTING</option>
              <option value="MISSING">MISSING</option>
            </select>
          </label>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-4 pt-1">
          <label className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={sameProviderOnly}
              onChange={(e) => setSameProviderOnly(e.target.checked)}
            />
            <span>Oturumlar yalnızca tek sağlayıcıda (Google AI Studio / Gemini) yürütülüyor</span>
          </label>

          <div className="flex items-center gap-3 font-mono text-xs">
            <span className="text-slate-500">decision_time:</span>
            <input
              type="text"
              value={decisionTime}
              onChange={(e) => setDecisionTime(e.target.value)}
              className="font-mono border border-slate-200 rounded px-2 py-1 text-xs"
            />
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          <div
            className={`border rounded-md p-3 ${
              packetValid ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : 'bg-red-50 border-red-200 text-red-900'
            }`}
          >
            <div className="font-mono font-semibold">
              Veri Paketi Durumu: {packetValid ? 'CENTRAL_PACKET_VALID' : 'DATA_UNAVAILABLE / AL-SAT ENGELLİ'}
            </div>
            <div className="mt-1">
              {packetValid
                ? 'Tüm zorunlu Bölüm 89.3/89.5 alanları mevcut ve PIT zaman kısıtı (available_at <= decision_time) sağlanıyor.'
                : `Karar üretimi engellendi: ${[
                    missingFields.length > 0 ? `Eksik alan (${missingFields.join(', ')})` : null,
                    pitBlocked ? 'PIT İhlali (available_at > decision_time)' : null,
                    qualityStatus !== 'VALID' ? `Kalite durumu ${qualityStatus}` : null,
                  ]
                    .filter(Boolean)
                    .join(' · ')}`}
            </div>
          </div>

          <div
            className={`border rounded-md p-3 ${
              sameProviderOnly
                ? 'bg-amber-50 border-amber-200 text-amber-900'
                : 'bg-emerald-50 border-emerald-200 text-emerald-900'
            }`}
          >
            <div className="font-mono font-semibold">
              Sağlayıcı Bağımsızlığı: {sameProviderOnly ? 'NOT_INDEPENDENT_PROVIDER' : 'MULTI_PROVIDER_ELIGIBLE'}
            </div>
            <div className="mt-1">
              {sameProviderOnly
                ? 'Aynı sağlayıcı içi ayrı oturumlar bağımsız çoklu-sağlayıcı doğrulaması olarak raporlanamaz (Kural 3 / ODR-12).'
                : 'Farklı model/sağlayıcı doğrulaması için uygundur.'}
            </div>
          </div>
        </div>
      </section>

      {/* Agent Calculation Ownership Matrix */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="p-5 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">
            Hesaplama Sahipliği ve Denetim Yetki Matrisi (Bölüm 88.2 – 88.3)
          </h2>
          <p className="text-xs text-slate-600 mt-0.5">
            Her ajanın birincil matematiksel sahipliği, yalnızca denetim yetkisi ve kesin yasak sınırları.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="bg-slate-50 border-b border-slate-200 text-slate-600">
                <th className="py-2.5 px-4 font-semibold">Ajan / Merci</th>
                <th className="py-2.5 px-4 font-semibold">Birincil Hesaplama / Görev Sahipliği</th>
                <th className="py-2.5 px-4 font-semibold">Yalnızca Denetçi Olduğu Alanlar</th>
                <th className="py-2.5 px-4 font-semibold">Kesin Yetki Sınırı</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {AGENT_OWNERSHIP_MATRIX.map((agent) => (
                <tr key={agent.code} className="hover:bg-slate-50/70 align-top">
                  <td className="py-3 px-4 whitespace-nowrap">
                    <div className="font-mono font-semibold text-slate-900">{agent.code}</div>
                    <div className="text-[11px] text-slate-500 mt-0.5">{agent.roleTitle}</div>
                  </td>
                  <td className="py-3 px-4 text-slate-700 space-y-1">
                    {agent.ownsCalculations.map((item) => (
                      <div key={item}>{item}</div>
                    ))}
                  </td>
                  <td className="py-3 px-4 text-slate-600 space-y-1">
                    {agent.auditsOnly.map((item) => (
                      <div key={item}>{item}</div>
                    ))}
                  </td>
                  <td className="py-3 px-4 text-red-700 space-y-1">
                    {agent.prohibitedActions.map((item) => (
                      <div key={item}>{item}</div>
                    ))}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
