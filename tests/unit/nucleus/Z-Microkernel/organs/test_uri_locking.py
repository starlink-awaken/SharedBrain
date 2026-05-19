from __future__ import annotations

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
# Test Uri Locking ≡ Test
# 内涵 ≝ {Test, Uri, Locking}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriLocking)}
# 功能 ⊢ {Test_Uri, Uri_Locking, Locking_Init}
# =============================================================================
import asyncio
import os
import unittest
from unittest.mock import MagicMock

from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry


class TestURILocking(unittest.TestCase):
    def setUp(self):
        self.lock_db = "/tmp/test_uri_locking.db"
        if os.path.exists(self.lock_db):
            os.remove(self.lock_db)

        self.lock_registry = ResourceLockRegistry(db_path=self.lock_db)

        self.mock_orchestrator = MagicMock()
        self.mock_dispatcher = MagicMock()

        self.coordinator = ExecutionCoordinator(
            agent_orchestrator=self.mock_orchestrator, tool_dispatcher=self.mock_dispatcher
        )
        # 手动注入 lock_registry
        self.coordinator.lock_registry = self.lock_registry

    def tearDown(self):
        if os.path.exists(self.lock_db):
            os.remove(self.lock_db)

    def test_call_allowed_if_no_lock(self):
        """测试没有锁时允许调用"""
        self.mock_dispatcher.call.return_value = {"status": "success"}

        # 模拟 Agent-1 调用工具
        res = asyncio.run(self.coordinator.agent_call_tool("agent-1", "ls", "run", {"path": "."}))
        self.assertEqual(res["status"], "success")

    def test_call_blocked_if_locked_by_other(self):
        """测试被其他 Agent 锁定后拦截调用"""
        uri = "bos://tool/docker/run"
        asyncio.run(self.lock_registry.acquire(uri, "agent-2"))

        # 模拟 Agent-1 调用已被 Agent-2 锁定的资源
        res = asyncio.run(
            self.coordinator.agent_call_tool("agent-1", "docker", "run", {"image": "alpine"})
        )

        self.assertEqual(res["status"], "error")
        self.assertIn("Resource is locked", res["message"])
        # 验证底层工具未被调用
        self.mock_dispatcher.call.assert_not_called()

    def test_call_allowed_if_locked_by_self(self):
        """测试持有锁的 Agent 允许调用"""
        uri = "bos://tool/gh/commit"
        asyncio.run(self.lock_registry.acquire(uri, "agent-1"))

        self.mock_dispatcher.call.return_value = {"status": "success"}

        # 模拟 Agent-1 调用自己锁定的资源
        res = asyncio.run(
            self.coordinator.agent_call_tool("agent-1", "gh", "commit", {"m": "test"})
        )

        self.assertEqual(res["status"], "success")
        self.mock_dispatcher.call.assert_called()

    def test_call_status(self):
        """测试 bos://execution/status 调用"""
        self.mock_orchestrator.get_status.return_value = {"agents": []}
        self.mock_dispatcher.list_tools.return_value = []

        res = asyncio.run(self.coordinator.call("bos://execution/status"))
        self.assertEqual(res["status"], "success")
        self.assertIn("agents", res)

    def test_call_agent_status(self):
        """测试 bos://agent/{id}/status 调用"""
        self.mock_orchestrator.get_status.return_value = {"agents": [{"id": "agent-1"}]}

        res = asyncio.run(self.coordinator.call("bos://agent/agent-1/status"))
        self.assertEqual(res["status"], "success")
        self.assertEqual(res["agent"]["id"], "agent-1")

    def test_call_agent_start_stop(self):
        """测试 bos://agent/{id}/start 和 stop"""
        self.mock_orchestrator.start_agent.return_value = "inst-1"
        self.mock_orchestrator.stop_agent.return_value = True

        res_start = asyncio.run(self.coordinator.call("bos://agent/agent-1/start"))
        self.assertEqual(res_start["status"], "success")

        res_stop = asyncio.run(self.coordinator.call("bos://agent/agent-1/stop"))
        self.assertEqual(res_stop["status"], "success")

    def test_call_tool_proxied(self):
        """测试 bos://tool/{id}/{action} 的代理调用"""
        self.mock_dispatcher.call.return_value = {"status": "success"}

        res = asyncio.run(self.coordinator.call("bos://tool/my-tool/run", {"p": 1}))
        self.assertEqual(res["status"], "success")
        self.mock_dispatcher.call.assert_called_once()
        tool_id, action, params = self.mock_dispatcher.call.call_args.args
        self.assertEqual(tool_id, "my-tool")
        self.assertEqual(action, "run")
        self.assertEqual(params["p"], 1)
        self.assertEqual(params["_trace_context"]["origin_uri"], "bos://tool/my-tool/run")
        self.assertIn("trace_id", params["_trace_context"])

    def test_call_invalid_uri(self):
        """测试非法 URI"""
        res = asyncio.run(self.coordinator.call("not-a-uri"))
        self.assertEqual(res["status"], "error")
        self.assertIn("Invalid URI", res["message"])

    def test_execution_log(self):
        """测试执行日志记录与查询"""
        asyncio.run(self.coordinator.call("bos://execution/status"))
        log = self.coordinator.get_execution_log(limit=1)
        self.assertEqual(len(log), 1)

        res_log_uri = asyncio.run(self.coordinator.call("bos://execution/log", {"limit": 5}))
        self.assertEqual(res_log_uri["status"], "success")
        self.assertTrue(len(res_log_uri["logs"]) >= 1)

        self.coordinator.clear_log()
        self.assertEqual(len(self.coordinator.get_execution_log()), 0)

    def test_call_unknown_domain(self):
        """测试未知域"""
        res = asyncio.run(self.coordinator.call("bos://unknown/resource"))
        self.assertEqual(res["status"], "error")
        self.assertIn("Unknown domain", res["message"])

    def test_call_agent_not_found(self):
        """测试 agent 未找到"""
        self.mock_orchestrator.get_status.return_value = {"agents": []}
        res = asyncio.run(self.coordinator.call("bos://agent/nonexistent/status"))
        self.assertEqual(res["status"], "error")
        self.assertIn("not found", res["message"])

    def test_call_agent_unknown_action(self):
        """测试 agent 未知动作"""
        res = asyncio.run(self.coordinator.call("bos://agent/agent-1/jump"))
        self.assertEqual(res["status"], "error")
        self.assertIn("Unknown agent action", res["message"])

    def test_call_execution_unknown_resource(self):
        """测试 execution 未知资源"""
        res = asyncio.run(self.coordinator.call("bos://execution/unknown"))
        self.assertEqual(res["status"], "error")
        self.assertIn("Unknown execution resource", res["message"])

    def test_call_tool_no_action(self):
        """测试 tool 调用缺少 action"""
        res = asyncio.run(self.coordinator.call("bos://tool/my-tool"))
        self.assertEqual(res["status"], "error")
        self.assertIn("Tool action is required", res["message"])

    def test_execution_log_default_limit(self):
        """测试日志查询缺省 limit"""
        asyncio.run(self.coordinator.call("bos://execution/status"))
        res = asyncio.run(self.coordinator.call("bos://execution/log"))
        self.assertEqual(res["status"], "success")
        self.assertEqual(len(res["logs"]), 1)


if __name__ == "__main__":
    unittest.main()
