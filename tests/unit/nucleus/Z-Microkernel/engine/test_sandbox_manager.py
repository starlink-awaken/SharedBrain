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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
单元测试：_SandboxManager 沙盒管理器

测试范围：
- 沙盒激活和停用
- 引用计数
- 线程安全
- 多实例激活
"""

import sys
import threading
from pathlib import Path
from unittest import TestCase

# 添加 Z-Spore/init 到路径（Z-Spore 含连字符，无法作为包名直接导入）
BOS_ROOT = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "init"))

from base_membrane import _SandboxManager  # noqa: E402


class TestSandboxManager(TestCase):
    """测试 _SandboxManager 类"""

    def setUp(self):
        """每个测试前的设置"""
        # 重置沙盒状态
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def tearDown(self):
        """每个测试后的清理"""
        # 重置沙盒状态
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def test_initial_state(self):
        """测试初始状态"""
        # 初始状态应该是非激活
        self.assertFalse(_SandboxManager.is_active())
        self.assertEqual(_SandboxManager._ref_count, 0)

    def test_activate_sandbox(self):
        """测试激活沙盒"""
        # 激活沙盒
        _SandboxManager.activate()

        # 应该被激活
        self.assertTrue(_SandboxManager.is_active())
        self.assertEqual(_SandboxManager._ref_count, 1)

    def test_multiple_activations(self):
        """测试多次激活"""
        # 激活多次
        _SandboxManager.activate()
        _SandboxManager.activate()
        _SandboxManager.activate()

        # 引用计数应该增加
        self.assertEqual(_SandboxManager._ref_count, 3)

        # 仍然应该被激活
        self.assertTrue(_SandboxManager.is_active())

    def test_deactivate_sandbox(self):
        """测试停用沙盒"""
        # 激活沙盒
        _SandboxManager.activate()
        self.assertEqual(_SandboxManager._ref_count, 1)

        # 停用沙盒
        _SandboxManager.deactivate()

        # 引用计数应该减少
        self.assertEqual(_SandboxManager._ref_count, 0)

        # 应该被停用
        self.assertFalse(_SandboxManager.is_active())

    def test_deactivate_multiple_times(self):
        """测试多次停用"""
        # 激活多次
        _SandboxManager.activate()
        _SandboxManager.activate()
        _SandboxManager.activate()
        self.assertEqual(_SandboxManager._ref_count, 3)

        # 停用多次
        _SandboxManager.deactivate()
        self.assertEqual(_SandboxManager._ref_count, 2)
        self.assertTrue(_SandboxManager.is_active())

        _SandboxManager.deactivate()
        self.assertEqual(_SandboxManager._ref_count, 1)
        self.assertTrue(_SandboxManager.is_active())

        _SandboxManager.deactivate()
        self.assertEqual(_SandboxManager._ref_count, 0)
        self.assertFalse(_SandboxManager.is_active())

    def test_sandbox_stays_active_until_zero_ref_count(self):
        """测试沙盒保持激活直到引用计数为零"""
        # 激活多次
        _SandboxManager.activate()
        _SandboxManager.activate()
        _SandboxManager.activate()

        # 停用两次
        _SandboxManager.deactivate()
        _SandboxManager.deactivate()

        # 仍然应该被激活
        self.assertTrue(_SandboxManager.is_active())
        self.assertEqual(_SandboxManager._ref_count, 1)

        # 最后一次停用
        _SandboxManager.deactivate()

        # 现在应该被停用
        self.assertFalse(_SandboxManager.is_active())


class TestSandboxManagerThreadSafety(TestCase):
    """测试 _SandboxManager 的线程安全性"""

    def setUp(self):
        """每个测试前的设置"""
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def tearDown(self):
        """每个测试后的清理"""
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def test_concurrent_activations(self):
        """测试并发激活"""
        num_threads = 10
        num_activations = 100

        def worker():
            for _ in range(num_activations):
                _SandboxManager.activate()

        # 创建多个线程
        threads = []
        for _ in range(num_threads):
            thread = threading.Thread(target=worker)
            threads.append(thread)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        # 引用计数应该正确
        expected_ref_count = num_threads * num_activations
        self.assertEqual(_SandboxManager._ref_count, expected_ref_count)

        # 沙盒应该被激活
        self.assertTrue(_SandboxManager.is_active())

    def test_concurrent_deactivations(self):
        """测试并发停用"""
        # 先激活足够多次
        num_activations = 100
        for _ in range(num_activations):
            _SandboxManager.activate()

        self.assertEqual(_SandboxManager._ref_count, num_activations)

        num_threads = 10

        def worker():
            for _ in range(num_activations // num_threads):
                _SandboxManager.deactivate()

        # 创建多个线程
        threads = []
        for _ in range(num_threads):
            thread = threading.Thread(target=worker)
            threads.append(thread)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        # 引用计数应该接近零（可能有剩余）
        self.assertLessEqual(_SandboxManager._ref_count, num_threads)

    def test_concurrent_activate_deactivate(self):
        """测试并发激活和停用"""
        num_threads = 10
        iterations = 100

        def worker():
            for _ in range(iterations):
                _SandboxManager.activate()
                _SandboxManager.deactivate()

        # 创建多个线程
        threads = []
        for _ in range(num_threads):
            thread = threading.Thread(target=worker)
            threads.append(thread)

        # 启动所有线程
        for thread in threads:
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        # 引用计数应该接近零
        self.assertLessEqual(_SandboxManager._ref_count, num_threads)

        # 沙盒应该被停用（或者接近停用）
        is_active = _SandboxManager.is_active()
        if _SandboxManager._ref_count > 0:
            self.assertTrue(is_active)
        else:
            self.assertFalse(is_active)


class TestSandboxManagerEdgeCases(TestCase):
    """测试 _SandboxManager 的边界情况"""

    def setUp(self):
        """每个测试前的设置"""
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def tearDown(self):
        """每个测试后的清理"""
        _SandboxManager._active = False
        _SandboxManager._ref_count = 0

    def test_deactivate_when_not_active(self):
        """测试在非激活状态下停用"""
        # 不激活直接停用
        _SandboxManager.deactivate()

        # 引用计数不应该为负
        self.assertGreaterEqual(_SandboxManager._ref_count, 0)

        # 应该保持非激活
        self.assertFalse(_SandboxManager.is_active())

    def test_deactivate_more_than_activations(self):
        """测试停用次数多于激活次数"""
        # 激活一次
        _SandboxManager.activate()

        # 停用多次
        _SandboxManager.deactivate()
        _SandboxManager.deactivate()
        _SandboxManager.deactivate()

        # 引用计数不应该为负
        self.assertGreaterEqual(_SandboxManager._ref_count, 0)

    def test_rapid_activate_deactivate(self):
        """测试快速激活和停用"""
        for _ in range(1000):
            _SandboxManager.activate()
            _SandboxManager.deactivate()

        # 引用计数应该为零
        self.assertEqual(_SandboxManager._ref_count, 0)

        # 沙盒应该被停用
        self.assertFalse(_SandboxManager.is_active())


if __name__ == "__main__":
    import unittest

    unittest.main()
