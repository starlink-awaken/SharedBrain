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
      case 'healthy': return 'text-green-500';
      case 'degraded': return 'text-yellow-500';
      case 'critical': return 'text-red-500';
      default: return 'text-gray-500';
    }
  };

  const getProgressBarColor = (s: string) => {
    switch (s) {
      case 'healthy': return 'bg-green-500';
      case 'degraded': return 'bg-yellow-500';
      case 'critical': return 'bg-red-500';
      default: return 'bg-gray-500';
    }
  };

  return (
    <Card className={cn('w-full', className)}>
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
        <span className={cn('text-xs font-semibold', getStatusColor(status))}>
          {status.toUpperCase()}
        </span>
      </CardHeader>
      <CardContent>
        <div className="text-4xl font-bold mb-2">{score.toFixed(1)}%</div>
        <div className="w-full bg-gray-200 rounded-full h-2.5 dark:bg-gray-700">
          <div
            className={cn('h-2.5 rounded-full transition-all duration-500', getProgressBarColor(status))}
            style={{ width: `${Math.min(100, Math.max(0, score))}%` }}
          />
        </div>
      </CardContent>
    </Card>
  );
}
