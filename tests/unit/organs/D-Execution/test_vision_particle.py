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
# Component ≡ Vision_Particle_Test
# 内涵 ≝ {Test, Vision, Particle, Inheritance}
# =============================================================================

import os
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

# 假设我们在 intent_particle.py 中实现 VisionParticle
from intent_particle import IntentParticle, MetabolicStage, VisionParticle


class TestVisionParticle(unittest.TestCase):
    def test_vision_particle_inheritance(self):
        """测试 VisionParticle 是否正确继承自 IntentParticle 并扩展了领域特征"""
        vp = VisionParticle(
            intent="Build an AI OS",
            vision_domain="system_architecture",
            strategic_goals=["Anti-entropy", "Self-sustainability"],
            estimated_eu=100.0,
        )

        # 1. 验证基础属性
        self.assertIsInstance(vp, IntentParticle)
        self.assertEqual(vp.intent, "Build an AI OS")
        self.assertEqual(vp.stage, MetabolicStage.INGESTED)

        # 2. 验证扩展属性
        self.assertEqual(vp.vision_domain, "system_architecture")
        self.assertIn("Anti-entropy", vp.strategic_goals)

        # 3. 测试序列化
        data = vp.to_dict()
        self.assertEqual(data["vision_domain"], "system_architecture")
        self.assertIn("Anti-entropy", data["strategic_goals"])
        self.assertEqual(data["particle_type"], "vision")  # 期望有一个类型标识

        # 4. 测试反序列化 (假设我们在工厂方法中支持多态还原)
        # 这里验证 from_dict 能否正确还原出 VisionParticle 类型
        vp2 = IntentParticle.from_dict(data)
        self.assertIsInstance(vp2, VisionParticle)
        self.assertEqual(vp2.vision_domain, "system_architecture")
        self.assertEqual(vp2.id, vp.id)


if __name__ == "__main__":
    unittest.main()
