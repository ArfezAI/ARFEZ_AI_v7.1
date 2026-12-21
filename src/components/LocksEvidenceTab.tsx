import { LOCK_ROWS, SESSION_MANIFEST, TEST_EVIDENCE_SUMMARY } from '../data/arfezSession';

export function LocksEvidenceTab() {
  return (
    <div className="space-y-8">
      {/* Three-layer locks table */}
      <section className="bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">
            Üç Katmanlı Güvenlik Kilitleri ve Faz Bayrakları (§2.1)
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            8 değişmez güvenlik kilidi · 4 Faz-1 çekirdek bayrağı · 1 ayrı risk parametresi (KELLY_ENABLED = false). Statik inceleme canlı runtime kanıtı değildir.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 text-slate-600">
                <th className="py-2.5 px-4 font-medium">Parametre</th>
                <th className="py-2.5 px-4 font-medium">Grup</th>
                <th className="py-2.5 px-4 font-medium">Şartname Değeri</th>
                <th className="py-2.5 px-4 font-medium">Statik İnceleme</th>
                <th className="py-2.5 px-4 font-medium">Test & Runtime Kanıtı</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {LOCK_ROWS.map((row) => (
                <tr key={row.param} className="hover:bg-slate-50">
                  <td className="py-2.5 px-4 font-mono font-semibold text-slate-900 whitespace-nowrap">
                    {row.param}
                  </td>
                  <td className="py-2.5 px-4 text-slate-600 whitespace-nowrap">{row.group}</td>
                  <td className="py-2.5 px-4 font-mono font-semibold text-slate-900 whitespace-nowrap">
                    {row.specValue}
                  </td>
                  <td className="py-2.5 px-4 font-mono text-emerald-700 whitespace-nowrap">{row.staticReview}</td>
                  <td className="py-2.5 px-4 text-slate-600">{row.runtimeEvidence}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      {/* Test Evidence + Version Audit */}
      <section className="grid grid-cols-1 lg:grid-cols-2 gap-6 items-stretch">
        <div className="bg-white border border-slate-200 rounded-lg p-5 flex flex-col justify-between">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Yerel Tekrar Üretilebilir Test Kanıtı</h2>
            <p className="text-xs font-mono text-slate-500 mt-1">
              {TEST_EVIDENCE_SUMMARY.command} · {TEST_EVIDENCE_SUMMARY.timestampUtc}
            </p>
            <p className="mt-3 text-sm font-semibold text-slate-900 font-mono tabular-nums">
              {TEST_EVIDENCE_SUMMARY.passed} / {TEST_EVIDENCE_SUMMARY.total} geçti ·{' '}
              <span className="text-amber-700">{TEST_EVIDENCE_SUMMARY.knownOdrVariance} bilinen ODR-03 farkı</span> ·{' '}
              <span className="text-emerald-700">{TEST_EVIDENCE_SUMMARY.unexpectedFailed} beklenmeyen hata</span>
            </p>

            <div className="mt-4 divide-y divide-slate-200 text-xs">
              {TEST_EVIDENCE_SUMMARY.suites.map((s) => (
                <div key={s.name} className="py-2.5 flex items-start justify-between gap-4">
                  <div>
                    <p className="font-medium text-slate-900">{s.name}</p>
                    <p className="text-slate-500 mt-0.5">{s.note}</p>
                  </div>
                  <span className="font-mono tabular-nums font-semibold text-slate-900 whitespace-nowrap">
                    {s.passed}/{s.total}
                  </span>
                </div>
              ))}
            </div>
          </div>

          <div className="mt-4 pt-3 border-t border-slate-200">
            <p className="text-xs font-semibold text-slate-700">Kapsam Dışı / Canlı Olmayan Kontroller (RUNTIME_UNVERIFIED)</p>
            <ul className="mt-1.5 space-y-1 text-xs text-slate-600 list-disc list-inside">
              {TEST_EVIDENCE_SUMMARY.deferredExternal.map((item) => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>
        </div>

        <div className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Kanonik Dosya & Prompt SHA-256 Envanteri</h2>
            <p className="text-xs text-slate-500 mt-0.5">
              GitHub ana dalındaki güncel prompt ile çalışma alanındaki kopya arasındaki sürüm farkı açıkça kaydedilmiştir.
            </p>
          </div>

          <dl className="divide-y divide-slate-200 text-xs">
            <div className="py-3">
              <dt className="font-medium text-slate-900">ARFEZ_AI_v7.1.md (Yerel salt okunur)</dt>
              <dd className="mt-1 font-mono text-slate-600 break-all">{SESSION_MANIFEST.canonical_spec_sha256}</dd>
            </div>
            <div className="py-3">
              <dt className="font-medium text-slate-900">config/thresholds.yaml (EK-F SSOT)</dt>
              <dd className="mt-1 font-mono text-slate-600 break-all">{SESSION_MANIFEST.thresholds_yaml_sha256}</dd>
            </div>
            <div className="py-3">
              <dt className="font-medium text-emerald-700">
                GitHub PROMPT_GOOGLE_AI_3.md ({SESSION_MANIFEST.prompt_github_lines} satır — AKTİF)
              </dt>
              <dd className="mt-1 font-mono text-slate-600 break-all">{SESSION_MANIFEST.prompt_github_sha256}</dd>
            </div>
            <div className="py-3">
              <dt className="font-medium text-amber-700">
                Yerel arfez_live/PROMPT_GOOGLE_AI_3.md ({SESSION_MANIFEST.prompt_local_lines} satır — PROMPT_VERSION_MISMATCH)
              </dt>
              <dd className="mt-1 font-mono text-slate-600 break-all">{SESSION_MANIFEST.prompt_local_sha256}</dd>
            </div>
          </dl>

          <p className="pt-3 border-t border-slate-200 text-xs text-slate-600 leading-relaxed">
            Bu oturumda <span className="font-mono font-medium text-slate-900">GitHub main/PROMPT_GOOGLE_AI_3.md</span> sürümünün §4.4 (7 adımlı gömülü veri aktarım zinciri), §7 (10 bölümlü birleşik rapor şablonu) ve §8 (tek seferlik kullanıcı girdi bloğu) hükümleri uygulanmıştır.
          </p>
        </div>
      </section>
    </div>
  );
}
