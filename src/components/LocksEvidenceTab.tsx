import { useEffect, useState } from 'react';
import {
  arfezApi,
  ConfigLocksResponse,
  ManifestVerificationResponse,
  RotationStatusResponse,
} from '../api/arfezApi';
import { LOCK_ROWS, SESSION_MANIFEST, TEST_EVIDENCE_SUMMARY } from '../data/arfezSession';

export function LocksEvidenceTab() {
  const [locksData, setLocksData] = useState<ConfigLocksResponse | null>(null);
  const [manifestData, setManifestData] = useState<ManifestVerificationResponse | null>(null);
  const [rotationData, setRotationData] = useState<RotationStatusResponse | null>(null);
  const [apiError, setApiError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    Promise.all([arfezApi.getConfigLocks(), arfezApi.getManifest(), arfezApi.getRotationStatus()])
      .then(([locks, manifest, rotation]) => {
        if (!active) return;
        setLocksData(locks);
        setManifestData(manifest);
        setRotationData(rotation);
        setApiError(null);
      })
      .catch((err) => {
        if (!active) return;
        setApiError(err instanceof Error ? err.message : 'Backend doğrulaması alınamadı');
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-8">
      {/* Live Config & Prompt Manifest Verification Strip */}
      <section className="bg-white border border-slate-200 rounded-lg p-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h2 className="text-sm font-semibold text-slate-900">
            Canlı Kilit ve Prompt Manifest Doğrulaması
          </h2>
          <span className="text-xs font-mono text-slate-500">
            {locksData && manifestData
              ? `config_hash: ${locksData.config_hash.slice(0, 14)}…`
              : `çevrimdışı (${apiError ?? 'yükleniyor'})`}
          </span>
        </div>
        {locksData && manifestData && rotationData ? (
          <div className="mt-3 grid grid-cols-1 md:grid-cols-3 gap-3 text-xs font-mono">
            <div className="border border-slate-200 rounded-md p-3 bg-slate-50">
              <p className="text-slate-500">Güvenlik Kilitleri</p>
              <p className="text-emerald-700 font-semibold mt-1">
                {Object.keys(locksData.immutable_security_locks).length}/8 aktif · live={String(locksData.live_execution_allowed)}
              </p>
            </div>
            <div className="border border-slate-200 rounded-md p-3 bg-slate-50">
              <p className="text-slate-500">Prompt Manifest SHA-256</p>
              <p className={manifestData.all_prompt_hashes_verified ? 'text-emerald-700 font-semibold mt-1' : 'text-rose-700 font-semibold mt-1'}>
                {manifestData.checks.filter((c) => c.sha256_match).length}/{manifestData.checks.length} eşleşti
              </p>
            </div>
            <div className="border border-slate-200 rounded-md p-3 bg-slate-50">
              <p className="text-slate-500">Sermaye Rotasyonu</p>
              <p className="text-amber-700 font-semibold mt-1">
                {rotationData.status} (enable={String(rotationData.enable_capital_rotation)})
              </p>
            </div>
          </div>
        ) : (
          <p className="mt-2 text-xs text-slate-600">
            Backend API çevrimdışı olduğundan canlı kilit doğrulaması yapılamadı; aşağıdaki tablo yerel şartname referansını gösterir.
          </p>
        )}
      </section>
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
                Kanonik PROMPT_A0.md (prompts/ — v7.1-SYNC-2026-12-21-P0)
              </dt>
              <dd className="mt-1 font-mono text-slate-600 break-all">{SESSION_MANIFEST.prompt_github_sha256}</dd>
            </div>
            <div className="py-3">
              <dt className="font-medium text-slate-600">
                Eski Yerel Kopya (Aşama 0&apos;da kaldırıldı — tarihsel referans)
              </dt>
              <dd className="mt-1 font-mono text-slate-500 break-all">{SESSION_MANIFEST.prompt_local_sha256}</dd>
            </div>
          </dl>

          <p className="pt-3 border-t border-slate-200 text-xs text-slate-600 leading-relaxed">
            Bu panel artık <span className="font-mono font-medium text-slate-900">prompts/PROMPT_A0.md</span> (`v7.1-SYNC-2026-12-21-P0`) ve <span className="font-mono font-medium text-slate-900">arfez_repo/</span> tek kaynak düzenini esas alır (`MOD 1` seçici, `MOD 2` A0→A1..A5→A0 FINAL).
          </p>
        </div>
      </section>
    </div>
  );
}
