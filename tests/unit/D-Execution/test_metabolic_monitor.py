
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Economy/organs"))

from intent_particle import IntentParticle, MetabolicStage
from metabolic_monitor import MetabolicMonitor


class TestMetabolicMonitor(unittest.TestCase):
    def setUp(self):
        self.ledger = MagicMock()
        self.monitor = MetabolicMonitor(self.ledger)

    def test_settle_on_synthesis(self):
        """测试粒子合成时的能量结算"""
        particle = IntentParticle(
            id="INTENT-1",
            intent="Test task",
            stage=MetabolicStage.SYNTHESIZED,
            actual_eu=1.5,
            expected_nectar=2.0,
            assigned_role="developer-1"
        )

        self.monitor.settle(particle)

        # 应该调用扣费 (如果尚未扣除) 和 奖励
        # 在我们的设计中，synthesis 时进行最终结算
        self.ledger.deduct_eu.assert_called_with(
            agent_id="developer-1",
            operation="INTENT_EXECUTION",
            ref_id="INTENT-1"
        )
        self.ledger.credit_eu.assert_called_with(
            amount=2.0,
            memo="Nectar for INTENT-1"
        )

    def test_excretion_cleanup(self):
        """测试粒子排泄（失败）时的处理"""
        particle = IntentParticle(
            id="INTENT-2",
            intent="Failed task",
            stage=MetabolicStage.EXCRETED,
            assigned_role="developer-1"
        )

        self.monitor.settle(particle)

        # 失败任务不给予奖励，但仍扣除能量（消耗了算力）
        self.ledger.deduct_eu.assert_called()
        self.ledger.credit_eu.assert_not_called()

    def test_settle_no_role(self):
        """测试无角色粒子的结算（应直接返回 False）"""
        particle = IntentParticle(id="INTENT-3")
        result = self.monitor.settle(particle)
        self.assertFalse(result)

    def test_settle_ledger_exception(self):
        """测试账本异常时的容错"""
        self.ledger.deduct_eu.side_effect = Exception("DB Error")
        particle = IntentParticle(
            id="INTENT-4",
            assigned_role="operator-1",
            stage=MetabolicStage.SYNTHESIZED
        )
        result = self.monitor.settle(particle)
        self.assertFalse(result)

if __name__ == "__main__":
    unittest.main()
