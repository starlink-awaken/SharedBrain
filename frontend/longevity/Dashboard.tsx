import React from 'react';

const Dashboard = () => {
  return (
    <div className="bg-black text-blue-400 min-h-screen p-8 font-mono">
      <header className="border-b border-blue-900 pb-4 mb-8 flex justify-between items-center">
        <div>
          <h1 className="text-4xl font-bold tracking-tighter text-white">
            LONGEVITY<span className="text-blue-500">SENTINEL</span> v1.0
          </h1>
          <p className="text-xs text-blue-700 mt-1 uppercase tracking-widest">
            Autonomous Digital Lifeform Monitoring System
          </p>
        </div>
        <div className="text-right">
          <div className="px-3 py-1 bg-blue-950 border border-blue-800 rounded text-xs">
            SWARM STATUS: <span className="text-green-500">OPTIMAL</span>
          </div>
          <div className="text-[10px] mt-1 opacity-50">EPOCH: OMEGA | UPTIME: 35d 12h</div>
        </div>
      </header>

      <main className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Bio-Marker Analytics */}
        <div className="lg:col-span-2 space-y-8">
          <section className="bg-blue-950/20 border border-blue-900/50 p-6 rounded-lg">
            <h2 className="text-xl font-bold mb-4 flex items-center">
              <span className="w-2 h-2 bg-blue-500 rounded-full mr-2 animate-pulse"></span>
              Cellular Integrity & Aging Biomarkers
            </h2>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              <div className="space-y-4">
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span>TELOMERE LENGTH</span>
                    <span>12.5 kb</span>
                  </div>
                  <div className="h-2 bg-blue-900/30 rounded-full overflow-hidden">
                    <div className="h-full bg-blue-500 w-[83%]"></div>
                  </div>
                </div>
                <div>
                  <div className="flex justify-between text-xs mb-1">
                    <span>NAD+ CONCENTRATION</span>
                    <span>92%</span>
                  </div>
                  <div className="h-2 bg-blue-900/30 rounded-full overflow-hidden">
                    <div className="h-full bg-green-500 w-[92%]"></div>
                  </div>
                </div>
              </div>
              <div className="flex flex-col items-center justify-center p-4 bg-black/40 border border-blue-900/30 rounded">
                <div className="text-5xl font-black text-white">0.88</div>
                <div className="text-[10px] uppercase mt-2 tracking-tighter">HealthSpan Index</div>
              </div>
            </div>
          </section>

          <section className="bg-blue-950/20 border border-blue-900/50 p-6 rounded-lg">
            <h2 className="text-xl font-bold mb-4">Neural Synthesis (AggreResearch)</h2>
            <div className="space-y-4 text-sm">
              <div className="border-l-2 border-yellow-500 pl-4 py-1">
                <div className="font-bold text-yellow-500 text-xs">[CONFLICT RESOLVED]</div>
                <p className="text-blue-200">NMN vs NR Efficiency: Consensus achieved via @Council. NMN prioritized for performance_peak.</p>
              </div>
              <div className="border-l-2 border-blue-500 pl-4 py-1">
                <div className="font-bold text-blue-500 text-xs">[NEW DISCOVERY]</div>
                <p className="text-blue-200">EXG-34217 Clinical Trial: Sustained telomere lengthening verified in human TBD patients.</p>
              </div>
            </div>
          </section>
        </div>

        {/* System Side-bar */}
        <div className="space-y-8">
          <aside className="bg-blue-900/10 border border-blue-900/50 p-6 rounded-lg">
            <h3 className="text-xs font-bold text-blue-500 uppercase tracking-widest mb-4">Neural Resource Allocation</h3>
            <div className="space-y-3">
              <div className="flex justify-between text-sm">
                <span className="opacity-70">Main Brain:</span>
                <span className="text-white">qwen3.6-27b</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="opacity-70">Worker Pool:</span>
                <span className="text-white">8 Active Processes</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="opacity-70">Metabolic Mode:</span>
                <span className="text-green-400">Stable (WAL)</span>
              </div>
            </div>
          </aside>

          <aside className="bg-blue-900/10 border border-blue-900/50 p-6 rounded-lg">
            <h3 className="text-xs font-bold text-blue-500 uppercase tracking-widest mb-4">Metabolic Audit Log</h3>
            <div className="text-[10px] space-y-2 opacity-60 overflow-y-auto max-h-40">
              <p>11:00:22 [INFO] AggreResearch: Fetching 2026 data...</p>
              <p>11:05:41 [PASS] FactGraph: 3 clinical facts injected.</p>
              <p>11:12:09 [WARN] @Council: Contradiction detected in NR/NMN.</p>
              <p>11:18:33 [INFO] D-Genesis: Tool 'biomarker_integrator' synthesized.</p>
              <p>11:22:15 [PASS] Resilience: Swarm scaled to 8 workers.</p>
              <p>11:30:59 [INFO] Checkpoint: Phase 4 integrity verified.</p>
            </div>
          </aside>
        </div>
      </main>

      <footer className="mt-12 pt-4 border-t border-blue-950 text-[10px] flex justify-between opacity-30">
        <div>B-OS KERNEL v2.8.0-DELTA</div>
        <div>LATENCY: 8ms | CPU: 12% | MEM: 4.2GB</div>
      </footer>
    </div>
  );
};

export default Dashboard;
