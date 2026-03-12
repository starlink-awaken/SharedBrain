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
单元测试：LinkManager 符号链接管理器

测试范围：
- 符号链接创建
- 符号链接验证
- 损坏链接检测和恢复
- 操作摘要统计
"""

import os
import sys
import tempfile
from pathlib import Path
from unittest import TestCase

# ── 标准导入 ─────────────────────────────────────────────────

try:
    from bootstrap import LinkManager
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent.parent.parent

    # nucleus/Z-Spore (bootstrap.py is here)
    z_spore_path = root_path / "nucleus/Z-Spore"
    if str(z_spore_path) not in sys.path:
        sys.path.insert(0, str(z_spore_path))

    from bootstrap import LinkManager


class TestLinkManager(TestCase):
    """测试 LinkManager 类"""

    def setUp(self):
        """每个测试前的设置"""
        # 创建临时工作目录
        self.workspace = Path(tempfile.mkdtemp())
        self.spore_root = self.workspace / "nucleus" / "Z-Spore"
        self.spore_root.mkdir(parents=True)

        # 创建测试源文件
        self.test_source = self.spore_root / "test_file.py"
        self.test_source.write_text("# test file")

        # 创建 LinkManager 实例
        self.link_manager = LinkManager(self.workspace, self.spore_root)

    def tearDown(self):
        """每个测试后的清理"""
        # 清理临时目录
        import shutil

        if os.path.exists(self.workspace):
            shutil.rmtree(self.workspace)

    def test_create_symlink(self):
        """测试创建符号链接"""
        dst_rel = "target/test_link.py"
        result = self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 应该成功
        self.assertTrue(result)

        # 验证链接存在
        dst_abs = self.workspace / dst_rel
        self.assertTrue(dst_abs.is_symlink())

        # 验证链接指向正确的文件
        link_target = dst_abs.resolve()
        self.assertEqual(link_target, self.test_source.resolve())

    def test_verify_symlink(self):
        """测试验证符号链接"""
        dst_rel = "target/test_link.py"

        # 创建链接
        self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 验证链接
        dst_abs = self.workspace / dst_rel
        is_valid = self.link_manager.verify_symlink(dst_abs, self.test_source)

        # 应该是有效的
        self.assertTrue(is_valid)

    def test_verify_broken_symlink(self):
        """测试验证损坏的符号链接"""
        dst_rel = "target/test_link.py"
        dst_abs = self.workspace / dst_rel

        # 创建一个指向不存在文件的链接
        dst_abs.parent.mkdir(parents=True, exist_ok=True)
        nonexistent_source = self.spore_root / "nonexistent.py"
        dst_abs.symlink_to(os.path.relpath(nonexistent_source, dst_abs.parent))

        # 验证链接 - 指向正确路径（即使目标不存在），所以应该返回 True
        is_valid = self.link_manager.verify_symlink(dst_abs, nonexistent_source)
        self.assertTrue(is_valid)

        # 如果指向不同的路径，则应该返回 False
        wrong_source = self.spore_root / "wrong_file.py"
        is_valid = self.link_manager.verify_symlink(dst_abs, wrong_source)
        self.assertFalse(is_valid)

    def test_update_existing_symlink(self):
        """测试更新已存在的符号链接"""
        dst_rel = "target/test_link.py"

        # 创建第一个源文件
        source1 = self.spore_root / "source1.py"
        source1.write_text("# source 1")

        # 创建链接到 source1
        self.link_manager.create_or_update_link("source1.py", dst_rel)

        # 创建第二个源文件
        source2 = self.spore_root / "source2.py"
        source2.write_text("# source 2")

        # 更新链接到 source2
        result = self.link_manager.create_or_update_link("source2.py", dst_rel)

        # 应该成功
        self.assertTrue(result)

        # 验证链接指向 source2
        dst_abs = self.workspace / dst_rel
        link_target = dst_abs.resolve()
        self.assertEqual(link_target, source2.resolve())

    def test_skip_missing_source(self):
        """测试跳过不存在的源文件"""
        dst_rel = "target/test_link.py"
        result = self.link_manager.create_or_update_link("nonexistent.py", dst_rel)

        # 应该失败
        self.assertFalse(result)

        # 不应该创建链接
        dst_abs = self.workspace / dst_rel
        self.assertFalse(dst_abs.exists())

    def test_skip_valid_symlink(self):
        """测试跳过有效的符号链接"""
        dst_rel = "target/test_link.py"

        # 创建链接
        self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 记录创建前的统计
        stats_before = self.link_manager.stats.copy()

        # 再次尝试创建相同的链接
        result = self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 应该成功
        self.assertTrue(result)

        # 应该被验证而不是重新创建
        stats_after = self.link_manager.stats
        self.assertEqual(stats_after["verified"], stats_before["verified"] + 1)
        self.assertEqual(stats_after["created"], stats_before["created"])

    def test_statistics(self):
        """测试操作统计"""
        # 创建多个链接
        self.link_manager.create_or_update_link("test_file.py", "target/link1.py")
        self.link_manager.create_or_update_link("test_file.py", "target/link2.py")
        self.link_manager.create_or_update_link("nonexistent.py", "target/link3.py")

        # 验证统计
        self.assertEqual(self.link_manager.stats["total"], 3)
        self.assertEqual(self.link_manager.stats["created"], 2)
        self.assertEqual(self.link_manager.stats["skipped"], 1)
        self.assertEqual(self.link_manager.stats["failed"], 0)

    def test_create_nested_directory(self):
        """测试创建嵌套目标目录"""
        dst_rel = "deep/nested/path/test_link.py"

        # 创建链接
        result = self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 应该成功
        self.assertTrue(result)

        # 验证链接存在
        dst_abs = self.workspace / dst_rel
        self.assertTrue(dst_abs.is_symlink())


class TestLinkManagerErrorCases(TestCase):
    """测试 LinkManager 的错误情况"""

    def setUp(self):
        """每个测试前的设置"""
        self.workspace = Path(tempfile.mkdtemp())
        self.spore_root = self.workspace / "nucleus" / "Z-Spore"
        self.spore_root.mkdir(parents=True)

        self.test_source = self.spore_root / "test_file.py"
        self.test_source.write_text("# test file")

        self.link_manager = LinkManager(self.workspace, self.spore_root)

    def tearDown(self):
        """每个测试后的清理"""
        import shutil

        if os.path.exists(self.workspace):
            shutil.rmtree(self.workspace)

    def test_permission_denied(self):
        """测试权限拒绝情况"""
        # 创建只读目录
        readonly_dir = self.workspace / "readonly"
        readonly_dir.mkdir()
        os.chmod(readonly_dir, 0o444)  # 只读

        try:
            # 尝试在只读目录中创建链接
            dst_rel = "readonly/test_link.py"
            result = self.link_manager.create_or_update_link("test_file.py", dst_rel)

            # 应该失败
            self.assertFalse(result)

            # 统计应该显示失败
            self.assertGreater(self.link_manager.stats["failed"], 0)
        finally:
            # 恢复权限以便清理
            os.chmod(readonly_dir, 0o755)

    def test_replace_file_with_symlink(self):
        """测试用符号链接替换普通文件"""
        dst_rel = "target/test_link.py"
        dst_abs = self.workspace / dst_rel
        dst_abs.parent.mkdir(parents=True, exist_ok=True)

        # 创建一个普通文件
        dst_abs.write_text("# regular file")

        # 尝试创建符号链接
        result = self.link_manager.create_or_update_link("test_file.py", dst_rel)

        # 应该成功（旧文件被替换）
        self.assertTrue(result)

        # 应该是符号链接
        self.assertTrue(dst_abs.is_symlink())


class TestLinkManagerPlatformSpecific(TestCase):
    """测试 LinkManager 的平台特定行为"""

    def setUp(self):
        """每个测试前的设置"""
        self.workspace = Path(tempfile.mkdtemp())
        self.spore_root = self.workspace / "nucleus" / "Z-Spore"
        self.spore_root.mkdir(parents=True)

        self.test_source = self.spore_root / "test_file.py"
        self.test_source.write_text("# test file")

        self.link_manager = LinkManager(self.workspace, self.spore_root)

    def tearDown(self):
        """每个测试后的清理"""
        import shutil

        if os.path.exists(self.workspace):
            shutil.rmtree(self.workspace)

    def test_relative_symlink(self):
        """测试相对路径符号链接"""
        dst_rel = "target/test_link.py"

        self.link_manager.create_or_update_link("test_file.py", dst_rel)

        dst_abs = self.workspace / dst_rel

        # 检查是否使用相对路径
        link_target = os.readlink(dst_abs)
        self.assertTrue(not os.path.isabs(link_target), "应该使用相对路径")


if __name__ == "__main__":
    import unittest

    unittest.main()
