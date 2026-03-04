"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/tests/unit/test_tool_dispatcher.py'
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
Unit Tests for ToolDispatcher

测试工具调度器的核心功能
"""
import sys
import unittest
from pathlib import Path

# ── 标准导入 ─────────────────────────────────────────────────

# 由于 conftest.py 已经配置了 sys.path，我们可以直接导入
try:
    from tool_dispatcher import ToolDispatcher
except ImportError:
    # 兼容性回退
    root_path = Path(__file__).parent.parent.parent.parent.parent
    execution_path = root_path / "organs/D-Execution/organs"
    if str(execution_path) not in sys.path:
        sys.path.insert(0, str(execution_path))
    from tool_dispatcher import ToolDispatcher


class TestToolDispatcher(unittest.TestCase):
    """ToolDispatcher 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.dispatcher = ToolDispatcher(archetype_dir="nucleus/Z-Spore/archetypes/synapses")

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.dispatcher)
        self.assertIsInstance(self.dispatcher.tools, dict)

    def test_load_archetypes(self):
        """测试加载原型"""
        # 应该至少加载了一些工具
        self.assertGreater(len(self.dispatcher.tools), 0)
        print(f"Loaded {len(self.dispatcher.tools)} tools")

    def test_list_tools(self):
        """测试列出工具"""
        tools = self.dispatcher.list_tools()
        self.assertIsInstance(tools, list)
        self.assertGreater(len(tools), 0)
        print(f"Available tools: {tools}")

    def test_get_tool_info(self):
        """测试获取工具信息"""
        tools = self.dispatcher.list_tools()
        if tools:
            tool_id = tools[0]
            info = self.dispatcher.get_tool_info(tool_id)
            self.assertIsNotNone(info)
            self.assertEqual(info["tool_id"], tool_id)
            self.assertIn("binary_path", info)
            self.assertIn("capabilities", info)
            self.assertIn("actions", info)
            print(f"Tool info for {tool_id}: {info}")

    def test_get_nonexistent_tool_info(self):
        """测试获取不存在的工具信息"""
        info = self.dispatcher.get_tool_info("nonexistent-tool")
        self.assertIsNone(info)

    def test_call_nonexistent_tool(self):
        """测试调用不存在的工具"""
        result = self.dispatcher.call("nonexistent-tool", "action")
        self.assertEqual(result["status"], "error")
        self.assertIn("not registered", result["message"])

    def test_call_nonexistent_action(self):
        """测试调用不存在的动作"""
        tools = self.dispatcher.list_tools()
        if tools:
            tool_id = tools[0]
            result = self.dispatcher.call(tool_id, "nonexistent-action")
            self.assertEqual(result["status"], "error")
            self.assertIn("not defined", result["message"])

    def test_validate_internal_state(self):
        """测试内部状态验证"""
        self.assertTrue(self.dispatcher.validate_internal_state())


if __name__ == "__main__":
    unittest.main()
