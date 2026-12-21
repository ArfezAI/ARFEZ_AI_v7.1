import { useEffect, useMemo, useState } from 'react';
import { Check, Copy, Database, Download, Trash2 } from 'lucide-react';
import { arfezApi, DispatchPacketResponse } from '../api/arfezApi';
import { AGENT_PIPELINE, AgentId } from '../data/arfezSession';
import { buildAgentEnvelope } from '../utils/dispatchBuilder';

interface DispatchTabProps {
  priorReports: Partial<Record<AgentId, string>>;
  onUpdateReport: (agentId: AgentId, content: string) => void;
}

export function DispatchTab({ priorReports, onUpdateReport }: DispatchTabProps) {
  const [selectedAgent, setSelectedAgent] = useState<AgentId>('A1');
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [dispatchPacket, setDispatchPacket] = useState<DispatchPacketResponse | null>(null);
  const [archiveMessage, setArchiveMessage] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const meta = useMemo(
    () => AGENT_PIPELINE.find((a) => a.id === selectedAgent)!,
    [selectedAgent]
  );

  const envelopeMarkdown = useMemo(
    () => buildAgentEnvelope(selectedAgent, priorReports),
    [selectedAgent, priorReports]
  );

  const savedContent = priorReports[selectedAgent] ?? '';

  const todayUtc = useMemo(
    () => new Date().toISOString().slice(0, 10).replace(/-/g, ''),
    []
  );

  useEffect(() => {
    let active = true;
    arfezApi
      .buildDispatchPacket({
        agent_id: selectedAgent,
        workflow_mode: 'MOD_2_INVESTMENT_ANALYSIS',
        date_utc: todayUtc,
        a0_phase: 'DISPATCH',
      })
      .then((res) => {
        if (active) setDispatchPacket(res);
      })
      .catch(() => {
        if (active) setDispatchPacket(null);
      });
    return () => {
      active = false;
    };
  }, [selectedAgent, todayUtc]);

  const handleArchiveToDb = async () => {
    if (!savedContent.trim()) return;
    setSaving(true);
    setArchiveMessage(null);
    const filename =
      dispatchPacket?.expected_output_filename ??
      `${todayUtc}_${selectedAgent}_REPORT.md`;
    try {
      const res = await arfezApi.archiveAgentReport({
        agent_id: selectedAgent,
        workflow_mode: 'MOD_2_INVESTMENT_ANALYSIS',
        report_filename: filename,
        content_markdown: savedContent,
      });
      setArchiveMessage(`DB arşivlendi (${res.status}) · SHA-256: ${res.content_sha256.slice(0, 12)}…`);
    } catch (err) {
      setArchiveMessage(
        `DB kayıt başarısız (çevrimdışı taslak korundu): ${err instanceof Error ? err.message : 'hata'}`
      );
    } finally {
      setSaving(false);
    }
  };

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(envelopeMarkdown);
      setCopiedId(selectedAgent);
      window.setTimeout(() => setCopiedId(null), 1800);
    } catch {
      setCopiedId(null);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([envelopeMarkdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `20261221_${selectedAgent}_ENVELOPE.md`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
      {/* Left step selector */}
      <aside className="xl:col-span-4 bg-white border border-slate-200 rounded-lg overflow-hidden">
        <div className="px-5 py-4 border-b border-slate-200">
          <h2 className="text-base font-semibold text-slate-900">MOD 2 Manuel Görev Zinciri</h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Her ajanı ayrı oturumda çalıştırın; gelen raporu sağa yapıştırdığınızda sonraki zarfa otomatik gömülür.
          </p>
        </div>
        <div className="divide-y divide-slate-200">
          {AGENT_PIPELINE.map((agent) => {
            const isSelected = agent.id === selectedAgent;
            const hasSavedReport = Boolean(priorReports[agent.id]?.trim());
            const missingDeps = agent.requiredPriorReports.filter((r) => !priorReports[r]?.trim());
            return (
              <button
                key={agent.id}
                type="button"
                onClick={() => setSelectedAgent(agent.id)}
                className={`w-full text-left px-5 py-3.5 transition-colors cursor-pointer ${
                  isSelected ? 'bg-slate-900 text-white' : 'hover:bg-slate-50 text-slate-900'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-semibold whitespace-nowrap">
                    {agent.order}. {agent.id}
                  </span>
                  <span
                    className={`text-xs font-mono whitespace-nowrap ${
                      isSelected
                        ? hasSavedReport
                          ? 'text-emerald-300'
                          : 'text-slate-300'
                        : hasSavedReport
                        ? 'text-emerald-700'
                        : agent.optional
                        ? 'text-slate-500'
                        : 'text-amber-700'
                    }`}
                  >
                    {hasSavedReport ? 'RAPOR KAYITLI' : agent.optional ? 'KOŞULLU' : 'BEKLİYOR'}
                  </span>
                </div>
                <p className={`text-xs mt-0.5 ${isSelected ? 'text-slate-200' : 'text-slate-600'}`}>
                  {agent.role}
                </p>
                <p className={`text-xs font-mono mt-1 ${isSelected ? 'text-slate-400' : 'text-slate-500'}`}>
                  {agent.targetFile}
                  {missingDeps.length > 0 ? ` · eksik: ${missingDeps.join(', ')}` : ''}
                </p>
              </button>
            );
          })}
        </div>
      </aside>

      {/* Right envelope studio */}
      <div className="xl:col-span-8 space-y-6">
        <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4 pb-4 border-b border-slate-200">
            <div>
              <p className="text-xs font-mono text-slate-500">
                Adım {meta.order} · Hedef Dosya: {meta.targetFile}
              </p>
              <h2 className="text-lg font-semibold text-slate-900 mt-0.5">
                {meta.id} — {meta.role}
              </h2>
              <p className="text-xs text-slate-600 mt-1 leading-relaxed">{meta.summary}</p>
              <p className="text-xs text-rose-700 mt-1">
                <span className="font-semibold">Yasak Sınırı:</span> {meta.forbidden}
              </p>
            </div>
            <div className="flex items-center gap-2 shrink-0">
              <button
                type="button"
                onClick={handleCopy}
                className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                {copiedId === selectedAgent ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedId === selectedAgent ? 'Kopyalandı' : 'Zarfı Kopyala'}
              </button>
              <button
                type="button"
                onClick={handleDownload}
                className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
              >
                <Download className="w-3.5 h-3.5" />
                İndir (.md)
              </button>
            </div>
          </div>

          <div>
            <div className="flex items-center justify-between gap-2 mb-2">
              <h3 className="text-xs font-semibold text-slate-700">
                Kopyalanabilir AgentTaskEnvelope (Gerçek portföy, 40 sembol ve önceki raporlar doğrudan gömülü)
              </h3>
              <span className="text-xs font-mono text-slate-500">
                {envelopeMarkdown.length.toLocaleString('tr-TR')} karakter
              </span>
            </div>
            <pre className="bg-slate-950 text-slate-100 rounded-md p-4 text-xs font-mono leading-relaxed overflow-x-auto max-h-[420px] overflow-y-auto whitespace-pre-wrap">
              {envelopeMarkdown}
            </pre>
          </div>
        </section>

        {/* Save received report to feed downstream agents */}
        <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h3 className="text-sm font-semibold text-slate-900">
                {meta.id} Raporunu Kaydet (Yerel Tarayıcı Belleği)
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                {meta.id} oturumundan dönen <span className="font-mono">{meta.targetFile}</span> içeriğini buraya yapıştırın; sonraki uzman zarflarına otomatik eklenecek ve <span className="font-mono">MISSING_INPUT_REPORT</span> uyarısı kalkacaktır.
              </p>
            </div>
              <div className="flex items-center gap-2 shrink-0">
                <button
                  type="button"
                  disabled={saving || savedContent.trim().length === 0}
                  onClick={handleArchiveToDb}
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 disabled:opacity-40 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                >
                  <Database className="w-3.5 h-3.5" />
                  {saving ? 'Kaydediliyor...' : 'DB Arşivine Kaydet'}
                </button>
                {savedContent.trim().length > 0 && (
                  <button
                    type="button"
                    onClick={() => onUpdateReport(selectedAgent, '')}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-rose-700 bg-white border border-rose-200 rounded-md hover:bg-rose-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
                  >
                    <Trash2 className="w-3.5 h-3.5" />
                    Temizle
                  </button>
                )}
              </div>
          </div>
          {dispatchPacket && (
            <p className="text-xs font-mono text-emerald-700 bg-emerald-50 border border-emerald-200 rounded-md px-3 py-2">
              Prompt SHA-256 doğrulandı: {dispatchPacket.verified_prompt.prompt_sha256.slice(0, 16)}… · Standart çıktı: {dispatchPacket.expected_output_filename}
            </p>
          )}
          <textarea
            value={savedContent}
            onChange={(e) => onUpdateReport(selectedAgent, e.target.value)}
            rows={7}
            placeholder={`${meta.targetFile} rapor içeriğini buraya yapıştırın...`}
            className="w-full p-3 text-xs font-mono bg-slate-50 border border-slate-300 rounded-md text-slate-900 placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-slate-900/20 focus:border-slate-500"
          />
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
            <span>
              Durum:{' '}
              {savedContent.trim().length > 0 ? (
                <span className="text-emerald-700 font-medium">
                  Hazır ({savedContent.trim().length.toLocaleString('tr-TR')} karakter)
                </span>
              ) : (
                <span className="text-amber-700 font-medium">Henüz rapor eklenmedi (MISSING_INPUT_REPORT: {meta.id})</span>
              )}
            </span>
            {archiveMessage && <span className="font-mono text-slate-700">{archiveMessage}</span>}
          </div>
        </section>
      </div>
    </div>
  );
}
