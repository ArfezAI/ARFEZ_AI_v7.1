export type UpdateClassification = 'HATA' | 'EKSİK' | 'KARAR BEKLİYOR' | 'DOĞRULANAMADI';

export type PriorityLevel = 'P0' | 'P1';

export type SimulatorKey =
  | 'decision_fill_separation'
  | 'live_security_gate'
  | 'pit_guard'
  | 'spread_segregation'
  | 'trim_ledger'
  | 'schema_integrity'
  | 'paper_gate_null_lock';

export interface CriticalSpecIssue {
  id: string;
  priority: PriorityLevel;
  title: string;
  sections: string[];
  classifications: UpdateClassification[];
  auditEvidenceStatus: string;
  relatedOdrs: string[];
  summary: string;
  currentSpecProblem: string;
  normativeFix: string;
  acceptanceTestRef: string;
  simulatorKey?: SimulatorKey;
  blocksPhaseTransition: boolean;
}

export interface ImplementationStatusRow {
  layer: string;
  specStatus: string;
  actualImplementationStatus: string;
  relatedRefs: string;
}

export interface OdrOption {
  id: string;
  label: string;
  description: string;
}

export interface OdrRecord {
  id: string;
  tag: string;
  title: string;
  category: 'core_safety' | 'governance_data' | 'priority_7';
  specSections: string[];
  pendingQuestion: string;
  options: OdrOption[];
  safeDefault: string;
  lockedNullFields: string[];
  decisionAuthority: string;
  highlightInBrief: boolean;
}

export interface OwnerDecisionState {
  selectedOptionId: string | null; // null === OWNER_DECISION_REQUIRED (LOCKED)
  ownerNote: string;
  updatedAt: string | null;
}

export interface OperationalRule {
  id: string;
  number: number;
  title: string;
  specRef: string;
  classification: UpdateClassification;
  ruleStatement: string;
  enforcementCheck: string;
  antiPattern: string;
}

export interface AgentRoleOwnership {
  code: string;
  roleTitle: string;
  ownsCalculations: string[];
  auditsOnly: string[];
  prohibitedActions: string[];
}

export interface SchemaFieldContract {
  name: string;
  type: string;
  origin: 'EK-G Prototip' | '80A.1 / 77A Eki' | 'AK-05 Histerezis' | 'Hash Zarfı (Append-Only)';
  required: boolean;
  nullPolicy: string;
  notes?: string;
}

export interface SchemaEntitySummary {
  entityName: string;
  prototypeCount: number;
  targetCountLabel: string;
  specSections: string;
  odrLock: string | null;
  fields: SchemaFieldContract[];
}
