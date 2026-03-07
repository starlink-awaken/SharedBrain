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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_particle import IntentParticle, MetabolicStage


class TestIntentResilience(unittest.TestCase):
    def test_retry_logic(self):
        """测试粒子重试计数逻辑"""
        p = IntentParticle(intent="Flaky task", max_retries=2)

        # 第一次失败
        p.retry_count += 1
        p.failure_reason = "Network error"
        self.assertEqual(p.retry_count, 1)
        self.assertTrue(p.retry_count <= p.max_retries)

        # 第二次失败
        p.retry_count += 1
        self.assertEqual(p.retry_count, 2)
        self.assertTrue(p.retry_count <= p.max_retries)

        # 超过上限
        p.retry_count += 1
        self.assertFalse(p.retry_count <= p.max_retries)

    def test_failure_transition(self):
        """测试失败后的状态转移逻辑（模拟）"""
        p = IntentParticle(intent="Critical task")
        p.stage = MetabolicStage.METABOLIZING

        # 模拟执行失败
        p.retry_count += 1
        if p.retry_count > p.max_retries:
            p.stage = MetabolicStage.EXCRETED
        else:
            # 重置为已吸收，等待重新代谢
            p.stage = MetabolicStage.ABSORBED

        self.assertEqual(p.stage, MetabolicStage.ABSORBED)


if __name__ == "__main__":
    unittest.main()
