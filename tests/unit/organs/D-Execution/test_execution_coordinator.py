from __future__ import annotations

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
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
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
import unittest
from pathlib import Path
from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def _set_execution_env(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", "/tmp/sharedbrain-test")
    Path("/tmp/sharedbrain-test/data/db/organs/execution").mkdir(parents=True, exist_ok=True)

import organs.D_Execution.organs.agent_orchestrator_impl as agent_orchestrator_impl_module
from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher


class TestExecutionCoordinator(unittest.IsolatedAsyncioTestCase):
    """ExecutionCoordinator 单元测试"""

    async def asyncSetUp(self):
        """异步测试前准备"""
        self.orchestrator = AgentOrchestrator()
        self.dispatcher = ToolDispatcher(archetype_dir="nucleus/Z-Spore/archetypes/synapses")
        self.coordinator = ExecutionCoordinator(self.orchestrator, self.dispatcher)

    async def asyncTearDown(self):
        """异步测试后清理"""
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
        self.assertIn("Invalid URI:", result["message"])
        self.assertIn("Invalid scheme", result["message"])

    @pytest.mark.asyncio
    async def test_invalid_uri_format(self):
        """测试无效的 URI 格式"""
        result = await self.coordinator.call("bos://invalid")
        self.assertEqual(result["status"], "error")
        self.assertIn("Invalid URI:", result["message"])
        self.assertIn("Invalid format", result["message"])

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

    @pytest.mark.asyncio
    async def test_default_agent_seam_uses_lifecycle_orchestrator(self):
        """默认 agent seam 应退回到 lifecycle orchestrator 实现。"""

        class VisionOnlyOrchestrator:
            def get_status(self):
                return {"status": "ACTIVE", "recent_tasks": [], "active_visions": [], "agents": []}

        lifecycle = AgentOrchestrator()
        self.addCleanup(lifecycle.stop_all)

        with patch.object(
            agent_orchestrator_impl_module,
            "AgentOrchestrator",
            return_value=lifecycle,
            create=True,
        ):
            coordinator = ExecutionCoordinator(VisionOnlyOrchestrator(), self.dispatcher)

        agent_id = next(iter(lifecycle.archetypes))

        started = await coordinator.call(f"bos://agent/{agent_id}/start")
        self.assertEqual(started["status"], "success")
        self.assertEqual(started["agent_id"], agent_id)
        self.assertEqual(started["instance_id"], agent_id)

        status = await coordinator.call(f"bos://agent/{agent_id}/status")
        self.assertEqual(status["status"], "success")
        self.assertEqual(status["agent"]["id"], agent_id)
        self.assertEqual(status["agent"]["status"], "running")

        stopped = await coordinator.call(f"bos://agent/{agent_id}/stop")
        self.assertEqual(stopped["status"], "success")
        self.assertEqual(stopped["agent_id"], agent_id)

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

    def test_record_energy_consumption_uses_public_ledger_api(self):
        """record_energy_consumption 应通过协调器公开 ledger 接口计费。"""

        class LedgerStub:
            def __init__(self) -> None:
                self.calls: list[dict[str, object]] = []

            def record_debit_from_coordinator(
                self,
                amount: float,
                source: str,
                trace_id: str | None = None,
            ) -> dict[str, object]:
                self.calls.append({
                    "amount": amount,
                    "source": source,
                    "trace_id": trace_id,
                })
                return {"status": "success", "trace_id": trace_id}

        ledger = LedgerStub()

        with patch("organs.D_Economy.organs.energy_ledger.get_ledger", return_value=ledger):
            result = self.coordinator.record_energy_consumption(1.5, "execution")

        self.assertEqual(result["status"], "success")
        self.assertEqual(
            ledger.calls,
            [{"amount": 1.5, "source": "execution", "trace_id": None}],
        )

    # ── Dispatch Table Tests ───────────────────────────────────────────────────

    @pytest.mark.asyncio
    async def test_unknown_domain_returns_error(self):
        """dispatch table 对未知域应返回 error，不抛出异常"""
        result = await self.coordinator.call("bos://nonexistent_domain/resource/action")
        self.assertEqual(result["status"], "error")
        self.assertIn("Unknown domain", result["message"])

    def test_dispatch_table_covers_all_domains(self):
        """_DOMAIN_HANDLERS 应包含所有预期域"""
        domains = self.coordinator._DOMAIN_HANDLERS
        for expected in ("agent", "tool", "execution", "economy", "genesis"):
            self.assertIn(expected, domains, f"Domain '{expected}' missing from dispatch table")

    # ── Health Check Tests ─────────────────────────────────────────────────────

    def test_health_check_returns_dict(self):
        """health_check() 应返回字典"""
        result = self.coordinator.health_check()
        self.assertIsInstance(result, dict)

    def test_health_check_structure(self):
        """health_check() 返回值包含所有必要字段"""
        result = self.coordinator.health_check()
        for key in ("status", "tools_registered", "execution_log_size", "registered_domains"):
            self.assertIn(key, result, f"health_check missing key: '{key}'")

    def test_health_check_status_value(self):
        """health_check() status 字段应为 'healthy' 或 'degraded'"""
        result = self.coordinator.health_check()
        self.assertIn(result["status"], ("healthy", "degraded"))

    def test_health_check_registered_domains(self):
        """health_check() registered_domains 应包含核心域"""
        result = self.coordinator.health_check()
        domains = result["registered_domains"]
        self.assertIsInstance(domains, list)
        self.assertIn("agent", domains)
        self.assertIn("tool", domains)
        self.assertIn("execution", domains)

    def test_health_check_queue_depth_type(self):
        """health_check() tools_registered 应为非负整数"""
        result = self.coordinator.health_check()
        self.assertIsInstance(result["tools_registered"], int)
        self.assertGreaterEqual(result["tools_registered"], 0)

    def test_health_check_log_size_reflects_state(self):
        """execution_log_size 应与 get_execution_log 一致"""
        self.coordinator.clear_log()
        result = self.coordinator.health_check()
        self.assertEqual(result["execution_log_size"], 0)


if __name__ == "__main__":
    unittest.main()
