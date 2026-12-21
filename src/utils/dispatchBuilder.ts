import {
  AGENT_PIPELINE,
  AgentId,
  LOCK_ROWS,
  PORTFOLIO_ANOMALIES,
  PORTFOLIO_SNAPSHOT,
  SESSION_MANIFEST,
  TEST_EVIDENCE_SUMMARY,
  WATCHLIST_40,
} from '../data/arfezSession';

function buildSymbolsBlock(): string {
  return WATCHLIST_40.map((s) => {
    const flags: string[] = [];
    if (!s.priceGatePass) flags.push('FAIL_MIN_PRICE_$5');
    if (s.etfSeparated) flags.push('ETF_AK06_SEPARATE');
    if (s.priceUsd > PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore) flags.push('1_LOT_EXCEEDS_7PCT_CAP');
    return `${String(s.index).padStart(2, '0')}. ${s.symbol.padEnd(5, ' ')} | $${s.priceUsd.toFixed(2).padStart(7, ' ')} | ${s.exchange} | ${s.companyName}${flags.length ? ` | [${flags.join(', ')}]` : ''}`;
  }).join('\n');
}

function buildPortfolioBlock(): string {
  const p = PORTFOLIO_SNAPSHOT;
  return [
    `VERİ TARİHİ: ${p.dataDateLabel} (asof_date: ${SESSION_MANIFEST.asof_date}, decision_time_utc: ${SESSION_MANIFEST.decision_time_utc})`,
    `PORTFÖY TOPLAM DEĞERİ: $${p.totalValueUsd.toFixed(2)} (Haftalık: +$${p.weeklyPnlUsd.toFixed(2)} / +%${p.weeklyPnlPct.toFixed(2)})`,
    `NAKİT — USD: $${p.cashUsd.toFixed(2)} (%${((p.cashUsd / p.totalValueUsd) * 100).toFixed(2)})`,
    `NAKİT — TRY: ₺${p.cashTry.toFixed(2)} [UNIVERSE_EXCLUDED: TRY]`,
    `POZİSYON 1 — GOOGL (US / USD): Toplam $${p.googl.totalValueUsd.toFixed(2)} (%${((p.googl.totalValueUsd / p.totalValueUsd) * 100).toFixed(2)}) | Güncel Fiyat: $${p.googl.unitPriceUsd.toFixed(2)} | Türetilen Adet: ~${p.googl.impliedShares.toFixed(4)} (Ekrandaki belirsiz etiket: "${p.googl.strayLabel}") | Ortalama Maliyet: NOT_PROVIDED | Sınıf: NOT_PROVIDED [UYARI: %13,31 > %10 Core Tavanı]`,
    `POZİSYON 2 — ASELS (BIST / TRY) [UNIVERSE_EXCLUDED]: 39 ADET | Alış Tarihi: ${p.asels.purchaseDate} | Toplam Alış Bedeli: ₺${p.asels.totalCostTry.toFixed(2)} (Ort. Maliyet: ₺${p.asels.avgCostTry.toFixed(2)}) | Güncel Fiyat: ₺${p.asels.unitPriceTry.toFixed(2)} | Toplam Değer: ₺${p.asels.totalValueTry.toFixed(2)} | Raporlanan K/Z: -₺897,23 (-%6,12) | Hesaplanan K/Z: ₺${p.asels.computedPnlTry.toFixed(2)} (${p.asels.computedPnlPct.toFixed(2)}%) [Fark: ₺${p.asels.pnlDiffTry.toFixed(2)}] | Kalan USD Karşılığı: $${p.asels.residualUsdInTotal.toFixed(2)} (~%${((p.asels.residualUsdInTotal / p.totalValueUsd) * 100).toFixed(2)}) | Dolaylı USD/TRY (INFERRED): ~${p.asels.impliedUsdTryRate.toFixed(3)}`,
    `RİSK / TAVAN REFERANSLARI (config/thresholds.yaml — $2.156,05 bazlı): %7 Non-Core Tavan = $${p.caps.maxPositionUsdNonCore.toFixed(2)} | %10 Core Tavan = $${p.caps.maxPositionUsdCore.toFixed(2)} | %1 İşlem Riski = $${p.caps.singleTradeRiskUsd.toFixed(2)} | %0,5 Cold Start Riski = $${p.caps.coldStartRiskUsd.toFixed(2)} | %25 Sektör Tavanı = $${p.caps.maxSectorUsd.toFixed(2)} | Haftalık KS Eşiği = -%10`,
  ].join('\n');
}

