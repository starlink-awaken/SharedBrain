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
      case 'healthy': return 'text-green-500 bg-green-50';
      case 'active': return 'text-green-500 bg-green-50';
      case 'degraded': return 'text-yellow-500 bg-yellow-50';
      case 'critical': return 'text-red-500 bg-red-50';
      case 'error': return 'text-red-500 bg-red-50';
      default: return 'text-gray-500 bg-gray-50';
    }
  };

  const getStatusIcon = (s: string) => {
    switch (s) {
      case 'healthy':
      case 'active': return '🟢';
      case 'degraded': return '🟡';
      case 'critical':
      case 'error': return '🔴';
      default: return '⚪';
    }
  };

  return (
    <Card className={cn('w-full', className)}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{name}</CardTitle>
        <span className={cn('text-xs px-2 py-1 rounded', getStatusColor(status.status))}>
          {getStatusIcon(status.status)} {status.status.toUpperCase()}
        </span>
      </CardHeader>
      <CardContent>
        {status.sync_rate !== undefined && (
          <div className="mt-2">
            <div className="text-xs text-gray-500">同步率</div>
            <div className="text-lg font-bold">{status.sync_rate.toFixed(1)}%</div>
          </div>
        )}
        {status.total_events !== undefined && (
          <div className="mt-2 grid grid-cols-3 gap-2 text-xs">
            <div>
              <div className="text-gray-500">总事件</div>
              <div className="font-semibold">{status.total_events}</div>
            </div>
            <div>
              <div className="text-gray-500">已同步</div>
              <div className="font-semibold text-green-600">{status.synced || 0}</div>
            </div>
            <div>
              <div className="text-gray-500">待处理</div>
              <div className="font-semibold text-yellow-600">{status.pending || 0}</div>
            </div>
          </div>
        )}
        {status.reason && (
          <div className="mt-2 text-xs text-gray-500 italic">{status.reason}</div>
        )}
      </CardContent>
    </Card>
  );
}
