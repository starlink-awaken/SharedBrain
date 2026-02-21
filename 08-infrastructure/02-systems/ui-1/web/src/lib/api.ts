/**
 * SharedBrain Dashboard API Client
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface DashboardMetrics {
  timestamp: string;
  overall_health_score: number;
  overall_status: 'healthy' | 'degraded' | 'critical';
  components: {
    neural_pulsar: ComponentStatus;
    matrix: ComponentStatus;
    '3pc_sync': ComponentStatus;
    governance: ComponentStatus;
  };
  worker_load: Record<string, number>;
  recent_intercepts: Array<{
    type: string;
    payload: any;
    timestamp: string;
    permitted: boolean;
  }>;
  latest_reports: Array<{
    filename: string;
    created_at: string;
    title: string;
  }>;
}

export interface ComponentStatus {
  status: string;
  reason?: string;
  data?: any;
  total_events?: number;
  synced?: number;
  pending?: number;
  failed?: number;
  sync_rate?: number;
  event_types?: Record<string, number>;
  recent_events?: Array<{
    timestamp: string;
    event_type: string;
    status: 'synced' | 'pending' | 'failed';
  }>;
  [key: string]: any;
}

export async function fetchDashboardMetrics(): Promise<DashboardMetrics> {
  const response = await fetch(`${API_BASE_URL}/api/dashboard`);
  if (!response.ok) {
    throw new Error(`Dashboard API error: ${response.statusText}`);
  }
  return response.json();
}

export async function fetchMatrixData() {
  const response = await fetch(`${API_BASE_URL}/api/matrix`);
  if (!response.ok) {
    throw new Error(`Matrix API error: ${response.statusText}`);
  }
  return response.json();
}

export interface Skill {
  id: string;
  name: string;
  category: string;
  description: string;
}

export interface SkillsMatrix {
  status: string;
  total_skills: number;
  skills: Skill[];
  categories: Record<string, number>;
  usage_stats: {
    active: number;
    by_category: Record<string, number>;
  };
}

export async function fetchSkills(): Promise<SkillsMatrix> {
  const response = await fetch(`${API_BASE_URL}/api/skills`);
  if (!response.ok) {
    throw new Error(`Skills API error: ${response.statusText}`);
  }
  return response.json();
}

export interface MemorySyncState {
  status: 'synced' | 'syncing' | 'failed';
  last_sync_time: string;
  sync_delay_ms?: number;
}

export interface MemorySyncData {
  sqlite: MemorySyncState;
  git: MemorySyncState;
  vector: MemorySyncState;
  overall_status: 'synced' | 'syncing' | 'partial' | 'failed';
}

export async function fetchMemorySync(): Promise<MemorySyncData> {
  const response = await fetch(`${API_BASE_URL}/api/memory/sync`);
  if (!response.ok) {
    throw new Error(`Memory sync API error: ${response.statusText}`);
  }
  return response.json();
}

// Governance Compliance Types
export interface GovernanceRule {
  id: string;
  name: string;
  type: 'constitutional' | 'meta' | 'ethical';
  status: 'active' | 'pending' | 'revoked';
  description?: string;
}

export interface GovernanceConflict {
  id: string;
  rule_ids: string[];
  description: string;
  status: 'resolved' | 'pending' | 'escalated';
  resolved_at?: string;
  created_at: string;
}

export interface GovernanceCompliance {
  active_rules_count: number;
  conflicts_count: number;
  compliance_rate: number;
  rules: GovernanceRule[];
  recent_conflicts: GovernanceConflict[];
}

export async function fetchGovernanceCompliance(): Promise<GovernanceCompliance> {
  const response = await fetch(`${API_BASE_URL}/api/governance/compliance`);
  if (!response.ok) {
    throw new Error(`Governance API error: ${response.statusText}`);
  }
  return response.json();
}

// Audit Log Types
export interface AuditLogEntry {
  id: string;
  timestamp: string;
  type: string;
  actor: string;
  path: string;
  mode: string;
  permitted: string;
  layer: number;
  result: 'success' | 'failed' | 'warning';
}

export interface AuditLogResponse {
  status: string;
  total: number;
  logs: AuditLogEntry[];
}

export async function fetchAuditLogs(
  typeFilter: string = 'all',
  resultFilter: string = 'all',
  limit: number = 50
): Promise<AuditLogResponse> {
  const params = new URLSearchParams();
  if (typeFilter !== 'all') params.set('type', typeFilter);
  if (resultFilter !== 'all') params.set('result', resultFilter);
  params.set('limit', limit.toString());

  const response = await fetch(`/api/audit?${params.toString()}`);
  if (!response.ok) {
    throw new Error(`Audit API error: ${response.statusText}`);
  }
  return response.json();
}

// System Overview Types
export interface SystemPillar {
  name: string;
  layer: string;
  maturity: number;
  status: string;
}

export interface SystemWorker {
  id: string;
  name: string;
  platform: string;
  status: string;
}

export interface OKRTask {
  task: string;
  completed: boolean;
}

export interface SystemOKR {
  p0: OKRTask[];
  p1: OKRTask[];
  p2: OKRTask[];
  p3: OKRTask[];
}

export interface SystemOverview {
  status: string;
  pillars: SystemPillar[];
  workers: SystemWorker[];
  okr: SystemOKR;
  total_workers: number;
  total_pillars: number;
}

export async function fetchSystemOverview(): Promise<SystemOverview> {
  const response = await fetch(`${API_BASE_URL}/api/system/overview`);
  if (!response.ok) {
    throw new Error(`System Overview API error: ${response.statusText}`);
  }
  return response.json();
}

// Capability Map Types
export interface Capability {
  id: string;
  name: string;
  type: string;
}

export interface CapabilityMap {
  status: string;
  capabilities: {
    core: Capability[];
    agents: Capability[];
    infrastructure: Capability[];
    governance: Capability[];
  };
}

export async function fetchCapabilityMap(): Promise<CapabilityMap> {
  const response = await fetch(`${API_BASE_URL}/api/system/capabilities`);
  if (!response.ok) {
    throw new Error(`Capability Map API error: ${response.statusText}`);
  }
  return response.json();
}
