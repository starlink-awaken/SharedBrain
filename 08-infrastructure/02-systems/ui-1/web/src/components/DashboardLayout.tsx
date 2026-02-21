'use client';

import { useState, ReactNode } from 'react';
import { Sidebar, navItems } from './Sidebar';

interface DashboardLayoutProps {
  children: ReactNode;
  activeNav?: string;
  onNavigate?: (id: string) => void;
}

export function DashboardLayout({
  children,
  activeNav = 'overview',
  onNavigate,
}: DashboardLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = useState(false);

  const currentItem = navItems.find((item) => item.id === activeNav);

  return (
    <div className="min-h-screen" style={{ background: 'linear-gradient(135deg, #0f172a 0%, #1e293b 100%)' }}>
      {/* 移动端菜单按钮 */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="fixed top-4 left-4 z-50 lg:hidden p-2 rounded-lg bg-white/10 backdrop-blur-lg border border-white/10 text-white"
      >
        <svg
          className="w-6 h-6"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          {sidebarOpen ? (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
          ) : (
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
          )}
        </svg>
      </button>

      {/* 侧边栏 */}
      <Sidebar
        activeItem={activeNav}
        onNavigate={(id) => {
          onNavigate?.(id);
          setSidebarOpen(false);
        }}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(false)}
      />

      {/* 主内容区 */}
      <main
        className={`
          min-h-screen transition-all duration-300
          lg:ml-[240px]
        `}
      >
        {/* 顶部导航栏 */}
        <header
          className="sticky top-0 z-40 backdrop-blur-xl border-b"
          style={{
            background: 'rgba(15, 23, 42, 0.9)',
            borderColor: 'rgba(6, 182, 212, 0.2)',
          }}
        >
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4 pl-12 lg:pl-0">
                <div>
                  <h1
                    className="text-2xl font-bold"
                    style={{
                      background: 'linear-gradient(135deg, #00f5d4 0%, #00b8a9 100%)',
                      WebkitBackgroundClip: 'text',
                      WebkitTextFillColor: 'transparent',
                    }}
                  >
                    {currentItem?.label || 'Dashboard'}
                  </h1>
                  <p className="text-xs text-cyan-400">系统可观测性平台</p>
                </div>
              </div>
              <div className="flex items-center gap-6">
                <div className="text-right hidden sm:block">
                  <p className="text-xs text-cyan-400">数据更新时间</p>
                  <p className="text-sm font-medium text-gray-300">
                    {new Date().toLocaleString('zh-CN')}
                  </p>
                </div>
                <div
                  className="flex items-center gap-2 px-3 py-1.5 rounded-full"
                  style={{
                    background: 'rgba(6, 182, 212, 0.1)',
                    border: '1px solid rgba(6, 182, 212, 0.2)',
                  }}
                >
                  <span className="w-2 h-2 bg-cyan-500 rounded-full animate-pulse"></span>
                  <span className="text-xs font-medium text-cyan-400">系统正常</span>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* 页面内容 */}
        <div className="container mx-auto px-6 py-6">
          {children}
        </div>

        {/* 页脚 */}
        <footer className="container mx-auto px-6 py-6 mt-8">
          <div className="text-center text-xs text-gray-600 border-t border-white/5 pt-6">
            <p>SharedBrain Dashboard v2.0 - 侧边栏布局</p>
          </div>
        </footer>
      </main>
    </div>
  );
}
