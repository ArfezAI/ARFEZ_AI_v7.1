/**
 * Typed client for ARFEZ AI v7.1 Python backend (/api/*).
 * Falls back honestly (throws / returns error) when backend is unreachable;
 * never fabricates live prices or fake provider readiness.
 */

const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '');

async function apiRequest<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      'Content-Type': 'application/json',
      ...(init?.headers ?? {}),
    },
  });
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(body?.detail || body?.error || `HTTP ${res.status}`);
  }
  return body as T;
}

export interface HealthResponse {
  status: string;
  stage: string;
  canonical_python_root: string;
  config_hash: string;
  locks_verified: boolean;
  live_execution_allowed: boolean;
  auto_execute_default: boolean;
  database_mode: string;
}

export interface ConfigLocksResponse {
  source_path: string;
  config_hash: string;
  immutable_security_locks: Record<string, boolean>;
  null_policy: string;
  live_execution_allowed: boolean;
}

export interface ManifestCheckItem {
  agent_id: string;
  prompt_file: string;
  exists: boolean;
  expected_sha256: string;
  actual_sha256: string | null;
  sha256_match: boolean;
}

export interface ManifestVerificationResponse {
  manifest_version: string;
  dispatch_mode: string;
  auto_orchestration: string;
  all_prompt_hashes_verified: boolean;
  checks: ManifestCheckItem[];
}

export interface DataProviderStatus {
  provider_name: string;
  domain: string;
  requires_license: boolean;
  configured: boolean;
  status: string;
  detail: string;
}

export interface DataProvidersResponse {
  providers: DataProviderStatus[];
  live_feeds_verified: boolean;
}

export interface PortfolioSummaryResponse {
  database_mode: string;
  postgres_migration_file: string;
  position_count: number;
  positions: Array<{
    position_id: string;
    symbol: string;
    entry_price: number;
    current_quantity: number;
    initial_quantity: number;
    current_stop: number;
    status: string;
    realized_pnl: number;
  }>;
  cash_ledger_balance_usd: number;
  table_counts: Record<string, number>;
  audit_chain: { valid: boolean; row_count: number; head_hash?: string };
  live_execution_allowed: boolean;
}

export interface PaperGateResponse {
  signal_count: number;
  target_signals: number;
  avg_quality: number | null;
  ef_observed_count: number;
  avg_ef: number | null;
  can_unlock_live: boolean;
  reason: string;
  live_execution_allowed: boolean;
}

export interface RotationStatusResponse {
  module: string;
  enable_capital_rotation: boolean;
  status: string;
  note: string;
}

export interface ArchivedReportMeta {
  report_id: string;
  agent_id: string;
  workflow_mode: string;
  report_filename: string;
  prompt_manifest_version: string;
  prompt_sha256: string;
  content_sha256: string;
  created_at: string;
}

export interface AgentReportsListResponse {
  storage_mode: string;
  dispatch_mode: string;
  auto_orchestration: string;
  count: number;
  reports: ArchivedReportMeta[];
}

export interface ArchiveReportResponse {
  status: string;
  report_id: string;
  prompt_sha256_verified: boolean;
  content_sha256: string;
  report_filename?: string;
}

export interface DispatchPacketResponse {
  dispatch_mode: string;
  auto_orchestration: string;
  normative_authority: string;
  manifest_version: string;
  workflow_mode: string;
  agent_id: string;
  expected_output_filename: string;
  verified_prompt: {
    agent_id: string;
    prompt_file: string;
    prompt_sha256: string;
  };
  archived_inputs_same_day: Array<{
    report_id: string;
    agent_id: string;
    report_filename: string;
    content_sha256: string;
  }>;
}

export const arfezApi = {
  getHealth: () => apiRequest<HealthResponse>('/api/health'),
  getConfigLocks: () => apiRequest<ConfigLocksResponse>('/api/config/locks'),
  getManifest: () => apiRequest<ManifestVerificationResponse>('/api/governance/manifest'),
  getRotationStatus: () => apiRequest<RotationStatusResponse>('/api/rotation/status'),
  getDataProviders: () => apiRequest<DataProvidersResponse>('/api/data/providers'),
  getPortfolio: () => apiRequest<PortfolioSummaryResponse>('/api/portfolio'),
  getPaperGate: () => apiRequest<PaperGateResponse>('/api/paper/gate'),
  listAgentReports: (agentId?: string) =>
    apiRequest<AgentReportsListResponse>(
      agentId ? `/api/agents/reports?agent_id=${encodeURIComponent(agentId)}` : '/api/agents/reports'
    ),
  archiveAgentReport: (payload: {
    agent_id: string;
    workflow_mode: 'MOD_1_SPEC_REVIEW' | 'MOD_2_INVESTMENT_ANALYSIS';
    report_filename: string;
    content_markdown: string;
  }) =>
    apiRequest<ArchiveReportResponse>('/api/agents/reports', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
  buildDispatchPacket: (payload: {
    agent_id: string;
    workflow_mode: 'MOD_1_SPEC_REVIEW' | 'MOD_2_INVESTMENT_ANALYSIS';
    date_utc?: string;
    a0_phase?: 'DISPATCH' | 'FINAL';
  }) =>
    apiRequest<DispatchPacketResponse>('/api/agents/dispatch', {
      method: 'POST',
      body: JSON.stringify(payload),
    }),
};
