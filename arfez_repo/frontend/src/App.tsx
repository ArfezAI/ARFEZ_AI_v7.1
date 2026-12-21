import { useEffect, useState } from 'react';
import { CriticalReviewView } from './components/CriticalReviewView';
import { OdrRegistryView } from './components/OdrRegistryView';
import { OperationalRulesView } from './components/OperationalRulesView';
import { SpecAuditReportView } from './components/SpecAuditReportView';
import { OwnerDecisionState } from './types/spec';

type ActiveView = 'critical' | 'odr' | 'rules' | 'export';

const STORAGE_KEY = 'arfez_v71_governance_state_v1';

interface PersistedState {
  verifiedIssueIds: string[];
  issueNotes: Record<string, string>;
  decisions: Record<string, OwnerDecisionState>;
}

const DEFAULT_STATE: PersistedState = {
  verifiedIssueIds: [],
  issueNotes: {},
  decisions: {},
};

function loadPersistedState(): PersistedState {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return DEFAULT_STATE;
    const parsed = JSON.parse(raw) as Partial<PersistedState>;
    return {
      verifiedIssueIds: Array.isArray(parsed.verifiedIssueIds) ? parsed.verifiedIssueIds : [],
      issueNotes: parsed.issueNotes && typeof parsed.issueNotes === 'object' ? parsed.issueNotes : {},
      decisions: parsed.decisions && typeof parsed.decisions === 'object' ? parsed.decisions : {},
    };
  } catch {
    return DEFAULT_STATE;
  }
}

export default function App() {
  const [activeView, setActiveView] = useState<ActiveView>('critical');
  const [selectedOdrId, setSelectedOdrId] = useState<string>('ODR-01');
  const [state, setState] = useState<PersistedState>(() => loadPersistedState());

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    } catch {
      // Ignore storage quota errors
    }
  }, [state]);

  const handleToggleVerifyIssue = (issueId: string) => {
    setState((prev) => {
      const exists = prev.verifiedIssueIds.includes(issueId);
      return {
        ...prev,
        verifiedIssueIds: exists
          ? prev.verifiedIssueIds.filter((id) => id !== issueId)
          : [...prev.verifiedIssueIds, issueId],
      };
    });
  };

  const handleUpdateIssueNote = (issueId: string, note: string) => {
    setState((prev) => ({
      ...prev,
      issueNotes: { ...prev.issueNotes, [issueId]: note },
    }));
  };

  const handleSaveOdrDecision = (odrId: string, decisionState: OwnerDecisionState) => {
    setState((prev) => ({
      ...prev,
      decisions: { ...prev.decisions, [odrId]: decisionState },
    }));
  };

  const handleNavigateToOdr = (odrId: string) => {
    setSelectedOdrId(odrId);
    setActiveView('odr');
  };

  const handleResetAll = () => {
    setState(DEFAULT_STATE);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch {
      // Ignore
    }
  };

  const navItems: { id: ActiveView; label: string }[] = [
    { id: 'critical', label: 'Kritik Müdahale' },
    { id: 'odr', label: 'Açık Kararlar' },
    { id: 'rules', label: 'Operasyonel Kurallar' },
    { id: 'export', label: 'Teslimat Paketi' },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
      {/* Three-Zone Top Bar Contract */}
      <header className="bg-white border-b border-slate-200 sticky top-0 z-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-8">
          <button
            type="button"
            onClick={() => setActiveView('critical')}
            className="text-base font-bold tracking-tight text-slate-900 whitespace-nowrap shrink-0 text-left"
          >
            ARFEZ AI v7.1
          </button>

          <nav className="hidden md:flex items-center gap-6 text-sm font-medium">
            {navItems.map((item) => {
              const active = activeView === item.id;
              return (
                <button
                  key={item.id}
                  type="button"
                  onClick={() => setActiveView(item.id)}
                  className={`py-1 transition-colors whitespace-nowrap shrink-0 border-b-2 ${
                    active
                      ? 'text-slate-900 border-slate-900 font-semibold'
                      : 'text-slate-600 border-transparent hover:text-slate-900 hover:border-slate-300'
                  }`}
                >
                  {item.label}
                </button>
              );
            })}
          </nav>

          <div className="flex items-center shrink-0">
            <button
              type="button"
              onClick={() => setActiveView('export')}
              className="px-4 py-2 text-xs font-medium text-white bg-slate-900 rounded-md hover:bg-slate-800 transition-colors whitespace-nowrap shrink-0"
            >
              Paketi Dışa Aktar
            </button>
          </div>
        </div>

        {/* Mobile Nav Row */}
        <div className="md:hidden border-t border-slate-200 px-4 py-2 flex items-center gap-4 overflow-x-auto text-xs font-medium">
          {navItems.map((item) => (
            <button
              key={item.id}
              type="button"
              onClick={() => setActiveView(item.id)}
              className={`py-1 whitespace-nowrap shrink-0 border-b-2 ${
                activeView === item.id
                  ? 'text-slate-900 border-slate-900 font-semibold'
                  : 'text-slate-600 border-transparent'
              }`}
            >
              {item.label}
            </button>
          ))}
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
        {activeView === 'critical' && (
          <CriticalReviewView
            verifiedIssueIds={state.verifiedIssueIds}
            onToggleVerifyIssue={handleToggleVerifyIssue}
            issueNotes={state.issueNotes}
            onUpdateIssueNote={handleUpdateIssueNote}
            onNavigateToOdr={handleNavigateToOdr}
          />
        )}

        {activeView === 'odr' && (
          <OdrRegistryView
            selectedOdrId={selectedOdrId}
            onSelectOdrId={setSelectedOdrId}
            decisions={state.decisions}
            onSaveDecision={handleSaveOdrDecision}
          />
        )}

        {activeView === 'rules' && <OperationalRulesView />}

        {activeView === 'export' && (
          <SpecAuditReportView
            verifiedIssueIds={state.verifiedIssueIds}
            issueNotes={state.issueNotes}
            decisions={state.decisions}
          />
        )}
      </main>

      {/* Quiet Footer */}
      <footer className="border-t border-slate-200 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-4 flex flex-wrap items-center justify-between gap-4 text-xs text-slate-500">
          <span>
            ARFEZ AI v7.1 Şartname Yönetişim Çalışma Alanı · Nihai Karar Yetkisi: PROJECT_OWNER
          </span>
          <button
            type="button"
            onClick={handleResetAll}
            className="text-slate-600 hover:text-slate-900 underline underline-offset-2"
          >
            Yerel İnceleme Kayıtlarını Sıfırla
          </button>
        </div>
      </footer>
    </div>
  );
}
