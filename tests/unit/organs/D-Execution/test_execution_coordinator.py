"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/tests/unit/test_execution_coordinator.py'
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
Unit Tests for ExecutionCoordinator

测试执行协调器的核心功能
"""
import sys
import unittest

import pytest

# 添加路径
sys.path.insert(0, "organs/D-Execution/organs")
sys.path.insert(0, "nucleus/Z-Microkernel/organs")

from agent_orchestrator_impl import AgentOrchestrator
from execution_coordinator import ExecutionCoordinator
from tool_dispatcher import ToolDispatcher


class TestExecutionCoordinator(unittest.TestCase):
    """ExecutionCoordinator 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.orchestrator = AgentOrchestrator()
        self.dispatcher = ToolDispatcher(archetype_dir="nucleus/Z-Spore/archetypes/synapses")
        self.coordinator = ExecutionCoordinator(self.orchestrator, self.dispatcher)

    def tearDown(self):
        """测试后清理"""
        self.orchestrator.stop_all()

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.coordinator)
        self.assertIsNotNone(self.coordinator.agent_orchestrator)
        self.assertIsNotNone(self.coordinator.tool_dispatcher)

    @pytest.mark.asyncio
    async def test_invalid_uri_scheme(self):
        """测试无效的 URI scheme"""
        result = await self.coordinator.call("http://invalid/uri")
        self.assertEqual(result["status"], "error")
        self.assertIn("Invalid URI scheme", result["message"])

    @pytest.mark.asyncio
    async def test_invalid_uri_format(self):
        """测试无效的 URI 格式"""
        result = await self.coordinator.call("bos://invalid")
        self.assertEqual(result["status"], "error")
        self.assertIn("Invalid URI format", result["message"])

    @pytest.mark.asyncio
    async def test_unknown_domain(self):
        """测试未知的 domain"""
        result = await self.coordinator.call("bos://unknown/resource/action")
        self.assertEqual(result["status"], "error")
        self.assertIn("Unknown domain", result["message"])

    @pytest.mark.asyncio
    async def test_execution_status(self):
        """测试获取执行状态"""
        result = await self.coordinator.call("bos://execution/status")
        self.assertEqual(result["status"], "success")
        self.assertIn("agents", result)
        self.assertIn("tools", result)
        self.assertIn("execution_log_size", result)

    @pytest.mark.asyncio
    async def test_execution_log(self):
        """测试获取执行日志"""
        # 先执行一些操作
        await self.coordinator.call("bos://execution/status")

        # 获取日志
        result = await self.coordinator.call("bos://execution/log", {"limit": 10})
        self.assertEqual(result["status"], "success")
        self.assertIn("logs", result)
        self.assertIsInstance(result["logs"], list)
        self.assertGreater(len(result["logs"]), 0)

    def test_get_execution_log(self):
        """测试 get_execution_log 方法"""
        logs = self.coordinator.get_execution_log(limit=10)
        self.assertIsInstance(logs, list)

    @pytest.mark.asyncio
    async def test_clear_log(self):
        """测试清空日志"""
        # 先执行一些操作
        await self.coordinator.call("bos://execution/status")

        # 清空日志
        self.coordinator.clear_log()

        # 验证日志已清空
        logs = self.coordinator.get_execution_log()
        self.assertEqual(len(logs), 0)

    def test_validate_internal_state(self):
        """测试内部状态验证"""
        self.assertTrue(self.coordinator.validate_internal_state())


if __name__ == "__main__":
    unittest.main()
