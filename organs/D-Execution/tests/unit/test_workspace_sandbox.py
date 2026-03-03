"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/tests/unit/test_workspace_sandbox.py'
Tags:
- auto-metadata
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
Unit Tests for WorkspaceSandbox and WorkspaceManager

测试工作空间沙盒和管理的核心功能
"""

import os
import shutil
import sys
import tempfile
import unittest

# 添加路径
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "nucleus/Z-Microkernel/organs")

from workspace_manager import WorkspaceManager
from workspace_sandbox import WorkspaceSandbox


class TestWorkspaceSandbox(unittest.TestCase):
    """WorkspaceSandbox 单元测试"""

    def setUp(self):
        """测试前准备"""
        # 创建临时源目录
        self.source_dir = tempfile.mkdtemp(prefix="test_source_")
        self.workspace_root = os.path.join(tempfile.gettempdir(), "test_workspaces")

        # 在源目录中创建一些测试文件
        self._create_test_files(self.source_dir)

    def tearDown(self):
        """测试后清理"""
        # 清理临时目录
        if os.path.exists(self.source_dir):
            shutil.rmtree(self.source_dir)
        if os.path.exists(self.workspace_root):
            shutil.rmtree(self.workspace_root)

    def _create_test_files(self, directory: str):
        """在目录中创建测试文件。"""
        os.makedirs(directory, exist_ok=True)

        # 创建一些文件
        with open(os.path.join(directory, "file1.txt"), "w") as f:
            f.write("Hello, World!")

        with open(os.path.join(directory, "file2.py"), "w") as f:
            f.write("print('test')")

        # 创建子目录
        subdir = os.path.join(directory, "subdir")
        os.makedirs(subdir, exist_ok=True)

        with open(os.path.join(subdir, "nested.txt"), "w") as f:
            f.write("Nested content")

    def test_initialization(self):
        """测试初始化"""
        sandbox = WorkspaceSandbox(source_path=self.source_dir, workspace_root=self.workspace_root)

        self.assertIsNotNone(sandbox)
        self.assertEqual(sandbox.source_path, os.path.abspath(self.source_dir))
        self.assertTrue(sandbox.workspace_id.startswith("ws_"))
        self.assertTrue(sandbox.workspace_path.startswith(os.path.abspath(self.workspace_root)))

    def test_context_manager(self):
        """测试上下文管理器"""
        with WorkspaceSandbox(self.source_dir, workspace_root=self.workspace_root) as sandbox:
            # 检查工作空间是否创建
            self.assertTrue(os.path.exists(sandbox.workspace_path))

            # 检查文件是否复制
            self.assertTrue(os.path.exists(os.path.join(sandbox.workspace_path, "file1.txt")))
            self.assertTrue(os.path.exists(os.path.join(sandbox.workspace_path, "file2.py")))
            self.assertTrue(
                os.path.exists(os.path.join(sandbox.workspace_path, "subdir", "nested.txt"))
            )

            # 修改一个文件
            modified_file = os.path.join(sandbox.workspace_path, "file1.txt")
            with open(modified_file, "w") as f:
                f.write("Modified content")

            # 创建一个新文件
            new_file = os.path.join(sandbox.workspace_path, "new_file.txt")
            with open(new_file, "w") as f:
                f.write("New file")

        # 退出上下文后，差异应该被计算
        self.assertIsNotNone(sandbox.diff_summary)
        self.assertEqual(sandbox.diff_summary["total_changes"], 2)  # 修改1个，新增1个

    def test_no_changes(self):
        """测试无修改的情况"""
        with WorkspaceSandbox(self.source_dir, workspace_root=self.workspace_root) as sandbox:
            # 不修改任何文件
            pass

        self.assertIsNotNone(sandbox.diff_summary)
        self.assertEqual(sandbox.diff_summary["total_changes"], 0)
        self.assertEqual(len(sandbox.diff_summary["modified_files"]), 0)
        self.assertEqual(len(sandbox.diff_summary["added_files"]), 0)
        self.assertEqual(len(sandbox.diff_summary["deleted_files"]), 0)

    def test_file_deletion(self):
        """测试文件删除"""
        with WorkspaceSandbox(self.source_dir, workspace_root=self.workspace_root) as sandbox:
            # 删除一个文件
            file_to_delete = os.path.join(sandbox.workspace_path, "file1.txt")
            os.remove(file_to_delete)

        self.assertIsNotNone(sandbox.diff_summary)
        self.assertIn("file1.txt", sandbox.diff_summary["deleted_files"])
        self.assertEqual(len(sandbox.diff_summary["deleted_files"]), 1)

    def test_symlink_prevention(self):
        """测试符号链接逃逸预防"""
        # 创建一个符号链接
        link_target = os.path.join(self.source_dir, "symlink_target.txt")
        with open(link_target, "w") as f:
            f.write("Target content")

        link_path = os.path.join(self.source_dir, "symlink.txt")
        os.symlink(link_target, link_path)

        # 启用符号链接预防
        with WorkspaceSandbox(
            self.source_dir, workspace_root=self.workspace_root, prevent_symlink_escape=True
        ) as sandbox:
            workspace_link_path = os.path.join(sandbox.workspace_path, "symlink.txt")

            # 符号链接应该被跳过，因此文件不应该存在
            self.assertFalse(os.path.exists(workspace_link_path))

    def test_custom_workspace_id(self):
        """测试自定义工作空间ID"""
        custom_id = "test_custom_id_123"

        with WorkspaceSandbox(
            self.source_dir, workspace_id=custom_id, workspace_root=self.workspace_root
        ) as sandbox:
            self.assertEqual(sandbox.workspace_id, custom_id)
            self.assertIn(custom_id, sandbox.workspace_path)

    def test_invalid_source_path(self):
        """测试无效的源路径"""
        with self.assertRaises(ValueError):
            WorkspaceSandbox("/nonexistent/path", workspace_root=self.workspace_root)


class TestWorkspaceManager(unittest.TestCase):
    """WorkspaceManager 单元测试"""

    def setUp(self):
        """测试前准备"""
        # 创建临时工作空间根目录
        self.workspace_root = tempfile.mkdtemp(prefix="test_manager_")

        # 创建临时数据库路径
        self.db_path = os.path.join(self.workspace_root, "test_workspaces.db")

        # 初始化管理器
        self.manager = WorkspaceManager(
            workspace_root=self.workspace_root,
            db_path=self.db_path,
            default_quota_mb=10,  # 10MB 配额
        )

        # 创建一些测试工作空间目录
        self.test_workspace_dir = os.path.join(self.workspace_root, "test_ws_1")
        os.makedirs(self.test_workspace_dir, exist_ok=True)

        # 在工作空间中创建一些文件
        with open(os.path.join(self.test_workspace_dir, "test.txt"), "w") as f:
            f.write("Test content")

    def tearDown(self):
        """测试后清理"""
        # 清理临时目录
        if os.path.exists(self.workspace_root):
            shutil.rmtree(self.workspace_root)

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.manager)
        self.assertEqual(self.manager.workspace_root, os.path.abspath(self.workspace_root))
        self.assertEqual(self.manager.db_path, self.db_path)

        # 检查数据库是否创建
        self.assertTrue(os.path.exists(self.db_path))

    def test_register_workspace(self):
        """测试注册工作空间"""
        success = self.manager.register_workspace(
            workspace_id="test_ws_1",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=self.test_workspace_dir,
        )

        self.assertTrue(success)

        # 验证工作空间信息
        info = self.manager.get_workspace_info("test_ws_1")
        self.assertIsNotNone(info)
        self.assertEqual(info.workspace_id, "test_ws_1")
        self.assertEqual(info.agent_id, "test_agent")
        self.assertEqual(info.source_path, "/tmp/source")
        self.assertEqual(info.workspace_path, self.test_workspace_dir)
        self.assertTrue(info.is_active)

        # 检查配额信息
        quota_info = self.manager.get_quota_info("test_agent")
        self.assertIsNotNone(quota_info)
        self.assertGreaterEqual(quota_info["used_mb"], 0)

    def test_register_duplicate_workspace(self):
        """测试注册重复的工作空间"""
        # 第一次注册
        success1 = self.manager.register_workspace(
            workspace_id="test_ws_1",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=self.test_workspace_dir,
        )
        self.assertTrue(success1)

        # 第二次注册相同的ID应该失败
        success2 = self.manager.register_workspace(
            workspace_id="test_ws_1",
            agent_id="test_agent",
            source_path="/tmp/source2",
            workspace_path=self.test_workspace_dir,
        )
        self.assertFalse(success2)

    def test_unregister_workspace(self):
        """测试注销工作空间"""
        # 先注册
        self.manager.register_workspace(
            workspace_id="test_ws_1",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=self.test_workspace_dir,
        )

        # 注销（保留文件）
        success = self.manager.unregister_workspace("test_ws_1", keep_files=True)
        self.assertTrue(success)

        # 验证工作空间不再存在
        info = self.manager.get_workspace_info("test_ws_1")
        self.assertIsNone(info)

        # 文件应该仍然存在
        self.assertTrue(os.path.exists(self.test_workspace_dir))

    def test_unregister_nonexistent_workspace(self):
        """测试注销不存在的工作空间"""
        success = self.manager.unregister_workspace("nonexistent", keep_files=False)
        self.assertFalse(success)

    def test_list_workspaces(self):
        """测试列出工作空间"""
        # 注册多个工作空间
        for i in range(3):
            workspace_dir = os.path.join(self.workspace_root, f"ws_{i}")
            os.makedirs(workspace_dir, exist_ok=True)

            with open(os.path.join(workspace_dir, f"file{i}.txt"), "w") as f:
                f.write(f"Content {i}")

            self.manager.register_workspace(
                workspace_id=f"ws_{i}",
                agent_id=f"agent_{i % 2}",  # 两个代理
                source_path="/tmp/source",
                workspace_path=workspace_dir,
            )

        # 列出所有工作空间
        all_workspaces = self.manager.list_workspaces(active_only=True, limit=10)
        self.assertEqual(len(all_workspaces), 3)

        # 列出特定代理的工作空间
        agent0_workspaces = self.manager.list_workspaces(agent_id="agent_0", active_only=True)
        self.assertEqual(len(agent0_workspaces), 2)  # ws_0 和 ws_2

        agent1_workspaces = self.manager.list_workspaces(agent_id="agent_1", active_only=True)
        self.assertEqual(len(agent1_workspaces), 1)  # ws_1

    def test_set_and_get_quota(self):
        """测试设置和获取配额"""
        # 设置配额
        success = self.manager.set_quota("test_agent", 50)  # 50MB
        self.assertTrue(success)

        # 获取配额信息
        quota_info = self.manager.get_quota_info("test_agent")
        self.assertIsNotNone(quota_info)
        self.assertEqual(quota_info["quota_mb"], 50)
        self.assertEqual(quota_info["used_mb"], 0)
        self.assertEqual(quota_info["remaining_mb"], 50)

        # 注册一个工作空间来使用配额
        self.manager.register_workspace(
            workspace_id="test_ws_1",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=self.test_workspace_dir,
        )

        # 再次获取配额信息，使用量应该增加
        quota_info2 = self.manager.get_quota_info("test_agent")
        self.assertGreaterEqual(quota_info2["used_mb"], 0)
        self.assertLessEqual(quota_info2["remaining_mb"], 50)

    def test_quota_enforcement(self):
        """测试配额强制执行"""
        # 设置一个很小的配额
        self.manager.set_quota("test_agent", 1)  # 1MB

        # 创建一个较大的工作空间目录
        large_workspace_dir = os.path.join(self.workspace_root, "large_ws")
        os.makedirs(large_workspace_dir, exist_ok=True)

        # 创建一个1.5MB的文件（超过配额）
        large_file = os.path.join(large_workspace_dir, "large.bin")
        with open(large_file, "wb") as f:
            f.write(b"0" * (int(1.5 * 1024 * 1024)))  # 1.5MB

        # 尝试注册应该失败（配额不足）
        success = self.manager.register_workspace(
            workspace_id="large_ws",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=large_workspace_dir,
        )
        self.assertFalse(success)

    def test_cleanup_old_workspaces(self):
        """测试清理旧的工作空间"""
        # 注册一个工作空间
        self.manager.register_workspace(
            workspace_id="old_ws",
            agent_id="test_agent",
            source_path="/tmp/source",
            workspace_path=self.test_workspace_dir,
        )

        # 标记为非活跃（在实际使用中，工作空间退出时会标记为非活跃）
        # 这里我们直接更新数据库
        import sqlite3

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("UPDATE workspaces SET is_active = 0 WHERE workspace_id = ?", ("old_ws",))
        conn.commit()
        conn.close()

        # 模拟时间流逝：将最后访问时间设置为很久以前
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE workspaces SET last_accessed_at = ? WHERE workspace_id = ?",
            (0, "old_ws"),  # 1970年
        )
        conn.commit()
        conn.close()

        # 清理超过1小时的非活跃工作空间
        cleaned = self.manager.cleanup_old_workspaces(max_age_hours=1)
        self.assertEqual(cleaned, 1)

        # 验证工作空间已被删除
        info = self.manager.get_workspace_info("old_ws")
        self.assertIsNone(info)


class TestIntegration(unittest.TestCase):
    """集成测试：WorkspaceSandbox 与 WorkspaceManager 协同工作"""

    def setUp(self):
        """测试前准备"""
        self.source_dir = tempfile.mkdtemp(prefix="test_integration_source_")
        self.workspace_root = os.path.join(tempfile.gettempdir(), "test_integration_workspaces")

        # 创建源文件
        with open(os.path.join(self.source_dir, "test.txt"), "w") as f:
            f.write("Original content")

    def tearDown(self):
        """测试后清理"""
        if os.path.exists(self.source_dir):
            shutil.rmtree(self.source_dir)
        if os.path.exists(self.workspace_root):
            shutil.rmtree(self.workspace_root)

    def test_sandbox_with_manager(self):
        """测试沙盒与管理器集成"""
        # 创建管理器
        manager = WorkspaceManager(workspace_root=self.workspace_root, default_quota_mb=100)

        # 设置代理配额
        manager.set_quota("test_agent", 50)

        # 使用沙盒
        with WorkspaceSandbox(
            self.source_dir, workspace_root=self.workspace_root, workspace_id="integration_test"
        ) as sandbox:
            # 在工作空间中修改文件
            workspace_file = os.path.join(sandbox.workspace_path, "test.txt")
            with open(workspace_file, "w") as f:
                f.write("Modified content")

            # 注册工作空间到管理器
            # 注意：在实际使用中，沙盒可能自动注册
            manager.register_workspace(
                workspace_id=sandbox.workspace_id,
                agent_id="test_agent",
                source_path=self.source_dir,
                workspace_path=sandbox.workspace_path,
            )

        # 验证差异
        self.assertIsNotNone(sandbox.diff_summary)
        self.assertEqual(len(sandbox.diff_summary["modified_files"]), 1)

        # 验证管理器中的信息
        info = manager.get_workspace_info(sandbox.workspace_id)
        self.assertIsNotNone(info)
        self.assertEqual(info.workspace_id, sandbox.workspace_id)

        # 验证配额使用情况
        quota_info = manager.get_quota_info("test_agent")
        self.assertGreaterEqual(quota_info["used_mb"], 0)


if __name__ == "__main__":
    unittest.main()
