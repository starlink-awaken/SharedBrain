"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Metabolic Lock ≡ Test
# 内涵 ≝ {Test, Metabolic, Lock}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetabolicLock)}
# 功能 ⊢ {Test_Metabolic, Metabolic_Lock, Lock_Init}
# =============================================================================
import os
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_particle import IntentParticle
from metabolic_lock import MetabolicLock


class TestMetabolicLock(unittest.TestCase):
    def setUp(self):
        self.lock = MetabolicLock()

    def test_validate_valid_dag(self):
        """测试合法的 DAG"""
        p1 = IntentParticle(id="P1", intent="Task 1")
        p2 = IntentParticle(id="P2", intent="Task 2", dependencies=["P1"])
        p3 = IntentParticle(id="P3", intent="Task 3", dependencies=["P2"])

        is_valid, level, reason = self.lock.validate_dag([p1, p2, p3])
        self.assertTrue(is_valid)
        self.assertEqual(level, "PASS")
        self.assertEqual(reason, "DAG_VALID")

    def test_validate_circular_dependency(self):
        """测试循环依赖的拦截"""
        # P1 -> P2 -> P1
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["P2"])
        p2 = IntentParticle(id="P2", intent="Task 2", dependencies=["P1"])

        is_valid, level, reason = self.lock.validate_dag([p1, p2])
        self.assertFalse(is_valid)
        self.assertEqual(level, "FATAL")
        self.assertIn("Circular dependency detected", reason)

    def test_validate_self_dependency(self):
        """测试自依赖的拦截"""
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["P1"])

        is_valid, level, reason = self.lock.validate_dag([p1])
        self.assertFalse(is_valid)
        self.assertEqual(level, "FATAL")
        self.assertIn("Circular dependency detected", reason)

    def test_validate_missing_dependency(self):
        """测试缺失依赖的拦截"""
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["NONEXISTENT"])

        is_valid, level, reason = self.lock.validate_dag([p1])
        self.assertFalse(is_valid)
        self.assertEqual(level, "FATAL")
        self.assertIn("Unresolvable dependency", reason)

    def test_energy_budget_valid(self):
        """测试能量预算充足"""
        particles = [
            IntentParticle(id="P1", estimated_eu=10.0),
            IntentParticle(id="P2", estimated_eu=20.0),
        ]
        # 假设余额 100
        is_ok, level, reason = self.lock.validate_energy_budget(particles, current_balance=100.0)
        self.assertTrue(is_ok)
        self.assertEqual(level, "PASS")

    def test_energy_budget_warning(self):
        """测试高能耗预警 (消耗 > 50% 余额)"""
        particles = [IntentParticle(id="P1", estimated_eu=60.0)]
        is_ok, level, reason = self.lock.validate_energy_budget(particles, current_balance=100.0)
        self.assertTrue(is_ok)  # 依然允许，但给出警告
        self.assertEqual(level, "WARNING")
        self.assertIn("High energy consumption", reason)

    def test_energy_budget_fatal(self):
        """测试能量破产 (消耗 > 余额)"""
        particles = [IntentParticle(id="P1", estimated_eu=150.0)]
        is_ok, level, reason = self.lock.validate_energy_budget(particles, current_balance=100.0)
        self.assertFalse(is_ok)
        self.assertEqual(level, "FATAL")
        self.assertIn("Energy bankruptcy", reason)


if __name__ == "__main__":
    unittest.main()
