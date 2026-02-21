'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { ComponentStatus } from '@/lib/api';
import { cn } from '@/lib/utils';

interface ComponentCardProps {
  name: string;
  status: ComponentStatus;
  className?: string;
}

export function ComponentCard({ name, status, className }: ComponentCardProps) {
  const getStatusColor = (s: string) => {
    switch (s) {
      case 'healthy': return 'text-emerald-600';
      case 'active': return 'text-emerald-600';
      case 'degraded': return 'text-amber-600';
      case 'critical': return 'text-rose-600';
      case 'error': return 'text-rose-600';
      default: return 'text-slate-500';
    }
  };

  const getStatusBg = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-emerald-500';
      case 'active': return 'bg-emerald-500';
      case 'degraded': return 'bg-amber-500';
      case 'critical': return 'bg-rose-500';
      case 'error': return 'bg-rose-500';
      default: return 'bg-slate-500';
    }
  };

  const getStatusBorder = (s: string) => {
    switch (s) {
      case 'healthy': return 'border-emerald-200';
      case 'active': return 'border-emerald-200';
      case 'degraded': return 'border-amber-200';
      case 'critical': return 'border-rose-200';
      case 'error': return 'border-rose-200';
      default: return 'border-slate-200';
    }
  };

  const getIconBg = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-gradient-to-br from-emerald-400 to-emerald-600';
      case 'active': return 'bg-gradient-to-br from-emerald-400 to-emerald-600';
      case 'degraded': return 'bg-gradient-to-br from-amber-400 to-amber-600';
      case 'critical': return 'bg-gradient-to-br from-rose-400 to-rose-600';
      case 'error': return 'bg-gradient-to-br from-rose-400 to-rose-600';
      default: return 'bg-gradient-to-br from-slate-400 to-slate-600';
    }
  };

  return (
    <Card className={cn('w-full border-2 transition-all duration-300 hover:shadow-xl hover:-translate-y-1 overflow-hidden', getStatusBorder(status.status), className)}>
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <CardTitle className="text-sm font-semibold text-slate-700">{name}</CardTitle>
          <div className={cn('w-3 h-3 rounded-full animate-pulse', getStatusBg(status.status))}></div>
        </div>
        <div className="flex items-center gap-2 mt-2">
          <span className={cn('text-xs font-medium px-2.5 py-1 rounded-md capitalize flex items-center gap-1.5', getIconBg(status.status), 'text-white')}>
            {status.status}
          </span>
          {status.sync_rate !== undefined && (
            <span className="text-xs text-slate-500">
              同步率 {status.sync_rate.toFixed(1)}%
            </span>
          )}
        </div>
      </CardHeader>
      <CardContent>
        {status.total_events !== undefined && (
          <div className="grid grid-cols-3 gap-3 p-3 rounded-lg bg-slate-50">
            <div className="text-center">
              <div className="text-xs text-slate-500 mb-1">总事件</div>
              <div className="text-lg font-bold text-slate-700">{status.total_events.toLocaleString()}</div>
            </div>
            <div className="text-center">
              <div className="text-xs text-slate-500 mb-1">已同步</div>
              <div className="text-lg font-bold text-emerald-600">{status.synced?.toLocaleString() || 0}</div>
            </div>
            <div className="text-center">
              <div className="text-xs text-slate-500 mb-1">待处理</div>
              <div className="text-lg font-bold text-amber-600">{status.pending?.toLocaleString() || 0}</div>
            </div>
          </div>
        )}
        {status.reason && (
          <div className="mt-3 text-xs text-slate-500 italic bg-slate-50 p-2 rounded">{status.reason}</div>
        )}
      </CardContent>
    </Card>
  );
}
