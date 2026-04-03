/**
 * StatsCard - 统计卡片组件
 * 展示今日邮件统计、处理效率指标、分类准确率
 */

import React from 'react';
import {
  Mail,
  Clock,
  Target,
  Zap,
  TrendingUp,
  TrendingDown,
  Minus,
  CheckCircle2,
  AlertCircle,
  Brain,
  BarChart3,
  PieChart,
  Activity,
} from 'lucide-react';

interface StatsData {
  // 今日邮件统计
  todayTotal: number;
  todayRead: number;
  todayUnread: number;
  todayReplied: number;
  
  // 处理效率指标
  avgProcessTime: number; // 分钟
  efficiencyScore: number; // 0-100
  
  // 分类准确率
  classificationAccuracy: number; // 0-100
  manualCorrectionCount: number;
  
  // 趋势（相比昨日）
  totalTrend: number; // 百分比
  efficiencyTrend: number;
  accuracyTrend: number;
  
  // 节省时间估算
  timeSavedMinutes: number; // 节省的分钟数
  timeSavedTrend: number; // 节省时间趋势
}

interface StatsCardProps {
  stats?: StatsData;
}

// 默认统计数据
const defaultStats: StatsData = {
  todayTotal: 47,
  todayRead: 35,
  todayUnread: 12,
  todayReplied: 18,
  avgProcessTime: 3.2,
  efficiencyScore: 87,
  classificationAccuracy: 94.5,
  manualCorrectionCount: 3,
  totalTrend: 12.5,
  efficiencyTrend: -2.3,
  accuracyTrend: 1.8,
  timeSavedMinutes: 128, // 节省 128 分钟
  timeSavedTrend: 15.2,
};

// 趋势指示器组件
const TrendIndicator: React.FC<{ value: number; suffix?: string }> = ({ 
  value, 
  suffix = '%' 
}) => {
  const Icon = value > 0 ? TrendingUp : value < 0 ? TrendingDown : Minus;
  const colorClass = value > 0 ? 'text-green-600' : value < 0 ? 'text-red-600' : 'text-gray-500';
  const bgClass = value > 0 ? 'bg-green-50' : value < 0 ? 'bg-red-50' : 'bg-gray-50';
  
  return (
    <div className={`flex items-center gap-1 px-2 py-0.5 rounded-full ${bgClass} ${colorClass}`}>
      <Icon className="w-3 h-3" />
      <span className="text-xs font-medium">{Math.abs(value)}{suffix}</span>
    </div>
  );
};

// 进度环组件
const CircularProgress: React.FC<{ value: number; size?: number; strokeWidth?: number; color?: string }> = ({
  value,
  size = 48,
  strokeWidth = 4,
  color = '#3B82F6',
}) => {
  const radius = (size - strokeWidth) / 2;
  const circumference = radius * 2 * Math.PI;
  const offset = circumference - (value / 100) * circumference;
  
  return (
    <div className="relative" style={{ width: size, height: size }}>
      <svg className="transform -rotate-90" width={size} height={size}>
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#E5E7EB"
          strokeWidth={strokeWidth}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="transition-all duration-500"
        />
      </svg>
      <div className="absolute inset-0 flex items-center justify-center">
        <span className="text-sm font-bold" style={{ color }}>{value}</span>
      </div>
    </div>
  );
};

