import React, { useState, useEffect } from 'react';

const LongevityDashboard = () => {
  const [stats, setStats] = useState({
    telomere_score: 0.88,
    biomarker_status: 'optimal',
    active_workers: 8,
    synapses_healthy: 42,
    facts_processed: 128
  });

  return (
    <div className="bg-slate-950 text-slate-200 min-h-screen p-8 font-mono">
      {/* Header */}
      <header className="flex justify-between items-center border-b border-blue-900/50 pb-4 mb-8">
        <div>
          <h1 className="text-3xl font-bold tracking-tighter text-blue-400">
            SHARED<span className="text-white">BRAIN</span>: LONGEVITY SENTINEL
          </h1>
          <p className="text-xs text-slate-500 uppercase">System Epoch: Omega | 2026.04.27</p>
        </div>
        <div className="text-right">
          <div className="inline-block px-2 py-1 bg-green-950 text-green-400 text-xs rounded border border-green-800">
            SWARM HEALTHY
          </div>
        </div>
      </header>

      {/* Main Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        
        {/* Bio-Marker Analytics */}
        <div className="md:col-span-2 space-y-6">
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-lg backdrop-blur-sm">
            <h2 className="text-lg font-semibold mb-4 text-blue-300 border-l-4 border-blue-600 pl-3">
              Cellular Health Analytics
            </h2>
            <div className="grid grid-cols-2 gap-8">
              <div className="flex flex-col items-center justify-center p-4 bg-slate-950 rounded border border-slate-800">
                <div className="text-5xl font-black text-white">{ (stats.telomere_score * 100).toFixed(1) }</div>
                <div className="text-[10px] text-slate-500 mt-1 uppercase tracking-widest">Telomere Integrity Index</div>
              </div>
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-[10px] mb-1">
                    <span className="text-slate-400 uppercase">NAD+ Concentration</span>
                    <span className="text-blue-400">92%</span>
                  </div>
                  <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-blue-500 h-full w-[92%] transition-all duration-1000"></div>
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-[10px] mb-1">
                    <span className="text-slate-400 uppercase">Senescent Cell Load</span>
                    <span className="text-green-400">Low (8%)</span>
                  </div>
                  <div className="w-full bg-slate-800 h-1.5 rounded-full overflow-hidden">
                    <div className="bg-green-500 h-full w-[8%] transition-all duration-1000"></div>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-lg backdrop-blur-sm">
            <h2 className="text-lg font-semibold mb-4 text-purple-300 border-l-4 border-purple-600 pl-3">
              Research Synthesis (AggreResearch)
            </h2>
            <div className="space-y-3">
              <div className="p-3 bg-slate-950 border-l-2 border-yellow-500 text-sm">
                <span className="text-yellow-500 font-bold">[RESOLVED]</span> 
                Caffeine Paradox: Reconciled via 3-round @Council debate. Dosage-dependent logic applied to FactGraph.
              </div>
              <div className="p-3 bg-slate-950 border-l-2 border-blue-500 text-sm">
                <span className="text-blue-500 font-bold">[NEW]</span> 
                SRN-901 Oral: +33% lifespan in mouse models verified. Human clinical cross-check initiated.
              </div>
            </div>
          </div>
        </div>

        {/* System Side-bar */}
        <div className="space-y-6">
          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-lg">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-4">Neural Resource Status</h3>
            <div className="space-y-4">
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-400">Main Brain</span>
                <span className="text-sm text-white font-mono">qwen3.6-27b</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-400">Worker Pool</span>
                <span className="text-sm text-white font-mono">8 active</span>
              </div>
              <div className="flex justify-between items-center">
                <span className="text-sm text-slate-400">Evolved Tools</span>
                <span className="text-sm text-green-400 font-mono">+1 (telomere_scorer)</span>
              </div>
            </div>
          </div>

          <div className="bg-slate-900/50 border border-slate-800 p-6 rounded-lg">
            <h3 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-4">Recent Audit (D-Immunity)</h3>
            <div className="text-[10px] space-y-2 opacity-80">
              <p>10:15:22 [INFO] AggreResearch: 2026 facts stored.</p>
              <p>10:28:11 [WARN] Conflict detected: Coffee/Longevity.</p>
              <p>10:35:04 [INFO] @Council: Synthesis complete.</p>
              <p>10:42:55 [PASS] WAL Checkpoint: System state secured.</p>
            </div>
          </div>
        </div>

      </div>

      <footer className="mt-12 text-[10px] text-slate-600 flex justify-between border-t border-slate-900 pt-4">
        <div>B-OS KERNEL v2.8.0-DELTA</div>
        <div className="flex space-x-4">
          <span>LATENCY: 12ms</span>
          <span>UPTIME: 35d 12h 04m</span>
        </div>
      </footer>
    </div>
  );
};

export default LongevityDashboard;
