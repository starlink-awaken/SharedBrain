import logging

from base_membrane import BaseMembrane

"""
---
Type: Organ
Status: BETA
Version: 1.1.0
Owner: '@Architect'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] METABOLIC_DAG_SAFETY"
Summary: '代谢锁 (MetabolicLock)：负责对意图粒子拓扑与能量预算进行安全审计，拦截死锁与破产。'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metabolic Lock ≡ Module
# 内涵 ≝ {Metabolic, Lock}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, MetabolicLock)}
# 功能 ⊢ {Metabolic_Lock, Init_Metabolic, Validate_Lock}
# =============================================================================


_log = logging.getLogger(__name__)

class MetabolicLock(BaseMembrane):
    """代谢锁 - 确保系统调度不进入死循环且不发生能量破产的物理防线"""

    def __init__(self):
        super().__init__(metadata_path="nucleus/Z-Microkernel/organs/metabolic_lock.py")

    def validate_dag(self, particles: list) -> tuple[bool, str, str]:
        """对粒子群进行 DAG 校验 (Topological Sort)。

        Args:
            particles: IntentParticle 实例列表。

        Returns:
            一个元组 (is_valid, level, reason)，其中 level 为 PASS, WARNING, 或 FATAL。
        """
        if not particles:
            return True, "PASS", "DAG_EMPTY"

        # 1. 构建邻接表与入度表
        adj = {p.id: [] for p in particles}
        in_degree = {p.id: 0 for p in particles}
        all_ids = {p.id for p in particles}

        for p in particles:
            for dep_id in p.dependencies:
                if dep_id not in all_ids:
                    return False, "FATAL", f"Unresolvable dependency: {p.id} -> {dep_id}"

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

        # 3. 结果判定
        if count != len(particles):
            return False, "FATAL", "Circular dependency detected in the intent graph."

        return True, "PASS", "DAG_VALID"

    def validate_energy_budget(
        self, particles: list, current_balance: float
    ) -> tuple[bool, str, str]:
        """验证任务粒子群的能量总预算。

        Args:
            particles: IntentParticle 实例列表。
            current_balance: 当前账户余额 (EU)。

        Returns:
            一个元组 (is_ok, level, reason)。
        """
        total_estimated = sum(p.estimated_eu for p in particles)

        if total_estimated > current_balance:
            return (
                False,
                "FATAL",
                f"Energy bankruptcy: Total required {total_estimated} EU > Balance {current_balance} EU.",
            )

        if total_estimated > current_balance * 0.5:
            return (
                True,
                "WARNING",
                f"High energy consumption: Total required {total_estimated} EU (> 50% Balance).",
            )

        return True, "PASS", "BUDGET_OK"

    def validate_internal_state(self) -> bool:
        return True
