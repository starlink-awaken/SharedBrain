'use client';

import { useEffect, useState } from 'react';
import { HealthScoreCard } from '@/components/HealthScoreCard';
import { ComponentCard } from '@/components/ComponentCard';
import { ChartCard } from '@/components/ChartCard';
import { CoherenceGraph } from '@/components/CoherenceGraph';
import { EventStream } from '@/components/EventStream';
import { MemorySync } from '@/components/MemorySync';
import { Phase3Gates } from '@/components/Phase3Gates';
import { SkillMatrix } from '@/components/SkillMatrix';
import { GovernancePanel } from '@/components/GovernancePanel';
import { AuditLog } from '@/components/AuditLog';
import { DashboardLayout } from '@/components/DashboardLayout';
import { SystemOverview } from '@/components/SystemOverview';
import { CapabilityMap } from '@/components/CapabilityMap';
import { fetchDashboardMetrics, fetchMatrixData, fetchMemorySync, fetchSkills, fetchGovernanceCompliance } from '@/lib/api';

export default function DashboardPage() {
  const [mounted, setMounted] = useState(false);
  const [loading, setLoading] = useState(true);
  const [dashboardMetrics, setDashboardMetrics] = useState<any>(null);
  const [matrixData, setMatrixData] = useState<any>(null);
  const [memorySyncData, setMemorySyncData] = useState<any>(null);
  const [skillsData, setSkillsData] = useState<any>(null);
  const [governanceData, setGovernanceData] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [activeNav, setActiveNav] = useState('overview');

  useEffect(() => {
    // 确保只在客户端执行
    setMounted(true);
    console.log('[Dashboard] useEffect triggered, starting to load data...');
    async function loadData() {
      try {
        console.log('[Dashboard] Fetching dashboard metrics...');
        const dashboard = await fetchDashboardMetrics();
        console.log('[Dashboard] Dashboard metrics received:', dashboard);

        console.log('[Dashboard] Fetching matrix data...');
        const matrix = await fetchMatrixData();
        console.log('[Dashboard] Matrix data received:', matrix);

        console.log('[Dashboard] Fetching memory sync data...');
        const memorySync = await fetchMemorySync();
        console.log('[Dashboard] Memory sync data received:', memorySync);

        console.log('[Dashboard] Fetching skills data...');
        const skills = await fetchSkills();
        console.log('[Dashboard] Skills data received:', skills);

        console.log('[Dashboard] Fetching governance data...');
        const governance = await fetchGovernanceCompliance();
        console.log('[Dashboard] Governance data received:', governance);

        setDashboardMetrics(dashboard);
        setMatrixData(matrix);
        setMemorySyncData(memorySync);
        setSkillsData(skills);
        setGovernanceData(governance);
      } catch (err) {
        console.error('[Dashboard] Error loading data:', err);
        setError(err instanceof Error ? err.message : '加载失败');
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  // Skip SSR to avoid hydration mismatch
  if (!mounted) {
    return (
      <div
        className="min-h-screen flex items-center justify-center"
        style={{ background: 'linear-gradient(135deg, #0a0a0f 0%, #12121a 100%)' }}
      >
        <div className="text-center">
          <div className="relative">
            <div
              className="w-16 h-16 rounded-full animate-spin"
              style={{ border: '4px solid rgba(0, 245, 212, 0.2)', borderTopColor: '#00f5d4' }}
            ></div>
            <div
              className="absolute inset-0 w-16 h-16 rounded-full animate-spin"
              style={{
                border: '4px solid transparent',
                borderTopColor: '#00b8a9',
                animationDirection: 'reverse',
                animationDuration: '1.5s',
              }}
            ></div>
          </div>
          <p className="mt-6 text-cyan-400 font-medium">加载中...</p>
          <p className="mt-2 text-sm text-gray-500">正在获取系统数据</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <DashboardLayout activeNav={activeNav} onNavigate={setActiveNav}>
        <div className="min-h-[60vh] flex items-center justify-center">
          <div className="text-center">
            <div
              className="w-20 h-20 mx-auto mb-4 rounded-full flex items-center justify-center"
              style={{ background: 'rgba(244, 63, 94, 0.1)' }}
            >
              <svg className="w-10 h-10" style={{ color: '#f43f5e' }} fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
            <p className="text-lg font-semibold" style={{ color: '#f43f5e' }}>加载失败</p>
            <p className="text-sm text-gray-500 mt-2">{error}</p>
            <button
              onClick={() => window.location.reload()}
              className="mt-4 px-4 py-2 text-white rounded-lg transition-all duration-300 hover:shadow-lg"
              style={{
                background: 'linear-gradient(135deg, #00f5d4 0%, #00b8a9 100%)',
              }}
            >
              刷新页面
            </button>
          </div>
        </div>
      </DashboardLayout>
    );
  }

  const components = dashboardMetrics?.components || {};

  // 根据activeNav渲染不同页面
  const renderContent = () => {
    switch (activeNav) {
      case 'architecture':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">系统架构概览</h2>
            </div>
            <SystemOverview />
          </section>
        );

      case 'capabilities':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ffd60a 0%, #ff9500 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">能力地图</h2>
            </div>
            <CapabilityMap />
          </section>
        );

      case 'matrix':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #9b5de5 0%, #7b68ee 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">Matrix 图谱</h2>
            </div>
            <div className="rounded-2xl p-6" style={{ background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(0, 245, 212, 0.1)' }}>
              <CoherenceGraph data={matrixData} />
            </div>
          </section>
        );

      case 'events':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ff006e 0%, #ff4d6a 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">事件流监控</h2>
            </div>
            <EventStream syncData={components['3pc_sync']} />
          </section>
        );

      case 'phase3':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">Phase3 质量门禁</h2>
            </div>
            <Phase3Gates />
          </section>
        );

      case 'skills':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #ffd60a 0%, #ff9500 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">技能矩阵</h2>
            </div>
            <SkillMatrix />
          </section>
        );

      case 'memory':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">记忆同步</h2>
            </div>
            <div className="rounded-2xl p-6" style={{ background: 'rgba(255, 255, 255, 0.03)', border: '1px solid rgba(0, 245, 212, 0.1)' }}>
              <MemorySync data={memorySyncData} />
            </div>
          </section>
        );

      case 'governance':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #9b5de5 0%, #7b68ee 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">治理合规</h2>
            </div>
            <GovernancePanel />
          </section>
        );

      case 'audit':
        return (
          <section>
            <div className="flex items-center gap-2 mb-6">
              <span className="h-6 rounded-full" style={{ width: '4px', background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)' }}></span>
              <h2 className="text-lg font-bold text-white">审计日志</h2>
            </div>
            <AuditLog />
          </section>
        );

      case 'overview':
      default:
        return (
          <>
            {/* 第一行：健康度评分（通栏） */}
            <section>
              <div className="flex items-center gap-2 mb-4">
                <span
                  className="h-6 rounded-full"
                  style={{
                    width: '4px',
                    background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
                  }}
                ></span>
                <h2 className="text-lg font-bold text-white">系统健康度</h2>
              </div>
              <HealthScoreCard
                score={dashboardMetrics?.overall_health_score || 0}
                status={dashboardMetrics?.overall_status || 'critical'}
              />
            </section>

            {/* 第二行：4 个组件状态卡片 */}
            <section className="mt-8">
              <div className="flex items-center gap-2 mb-4">
                <span
                  className="h-6 rounded-full"
                  style={{
                    width: '4px',
                    background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
                  }}
                ></span>
                <h2 className="text-lg font-bold text-white">组件状态</h2>
              </div>
              <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                {components.neural_pulsar && <ComponentCard name="Neural Pulsar" status={components.neural_pulsar} />}
                {components.matrix && <ComponentCard name="Matrix" status={components.matrix} />}
                {components['3pc_sync'] && <ComponentCard name="3PC Sync" status={components['3pc_sync']} />}
                {components.governance && <ComponentCard name="Governance" status={components.governance} />}
              </div>
            </section>

            {/* 第三行：3 个图表卡片 */}
            <section className="mt-8">
        <div className="flex items-center gap-2 mb-4">
          <span
            className="h-6 rounded-full"
            style={{
              width: '4px',
              background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
            }}
          ></span>
          <h2 className="text-lg font-bold text-white">数据分析</h2>
        </div>
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          <ChartCard
            title="事件类型分布"
            type="pie"
            data={Object.entries(components.neural_pulsar?.data?.event_types || {}).map(([name, value]) => ({ name, value: value as number }))}
          />
          <ChartCard
            title="同步率"
            type="bar"
            data={[
              { name: '同步率', value: components['3pc_sync']?.sync_rate || 0 },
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
      </section>

      {/* 第四行：Coherence Graph（通栏） */}
      <section className="mt-8">
        <div className="flex items-center gap-2 mb-4">
          <span
            className="h-6 rounded-full"
            style={{
              width: '4px',
              background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
            }}
          ></span>
          <h2 className="text-lg font-bold text-white">Coherence Graph</h2>
        </div>
        <div
          className="rounded-2xl p-6 overflow-hidden"
          style={{
            background: 'rgba(255, 255, 255, 0.03)',
            border: '1px solid rgba(0, 245, 212, 0.1)',
          }}
        >
          <CoherenceGraph data={matrixData} />
        </div>
      </section>

      {/* 第五行：事件流监控（通栏） */}
      <section className="mt-8">
        <EventStream syncData={components['3pc_sync']} />
      </section>

      {/* 第六行：记忆同步状态（通栏） */}
      <section className="mt-8">
        <div className="flex items-center gap-2 mb-4">
          <span
            className="h-6 rounded-full"
            style={{
              width: '4px',
              background: 'linear-gradient(180deg, #00f5d4 0%, #00b8a9 100%)',
            }}
          ></span>
          <h2 className="text-lg font-bold text-white">记忆同步</h2>
        </div>
        <div
          className="rounded-2xl p-6 overflow-hidden"
          style={{
            background: 'rgba(255, 255, 255, 0.03)',
            border: '1px solid rgba(0, 245, 212, 0.1)',
          }}
        >
          <MemorySync data={memorySyncData} />
        </div>
      </section>

      {/* 第七行：Phase3质量门禁 */}
      <section className="mt-8">
        <Phase3Gates className="rounded-2xl p-6" />
      </section>

      {/* 第八行：技能矩阵 */}
      <section className="mt-8">
        <SkillMatrix />
      </section>

      {/* 第九行：治理合规 */}
      <section className="mt-8">
        <GovernancePanel className="rounded-2xl p-6" />
      </section>

      {/* 第十行：审计日志 */}
      <section className="mt-8 mb-8">
        <AuditLog />
      </section>
          </>
        );
    }
  };

  return (
    <DashboardLayout activeNav={activeNav} onNavigate={setActiveNav}>
      {renderContent()}
    </DashboardLayout>
  );
}
