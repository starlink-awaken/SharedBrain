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


class TestIntentParticle(unittest.TestCase):
    def test_serialization_cycle(self):
        """测试粒子序列化与反序列化的物理完整性"""
        p = IntentParticle(
            intent="Test intent", estimated_eu=2.5, required_capabilities=["test.cap"]
        )

        # 1. 转换为字典
        data = p.to_dict()
        self.assertEqual(data["intent"], "Test intent")
        self.assertEqual(data["estimated_eu"], 2.5)
        self.assertEqual(data["stage"], "ingested")
        self.assertIn("test.cap", data["required_capabilities"])

        # 2. 从字典还原
        p2 = IntentParticle.from_dict(data)
        self.assertEqual(p2.id, p.id)
        self.assertEqual(p2.intent, "Test intent")
        self.assertEqual(p2.stage, MetabolicStage.INGESTED)
        self.assertEqual(p2.estimated_eu, 2.5)

    def test_dependency_readiness(self):
        """测试依赖就绪检查逻辑"""
        p = IntentParticle(intent="Child task", dependencies=["INTENT-1", "INTENT-2"])

        self.assertFalse(p.is_ready(["INTENT-1"]))
        self.assertTrue(p.is_ready(["INTENT-1", "INTENT-2"]))
        self.assertTrue(p.is_ready(["INTENT-1", "INTENT-2", "INTENT-3"]))


if __name__ == "__main__":
    unittest.main()
