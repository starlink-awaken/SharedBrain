'use client';

import { useEffect, useState } from 'react';
import { HealthScoreCard } from '@/components/HealthScoreCard';
import { ComponentCard } from '@/components/ComponentCard';
import { ChartCard } from '@/components/ChartCard';
import { CoherenceGraph } from '@/components/CoherenceGraph';
import { fetchDashboardMetrics, fetchMatrixData } from '@/lib/api';

export default function DashboardPage() {
  const [loading, setLoading] = useState(true);
  const [dashboardMetrics, setDashboardMetrics] = useState<any>(null);
  const [matrixData, setMatrixData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function loadData() {
      try {
        const [dashboard, matrix] = await Promise.all([
          fetchDashboardMetrics(),
          fetchMatrixData(),
        ]);
        setDashboardMetrics(dashboard);
        setMatrixData(matrix);
      } catch (err) {
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto" />
          <p className="mt-4 text-gray-600">加载中...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center text-red-600">
          <p className="text-lg font-semibold">加载失败</p>
          <p className="text-sm">{error}</p>
        </div>
      </div>
    );
  }

  const components = dashboardMetrics?.components || {};

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b">
        <div className="container mx-auto px-4 py-4">
          <h1 className="text-2xl font-bold text-gray-900">🔭 SharedBrain Dashboard</h1>
          <p className="text-sm text-gray-500 mt-1">
            最后更新：{dashboardMetrics?.timestamp ? new Date(dashboardMetrics.timestamp).toLocaleString('zh-CN') : 'N/A'}
          </p>
        </div>
      </header>

      <main className="container mx-auto px-4 py-6">
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6">
          <HealthScoreCard
            score={dashboardMetrics?.overall_health_score || 0}
            status={dashboardMetrics?.overall_status || 'critical'}
            className="col-span-full"
          />
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6">
          {components.neural_pulsar && <ComponentCard name="Neural Pulsar" status={components.neural_pulsar} />}
          {components.matrix && <ComponentCard name="Matrix" status={components.matrix} />}
          {components['3pc_sync'] && <ComponentCard name="3PC Sync" status={components['3pc_sync']} />}
          {components.governance && <ComponentCard name="Governance" status={components.governance} />}
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3 mb-6">
          <ChartCard
            title="事件类型分布"
            type="pie"
            data={Object.entries(components.neural_pulsar?.data?.event_types || {}).map(([name, value]) => ({ name, value: value as number }))}
          />
          <ChartCard
            title="同步率"
            type="bar"
            data={[
              { name: '当前', value: components['3pc_sync']?.sync_rate || 0 },
            ]}
          />
          <ChartCard
            title="事件统计"
            type="bar"
            data={[
              { name: '总事件', value: components['3pc_sync']?.total_events || 0 },
              { name: '已同步', value: components['3pc_sync']?.synced || 0 },
              { name: '待处理', value: components['3pc_sync']?.pending || 0 },
            ]}
          />
        </div>

        <div className="mb-6">
          <h2 className="text-lg font-semibold mb-4">Coherence Graph</h2>
          <CoherenceGraph data={matrixData} />
        </div>
      </main>
    </div>
  );
}