export const StatsCard: React.FC<StatsCardProps> = ({ stats = defaultStats }) => {
  const readRate = Math.round((stats.todayRead / stats.todayTotal) * 100) || 0;
  const replyRate = Math.round((stats.todayReplied / stats.todayTotal) * 100) || 0;
  
  return (
    <div className="h-full overflow-y-auto pr-2 space-y-6">
      {/* 今日邮件统计卡片 */}
      <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-2xl p-5 text-white">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-white/20 rounded-lg">
              <Mail className="w-5 h-5" />
            </div>
            <span className="font-medium">今日邮件</span>
          </div>
          <TrendIndicator value={stats.totalTrend} />
        </div>
        
        <div className="grid grid-cols-3 gap-4">
          <div className="text-center">
            <div className="text-3xl font-bold">{stats.todayTotal}</div>
            <div className="text-xs text-blue-100 mt-1">总接收</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold">{stats.todayRead}</div>
            <div className="text-xs text-blue-100 mt-1">已读 ({readRate}%)</div>
          </div>
          <div className="text-center">
            <div className="text-3xl font-bold">{stats.todayUnread}</div>
            <div className="text-xs text-blue-100 mt-1">未读</div>
          </div>
        </div>
        
        {/* 进度条 */}
        <div className="mt-4">
          <div className="flex justify-between text-xs text-blue-100 mb-1">
            <span>阅读进度</span>
            <span>{readRate}%</span>
          </div>
          <div className="h-2 bg-white/20 rounded-full overflow-hidden">
            <div 
              className="h-full bg-white rounded-full transition-all duration-500"
              style={{ width: `${readRate}%` }}
            />
          </div>
        </div>
      </div>

      {/* 处理效率指标 */}
      <div className="bg-white border border-gray-100 rounded-2xl p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-amber-100 rounded-lg">
              <Zap className="w-5 h-5 text-amber-600" />
            </div>
            <span className="font-medium text-gray-900">处理效率</span>
          </div>
          <TrendIndicator value={stats.efficiencyTrend} />
        </div>
        
        <div className="flex items-center gap-4 mb-4">
          <CircularProgress 
            value={stats.efficiencyScore} 
            color="#F59E0B"
            size={56}
            strokeWidth={5}
          />
          <div className="flex-1">
            <div className="text-2xl font-bold text-gray-900">{stats.efficiencyScore}</div>
            <div className="text-sm text-gray-500">效率评分</div>
          </div>
        </div>
        
        <div className="grid grid-cols-2 gap-3">
          <div className="p-3 bg-gray-50 rounded-xl">
            <div className="flex items-center gap-2 text-gray-500 mb-1">
              <Clock className="w-4 h-4" />
              <span className="text-xs">平均处理时间</span>
            </div>
            <div className="text-lg font-semibold text-gray-900">
              {stats.avgProcessTime}
              <span className="text-sm font-normal text-gray-500 ml-1">分钟</span>
            </div>
          </div>
          <div className="p-3 bg-gray-50 rounded-xl">
            <div className="flex items-center gap-2 text-gray-500 mb-1">
              <Activity className="w-4 h-4" />
              <span className="text-xs">回复率</span>
            </div>
            <div className="text-lg font-semibold text-gray-900">
              {replyRate}
              <span className="text-sm font-normal text-gray-500 ml-1">%</span>
            </div>
          </div>
        </div>
      </div>

      {/* 分类准确率 */}
      <div className="bg-white border border-gray-100 rounded-2xl p-5 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-purple-100 rounded-lg">
              <Brain className="w-5 h-5 text-purple-600" />
            </div>
            <span className="font-medium text-gray-900">AI 分类准确率</span>
          </div>
          <TrendIndicator value={stats.accuracyTrend} />
        </div>
        
        <div className="flex items-center gap-4 mb-4">
          <CircularProgress 
            value={Math.round(stats.classificationAccuracy)} 
            color="#8B5CF6"
            size={56}
            strokeWidth={5}
          />
          <div className="flex-1">
            <div className="text-2xl font-bold text-gray-900">
              {stats.classificationAccuracy.toFixed(1)}%
            </div>
            <div className="text-sm text-gray-500">自动分类准确率</div>
          </div>
        </div>
        
        <div className="p-3 bg-gray-50 rounded-xl">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 text-gray-500">
              <AlertCircle className="w-4 h-4" />
              <span className="text-sm">今日人工修正</span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-lg font-semibold text-gray-900">{stats.manualCorrectionCount}</span>
              <span className="text-xs text-gray-500">封</span>
            </div>
          </div>
          <div className="mt-2 h-1.5 bg-gray-200 rounded-full overflow-hidden">
            <div 
              className="h-full bg-purple-500 rounded-full transition-all duration-500"
              style={{ width: `${(stats.manualCorrectionCount / stats.todayTotal) * 100}%` }}
            />
          </div>
        </div>
      </div>

      {/* 快捷统计 */}
      <div className="grid grid-cols-2 gap-4">
        <div className="p-4 bg-green-50 dark:bg-green-900/20 border border-green-100 dark:border-green-800 rounded-xl">
          <div className="flex items-center gap-2 mb-2">
            <CheckCircle2 className="w-4 h-4 text-green-600 dark:text-green-400" />
            <span className="text-sm font-medium text-green-800 dark:text-green-300">已处理</span>
          </div>
          <div className="text-2xl font-bold text-green-900 dark:text-green-100">
            {stats.todayRead + stats.todayReplied}
          </div>
          <div className="text-xs text-green-600 dark:text-green-400 mt-1">
            已读 {stats.todayRead} / 已回复 {stats.todayReplied}
          </div>
        </div>
        
        <div className="p-4 bg-orange-50 dark:bg-orange-900/20 border border-orange-100 dark:border-orange-800 rounded-xl">
          <div className="flex items-center gap-2 mb-2">
            <Target className="w-4 h-4 text-orange-600 dark:text-orange-400" />
            <span className="text-sm font-medium text-orange-800 dark:text-orange-300">待处理</span>
          </div>
          <div className="text-2xl font-bold text-orange-900 dark:text-orange-100">
            {stats.todayUnread}
          </div>
          <div className="text-xs text-orange-600 dark:text-orange-400 mt-1">
            需关注邮件
          </div>
        </div>
      </div>

      {/* 节省时间估算卡片 */}
      <div className="bg-gradient-to-br from-emerald-500 to-teal-600 rounded-2xl p-5 text-white">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-white/20 rounded-lg">
              <Clock className="w-5 h-5" />
            </div>
            <span className="font-medium">节省时间</span>
          </div>
          <TrendIndicator value={stats.timeSavedTrend} />
        </div>
        
        <div className="flex items-baseline gap-2 mb-2">
          <span className="text-4xl font-bold">
            {Math.floor(stats.timeSavedMinutes / 60)}h {stats.timeSavedMinutes % 60}m
          </span>
          <span className="text-emerald-100">今日累计</span>
        </div>
        
        <div className="text-sm text-emerald-100">
          相当于 {Math.round(stats.timeSavedMinutes / 30)} 个番茄工作法周期
        </div>
        
        {/* 时间节省进度条 */}
        <div className="mt-4 pt-4 border-t border-white/20">
          <div className="flex justify-between text-xs text-emerald-100 mb-2">
            <span>本周累计节省</span>
            <span>{Math.floor(stats.timeSavedMinutes * 7 / 60)} 小时</span>
          </div>
          <div className="h-2 bg-white/20 rounded-full overflow-hidden">
            <div 
              className="h-full bg-white rounded-full transition-all duration-500"
              style={{ width: `${Math.min((stats.timeSavedMinutes / 180) * 100, 100)}%` }}
            />
          </div>
        </div>
      </div>

      {/* 底部图表占位 */}
      <div className="bg-white border border-gray-100 rounded-2xl p-5 shadow-sm">
        <div className="flex items-center gap-2 mb-4">
          <BarChart3 className="w-5 h-5 text-gray-400" />
          <span className="font-medium text-gray-900">本周趋势</span>
        </div>
        <div className="h-24 flex items-end justify-between gap-2">
          {[40, 65, 45, 80, 55, 90, stats.todayTotal].map((h, i) => {
            const day = ['一', '二', '三', '四', '五', '六', '日'][i];
            const isToday = i === 6;
            return (
              <div key={i} className="flex-1 flex flex-col items-center gap-1">
                <div 
                  className={`w-full rounded-t transition-all duration-300 ${
                    isToday ? 'bg-blue-500' : 'bg-gray-200'
                  }`}
                  style={{ height: `${h}%` }}
                />
                <span className={`text-xs ${isToday ? 'text-blue-600 font-medium' : 'text-gray-400'}`}>
                  {day}
                </span>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

export default StatsCard;
