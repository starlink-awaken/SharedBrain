"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Dynamic Budgeting ≡ Test
# 内涵 ≝ {Test, Dynamic, Budgeting}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestDynamicBudgeting)}
# 功能 ⊢ {Test_Dynamic, Dynamic_Budgeting, Budgeting_Init}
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


class TestDynamicBudgetingLoop(unittest.TestCase):
    def setUp(self):
        self.ledger = MagicMock()
        self.monitor = MetabolicMonitor(self.ledger)

    def test_full_usage_deduction_loop(self):
        """测试从 Usage 记录到 Monitor 结算的完整回路"""
        # 1. 模拟一个带有真实 Usage 的粒子
        # 这通常是由 CognitiveGateway 返回并设置到粒子上的
        usage_data = {"prompt_tokens": 1000, "completion_tokens": 500}
        particle = IntentParticle(
            id="INTENT-TOKEN-TEST",
            assigned_role="agent-1",
            stage=MetabolicStage.SYNTHESIZED,
            expected_nectar=5.0,
            usage=usage_data,
        )

        # 2. 触发结算
        self.monitor.settle(particle)

        # 3. 验证是否调用了新的 deduct_usage 接口且参数正确
        self.ledger.deduct_usage.assert_called_with(
            agent_id="agent-1",
            operation="INTENT_EXECUTION",
            ref_id="INTENT-TOKEN-TEST",
            usage=usage_data,
        )

        # 4. 验证奖励发放
        self.ledger.credit_eu.assert_called_with(amount=5.0, memo="Nectar for INTENT-TOKEN-TEST")


if __name__ == "__main__":
    unittest.main()
