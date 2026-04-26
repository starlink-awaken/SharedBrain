import React from 'react';

const Dashboard = () => {
  return (
    <div className="bg-black text-blue-400 min-h-screen p-8 font-mono">
      <h1 className="text-4xl border-b-2 border-blue-900 mb-8">LONGEVITY SENTINEL v1.0</h1>
      <div className="grid grid-cols-2 gap-8">
        <div className="border border-blue-900 p-4 bg-gray-900">
          <h2 className="text-xl text-yellow-500">FactGraph Status</h2>
          <ul>
            <li>F-LON-01: CRISPR human trials active</li>
            <li>F-CON-01: Caffeine/Telomere conflict (RESOLVED)</li>
          </ul>
        </div>
        <div className="border border-blue-900 p-4 bg-gray-900">
          <h2 className="text-xl text-green-500">Digital Twin Health</h2>
          <div className="text-6xl text-center mt-4">88.2</div>
          <p className="text-center">Telomere Length Index</p>
        </div>
      </div>
      <div className="mt-8 text-xs opacity-50">
        System: qwen/qwen3.6-27b | Swarm Status: HEALTHY
      </div>
    </div>
  );
};

export default Dashboard;
