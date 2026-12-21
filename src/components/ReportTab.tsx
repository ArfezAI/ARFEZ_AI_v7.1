import { useMemo, useState } from 'react';
import { Check, Copy, Download } from 'lucide-react';
import { AgentId, SESSION_MANIFEST } from '../data/arfezSession';
import { buildA0FullReport } from '../utils/dispatchBuilder';

interface ReportTabProps {
  priorReports: Partial<Record<AgentId, string>>;
}

export function ReportTab({ priorReports }: ReportTabProps) {
  const [copied, setCopied] = useState(false);

  const reportMarkdown = useMemo(() => buildA0FullReport(priorReports), [priorReports]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(reportMarkdown);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([reportMarkdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = SESSION_MANIFEST.target_report_file;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  return (
    <section className="bg-white border border-slate-200 rounded-lg p-6 space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
        <div>
          <h2 className="text-lg font-semibold text-slate-900">
            {SESSION_MANIFEST.target_report_file}
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            PROMPT_GOOGLE_AI_3.md §7 uyumlu tam A0 raporu · Gerçek portföy, 40 sembol ön-kapı denetimi ve 3 katmanlı kilit tablosu
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <button
            type="button"
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-700" /> : <Copy className="w-3.5 h-3.5" />}
            {copied ? 'Kopyalandı' : 'Markdown Kopyala'}
          </button>
          <button
            type="button"
            onClick={handleDownload}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            A0 Raporunu İndir
          </button>
          <a
            href="/21122026_GOOGLE.md"
            download="21122026_GOOGLE.md"
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0"
          >
            <Download className="w-3.5 h-3.5" />
            21122026_GOOGLE.md
          </a>
          <a
            href="/21122026_GOOGLE_AI_5.md"
            download="21122026_GOOGLE_AI_5.md"
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 transition-colors whitespace-nowrap shrink-0"
          >
            <Download className="w-3.5 h-3.5" />
            21122026_GOOGLE_AI_5.md
          </a>
          <a
            href="/21122026_A0_FINAL_REPORT.md"
            download="21122026_A0_FINAL_REPORT.md"
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-emerald-700 text-white rounded-md hover:bg-emerald-800 transition-colors whitespace-nowrap shrink-0"
          >
            <Download className="w-3.5 h-3.5" />
            NİHAİ A0 Raporu (.md)
          </a>
        </div>
      </div>

      <div className="bg-amber-50 border border-amber-200 rounded-md p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              P0 Onarım Paketi (p0-repair-2026-12-21 · 24 Dosya)
            </h3>
            <p className="text-xs text-slate-700 mt-0.5">
              P0-01..P0-06 yerel paketi (9 tarihsel rapor + v7.0 + EK-N.1 düzeltmeli v7.1 + 8 prompt + manifest + denetim/final rapor). GitHub push bu ortamda BLOCKED (yazma yetkisi yok).
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <a
              href="/p0_repair/ARFEZ_V71_P0_REPAIR_BUNDLE_20261221.zip"
              download="ARFEZ_V71_P0_REPAIR_BUNDLE_20261221.zip"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              24 Dosyalık P0 ZIP
            </a>
            <a
              href="/p0_repair/arfez_repo_canonical_P0_05.zip"
              download="arfez_repo_canonical_P0_05.zip"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              arfez_repo ZIP (Yöntem B)
            </a>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {[
            '20261221_P0_REPAIR_FINAL_REPORT.md',
            'ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md',
            'PROMPT_MANIFEST.json',
            'ARFEZ_AI_v7.1.md',
            'ARFEZ_AI_v7.0.md',
            'ARFEZ_AI_v7.0_ARCHIVE_NOTE.md',
            'PROMPT_A0.md',
            'PROMPT_GITHUB_2.md',
          ].map((file) => (
            <a
              key={`p0-${file}`}
              href={`/p0_repair/${file}`}
              download={file}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono bg-white border border-amber-300 text-slate-800 rounded-md hover:bg-amber-100 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5 text-amber-800" />
              {file}
            </a>
          ))}
        </div>
      </div>

      <div className="bg-slate-50 border border-slate-200 rounded-md p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              Yeniden Yapılandırılmış Prompt Paketi (v7.1-SYNC-2026-12-21)
            </h3>
            <p className="text-xs text-slate-600 mt-0.5">
              Ortak 6 aşamalı protokol, YYYYMMDD_AGENT_ID_REPORT.md standardı ve NEXT_AGENT_HANDOFF ile güncellenmiş 8 tam prompt dosyası (Yerel paket — GITHUB_WRITE_UNVERIFIED)
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <a
              href="/rebuilt_prompts/ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md"
              download="ARFEZ_V71_PROMPT_AUDIT_AND_REBUILD.md"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              Denetim &amp; Geçiş Raporu (.md)
            </a>
            <a
              href="/rebuilt_prompts/PROMPT_MANIFEST.json"
              download="PROMPT_MANIFEST.json"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              PROMPT_MANIFEST.json
            </a>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          {[
            'PROMPT_A0.md',
            'PROMPT_GITHUB.md',
            'PROMPT_GITHUB_2.md',
            'PROMPT_A1.md',
            'PROMPT_A2.md',
            'PROMPT_A3.md',
            'PROMPT_A4.md',
            'PROMPT_A5.md',
          ].map((file) => (
            <a
              key={file}
              href={`/rebuilt_prompts/${file}`}
              download={file}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5 text-slate-600" />
              {file}
            </a>
          ))}
        </div>
      </div>

      <pre className="bg-slate-950 text-slate-100 rounded-md p-5 text-xs font-mono leading-relaxed overflow-x-auto max-h-[680px] overflow-y-auto whitespace-pre-wrap">
        {reportMarkdown}
      </pre>
    </section>
  );
}
