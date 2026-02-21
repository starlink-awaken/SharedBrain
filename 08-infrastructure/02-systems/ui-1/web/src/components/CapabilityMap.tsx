'use client';

import { useEffect, useState } from 'react';
import { cn } from '@/lib/utils';
import { CapabilityMap as CapabilityMapType } from '@/lib/api';

interface CapabilityMapProps {
  className?: string;
}

const CATEGORY_COLORS: Record<string, string> = {
  core: 'from-[#00f5d4] to-[#00b8a9]',
  agents: 'from-[#ffd60a] to-[#ff9500]',
  infrastructure: 'from-[#ff006e] to-[#ff4d6a]',
  governance: 'from-[#9b5de5] to-[#7b68ee]',
};

const CATEGORY_ICONS: Record<string, string> = {
  core: '⚡',
  agents: '🤖',
  infrastructure: '🔧',
  governance: '⚖️',
};

export function CapabilityMap({ className }: CapabilityMapProps) {
  const [data, setData] = useState<CapabilityMapType | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeCategory, setActiveCategory] = useState<string>('all');

  useEffect(() => {
    async function loadData() {
      try {
        const response = await fetch('http://localhost:8000/api/system/capabilities');
        if (!response.ok) throw new Error('Failed to load');
        const result = await response.json();
        setData(result);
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
      <div className={cn('bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-6', className)}>
        <div className="animate-pulse space-y-4">
          <div className="h-6 bg-[#0a0a0f] rounded w-1/4"></div>
          <div className="grid grid-cols-2 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-24 bg-[#0a0a0f] rounded"></div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className={cn('bg-[#1e293b] border border-[rgba(255,0,110,0.2)] rounded-xl p-6', className)}>
        <p className="text-[#ff006e]">{error || '暂无数据'}</p>
      </div>
    );
  }

  const { capabilities = {} } = data;
  const categories = Object.keys(capabilities);

  // Filter by active category
  const filteredCategories = activeCategory === 'all'
    ? categories
    : categories.filter(c => c === activeCategory);

  return (
    <div className={cn('space-y-6', className)}>
      {/* Category Tabs */}
      <div className="flex gap-2 flex-wrap">
        <button
          onClick={() => setActiveCategory('all')}
          className={cn(
            'px-4 py-2 rounded-lg text-sm font-medium transition-all',
            activeCategory === 'all'
              ? 'bg-[#00f5d4] text-[#0a0a0f]'
              : 'bg-[#0a0a0f] text-gray-400 hover:text-white'
          )}
        >
          全部能力
        </button>
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={cn(
              'px-4 py-2 rounded-lg text-sm font-medium transition-all flex items-center gap-2',
              activeCategory === cat
                ? 'bg-gradient-to-r ' + CATEGORY_COLORS[cat] + ' text-[#0a0a0f]'
                : 'bg-[#0a0a0f] text-gray-400 hover:text-white'
            )}
          >
            <span>{CATEGORY_ICONS[cat]}</span>
            <span>{cat}</span>
          </button>
        ))}
      </div>

      {/* Capability Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {filteredCategories.map((category) => {
          const caps = capabilities[category] || [];
          return caps.map((cap, idx) => (
            <div
              key={`${category}-${idx}`}
              className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4 hover:border-[rgba(0,245,212,0.4)] transition-all"
            >
              <div className="flex items-center gap-3">
                <div className={cn(
                  'w-10 h-10 rounded-lg flex items-center justify-center text-lg',
                  'bg-gradient-to-br ' + CATEGORY_COLORS[category]
                )}>
                  {CATEGORY_ICONS[category]}
                </div>
                <div>
                  <div className="text-white font-medium">{cap.name}</div>
                  <div className="text-xs text-gray-500">{cap.type}</div>
                </div>
              </div>
            </div>
          ));
        })}
      </div>

      {/* Stats Summary */}
      <div className="grid grid-cols-4 gap-4">
        {categories.map((cat) => {
          const count = (capabilities[cat] || []).length;
          return (
            <div key={cat} className="bg-[#1e293b] border border-[rgba(0,245,212,0.2)] rounded-xl p-4 text-center">
              <div className={cn('text-2xl font-bold bg-gradient-to-r bg-clip-text text-transparent', CATEGORY_COLORS[cat])}>
                {count}
              </div>
              <div className="text-xs text-gray-500 mt-1">
                {CATEGORY_ICONS[cat]} {cat}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default CapabilityMap;