export function buildAgentEnvelope(
  agentId: AgentId,
  priorReports: Partial<Record<AgentId, string>>
): string {
  const meta = AGENT_PIPELINE.find((a) => a.id === agentId)!;
  const embeddedPrior = meta.requiredPriorReports.map((reqId) => {
    const content = priorReports[reqId]?.trim();
    if (content) {
      return `### GÖMÜLÜ ÖNCEKİ UZMAN RAPORU — ${reqId}\n\`\`\`markdown\n${content}\n\`\`\``;
    }
    return `### ÖNCEKİ UZMAN RAPORU — ${reqId}\n**DURUM:** \`MISSING_INPUT_REPORT: ${reqId}\` *(Bu rapor henüz PROJECT_OWNER tarafından sağlanmadı. Eksik veriyi uydurma; ilgili bağımlı hesaplamaları \`PARTIALLY_COMPLETED\` / \`DATA_UNAVAILABLE\` olarak işaretle.)*`;
  });

  return `# ARFEZ AI v7.1 — AGENT TASK ENVELOPE (${agentId} · ${meta.role})

- **workflow_mode:** \`${SESSION_MANIFEST.workflow_mode}\`
- **analysis_id:** \`${SESSION_MANIFEST.analysis_id}\`
- **session_id:** \`${SESSION_MANIFEST.session_id}\`
- **report_date_trt:** \`${SESSION_MANIFEST.report_date_trt}\`
- **asof_date:** \`${SESSION_MANIFEST.asof_date}\` *(Son NYSE kapanışı: 2026-12-18 Cuma)*
- **decision_time_utc:** \`${SESSION_MANIFEST.decision_time_utc}\`
- **agent_id:** \`${agentId}\`
- **runtime_provider / runtime_model:** \`NOT_PROVIDED (Kendi oturumunda bildir)\`
- **canonical_spec:** \`${SESSION_MANIFEST.canonical_spec_version}\` (SHA-256: \`${SESSION_MANIFEST.canonical_spec_sha256}\`)
- **expected_output_file:** \`${meta.targetFile}\`
- **execution_mode:** \`${SESSION_MANIFEST.execution_mode}\` (\`LIVE_EXECUTION_ALLOWED = false\`, \`AUTO_EXECUTE_DEFAULT = false\`)
- **portfolio_input_status:** \`${SESSION_MANIFEST.portfolio_input_status}\`
- **missing_data_policy:** \`DATA_UNAVAILABLE / WAIT("DATA_QUALITY") — eksik OHLCV, ADV, NBBO, bilanço veya önceki rapor asla uydurulmaz.\`

## 1. MERKEZİ VERİ PAKETİ (Bölüm 89.5 — Doğrudan Gömülü)
- **Kesim:** \`asof_date = 2026-12-20\` / \`decision_time_utc = 2026-12-20T21:12:00Z\`
- **Kaynaklar:** Kullanıcı portföy anlık görüntüsü (21.12.2026 00:12 TRT) + kamuya açık web borsa doğrulaması (20.12.2026)
- **Eksik / Canlı Olmayan Alanlar:** 252G PIT OHLCV, 20G ADV ($20M kapısı), L1 NBBO/Spread, ATR(14), ADX(14), SEC EDGAR XBRL \`available_at\`, bilanço takvimi -> **\`DATA_UNAVAILABLE\`**
- **quality_status:** Fiyat noktaları = \`UNKNOWN\` (kaynak/zaman damgası belirtilmedi); Borsa eşleştirmeleri = \`VALID\` (kamuya açık web); Canlı OHLCV = \`MISSING\`
- **GROK_NEWS_RESEARCH:** \`NOT_PROVIDED\`

## 2. KULLANICI PORTFÖYÜ (Gerçek Döküm — Doğrudan Gömülü)
\`\`\`text
${buildPortfolioBlock()}
\`\`\`

## 3. ARAŞTIRILACAK 40 HİSSENİN TAM LİSTESİ (40/40 Doğrulandı · 0 Tekrar · 0 Boş)
\`\`\`text
${buildSymbolsBlock()}
\`\`\`

**Önemli Ön-Kapı Bulguları:**
- **\`MIN_PRICE_USD ($5,00)\` İhlali (2 Sembol):** \`ACHR\` ($2.98), \`TE\` ($0.72)
- **\`AK-06\` ETF Ayrımı (1 Sembol):** \`EMXC\` (iShares MSCI EM ex China ETF)
- **\`UNIVERSE_EXCLUDED\` (Portföy İçi):** \`ASELS\` (BIST / TRY), \`₺0,43\` nakit
- **Tam Lot / %7 Tavan Uyarısı (5 Sembol):** \`MU\` ($804.22), \`CLS\` ($245.42), \`ITT\` ($229.15), \`COF\` ($171.65), \`CRM\` ($158.40) -> 1 tam hisse > $150.92 (%7 tavan; ODR-04 kesirli lot \`null == LOCKED\`)

${embeddedPrior.length > 0 ? `## 4. ZORUNLU ÖNCEKİ UZMAN RAPORLARI\n\n${embeddedPrior.join('\n\n')}\n` : '## 4. ZORUNLU ÖNCEKİ UZMAN RAPORLARI\n- Önceki rapor zorunluluğu yok (ilk halka / bağımsız araştırma adımı).\n'}
## 5. GÖREV KAPSAMI, YASAKLAR VE TESLİM STANDARDI
1. **Yapacağı (${agentId}):** ${meta.summary}
2. **Yapmayacağı (Bölüm 88.3 Sınırı):** ${meta.forbidden}
3. **Teslim Standardı:** \`Bölüm 90\` **13 bölümlü** teslim formatı ve **9 zorunlu durum etiketi** (\`CANONICAL_RULE\`, \`SPEC_CONFLICT\`, \`SPEC_GAP\`, \`OWNER_DECISION_REQUIRED\`, \`DATA_UNAVAILABLE\`, \`RUNTIME_UNVERIFIED\`, \`TEST_NOT_RUN\`, \`VERIFIED\`, \`NOT_VERIFIED\`).
4. **Ufuk Kuralı:** \`1D / 5D / 20D\` kanonik ufukları ile \`3M\` (\`NON_CANONICAL_HORIZON\`) kesinlikle ayrılır; içsel değer ≠ 3M fiyat beklentisi.
5. **Kilit Kuralı:** \`LIVE_EXECUTION_ALLOWED = false\`, \`null == LOCKED\`. Tüm \`OWNER_DECISION_REQUIRED\` maddelerini değiştirme.
`;
}

