import { useState } from 'react';
import { Lock, RotateCcw, Search, CheckCircle2 } from 'lucide-react';
import { ODR_RECORDS } from '../data/arfezSpecData';
import { OwnerDecisionState } from '../types/spec';

interface OdrRegistryViewProps {
  selectedOdrId: string;
  onSelectOdrId: (id: string) => void;
  decisions: Record<string, OwnerDecisionState>;
  onSaveDecision: (odrId: string, state: OwnerDecisionState) => void;
}

type CategoryFilter = 'ALL' | 'HIGHLIGHT' | 'core_safety' | 'governance_data' | 'priority_7';

export function OdrRegistryView({
  selectedOdrId,
  onSelectOdrId,
  decisions,
  onSaveDecision,
}: OdrRegistryViewProps) {
  const [categoryFilter, setCategoryFilter] = useState<CategoryFilter>('ALL');
  const [searchQuery, setSearchQuery] = useState('');

  const filtered = ODR_RECORDS.filter((rec) => {
    const matchesCategory =
      categoryFilter === 'ALL'
        ? true
        : categoryFilter === 'HIGHLIGHT'
        ? rec.highlightInBrief
        : rec.category === categoryFilter;
    const q = searchQuery.trim().toLowerCase();
    const matchesQuery =
      !q ||
      rec.id.toLowerCase().includes(q) ||
      rec.title.toLowerCase().includes(q) ||
      rec.pendingQuestion.toLowerCase().includes(q) ||
      rec.lockedNullFields.some((f) => f.toLowerCase().includes(q));
    return matchesCategory && matchesQuery;
  });

  const activeOdr = ODR_RECORDS.find((r) => r.id === selectedOdrId) ?? ODR_RECORDS[0];
  const currentDecision = decisions[activeOdr.id] ?? {
    selectedOptionId: null,
    ownerNote: '',
    updatedAt: null,
  };

  const approvedCount = ODR_RECORDS.filter((r) => Boolean(decisions[r.id]?.selectedOptionId)).length;
  const lockedCount = ODR_RECORDS.length - approvedCount;

  const handleSelectOption = (optionId: string) => {
    onSaveDecision(activeOdr.id, {
      selectedOptionId: optionId,
      ownerNote: currentDecision.ownerNote,
      updatedAt: new Date().toISOString(),
    });
  };

  const handleUpdateNote = (note: string) => {
    onSaveDecision(activeOdr.id, {
      selectedOptionId: currentDecision.selectedOptionId,
      ownerNote: note,
      updatedAt: new Date().toISOString(),
    });
  };

  const handleResetToNull = () => {
    onSaveDecision(activeOdr.id, {
      selectedOptionId: null,
      ownerNote: '',
      updatedAt: null,
    });
  };

  return (
    <div className="space-y-6">
      {/* Header & Strict Null Policy */}
      <section className="bg-white border border-slate-200 rounded-lg p-5">
        <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <h1 className="text-xl font-semibold text-slate-900 tracking-tight">
              Açık Karar Kayıt Defteri (ODR-01 – ODR-18)
            </h1>
            <p className="text-sm text-slate-600 mt-1 max-w-3xl">
              Şartnamedeki 18 açık kararın tamamı korunur. Hiçbir null değer tahmini bir sayıyla doldurulmaz; PROJECT_OWNER onayı olmayan her eşik null == LOCKED kalır.
            </p>
          </div>
          <div className="flex items-center gap-6 shrink-0 font-mono text-xs tabular-nums">
            <div>
              <div className="text-slate-500 font-sans">Karar Bekliyor (null == LOCKED)</div>
              <div className="text-sm font-semibold text-indigo-700 mt-0.5">{lockedCount} / 18 ODR</div>
            </div>
            <div className="h-8 w-px bg-slate-200" />
            <div>
              <div className="text-slate-500 font-sans">Sahip Taslak Seçimi</div>
              <div className="text-sm font-semibold text-emerald-700 mt-0.5">{approvedCount} / 18 ODR</div>
            </div>
          </div>
        </div>

        {/* Filters + Search */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pt-4">
          <div className="flex flex-wrap items-center gap-1 p-1 bg-slate-100 rounded-md">
            {(
              [
                { id: 'ALL', label: 'Tümü (18)' },
                { id: 'HIGHLIGHT', label: 'Öncelikli ODR (12)' },
                { id: 'core_safety', label: 'Çekirdek 01–06' },
                { id: 'governance_data', label: 'Yönetişim 07–12' },
                { id: 'priority_7', label: 'Öncelik-7 13–18' },
              ] as const
            ).map((tab) => (
              <button
                key={tab.id}
                type="button"
                onClick={() => setCategoryFilter(tab.id)}
                className={`px-3 py-1.5 text-xs font-medium rounded transition-colors whitespace-nowrap shrink-0 ${
                  categoryFilter === tab.id
                    ? 'bg-white text-slate-900 shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                {tab.label}
              </button>
            ))}
          </div>

          <div className="relative w-full md:w-72">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="ODR kodu, alan veya konu ara..."
              className="w-full pl-8 pr-3 py-1.5 text-xs border border-slate-200 rounded-md bg-white text-slate-900 focus:outline-none focus:ring-2 focus:ring-blue-600"
            />
          </div>
        </div>
      </section>

      {/* 2-Column ODR List & Detail */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        <aside className="lg:col-span-5 bg-white border border-slate-200 rounded-lg divide-y divide-slate-200 max-h-[720px] overflow-y-auto">
          {filtered.length === 0 ? (
            <div className="p-6 text-center text-xs text-slate-500">
              Arama kriterine uyan ODR kaydı bulunamadı.
            </div>
          ) : (
            filtered.map((rec) => {
              const isSelected = rec.id === activeOdr.id;
              const decided = Boolean(decisions[rec.id]?.selectedOptionId);
              return (
                <button
                  key={rec.id}
                  type="button"
                  onClick={() => onSelectOdrId(rec.id)}
                  className={`w-full text-left px-4 py-3 transition-colors block ${
                    isSelected ? 'bg-slate-100' : 'hover:bg-slate-50'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 text-xs font-mono">
                    <span className="font-semibold text-slate-900">
                      {rec.id} <span className="text-slate-400 font-normal">· {rec.tag}</span>
                    </span>
                    <span className={decided ? 'text-emerald-700 font-medium' : 'text-indigo-700 font-medium'}>
                      {decided ? 'SEÇİM KAYDEDİLDİ' : 'null == LOCKED'}
                    </span>
                  </div>
                  <div className="text-sm font-medium text-slate-900 mt-1 leading-snug">{rec.title}</div>
                  <div className="text-[11px] text-slate-500 mt-1">
                    {rec.specSections.join(', ')} · {rec.decisionAuthority}
                  </div>
                </button>
              );
            })
          )}
        </aside>

        <section className="lg:col-span-7 bg-white border border-slate-200 rounded-lg p-6 space-y-5">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 pb-4 border-b border-slate-200">
            <div>
              <div className="text-xs font-mono text-slate-500">
                <span className="text-slate-900 font-semibold">{activeOdr.id}</span>
                <span className="mx-1.5 text-slate-300">·</span>
                <span>{activeOdr.tag}</span>
                <span className="mx-1.5 text-slate-300">·</span>
                <span>{activeOdr.specSections.join(', ')}</span>
              </div>
              <h2 className="text-lg font-semibold text-slate-900 mt-1">{activeOdr.title}</h2>
              <div className="text-xs text-slate-600 mt-1">
                Yetkili Karar Mercii: <span className="font-medium text-slate-900">{activeOdr.decisionAuthority}</span>
              </div>
            </div>

            {currentDecision.selectedOptionId && (
              <button
                type="button"
                onClick={handleResetToNull}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium text-slate-700 bg-slate-100 border border-slate-200 rounded-md hover:bg-slate-200 whitespace-nowrap shrink-0"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                null == LOCKED Durumuna Döndür
              </button>
            )}
          </div>

          <div className="space-y-1.5">
            <h3 className="text-xs font-semibold text-slate-700">Karar Bekleyen Konu ve Kapsam</h3>
            <p className="text-sm text-slate-700 leading-relaxed">{activeOdr.pendingQuestion}</p>
          </div>

          {/* Safe Default + Locked Null Fields */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="border border-slate-200 rounded-md p-3.5 space-y-1.5 bg-slate-50/70">
              <div className="text-xs font-semibold text-slate-800">Onay Beklerken Kilitli Güvenli Varsayılan</div>
              <p className="text-xs font-mono text-slate-700 leading-relaxed">{activeOdr.safeDefault}</p>
            </div>
            <div className="border border-slate-200 rounded-md p-3.5 space-y-1.5 bg-slate-50/70">
              <div className="text-xs font-semibold text-indigo-800">null == LOCKED Konfigürasyon Alanları</div>
              <div className="font-mono text-[11px] text-slate-700 space-y-0.5">
                {activeOdr.lockedNullFields.map((field) => (
                  <div key={field}>{field}: null</div>
                ))}
              </div>
            </div>
          </div>

          {/* Owner Options Selection */}
          <div className="space-y-2.5 pt-2 border-t border-slate-200">
            <div className="flex items-center justify-between">
              <h3 className="text-xs font-semibold text-slate-900">
                Yetkili Karar Mercii Seçimi (Otomatik Değer Atanmaz)
              </h3>
              <span className="font-mono text-[11px] text-slate-500">
                {currentDecision.selectedOptionId ? 'TASLAK SEÇİM KAYITLI' : 'OWNER_DECISION_REQUIRED'}
              </span>
            </div>

            <div className="space-y-2">
              {activeOdr.options.map((opt) => {
                const selected = currentDecision.selectedOptionId === opt.id;
                return (
                  <button
                    key={opt.id}
                    type="button"
                    onClick={() => handleSelectOption(opt.id)}
                    className={`w-full text-left p-3.5 rounded-md border transition-colors ${
                      selected
                        ? 'bg-emerald-50/60 border-emerald-500'
                        : 'bg-white border-slate-200 hover:bg-slate-50'
                    }`}
                  >
                    <div className="flex items-center justify-between gap-2">
                      <span className="text-xs font-semibold text-slate-900">{opt.label}</span>
                      {selected ? (
                        <CheckCircle2 className="w-4 h-4 text-emerald-700 shrink-0" />
                      ) : (
                        <Lock className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                      )}
                    </div>
                    <p className="text-xs text-slate-600 mt-1 leading-relaxed">{opt.description}</p>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Owner Rationale Note */}
          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-800">
              Proje Sahibi / Risk Komitesi Karar Gerekçesi ve Değer Notu
            </label>
            <textarea
              rows={2}
              value={currentDecision.ownerNote}
              onChange={(e) => handleUpdateNote(e.target.value)}
              placeholder="Onaylanan kesin eşik değerini, yürürlük tarihini veya ek kısıtları yazın..."
              className="w-full text-xs border border-slate-200 rounded-md p-2.5 text-slate-800 focus:outline-none focus:ring-2 focus:ring-blue-600"
            />
          </div>
        </section>
      </div>
    </div>
  );
}
