'use client';

import { useEffect, useRef, useState } from 'react';
import { ForceGraph3D } from 'react-force-graph';
import * as THREE from 'three';

interface MatrixNode {
  id: string;
  pillar: number;
  layer: number;
  name: string;
  type: string;
  status: string;
  maturity: number;
}

interface MatrixData {
  nodes: MatrixNode[];
  links: Array<{ source: string; target: string }>;
}

interface CoherenceGraph3DProps {
  data?: MatrixData;
  className?: string;
}

export function CoherenceGraph3D({ data, className }: CoherenceGraph3DProps) {
  const fgRef = useRef<any>();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  const getMaturityColor = (maturity: number) => {
    if (maturity >= 80) return '#00f5d4'; // Cyan (Alive)
    if (maturity >= 60) return '#eab308'; // Yellow (Active)
    if (maturity >= 40) return '#f97316'; // Orange (Stagnant)
    return '#ef4444'; // Red (Red-shift/Dying)
  };

  const mockData: MatrixData = {
    nodes: [
      { id: '08-ILSGateway', pillar: 8, layer: 2, name: 'ILS Gateway', type: 'INFRA', status: 'ACTIVE', maturity: 86 },
      { id: '08-CryptEngine', pillar: 8, layer: 2, name: 'Crypt Engine', type: 'INFRA', status: 'ACTIVE', maturity: 72 },
      { id: '06-RFC', pillar: 6, layer: 1, name: 'RFC Theory', type: 'CONTEXT', status: 'ACTIVE', maturity: 65 },
      { id: '07-Memory', pillar: 7, layer: 2, name: 'Memory System', type: 'INFRA', status: 'ACTIVE', maturity: 78 },
      { id: '09-Governance', pillar: 9, layer: 1, name: 'Governance', type: 'GOVERNANCE', status: 'ACTIVE', maturity: 82 },
    ],
    links: [
      { source: '06-RFC', target: '07-Memory' },
      { source: '07-Memory', target: '08-ILSGateway' },
      { source: '07-Memory', target: '08-CryptEngine' },
      { source: '08-ILSGateway', target: '09-Governance' },
    ],
  };

  if (!mounted) return <div className="h-[600px] w-full bg-gray-900 animate-pulse rounded-lg" />;

  return (
    <div className={`h-[600px] w-full bg-black rounded-lg shadow-2xl overflow-hidden ${className}`}>
      <ForceGraph3D
        ref={fgRef}
        graphData={data || mockData}
        nodeLabel={(node: any) => `${node.name} (${node.maturity}%)`}
        nodeColor={(node: any) => getMaturityColor(node.maturity)}
        nodeVal={(node: any) => (100 - node.maturity) / 10 + 2} // Lower maturity = higher "mass" (Gravity)
        linkDirectionalParticles={2}
        linkDirectionalParticleSpeed={0.005}
        backgroundColor="#000000"
        onNodeClick={(node: any) => {
          // Aim at node from outside
          const distance = 40;
          const distRatio = 1 + distance / Math.hypot(node.x, node.y, node.z);
          fgRef.current.cameraPosition(
            { x: node.x * distRatio, y: node.y * distRatio, z: node.z * distRatio },
            node,
            3000
          );
        }}
        nodeThreeObject={(node: any) => {
          // Create a custom glow effect for "Alive" nodes
          const geometry = new THREE.SphereGeometry(5);
          const material = new THREE.MeshPhongMaterial({
            color: getMaturityColor(node.maturity),
            transparent: true,
            opacity: 0.8,
            shininess: 100
          });
          return new THREE.Mesh(geometry, material);
        }}
        nodeThreeObjectExtend={false}
      />
    </div>
  );
}
