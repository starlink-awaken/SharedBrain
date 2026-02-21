'use client';

import { useState } from 'react';

interface NavItem {
  id: string;
  label: string;
  icon: string;
}

const navItems: NavItem[] = [
  { id: 'overview', label: '总览', icon: '📊' },
  { id: 'architecture', label: '架构', icon: '🏗️' },
  { id: 'capabilities', label: '能力', icon: '💪' },
  { id: 'matrix', label: 'Matrix图谱', icon: '🔮' },
  { id: 'events', label: '事件流', icon: '⚡' },
  { id: 'phase3', label: 'Phase3', icon: '🎯' },
  { id: 'skills', label: '技能', icon: '🛠️' },
  { id: 'memory', label: '记忆', icon: '🧠' },
  { id: 'governance', label: '治理', icon: '⚖️' },
  { id: 'audit', label: '审计', icon: '📋' },
];

interface SidebarProps {
  activeItem?: string;
  onNavigate?: (id: string) => void;
  isOpen?: boolean;
  onToggle?: () => void;
}

export function Sidebar({ activeItem = 'overview', onNavigate, isOpen = true, onToggle }: SidebarProps) {
  const [hoveredItem, setHoveredItem] = useState<string | null>(null);

  return (
    <>
      {/* 移动端遮罩层 */}
      {isOpen && (
        <div
          className="fixed inset-0 bg-black/50 z-40 lg:hidden"
          onClick={onToggle}
        />
      )}

      {/* 侧边栏 */}
      <aside
        className={`
          fixed top-0 left-0 h-full z-50
          transition-transform duration-300 ease-in-out
          ${isOpen ? 'translate-x-0' : '-translate-x-full'}
          lg:translate-x-0
        `}
        style={{
          width: '240px',
          background: 'linear-gradient(180deg, #1e293b 0%, #334155 100%)',
          borderRight: '1px solid rgba(6, 182, 212, 0.2)',
        }}
      >
        {/* Logo区域 */}
        <div className="p-5 border-b border-cyan-200/30">
          <div className="flex items-center gap-3">
            <div
              className="w-10 h-10 rounded-xl flex items-center justify-center"
              style={{
                background: 'linear-gradient(135deg, #06b6d4 0%, #0891b2 100%)',
                boxShadow: '0 4px 12px rgba(6, 182, 212, 0.3)',
              }}
            >
              <span className="text-xl">🔭</span>
            </div>
            <div>
              <h1 className="text-lg font-bold text-white">SharedBrain</h1>
              <p className="text-xs text-cyan-400">系统控制台</p>
            </div>
          </div>
        </div>

        {/* 导航菜单 */}
        <nav className="p-3 space-y-1">
          {navItems.map((item) => {
            const isActive = activeItem === item.id;
            const isHovered = hoveredItem === item.id;

            return (
              <button
                key={item.id}
                onClick={() => onNavigate?.(item.id)}
                onMouseEnter={() => setHoveredItem(item.id)}
                onMouseLeave={() => setHoveredItem(null)}
                className={`
                  w-full flex items-center gap-3 px-4 py-3 rounded-lg
                  transition-all duration-200 text-left
                  ${isActive
                    ? 'bg-cyan-900/50 text-cyan-400'
                    : isHovered
                      ? 'bg-cyan-900/30 text-white'
                      : 'text-gray-300 hover:text-white'
                  }
                `}
                style={{
                  borderLeft: isActive ? '3px solid #06b6d4' : '3px solid transparent',
                  background: isActive
                    ? 'rgba(6, 182, 212, 0.1)'
                    : isHovered
                      ? 'rgba(6, 182, 212, 0.05)'
                      : 'transparent',
                }}
              >
                <span className="text-lg">{item.icon}</span>
                <span className="font-medium">{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* 底部信息 */}
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-cyan-200/30">
          <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-cyan-50 border border-cyan-200">
            <span className="w-2 h-2 bg-cyan-500 rounded-full animate-pulse"></span>
            <span className="text-xs text-cyan-400 font-medium">系统在线</span>
          </div>
        </div>
      </aside>
    </>
  );
}

export { navItems };
