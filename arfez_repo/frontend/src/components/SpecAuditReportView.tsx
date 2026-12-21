import { useMemo, useState } from 'react';
import { Archive, Check, Copy, Download } from 'lucide-react';
import {
  CRITICAL_ISSUES,
  GENERAL_IMPLEMENTATION_STATUS,
  ODR_RECORDS,
  OPERATIONAL_RULES,
} from '../data/arfezSpecData';
import { OwnerDecisionState } from '../types/spec';

interface SpecAuditReportViewProps {
  verifiedIssueIds: string[];
  issueNotes: Record<string, string>;
  decisions: Record<string, OwnerDecisionState>;
}

export function SpecAuditReportView({
  verifiedIssueIds,
  issueNotes,
  decisions,
}: SpecAuditReportViewProps) {
  const [copied, setCopied] = useState(false);

  const markdownReport = useMemo(() => {
    const blockingP0Ids = CRITICAL_ISSUES.filter((i) => i.blocksPhaseTransition).map((i) => i.id);
    const p0Cleared = blockingP0Ids.every((id) => verifiedIssueIds.includes(id));

    const lines: string[] = [
      '# ARFEZ AI v7.1 — Statik Denetim, EK-G Yama ve ODR Teslimat Paketi',
      '',
      `- **Temel Şartname:** ARFEZ_AI_v7.1.md`,
      `- **Çekirdek P0 Geçiş Kapısı (P0-01..P0-03):** ${p0Cleared ? 'P0 TAMAMLANDI (P1 İncelemesine Geçilebilir)' : 'P0 BEKLEMEDE (P1 Değişiklikleri Kilitli)'}`,
      `- **Kanıt Statüsü (LOCAL_PYTHON_3_11_SQLITE_MOCK_SIMULATION):** config/thresholds.yaml + arfez/core/ (15 modül) + tests/ → \`python3 -m tests.run_all_tests\` = **104/105 PASSED** (46/47 EK-G.5 + 5/5 SSOT/PIT/AK-08 + 40/40 AK-40 + 13/13 Priority 7; 1 beklenen ODR-03 farkı). Canlı broker, donanım HSM (HSM_ED25519_CAPABILITY_VERIFIED=false), gerçek PostgreSQL SKIP LOCKED ve canlı SEC EDGAR/NBBO akışları hâlâ EXTERNAL_DATA_REQUIRED / NOT_VERIFIED_ON_LIVE_PG_HSM statüsündedir.`,
      '',
      '## 1. Statik Denetim Bulguları (P0-01 – P0-10 & P1-01 – P1-04)',
      '',
      '| Öncelik | ID | Sınıf | Şartname Yeri | Konu | Denetim Kanıtı | İnceleme Durumu |',
      '|---|---|---|---|---|---|---|',
      ...CRITICAL_ISSUES.map((issue) => {
        const done = verifiedIssueIds.includes(issue.id);
        const status = done
          ? 'STATİK_DOĞRULANDI'
          : issue.priority === 'P1' && !p0Cleared
          ? 'P0_KİLİDİ_BEKLİYOR'
          : 'AÇIK';
        return `| ${issue.priority} | ${issue.id} | ${issue.classifications.join(' / ')} | ${issue.sections.join(', ')} | ${issue.title} | ${issue.auditEvidenceStatus} | ${status} |`;
      }),
      '',
      '### Kritik Konular Normatif Düzeltme ve Yama Özeti',
      '',
      ...CRITICAL_ISSUES.flatMap((issue) => [
        `#### ${issue.id} (${issue.priority}) — ${issue.title}`,
        `- **Sınıf:** ${issue.classifications.join(', ')}`,
        `- **Kanıt Durumu:** ${issue.auditEvidenceStatus}`,
        `- **Şartnamede İlgili Yer:** ${issue.sections.join(', ')}`,
        `- **Tespit:** ${issue.currentSpecProblem}`,
        `- **Normatif Düzeltme / Yama:** ${issue.normativeFix}`,
        ...(issueNotes[issue.id]?.trim()
          ? [`- **İnceleme Notu:** ${issueNotes[issue.id].trim()}`]
          : []),
        '',
      ]),
      '## 2. Genel Uygulama Durumu Matrisi (12 Katman)',
      '',
      '| Katman | Belge & Prototip Durumu | Gerçek Uygulama Durumu | Referanslar |',
      '|---|---|---|---|',
      ...GENERAL_IMPLEMENTATION_STATUS.map(
        (row) =>
          `| ${row.layer} | ${row.specStatus} | ${row.actualImplementationStatus} | ${row.relatedRefs} |`
      ),
      '',
      '## 3. Açık Kararlar Kayıt Defteri (ODR-01 – ODR-18)',
      '',
      '> **Kural:** PROJECT_OWNER onayı olmayan hiçbir `null` eşik tahmini değerle doldurulmaz (`null == LOCKED`).',
      '',
      '| Karar ID | Konu | Yetkili Mercii | Durum / Seçim | Kilitli Null Alanlar |',
      '|---|---|---|---|---|',
      ...ODR_RECORDS.map((odr) => {
        const st = decisions[odr.id];
        const chosen = odr.options.find((o) => o.id === st?.selectedOptionId);
        const statusText = chosen
          ? `TASLAK SEÇİM: ${chosen.label}${st?.ownerNote ? ` (${st.ownerNote})` : ''}`
          : 'KARAR_BEKLİYOR (null == LOCKED)';
        return `| ${odr.id} (${odr.tag}) | ${odr.title} | ${odr.decisionAuthority} | ${statusText} | ${odr.lockedNullFields.join(', ')} |`;
      }),
      '',
      '## 4. Ana Şartname Operasyonel Kuralları (Bölüm 88–90)',
      '',
      ...OPERATIONAL_RULES.map(
        (r) =>
          `${r.number}. **${r.title}** (${r.specRef} · ${r.classification}): ${r.ruleStatement} *Denetim:* ${r.enforcementCheck}`
      ),
      '',
    ];

    return lines.join('\n');
  }, [verifiedIssueIds, issueNotes, decisions]);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(markdownReport);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      setCopied(false);
    }
  };

  const handleDownload = () => {
    const blob = new Blob([markdownReport], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = 'ARFEZ_AI_v7.1_Denetim_ve_ODR_Paketi.md';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  };

  const triggerStaticDownload = (href: string, filename: string) => {
    const link = document.createElement('a');
    link.href = href;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  const handleDownloadFullSpec = () => {
    triggerStaticDownload('/ARFEZ_AI_v7.1.md', 'ARFEZ_AI_v7.1.md');
  };

  const handleDownloadCoreZip = () => {
    triggerStaticDownload('/arfez_python_core_ve_test_paketi.zip', 'arfez_python_core_ve_test_paketi.zip');
  };

  const handleDownloadWorkspaceZip = () => {
    triggerStaticDownload('/arfez_tum_calismalar_v71_haric.zip', 'arfez_tum_calismalar_v71_haric.zip');
  };

  const patchedSpecSections = [
    {
      section: '79A.2 & 79A.4',
      issue: 'P1 / ODR-04',
      change: '79A.2 Profit Ratchet iki bağımsız if yerine if/elif/else ile tek eşik dalına alındı; 79A.4 içine TRIM_FRACTIONAL_LOTS_ENABLED=true şartlı Dal B (lot_step, Decimal) formülü eklendi (null == LOCKED).',
    },
    {
      section: '80A.2 & 80A.6',
      issue: 'P0-01 / P1-02',
      change: 'Yaşam döngüsü SatDecision → OrderIntent → FillEvent → PositionState update olarak yazıldı; BROKER_EVENT_SEQ_SCOPE="ORDER_INTENT", INITIAL_ORDER_INTENT_STATUSES, reject_order_intent(), AK-08 apply_fill_adjustment() ve 36 alanlı PositionState kontratı eklendi.',
    },
    {
      section: 'EK-G.1',
      issue: 'P0-03',
      change: 'filter_pit_records / extract_pit_series varsayılanı strict=True yapıldı; eksik/bozuk available_at sessizce atlanmaz.',
    },
    {
      section: 'EK-G.2',
      issue: 'P0-01 / P0-09 / P1-02',
      change: '36 alan/sütunlu PositionState, ON CONFLICT DO UPDATE (sıfır INSERT OR REPLACE), INITIAL_ORDER_INTENT_STATUSES, BROKER_EVENT_SEQ_SCOPE="ORDER_INTENT", AK-08 apply_fill_adjustment() (BUSTED/CORRECTED + CLOSED yeniden açma) ve audit_trail eklendi.',
    },
    {
      section: 'EK-G.3',
      issue: 'P0-01 / P0-05 / P0-09 / P1-01',
      change: 'SellEngine.evaluate() 31/33 kanonik SatDecision alanı üretecek şekilde hizalandı (yan etkisiz), compute_spread_avg() strict=True fail-closed + allow_range_proxy=False korundu.',
    },
    {
      section: 'EK-G.4b',
      issue: 'P0-02 / P1-04',
      change: 'PaperTradingGate.can_unlock_live() persistent_store_verified=True ve 6 null==LOCKED eşik kontrolü olmadan PASS üretmez.',
    },
    {
      section: 'EK-G.4c',
      issue: 'P0-01 / P1-02 / P1-03',
      change: 'build_sat_audit_event() (34 payload + 2 SHA-256 = 36 alan), BUSTED/CORRECTED akışında apply_fill_adjustment() entegrasyonu ve get_by_position_id() kapatılmış pozisyon yeniden açma desteği eklendi.',
    },
    {
      section: 'EK-F & config/thresholds.yaml',
      issue: 'P0-04 / ODR-01..18',
      change: '530 satırlık bağımsız config/thresholds.yaml SSOT dosyası ve arfez/core/config_loader.py null == LOCKED + 8/8 güvenlik kilidi parity testleri (5/5 PASS) oluşturuldu.',
    },
    {
      section: 'arfez/core/ & tests/',
      issue: 'P0-01..P1-04 / EK-O.2 / P7',
      change: '15 Python modülü + 4 test paketi kuruldu; `python3 -m tests.run_all_tests` ile 104/105 PASSED (46/47 EK-G.5 + 5/5 SSOT/PIT/77A/AK-08 + 40/40 AK-40 + 13/13 Priority 7; beklenen ODR-03=1).',
    },
    {
      section: 'Bölüm 88–90 & Raporlar',
      issue: 'P0-07 / ODR-12',
      change: 'A1–A5, A-GITHUB, GITHUB_2 & A0 çapraz denetimi reports/AGENT_CROSS_AUDIT_REPORT.md ve VERIFICATION_EVIDENCE.json olarak üretildi (NOT_INDEPENDENT_PROVIDER; canlı HSM/PG/SEC EXTERNAL_DATA_REQUIRED).',
    },
  ];

  return (
    <div className="space-y-6">
      {/* Direct Patched ARFEZ_AI_v7.1.md Download & Verification */}
      <section className="bg-white border border-slate-200 rounded-lg p-5 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <h1 className="text-xl font-semibold text-slate-900 tracking-tight">
              Güncellenmiş ARFEZ_AI_v7.1.md (Tam Dosya) ve Yama Doğrulaması
            </h1>
            <p className="text-xs text-slate-600 mt-1 max-w-3xl leading-relaxed">
              Tüm normatif güncellemeler çalışma alanındaki <span className="font-mono font-medium text-slate-900">ARFEZ_AI_v7.1.md</span>, <span className="font-mono font-medium text-slate-900">config/thresholds.yaml</span> ve <span className="font-mono font-medium text-slate-900">arfez/core/</span> paketine işlendi (Python 3.11 CLI: 104/105 PASS — 40/40 AK + 13/13 P7 + 5/5 SSOT/PIT/AK-08 + 46/47 EK-G.5). Canlı broker, donanım HSM, PostgreSQL SKIP LOCKED ve canlı SEC/NBBO verileri dış ortam sınırında tutulur.
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={handleDownloadCoreZip}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 whitespace-nowrap shrink-0"
              title="arfez/, config/, tests/, reports/ (26 dosya — ARFEZ_AI_v7.1.md hariç)"
            >
              <Archive className="w-3.5 h-3.5" />
              Python + YAML + Test ZIP İndir
            </button>
            <button
              type="button"
              onClick={handleDownloadWorkspaceZip}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 whitespace-nowrap shrink-0"
              title="Panel + Python + YAML + Test + Raporlar (44 dosya — ARFEZ_AI_v7.1.md hariç)"
            >
              <Archive className="w-3.5 h-3.5" />
              Tüm Çalışmalar ZIP (v7.1 Hariç)
            </button>
            <button
              type="button"
              onClick={handleDownloadFullSpec}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-emerald-700 text-white rounded-md hover:bg-emerald-800 whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              Güncel ARFEZ_AI_v7.1.md İndir
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left border-collapse text-xs">
            <thead>
              <tr className="border-b border-slate-200 text-slate-500">
                <th className="py-2 pr-4 font-semibold">Bölüm</th>
                <th className="py-2 px-4 font-semibold">Bulgu</th>
                <th className="py-2 pl-4 font-semibold">ARFEZ_AI_v7.1.md İçindeki Güncelleme</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200">
              {patchedSpecSections.map((item) => (
                <tr key={item.section} className="hover:bg-slate-50">
                  <td className="py-2 pr-4 font-mono font-medium text-slate-900 whitespace-nowrap">
                    {item.section}
                  </td>
                  <td className="py-2 px-4 font-mono text-slate-700 whitespace-nowrap">
                    {item.issue}
                  </td>
                  <td className="py-2 pl-4 text-slate-700">{item.change}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="bg-white border border-slate-200 rounded-lg p-5">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-200">
          <div>
            <h2 className="text-lg font-semibold text-slate-900 tracking-tight">
              Şartname Denetim Özeti ve ODR Teslimat Paketi
            </h2>
            <p className="text-sm text-slate-600 mt-1">
              Mevcut P0/P1 doğrulamalarınızı, 12 katmanlı uygulama durumunu, 18 ODR karar durumunu ve 6 operasyonel kuralı tek bir Markdown teslimatında dışa aktarın.
            </p>
          </div>

          <div className="flex items-center gap-2 shrink-0">
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 px-3.5 py-2 text-xs font-medium bg-white border border-slate-300 text-slate-800 rounded-md hover:bg-slate-50 whitespace-nowrap shrink-0"
            >
              {copied ? <Check className="w-3.5 h-3.5 text-emerald-700" /> : <Copy className="w-3.5 h-3.5" />}
              {copied ? 'Kopyalandı' : 'Markdown Kopyala'}
            </button>
            <button
              type="button"
              onClick={handleDownload}
              className="inline-flex items-center gap-1.5 px-4 py-2 text-xs font-medium bg-slate-900 text-white rounded-md hover:bg-slate-800 whitespace-nowrap shrink-0"
            >
              <Download className="w-3.5 h-3.5" />
              Denetim Paketi İndir
            </button>
          </div>
        </div>

        <pre className="mt-4 bg-slate-950 text-slate-100 rounded-md p-5 text-xs font-mono leading-relaxed overflow-x-auto max-h-[640px] overflow-y-auto whitespace-pre-wrap">
          {markdownReport}
        </pre>
      </section>
    </div>
  );
}
