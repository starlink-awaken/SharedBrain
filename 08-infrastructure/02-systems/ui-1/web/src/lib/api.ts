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
}

export interface ComponentStatus {
  status: string;
  reason?: string;
  data?: any;
  total_events?: number;
  synced?: number;
  pending?: number;
  sync_rate?: number;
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
