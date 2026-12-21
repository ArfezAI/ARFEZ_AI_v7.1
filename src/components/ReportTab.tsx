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
        </div>
      </div>

      <div className="bg-slate-50 border border-slate-200 rounded-md p-4 space-y-3">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
          <div>
            <h3 className="text-sm font-semibold text-slate-900">
              İndirilebilir Paketler &amp; Kanonik Manifest (v7.1-SYNC-2026-12-21-P0)
            </h3>
            <p className="text-xs text-slate-600 mt-0.5">
              Tek kaynak klasör düzeni: bağlayıcı şartname kökte (ARFEZ_AI_v7.1.md), Python motoru (arfez_repo/), güncel promptlar (prompts/), dokümantasyon ve arşiv (docs/).
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <a
              href="/downloads/ARFEZ_V71_P0_REPAIR_BUNDLE_20261221.zip"
              download="ARFEZ_V71_P0_REPAIR_BUNDLE_20261221.zip"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              24 Dosyalık P0 ZIP
            </a>
            <a
              href="/downloads/arfez_repo_canonical_P0_05.zip"
              download="arfez_repo_canonical_P0_05.zip"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              arfez_repo ZIP (Yöntem B)
            </a>
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <a
            href="/downloads/20261221_P0_REPAIR_FINAL_REPORT.md"
            download="20261221_P0_REPAIR_FINAL_REPORT.md"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
          >
            <Download className="w-3.5 h-3.5 text-slate-600" />
            20261221_P0_REPAIR_FINAL_REPORT.md
          </a>
          <a
            href="/downloads/PROMPT_MANIFEST.json"
            download="PROMPT_MANIFEST.json"
            className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-mono bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-100 transition-colors whitespace-nowrap shrink-0"
          >
            <Download className="w-3.5 h-3.5 text-slate-600" />
            PROMPT_MANIFEST.json
          </a>
        </div>
      </div>

      <pre className="bg-slate-950 text-slate-100 rounded-md p-5 text-xs font-mono leading-relaxed overflow-x-auto max-h-[680px] overflow-y-auto whitespace-pre-wrap">
        {reportMarkdown}
      </pre>
    </section>
  );
}
