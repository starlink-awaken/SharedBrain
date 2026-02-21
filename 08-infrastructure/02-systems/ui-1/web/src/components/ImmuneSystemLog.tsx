'use client';

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { cn } from '@/lib/utils';

interface Intercept {
  type: string;
  payload: any;
  timestamp: string;
  permitted: boolean;
}

interface ImmuneSystemLogProps {
  intercepts: Intercept[];
}

export function ImmuneSystemLog({ intercepts }: ImmuneSystemLogProps) {
  return (
    <Card className="neural-card border-0">
      <CardHeader className="border-b border-white/5 pb-4">
        <div className="flex items-center justify-between">
          <CardTitle className="text-md font-bold text-white flex items-center gap-2">
            <svg className="w-5 h-5 text-rose-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.040L3 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622l-.382-3.016z" />
            </svg>
            Immune System (ILS) Intercepts
          </CardTitle>
          <span className="text-[10px] bg-rose-500/10 text-rose-500 px-2 py-0.5 rounded-full border border-rose-500/20 uppercase font-bold">
            Real-time Protection
          </span>
        </div>
      </CardHeader>
      <CardContent className="p-0 max-h-[400px] overflow-y-auto">
        <div className="divide-y divide-white/5">
          {intercepts.map((item, idx) => (
            <div key={idx} className="p-4 hover:bg-white/5 transition-colors">
              <div className="flex items-start justify-between gap-4">
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className={cn(
                      "text-[10px] px-1.5 py-0.5 rounded font-bold uppercase",
                      item.permitted ? "bg-emerald-500/10 text-emerald-500" : "bg-rose-500/10 text-rose-500"
                    )}>
                      {item.permitted ? 'Permitted' : 'Blocked'}
                    </span>
                    <span className="text-xs font-mono text-gray-400 truncate">
                      {item.payload.actor || 'Unknown'} → {item.payload.operation || item.type}
                    </span>
                  </div>
                  <p className="text-sm text-gray-300 truncate font-mono">
                    {item.payload.target_path || item.payload.path || 'System Operation'}
                  </p>
                  {item.payload.reason && (
                    <p className="mt-1 text-xs text-rose-400 italic">
                      Reason: {item.payload.reason}
                    </p>
                  )}
                </div>
                <div className="text-right flex-shrink-0">
                  <p className="text-[10px] text-gray-500 font-mono">
                    {new Date(item.timestamp).toLocaleTimeString()}
                  </p>
                  <p className="text-[10px] text-gray-600 font-mono">
                    Layer {item.payload.layer || item.payload.target_layer || '?'}
                  </p>
                </div>
              </div>
            </div>
          ))}
          {intercepts.length === 0 && (
            <div className="p-8 text-center text-gray-500">
              No recent intercepts detected.
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
