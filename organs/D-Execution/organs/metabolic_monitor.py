"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import logging

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.intent_particle import IntentParticle, MetabolicStage

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Organ
Status: BETA
Version: 1.0.0
Owner: '@Architect'
Authority: organs/D-Execution/AGENTS.md
Layer: L3
Constraint: "[!!] METABOLIC_MONITOR_SETTLEMENT"
Summary: '代谢监控器 (MetabolicMonitor)：负责追踪意图粒子的生命周期，并触发能量结算。'
---
"""

_log = logging.getLogger(__name__)

class MetabolicMonitor(BaseMembrane):
    """代谢监控器 - 系统的生命体征监控与结算中心"""

    def __init__(self, energy_ledger):
        super().__init__(metadata_path="organs/D-Execution/organs/metabolic_monitor.py")
        self.energy_ledger = energy_ledger

    def settle(self, particle: IntentParticle) -> bool:
        """
        对已完成或已排泄的粒子进行能量结算。

        Args:
            particle: IntentParticle 实例

        Returns:
            结算是否成功
        """
        if not particle.assigned_role:
            return False

        try:
            # [Evolution V2] 优先使用真实 Usage 扣费 (Surgery 6.2)
            if particle.usage:
                self.energy_ledger.deduct_usage(
                    agent_id=particle.assigned_role,
                    operation="INTENT_EXECUTION",
                    ref_id=particle.id,
                    usage=particle.usage,
                )
            else:
                # 兜底：使用预估扣费 (Legacy deduct_eu)
                self.energy_ledger.deduct_eu(
                    agent_id=particle.assigned_role,
                    operation="INTENT_EXECUTION",
                    ref_id=particle.id,
                )

            # 2. 如果合成成功，给予价值奖励 (Nectar)
            if particle.stage == MetabolicStage.SYNTHESIZED:
                self.energy_ledger.credit_eu(
                    amount=particle.expected_nectar, memo=f"Nectar for {particle.id}"
                )

            return True
        except (TypeError, ValueError, AttributeError):
            _log.info("⚠️ [MetabolicMonitor] Settlement failed for {particle.id}: {e}")
            return False

    def validate_internal_state(self) -> bool:
        """验证监控器内部状态。

        Returns:
            如果能量账本已初始化则返回 True。
        """
        return self.energy_ledger is not None