export function buildA0FullReport(priorReports: Partial<Record<AgentId, string>>): string {
  const receivedAgents = AGENT_PIPELINE.filter((a) => Boolean(priorReports[a.id]?.trim())).map((a) => a.id);
  const missingCore = ['A1', 'A2', 'A3', 'A4', 'A5'].filter((id) => !priorReports[id as AgentId]?.trim());

  const workflowStatus =
    receivedAgents.length === 0 ? 'TASKS_NOT_ASSIGNED' : missingCore.length > 0 ? 'PARTIALLY_RECEIVED' : 'READY_FOR_OWNER_REVIEW';

  const lockRowsMd = LOCK_ROWS.map(
    (l) => `| \`${l.param}\` | ${l.group} | \`${l.specValue}\` | ${l.staticReview} | ${l.runtimeEvidence} |`
  ).join('\n');

  const anomaliesMd = PORTFOLIO_ANOMALIES.map(
    (a) => `- **\`${a.id}\` · \`${a.code}\` (${a.severity}):** ${a.title} — ${a.detail} *(${a.specRef})*`
  ).join('\n');

  const symbolsMd = WATCHLIST_40.map(
    (s) =>
      `| ${String(s.index).padStart(2, '0')} | \`${s.symbol}\` | ${s.companyName} | ${s.exchange} | $${s.priceUsd.toFixed(2)} | %${((s.priceUsd / PORTFOLIO_SNAPSHOT.totalValueUsd) * 100).toFixed(2)} | ${s.priceGatePass ? 'GEÇTİ' : 'RED (<$5)'} | ${s.etfSeparated ? 'ETF (AK-06)' : s.priceUsd > PORTFOLIO_SNAPSHOT.caps.maxPositionUsdNonCore ? '1 lot > %7' : 'OK (Fiyat bazlı)'} | \`DATA_UNAVAILABLE\` |`
  ).join('\n');

  return `# ARFEZ AI v7.1 — A0 GOOGLE AI_3 RAPORU (MOD 2 — INVESTMENT_ANALYSIS · GÖREV DAĞITIMI)

- **Hedef Rapor Dosyası:** \`${SESSION_MANIFEST.target_report_file}\` *(Sohbet/panel içi Markdown teslimi; GitHub'a yazılmadı)*
- **Çalışma Mimarisi & Dağıtım:** \`MULTI_AGENT_SPECIALIST_MODEL\` · \`MANUAL_AGENT_DISPATCH\` *(Otomatik orkestrasyon \`DISABLED\`)*
- **Nihai Normatif Otorite:** \`PROJECT_OWNER\` *(A0 raporu Proje Sahibi onayı yerine geçmez ve \`AL/SAT\` emri üretmez)*
- **Oturum & Analiz Kimliği:** \`session_id = ${SESSION_MANIFEST.session_id}\` · \`analysis_id = ${SESSION_MANIFEST.analysis_id}\`
- **Zaman & Kesit Alanları:** \`report_date_trt = ${SESSION_MANIFEST.report_date_trt}\` · \`asof_date = ${SESSION_MANIFEST.asof_date}\` · \`decision_time_utc = ${SESSION_MANIFEST.decision_time_utc}\`
- **Kanonik Şartname:** \`${SESSION_MANIFEST.canonical_spec_version}\` *(Öncelik 2 — yerel salt okunur; SHA-256: \`${SESSION_MANIFEST.canonical_spec_sha256}\`)*
- **Aktif A0 Promptu:** GitHub \`main/PROMPT_GOOGLE_AI_3.md\` *(534 satır · SHA-256: \`${SESSION_MANIFEST.prompt_github_sha256}\` — yerel 378 satırlık kopyadan güncel)*
- **İş Akışı Durumu (\`Workflow Status\`):** \`${workflowStatus}\` *(Alınan uzman raporları: ${receivedAgents.length ? receivedAgents.join(', ') : 'YOK'} · Eksik çekirdek raporlar: ${missingCore.length ? missingCore.join(', ') : 'YOK'})*

> **KRİTİK YETKİ UYARISI (Bölüm 88.1 & §1-B):** Kullanıcı "mantıklı olan alım sinyali veren varsa aldırt" talebinde bulunmuştur. Ancak \`LIVE_EXECUTION_ALLOWED = false\`, \`AUTO_EXECUTE_DEFAULT = false\` kilitlidir ve **A0 — Google AI_3 kendi başına \`AL / SAT / HOLD / WATCH / TRIM / EXIT\` kararı üretmez.** Gerçek 252G OHLCV, 20G ADV ($20M), NBBO spread, bilanço takvimi ve \`A1 → A2 → A3 → A4 → A5\` uzman raporları olmadan alım yapılması **şartname ihlalidir (\`WAIT("DATA_QUALITY")\`)**.

## 7.1. Oturum, Merkezi Veri Paketi ve PIT / Mod Özeti
- **Aktif Mod & Kapsam:** \`MOD 2 — INVESTMENT_ANALYSIS\` · 40 izleme sembolü (\`40/40\`, 0 tekrar, 0 boş) + kullanıcı portföyü (\`21.12.2026 TR 00:12\`)
- **Merkezi Veri Paketi (\`Bölüm 89.5\`):**
  - **Kesim:** \`asof_date = 2026-12-20\` (\`${SESSION_MANIFEST.last_nyse_close_note}\`)
  - **Kaynaklar:** Kullanıcı portföy bildirimi + kamuya açık web borsa doğrulaması (20.12.2026)
  - **Para Birimi:** \`USD\` (izleme listesi + GOOGL + $1.600,35 nakit) ve \`TRY\` (ASELS + ₺0,43 nakit — \`UNIVERSE_EXCLUDED\`)
  - **Kalite Durumu:** Fiyat noktaları = \`UNKNOWN\` (kaynak/timestamp belirtilmemiş), Borsa kodları = \`VALID\`, Canlı OHLCV / ADV / NBBO / SEC XBRL = \`MISSING\` (\`DATA_UNAVAILABLE\`)
  - **Kesim Eşitliği:** \`UYGULANMADI\` *(henüz uzman raporu teslim alınmadı)*
- **PIT & Zaman Kontrolü:** \`available_at <= 2026-12-20T21:12:00Z\` kuralı aktiftir; kullanıcı fiyat listesinde \`available_at\` ve \`published_at\` eksik olduğundan PIT doğrulaması \`NOT_VERIFIED\` durumundadır.

## 7.2. Portföy Ön-Denetimi, Tespit Edilen Anomaliler ve 40 Sembol Doğrulama
\`\`\`text
${buildPortfolioBlock()}
\`\`\`

### Tespit Edilen Çelişki, Kapı ve Veri Eksikliği Kayıtları
${anomaliesMd}

### 40 Sembol Ön-Kapı Tablosu (\`MIN_PRICE_USD = $5,00\` · \`AK-06 ETF\` · \`%7 Non-Core Tavan = $150,92\`)
| # | Sembol | Şirket / Fon | Borsa | Fiyat ($) | 1 Lot / Portföy | Fiyat Kapısı ($5) | Ek Kontrol | ADV / OHLCV / PIT |
|---:|---|---|---|---:|---:|---|---|---|
${symbolsMd}

## 7.3. Üç Katmanlı Kilit ve Statik vs Runtime Doğrulama Tablosu (§2.1)
| Parametre / Kilit | Grup | Şartname Değeri (\`ARFEZ_AI_v7.1.md\`) | Statik Kod/Config İncelemesi | Test & Runtime Kanıtı |
|---|---|---|---|---|
${lockRowsMd}

- **Tekrar Üretilebilir Yerel Test Kanıtı (\`VERIFICATION_EVIDENCE.json\`):** \`${TEST_EVIDENCE_SUMMARY.command}\` · \`${TEST_EVIDENCE_SUMMARY.timestampUtc}\` · **${TEST_EVIDENCE_SUMMARY.passed}/${TEST_EVIDENCE_SUMMARY.total} GEÇTİ** (\`1\` bilinen ODR-03 kalibrasyon farkı, \`0\` beklenmeyen hata; kapsam: \`${TEST_EVIDENCE_SUMMARY.scope}\`).
- **Erteli / Canlı Olmayan Kapsam:** ${TEST_EVIDENCE_SUMMARY.deferredExternal.join('; ')}.

## 7.4. Faz 1 — GÖREV DAĞITIMI (\`MOD 2\` 7 Adımlı Zincir)
Manuel görev sırası: **\`A0\` (Başlangıç) → \`A1\` → \`A2\` (\`A1\` gömülü) → \`A3\` (\`A1–A2\` gömülü) → \`A4\` (\`A1–A3\` gömülü) → \`A5\` (\`A1–A4\` gömülü) → \`A0\` (Çapraz Denetim & 10 Bölümlü Birleşik Rapor)** *(isteğe bağlı \`A-GITHUB\` ve \`GITHUB_2\` yalnız veri/kod kanıtı gerektiğinde eklenir)*.

> Her uzman için tam gerçek veriler ve varsa önceki uzman raporları **doğrudan gömülü** kopyalanabilir zarflar paneldeki **“A1–A5 Görev Dağıtımı”** sekmesindedir.

## 7.5. Bölüm 90 Durum Etiketleri Özeti ve Sonraki Adım
- **Aktif Etiketler:** \`CANONICAL_RULE\` · \`OWNER_DECISION_REQUIRED\` · \`DATA_UNAVAILABLE\` · \`RUNTIME_UNVERIFIED\` · \`NOT_VERIFIED\` · \`VERIFIED\` *(yalnız borsa kotasyonu web doğrulaması ve yerel mock test suite için)*
- **PROJECT_OWNER İçin İlk Adım:**
  1. **A1** görev zarfını ayrı bir Google AI Studio / Gemini oturumuna kopyalayıp çalıştırın (\`YYYYMMDD_A1_REPORT.md\`).
  2. Gelen \`A1\` raporunu paneldeki **“A1–A5 Görev Dağıtımı”** sekmesine yapıştırarak \`A2\` zarfını otomatik doldurun; aynı şekilde \`A3 → A4 → A5\` zincirini tamamlayın.
  3. İsteğe bağlı olarak \`GOOGL\` adet/ortalama maliyetini, \`"16.11"\` etiketinin anlamını ve \`ASELS\` ₺19,27 farkını netleştirin; **\`ACHR\`** ve **\`TE\`** için $5 kapısı altı nedeniyle evren dışı bırakma onayınızı verin.
`;
}
