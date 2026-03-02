"""
---
Type: Organ
Status: ALPHA
Version: 1.0.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] METABOLIC_DAG_SAFETY"
Summary: '代谢锁 (MetabolicLock)：负责对意图粒子拓扑进行安全审计，拦截死锁与循环依赖。'
---
"""
from typing import List, Tuple, Dict, Set
from base_membrane import BaseMembrane

class MetabolicLock(BaseMembrane):
    """代谢锁 - 确保系统调度不进入死循环的物理防线"""

    def __init__(self):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/metabolic_lock.py")

    def validate_dag(self, particles: List) -> Tuple[bool, str]:
        """
        对粒子群进行 DAG 校验 (Topological Sort)。
        
        Returns:
            (is_valid, reason)
        """
        if not particles:
            return True, "DAG_EMPTY"

        # 1. 构建邻接表与入度表
        adj = {p.id: [] for p in particles}
        in_degree = {p.id: 0 for p in particles}
        all_ids = {p.id for p in particles}

        for p in particles:
            for dep_id in p.dependencies:
                if dep_id not in all_ids:
                    return False, f"Unresolvable dependency: {p.id} -> {dep_id}"
                
                # dep_id -> p.id (依赖项指向被依赖项，即执行顺序 dep_id 先，p.id 后)
                # 在拓扑排序中，边是从 前置 连向 后置
                adj[dep_id].append(p.id)
                in_degree[p.id] += 1

        # 2. Kahn's Algorithm
        queue = [nid for nid in all_ids if in_degree[nid] == 0]
        count = 0
        
        while queue:
            u = queue.pop(0)
            count += 1
            for v in adj[u]:
                in_degree[v] -= 1
                if in_degree[v] == 0:
                    queue.append(v)

        # 3. 如果处理的节点数不等于总节点数，说明有环
        if count != len(particles):
            return False, "Circular dependency detected in the intent graph."

        return True, "DAG_VALID"

    def validate_internal_state(self) -> bool:
        return True
