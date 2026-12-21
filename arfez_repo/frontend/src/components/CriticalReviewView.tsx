import { useState } from 'react';
import { Check, Lock, ShieldAlert, ArrowRight } from 'lucide-react';
import {
  CLASSIFICATION_META,
  CRITICAL_ISSUES,
  GENERAL_IMPLEMENTATION_STATUS,
} from '../data/arfezSpecData';
import { UpdateClassification } from '../types/spec';
import { CriticalSimulator } from './CriticalSimulators';

interface CriticalReviewViewProps {
  verifiedIssueIds: string[];
  onToggleVerifyIssue: (issueId: string) => void;
  issueNotes: Record<string, string>;
  onUpdateIssueNote: (issueId: string, note: string) => void;
  onNavigateToOdr: (odrId: string) => void;
}

export function CriticalReviewView({
  verifiedIssueIds,
  onToggleVerifyIssue,
  issueNotes,
  onUpdateIssueNote,
  onNavigateToOdr,
}: CriticalReviewViewProps) {
  const [selectedId, setSelectedId] = useState<string>('P0-01');
  const [classFilter, setClassFilter] = useState<'ALL' | UpdateClassification>('ALL');

  const blockingP0Issues = CRITICAL_ISSUES.filter((i) => i.blocksPhaseTransition);
  const blockingP0VerifiedCount = blockingP0Issues.filter((i) =>
    verifiedIssueIds.includes(i.id)
  ).length;
  const allCoreP0Cleared = blockingP0VerifiedCount === blockingP0Issues.length;

  const filteredIssues = CRITICAL_ISSUES.filter(
    (issue) => classFilter === 'ALL' || issue.classifications.includes(classFilter)
  );

  const activeIssue =
    filteredIssues.find((i) => i.id === selectedId) ??
    CRITICAL_ISSUES.find((i) => i.id === selectedId) ??
    CRITICAL_ISSUES[0];

  const isSelectedVerified = verifiedIssueIds.includes(activeIssue.id);
  const isP1BlockedByP0 = activeIssue.priority === 'P1' && !allCoreP0Cleared;

  return (
    <div className="space-y-6">
      {/* Audit Taxonomy & P0 Gate Banner */}
      <section className="bg-white border border-slate-200 rounded-lg p-5">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <h1 className="text-xl font-semibold text-slate-900 tracking-tight">
              v7.1 Statik Denetim Bulguları ve P0 Güvenlik Kapısı
            </h1>
            <p className="text-sm text-slate-600 mt-1 max-w-3xl">
              Belge ve gömülü EK-G prototipleri üzerindeki statik denetim özeti (TEST_NOT_RUN / RUNTIME_UNVERIFIED). İlk üç bloklayıcı P0 maddesi (P0-01, P0-02, P0-03) doğrulanmadan P1 geçiş onayı açılmaz.
            </p>
          </div>
          <div className="flex items-center gap-6 shrink-0 font-mono text-xs tabular-nums">
            <div>
              <div className="text-slate-500 font-sans">Çekirdek P0 Kapısı</div>
              <div className={`text-sm font-semibold mt-0.5 ${allCoreP0Cleared ? 'text-emerald-700' : 'text-red-700'}`}>
                {blockingP0VerifiedCount} / {blockingP0Issues.length} {allCoreP0Cleared ? '· P1 AÇIK' : '· P1 KİLİTLİ'}
              </div>
            </div>
            <div className="h-8 w-px bg-slate-200" />
            <div>
              <div className="text-slate-500 font-sans">Tüm Denetim Bulguları</div>
              <div className="text-sm font-semibold text-slate-900 mt-0.5">
                {verifiedIssueIds.length} / {CRITICAL_ISSUES.length} İncelendi
              </div>
            </div>
          </div>
        </div>

        {/* 4 Audit Classification Definitions + Filter */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 pt-4">
          {(['HATA', 'EKSİK', 'KARAR BEKLİYOR', 'DOĞRULANAMADI'] as const).map((cls) => {
            const count = CRITICAL_ISSUES.filter((i) => i.classifications.includes(cls)).length;
            const active = classFilter === cls;
            return (
              <button
                key={cls}
                type="button"
                onClick={() => setClassFilter(active ? 'ALL' : cls)}
                className={`text-left p-3.5 rounded-md border transition-colors ${
                  active
                    ? 'bg-slate-900 text-white border-slate-900'
                    : 'bg-slate-50 text-slate-800 border-slate-200 hover:bg-slate-100'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold tracking-wide">{CLASSIFICATION_META[cls].label}</span>
                  <span className={`font-mono text-xs tabular-nums ${active ? 'text-slate-300' : 'text-slate-500'}`}>
                    {count} bulgu
                  </span>
                </div>
                <p className={`text-xs mt-1.5 leading-relaxed ${active ? 'text-slate-200' : 'text-slate-600'}`}>
                  {CLASSIFICATION_META[cls].description}
                </p>
              </button>
            );
          })}
        </div>
      </section>

      {/* Main 2-Column Triage Workbench */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        {/* Left List */}
        <aside className="lg:col-span-4 bg-white border border-slate-200 rounded-lg divide-y divide-slate-200 max-h-[820px] overflow-y-auto">
          <div className="px-4 py-3 flex items-center justify-between sticky top-0 bg-white z-10 border-b border-slate-200">
            <span className="text-xs font-semibold text-slate-700">
              P0 & P1 Denetim Bulguları ({filteredIssues.length})
            </span>
            {classFilter !== 'ALL' && (
              <button
                type="button"
                onClick={() => setClassFilter('ALL')}
                className="text-xs text-blue-700 hover:underline font-medium"
              >
                Filtreyi Temizle
              </button>
            )}
          </div>

          {filteredIssues.map((issue) => {
            const isSelected = issue.id === activeIssue.id;
            const isDone = verifiedIssueIds.includes(issue.id);
            const blocked = issue.priority === 'P1' && !allCoreP0Cleared;

            return (
              <button
                key={issue.id}
                type="button"
                onClick={() => setSelectedId(issue.id)}
                className={`w-full text-left px-4 py-3.5 transition-colors block ${
                  isSelected ? 'bg-slate-100/90' : 'hover:bg-slate-50'
                }`}
              >
                <div className="flex items-center justify-between gap-2 text-xs">
                  <div className="font-mono text-slate-600">
                    <span className={issue.priority === 'P0' ? 'text-red-700 font-semibold' : 'text-slate-700 font-semibold'}>
                      {issue.priority}
                    </span>
                    <span className="mx-1.5 text-slate-300">·</span>
                    <span>{issue.id}</span>
                    {issue.blocksPhaseTransition && (
                      <>
                        <span className="mx-1.5 text-slate-300">·</span>
                        <span className="text-red-700 font-semibold">KAPIDA</span>
                      </>
                    )}
                  </div>
                  <span
                    className={`font-mono text-[11px] font-medium ${
                      isDone
                        ? 'text-emerald-700'
                        : blocked
                        ? 'text-slate-400'
                        : 'text-amber-700'
                    }`}
                  >
                    {isDone ? 'DOĞRULANDI' : blocked ? 'P0 BEKLER' : 'AÇIK'}
                  </span>
                </div>
                <div className="text-sm font-medium text-slate-900 mt-1 leading-snug">
                  {issue.title}
                </div>
                <div className="text-[11px] text-slate-500 mt-1">
                  {issue.classifications.join(' / ')}
                </div>
              </button>
            );
          })}
        </aside>

        {/* Right Detail Panel */}
        <section className="lg:col-span-8 bg-white border border-slate-200 rounded-lg p-6 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-5 border-b border-slate-200">
            <div className="space-y-1.5">
              <div className="text-xs font-mono text-slate-500">
                <span className={activeIssue.priority === 'P0' ? 'text-red-700 font-semibold' : 'text-slate-800 font-semibold'}>
                  {activeIssue.priority}
                </span>
                <span className="mx-2 text-slate-300">/</span>
                <span>{activeIssue.id}</span>
                <span className="mx-2 text-slate-300">/</span>
                <span>{activeIssue.sections.join(', ')}</span>
                <span className="mx-2 text-slate-300">/</span>
                <span className="text-slate-800 font-medium">{activeIssue.classifications.join(' · ')}</span>
              </div>
              <h2 className="text-lg font-semibold text-slate-900">{activeIssue.title}</h2>
              <p className="text-sm text-slate-600 leading-relaxed">{activeIssue.summary}</p>
              <div className="text-xs font-mono text-slate-700 pt-1">
                Kanıt Statüsü: {activeIssue.auditEvidenceStatus}
              </div>
            </div>

            <button
              type="button"
              disabled={isP1BlockedByP0}
              onClick={() => onToggleVerifyIssue(activeIssue.id)}
              className={`inline-flex items-center gap-2 px-4 py-2 text-xs font-medium rounded-md border transition-colors whitespace-nowrap shrink-0 ${
                isP1BlockedByP0
                  ? 'bg-slate-100 text-slate-400 border-slate-200 cursor-not-allowed'
                  : isSelectedVerified
                  ? 'bg-emerald-700 text-white border-emerald-700 hover:bg-emerald-800'
                  : 'bg-slate-900 text-white border-slate-900 hover:bg-slate-800'
              }`}
            >
              {isP1BlockedByP0 ? (
                <>
                  <Lock className="w-3.5 h-3.5" />
                  Önce P0-01..03 Çözülmeli
                </>
              ) : isSelectedVerified ? (
                <>
                  <Check className="w-3.5 h-3.5" />
                  Statik Kontrol Doğrulandı
                </>
              ) : (
                <>
                  <ShieldAlert className="w-3.5 h-3.5" />
                  Çözümü Doğrula
                </>
              )}
            </button>
          </div>

          {isP1BlockedByP0 && (
            <div className="bg-amber-50 border border-amber-200 rounded-md p-3.5 text-xs text-amber-900">
              P0 Geçiş Kuralı: İlk üç P0 maddesi (P0-01, P0-02, P0-03) doğrulanmadan bu P1 güncellemesinin geçiş onayı kilitlidir. Yine de teknik inceleme ve simülasyon çalıştırabilirsiniz.
            </div>
          )}

          {/* Side-by-Side Spec Comparison */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-slate-200 rounded-md p-4 space-y-2">
              <div className="text-xs font-semibold text-red-700">Statik Denetim Tespiti (Belge / Prototip)</div>
              <p className="text-xs text-slate-700 leading-relaxed">{activeIssue.currentSpecProblem}</p>
            </div>
            <div className="border border-slate-200 rounded-md p-4 space-y-2">
              <div className="text-xs font-semibold text-emerald-700">Hedef Normatif Düzeltme & Yama Durumu</div>
              <p className="text-xs text-slate-700 leading-relaxed">{activeIssue.normativeFix}</p>
            </div>
          </div>

          {/* Interactive Domain Simulator or Static Audit Evidence Notice */}
          {activeIssue.simulatorKey ? (
            <CriticalSimulator simulatorKey={activeIssue.simulatorKey} />
          ) : (
            <div className="border border-slate-200 rounded-md bg-slate-50 p-4 space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-semibold text-slate-900">
                  Statik Denetim & Kanıt Sınırı
                </span>
                <span className="font-mono text-[11px] text-slate-600">
                  RUNTIME_UNVERIFIED · TEST_NOT_RUN
                </span>
              </div>
              <p className="text-xs text-slate-600 leading-relaxed">
                Bu bulgu belge tanımları, istatistiksel tutarlılık veya eksik üretim kodu/YAML/ODR kararına ilişkindir. Gerçek Python paketi ve CI pytest çalıştırması mevcut olmadığından çalışma zamanı sonucu üretilmiş gibi gösterilmez; bağlı ODR kayıtları üzerinden Proje Sahibi kararı beklenir.
              </p>
            </div>
          )}

          {/* Traceability + Reviewer Note */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2 border-t border-slate-200">
            <div className="space-y-2">
              <div className="text-xs font-semibold text-slate-800">Bağlı Açık Kararlar ve Kanıt Referansı</div>
              <div className="text-xs text-slate-600 font-mono">
                Kabul Testi: {activeIssue.acceptanceTestRef}
              </div>
              <div className="flex flex-wrap gap-2 pt-1">
                {activeIssue.relatedOdrs.map((odrId) => (
                  <button
                    key={odrId}
                    type="button"
                    onClick={() => onNavigateToOdr(odrId)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 text-xs font-mono text-blue-700 bg-blue-50 border border-blue-200 rounded hover:bg-blue-100 whitespace-nowrap shrink-0"
                  >
                    {odrId}
                    <ArrowRight className="w-3 h-3" />
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="block text-xs font-semibold text-slate-800">
                Denetim / Yama Notu (İsteğe Bağlı)
              </label>
              <textarea
                rows={2}
                value={issueNotes[activeIssue.id] ?? ''}
                onChange={(e) => onUpdateIssueNote(activeIssue.id, e.target.value)}
                placeholder="Şartname revizyonu veya Python deposu uygulanması için özel not ekleyin..."
                className="w-full text-xs border border-slate-200 rounded-md p-2.5 text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-600"
              />
            </div>
          </div>
        </section>
      </div>

      {/* 12-Layer General Implementation Status Matrix (EK-N.5.2) */}
      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 pb-3 border-b border-slate-200">
          <div>
            <h2 className="text-base font-semibold text-slate-900">
              Genel Uygulama Durumu Matrisi (12 Katman — Belge vs Gerçek Sistem)
            </h2>
            <p className="text-xs text-slate-600 mt-0.5">
              EK-N.5.2 çapraz kontrol özeti: Doküman tanımları ve EK-G prototip yamaları ile gerçek üretim kodu/CI kanıtı birbirinden açıkça ayrılır.
            </p>
          </div>
          <span className="font-mono text-xs text-red-700 font-semibold shrink-0">
            CI pytest: 0/40 RUNTIME_VERIFIED
          </span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2.5 pr-4 font-semibold">Katman</th>
                <th className="py-2.5 px-4 font-semibold">Belge & Prototip Durumu</th>
                <th className="py-2.5 px-4 font-semibold">Gerçek Uygulama Durumu</th>
                <th className="py-2.5 pl-4 font-semibold">Referanslar</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {GENERAL_IMPLEMENTATION_STATUS.map((row) => (
                <tr key={row.layer} className="hover:bg-slate-50">
                  <td className="py-2.5 pr-4 font-medium text-slate-900 whitespace-nowrap">
                    {row.layer}
                  </td>
                  <td className="py-2.5 px-4 text-slate-700">{row.specStatus}</td>
                  <td className="py-2.5 px-4 text-amber-800 font-medium">
                    {row.actualImplementationStatus}
                  </td>
                  <td className="py-2.5 pl-4 font-mono text-[11px] text-slate-500 whitespace-nowrap">
                    {row.relatedRefs}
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
