import unittest
import sys
import os
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from metabolic_lock import MetabolicLock
from intent_particle import IntentParticle

class TestMetabolicLock(unittest.TestCase):
    def setUp(self):
        self.lock = MetabolicLock()

    def test_validate_valid_dag(self):
        """测试合法的 DAG"""
        p1 = IntentParticle(id="P1", intent="Task 1")
        p2 = IntentParticle(id="P2", intent="Task 2", dependencies=["P1"])
        p3 = IntentParticle(id="P3", intent="Task 3", dependencies=["P2"])
        
        is_valid, reason = self.lock.validate_dag([p1, p2, p3])
        self.assertTrue(is_valid)
        self.assertEqual(reason, "DAG_VALID")

    def test_validate_circular_dependency(self):
        """测试循环依赖的拦截"""
        # P1 -> P2 -> P1
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["P2"])
        p2 = IntentParticle(id="P2", intent="Task 2", dependencies=["P1"])
        
        is_valid, reason = self.lock.validate_dag([p1, p2])
        self.assertFalse(is_valid)
        self.assertIn("Circular dependency detected", reason)

    def test_validate_self_dependency(self):
        """测试自依赖的拦截"""
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["P1"])
        
        is_valid, reason = self.lock.validate_dag([p1])
        self.assertFalse(is_valid)
        self.assertIn("Circular dependency detected", reason)

    def test_validate_missing_dependency(self):
        """测试缺失依赖的警告（在同一批次内无法解析）"""
        p1 = IntentParticle(id="P1", intent="Task 1", dependencies=["NONEXISTENT"])
        
        # 严格模式下应该报错，或者至少标记
        is_valid, reason = self.lock.validate_dag([p1])
        # 如果是分批次执行，可能允许缺失，但此处我们假设所有子粒子都在一起
        self.assertFalse(is_valid)
        self.assertIn("Unresolvable dependency", reason)

if __name__ == "__main__":
    unittest.main()
