import { useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import { AgentId, SESSION_MANIFEST } from './data/arfezSession';
import { buildA0FullReport } from './utils/dispatchBuilder';
import { OverviewTab } from './components/OverviewTab';
import { WatchlistTab } from './components/WatchlistTab';
import { DispatchTab } from './components/DispatchTab';
import { LocksEvidenceTab } from './components/LocksEvidenceTab';
import { ReportTab } from './components/ReportTab';

type TabId = 'overview' | 'watchlist' | 'dispatch' | 'locks' | 'report';

const STORAGE_KEY = 'arfez_v71_mod2_reports_21122026';

export default function App() {
  const [activeTab, setActiveTab] = useState<TabId>('overview');
  const [priorReports, setPriorReports] = useState<Partial<Record<AgentId, string>>>(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === 'object' ? parsed : {};
    } catch {
      return {};
    }
  });

  useEffect(() => {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(priorReports));
    } catch {
      // Ignore storage quota errors
    }
  }, [priorReports]);

  const handleUpdateReport = (agentId: AgentId, content: string) => {
    setPriorReports((prev) => {
      const next = { ...prev };
      if (content.trim().length === 0) {
        delete next[agentId];
      } else {
        next[agentId] = content;
      }
      return next;
    });
  };

  const handleDownloadReport = () => {
    const markdown = buildA0FullReport(priorReports);
    const blob = new Blob([markdown], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = SESSION_MANIFEST.target_report_file;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const navItems: { id: TabId; label: string }[] = [
    { id: 'overview', label: 'Portföy' },
    { id: 'watchlist', label: '40 Hisse' },
    { id: 'dispatch', label: 'Görev Dağıtımı' },
    { id: 'locks', label: 'Kilitler' },
    { id: 'report', label: 'A0 Raporu' },
  ];

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
      {/* Strict 3-zone single-row top bar */}
      <header className="sticky top-0 z-20 bg-white border-b border-slate-200">
        <div className="max-w-[1400px] mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-8">
          <button
            type="button"
            onClick={() => setActiveTab('overview')}
            className="text-base font-bold tracking-tight text-slate-900 whitespace-nowrap shrink-0 cursor-pointer"
          >
            ARFEZ AI v7.1
          </button>

          <nav aria-label="Ana menü" className="hidden md:flex items-center gap-6">
            {navItems.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setActiveTab(item.id)}
                className={`text-sm font-medium pb-0.5 border-b-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                  activeTab === item.id
                    ? 'text-slate-900 border-slate-900'
                    : 'text-slate-600 border-transparent hover:text-slate-900'
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>

          <button
            type="button"
            onClick={handleDownloadReport}
            className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0 cursor-pointer"
          >
            <Download className="w-3.5 h-3.5" />
            Raporu İndir
          </button>
        </div>

        {/* Mobile single-row scrollable navigation */}
        <nav
          aria-label="Mobil menü"
          className="md:hidden border-t border-slate-200 px-4 py-2 flex items-center gap-4 overflow-x-auto"
        >
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setActiveTab(item.id)}
              className={`text-xs font-medium pb-0.5 border-b-2 transition-colors whitespace-nowrap shrink-0 cursor-pointer ${
                activeTab === item.id
                  ? 'text-slate-900 border-slate-900'
                  : 'text-slate-600 border-transparent'
              }`}
            >
              {item.label}
            </button>
          ))}
        </nav>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-[1400px] w-full mx-auto px-4 sm:px-6 py-8">
        {activeTab === 'overview' && (
          <OverviewTab
            onOpenWatchlist={() => setActiveTab('watchlist')}
            onOpenDispatch={() => setActiveTab('dispatch')}
          />
        )}
        {activeTab === 'watchlist' && <WatchlistTab />}
        {activeTab === 'dispatch' && (
          <DispatchTab priorReports={priorReports} onUpdateReport={handleUpdateReport} />
        )}
        {activeTab === 'locks' && <LocksEvidenceTab />}
        {activeTab === 'report' && <ReportTab priorReports={priorReports} />}
      </main>

      {/* Clean footer with session metadata */}
      <footer className="border-t border-slate-200 bg-white mt-auto">
        <div className="max-w-[1400px] mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
          <span>
            Oturum: <span className="font-mono">{SESSION_MANIFEST.session_id}</span> · Kesim:{' '}
            <span className="font-mono">{SESSION_MANIFEST.decision_time_utc}</span>
          </span>
          <span>
            Nihai normatif otorite: PROJECT_OWNER · Yatırım tavsiyesi veya canlı emir içermez
          </span>
        </div>
      </footer>
    </div>
  );
}
