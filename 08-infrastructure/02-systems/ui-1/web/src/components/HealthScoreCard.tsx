'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface HealthScoreCardProps {
  score: number;
  status: 'healthy' | 'degraded' | 'critical';
  title?: string;
  className?: string;
}

export function HealthScoreCard({ score, status, title = '系统健康度', className }: HealthScoreCardProps) {
  const getStatusColor = (s: string) => {
    switch (s) {
      case 'healthy': return 'text-emerald-500';
      case 'degraded': return 'text-amber-500';
      case 'critical': return 'text-rose-500';
      default: return 'text-gray-500';
    }
  };

  const getProgressBarColor = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-gradient-to-r from-emerald-400 to-emerald-600';
      case 'degraded': return 'bg-gradient-to-r from-amber-400 to-amber-600';
      case 'critical': return 'bg-gradient-to-r from-rose-400 to-rose-600';
      default: return 'bg-gray-400';
    }
  };

  const getStatusBg = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-emerald-50 border-emerald-200';
      case 'degraded': return 'bg-amber-50 border-amber-200';
      case 'critical': return 'bg-rose-50 border-rose-200';
      default: return 'bg-gray-50 border-gray-200';
    }
  };

  const getScoreGradient = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-gradient-to-br from-emerald-400 to-emerald-600';
      case 'degraded': return 'bg-gradient-to-br from-amber-400 to-amber-600';
      case 'critical': return 'bg-gradient-to-br from-rose-400 to-rose-600';
      default: return 'bg-gradient-to-br from-gray-400 to-gray-600';
    }
  };

  return (
    <Card className={cn('w-full border-0 shadow-lg overflow-hidden', className)}>
      <div className="absolute top-0 right-0 w-32 h-32 opacity-10">
        <div className={cn('w-full h-full rounded-full blur-2xl', getScoreGradient(status))}></div>
      </div>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2 relative z-10">
        <CardTitle className="text-sm font-medium text-slate-600">{title}</CardTitle>
        <span className={cn('text-xs font-semibold px-3 py-1 rounded-full border capitalize flex items-center gap-1.5', getStatusBg(status), getStatusColor(status))}>
          <span className="w-2 h-2 rounded-full bg-current animate-pulse"></span>
          {status}
        </span>
      </CardHeader>
      <CardContent className="relative z-10">
        <div className={cn('text-5xl font-bold mb-4 bg-gradient-to-r bg-clip-text text-transparent', score >= 80 ? 'from-emerald-400 to-emerald-600' : score >= 50 ? 'from-amber-400 to-amber-600' : 'from-rose-400 to-rose-600')}>
          {score.toFixed(1)}%
        </div>
        <div className="w-full bg-slate-100 rounded-full h-3 overflow-hidden">
          <div
            className={cn('h-3 rounded-full transition-all duration-1000 ease-out', getProgressBarColor(status))}
            style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
          />
        </div>
      </CardContent>
    </Card>
  );
}
