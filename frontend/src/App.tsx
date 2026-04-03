/**
 * App.tsx - Dashboard 主应用组件
 * 整合 TodayView、SearchView、StatsCard 以及设置面板
 */

import React, { useState } from 'react';
import {
  LayoutDashboard,
  Search,
  BarChart3,
  Settings,
  Bell,
  User,
  Menu,
  X,
  LogOut,
  HelpCircle,
  Moon,
  Shield,
  Mail,
  Keyboard,
  ChevronRight,
} from 'lucide-react';
import { TodayView } from './components/TodayView';
import { SearchView } from './components/SearchView';
import { StatsCard } from './components/StatsCard';

// 视图类型
type ViewType = 'dashboard' | 'search' | 'stats';

// 设置项类型
interface SettingItem {
  id: string;
  label: string;
  icon: React.ElementType;
  type: 'toggle' | 'select' | 'button';
  value?: boolean | string;
  options?: { value: string; label: string }[];
}

// 设置分组
interface SettingGroup {
  title: string;
  items: SettingItem[];
}

const App: React.FC = () => {
  const [currentView, setCurrentView] = useState<ViewType>('dashboard');
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [unreadCount] = useState(12);

  // 设置面板状态
  const [settings, setSettings] = useState<SettingGroup[]>([
    {
      title: '外观',
      items: [
        { id: 'darkMode', label: '深色模式', icon: Moon, type: 'toggle', value: false },
        { id: 'compactView', label: '紧凑视图', icon: LayoutDashboard, type: 'toggle', value: false },
      ],
    },
    {
      title: '通知',
      items: [
        { id: 'emailNotifications', label: '邮件通知', icon: Mail, type: 'toggle', value: true },
        { id: 'pushNotifications', label: '推送通知', icon: Bell, type: 'toggle', value: true },
        { id: 'digestFrequency', label: '摘要频率', icon: Clock, type: 'select', value: 'daily', options: [
          { value: 'realtime', label: '实时' },
          { value: 'hourly', label: '每小时' },
          { value: 'daily', label: '每日' },
          { value: 'weekly', label: '每周' },
        ]},
      ],
    },
    {
      title: '隐私与安全',
      items: [
        { id: 'autoClassify', label: '自动分类邮件', icon: Shield, type: 'toggle', value: true },
        { id: 'saveSearchHistory', label: '保存搜索历史', icon: Search, type: 'toggle', value: true },
      ],
    },
    {
      title: '快捷操作',
      items: [
        { id: 'keyboardShortcuts', label: '键盘快捷键', icon: Keyboard, type: 'button' },
        { id: 'help', label: '帮助中心', icon: HelpCircle, type: 'button' },
      ],
    },
  ]);

  // 导航项
  const navItems: { id: ViewType; label: string; icon: React.ElementType }[] = [
    { id: 'dashboard', label: '今日概览', icon: LayoutDashboard },
    { id: 'search', label: '搜索邮件', icon: Search },
    { id: 'stats', label: '统计分析', icon: BarChart3 },
  ];

  // 处理设置切换
  const handleSettingToggle = (groupIndex: number, itemIndex: number) => {
    setSettings(prev => {
      const newSettings = [...prev];
      const item = newSettings[groupIndex].items[itemIndex];
      if (item.type === 'toggle') {
        item.value = !item.value;
      }
      return newSettings;
    });
  };

  // 处理设置选择
  const handleSettingSelect = (groupIndex: number, itemIndex: number, value: string) => {
    setSettings(prev => {
      const newSettings = [...prev];
      newSettings[groupIndex].items[itemIndex].value = value;
      return newSettings;
    });
  };

  // 渲染主内容区
  const renderMainContent = () => {
    switch (currentView) {
      case 'dashboard':
        return (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full">
            {/* 左侧：今日邮件 */}
            <div className="lg:col-span-2 bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
              <TodayView />
            </div>
            {/* 右侧：统计卡片 */}
            <div className="hidden lg:block">
              <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 h-full">
                <StatsCard />
              </div>
            </div>
          </div>
        );
      
      case 'search':
        return (
          <div className="h-full bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
            <SearchView />
          </div>
        );
      
      case 'stats':
        return (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 h-full">
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6">
              <StatsCard />
            </div>
            <div className="bg-white rounded-2xl shadow-sm border border-gray-100 p-6 flex items-center justify-center text-gray-400">
              <div className="text-center">
                <BarChart3 className="w-16 h-16 mx-auto mb-4 opacity-30" />
                <p>详细图表分析功能开发中...</p>
              </div>
            </div>
          </div>
        );
      
      default:
        return null;
    }
  };

  return (
    <div className="h-screen bg-gray-50 flex overflow-hidden">
      {/* 侧边导航 */}
      <aside 
        className={`
          bg-white border-r border-gray-200 flex-shrink-0 transition-all duration-300
          ${isSidebarOpen ? 'w-64' : 'w-0 md:w-20'}
        `}
      >
        <div className={`h-full flex flex-col ${isSidebarOpen ? '' : 'md:items-center'}`}>
          {/* Logo */}
          <div className={`p-6 ${isSidebarOpen ? '' : 'md:p-4 md:justify-center'}`}>
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center flex-shrink-0">
                <Mail className="w-5 h-5 text-white" />
              </div>
              {isSidebarOpen && (
                <div>
                  <h1 className="font-bold text-xl text-gray-900">MailDash</h1>
                  <p className="text-xs text-gray-400">AI 邮件助手</p>
                </div>
              )}
            </div>
          </div>

          {/* 导航菜单 */}
          <nav className="flex-1 px-4 space-y-1">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = currentView === item.id;
              
              return (
                <button
                  key={item.id}
                  onClick={() => setCurrentView(item.id)}
                  className={`
                    w-full flex items-center gap-3 px-4 py-3 rounded-xl transition-all
                    ${isActive 
                      ? 'bg-blue-50 text-blue-600' 
                      : 'text-gray-600 hover:bg-gray-50'
                    }
                    ${isSidebarOpen ? '' : 'md:justify-center md:px-2'}
                  `}
                >
                  <Icon className="w-5 h-5 flex-shrink-0" />
                  {isSidebarOpen && <span className="font-medium">{item.label}</span>}
                  {isActive && isSidebarOpen && (
                    <div className="ml-auto w-1.5 h-1.5 bg-blue-500 rounded-full" />
                  )}
                </button>
              );
            })}
          </nav>

          {/* 底部操作 */}
          <div className="p-4 space-y-1">
            <button
              onClick={() => setIsSettingsOpen(true)}
              className={`
                w-full flex items-center gap-3 px-4 py-3 rounded-xl text-gray-600 
                hover:bg-gray-50 transition-all
                ${isSidebarOpen ? '' : 'md:justify-center md:px-2'}
              `}
            >
              <Settings className="w-5 h-5 flex-shrink-0" />
              {isSidebarOpen && <span className="font-medium">设置</span>}
            </button>
            <button
              className={`
                w-full flex items-center gap-3 px-4 py-3 rounded-xl text-red-600 
                hover:bg-red-50 transition-all
                ${isSidebarOpen ? '' : 'md:justify-center md:px-2'}
              `}
            >
              <LogOut className="w-5 h-5 flex-shrink-0" />
              {isSidebarOpen && <span className="font-medium">退出</span>}
            </button>
          </div>
        </div>
      </aside>

      {/* 主内容区 */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* 顶部栏 */}
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-4">
              <button
                onClick={() => setIsSidebarOpen(!isSidebarOpen)}
                className="p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors"
              >
                <Menu className="w-5 h-5" />
              </button>
              <h2 className="text-lg font-semibold text-gray-900">
                {navItems.find(n => n.id === currentView)?.label}
              </h2>
            </div>

            <div className="flex items-center gap-3">
              {/* 通知按钮 */}
              <button className="relative p-2 text-gray-500 hover:bg-gray-100 rounded-lg transition-colors">
                <Bell className="w-5 h-5" />
                {unreadCount > 0 && (
                  <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full" />
                )}
              </button>

              {/* 用户头像 */}
              <button className="flex items-center gap-3 p-1.5 hover:bg-gray-100 rounded-xl transition-colors">
                <div className="w-8 h-8 bg-gradient-to-br from-purple-500 to-pink-500 rounded-full flex items-center justify-center">
                  <User className="w-4 h-4 text-white" />
                </div>
                <span className="hidden md:block text-sm font-medium text-gray-700">用户</span>
              </button>
            </div>
          </div>
        </header>

        {/* 内容区域 */}
        <div className="flex-1 overflow-auto p-6">
          {renderMainContent()}
        </div>
      </main>

      {/* 设置面板 */}
      {isSettingsOpen && (
        <div className="fixed inset-0 z-50 flex">
          {/* 遮罩 */}
          <div 
            className="flex-1 bg-black/30 backdrop-blur-sm"
            onClick={() => setIsSettingsOpen(false)}
          />
          
          {/* 设置面板 */}
          <div className="w-full max-w-md bg-white shadow-2xl animate-in slide-in-from-right">
            <div className="h-full flex flex-col">
              {/* 面板头部 */}
              <div className="flex items-center justify-between p-6 border-b border-gray-100">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-gray-100 rounded-lg">
                    <Settings className="w-5 h-5 text-gray-600" />
                  </div>
                  <div>
                    <h2 className="text-lg font-semibold text-gray-900">设置</h2>
                    <p className="text-sm text-gray-500">自定义您的体验</p>
                  </div>
                </div>
                <button
                  onClick={() => setIsSettingsOpen(false)}
                  className="p-2 text-gray-400 hover:text-gray-600 hover:bg-gray-100 rounded-lg transition-colors"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {/* 设置内容 */}
              <div className="flex-1 overflow-y-auto p-6 space-y-8">
                {settings.map((group, groupIndex) => (
                  <div key={group.title}>
                    <h3 className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-4">
                      {group.title}
                    </h3>
                    <div className="space-y-3">
                      {group.items.map((item, itemIndex) => {
                        const Icon = item.icon;
                        
                        return (
                          <div
                            key={item.id}
                            className="flex items-center justify-between p-4 bg-gray-50 rounded-xl hover:bg-gray-100 transition-colors"
                          >
                            <div className="flex items-center gap-3">
                              <Icon className="w-5 h-5 text-gray-500" />
                              <span className="text-sm font-medium text-gray-700">{item.label}</span>
                            </div>
                            
                            {item.type === 'toggle' && (
                              <button
                                onClick={() => handleSettingToggle(groupIndex, itemIndex)}
                                className={`
                                  relative w-11 h-6 rounded-full transition-colors
                                  ${item.value ? 'bg-blue-500' : 'bg-gray-300'}
                                `}
                              >
                                <span 
                                  className={`
                                    absolute top-1 w-4 h-4 bg-white rounded-full transition-transform
                                    ${item.value ? 'left-6' : 'left-1'}
                                  `}
                                />
                              </button>
                            )}
                            
                            {item.type === 'select' && (
                              <select
                                value={item.value as string}
                                onChange={(e) => handleSettingSelect(groupIndex, itemIndex, e.target.value)}
                                className="text-sm bg-white border border-gray-200 rounded-lg px-3 py-1.5 
                                           focus:outline-none focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500"
                              >
                                {item.options?.map(opt => (
                                  <option key={opt.value} value={opt.value}>{opt.label}</option>
                                ))}
                              </select>
                            )}
                            
                            {item.type === 'button' && (
                              <ChevronRight className="w-5 h-5 text-gray-400" />
                            )}
                          </div>
                        );
                      })}
                    </div>
                  </div>
                ))}
              </div>

              {/* 面板底部 */}
              <div className="p-6 border-t border-gray-100 text-center">
                <p className="text-xs text-gray-400">MailDash v1.0.0</p>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

// 时钟图标组件
const Clock: React.FC<{ className?: string }> = ({ className }) => (
  <svg 
    className={className} 
    fill="none" 
    stroke="currentColor" 
    viewBox="0 0 24 24"
  >
    <circle cx="12" cy="12" r="10" strokeWidth="2" />
    <path strokeWidth="2" strokeLinecap="round" d="M12 6v6l4 2" />
  </svg>
);

export default App;
