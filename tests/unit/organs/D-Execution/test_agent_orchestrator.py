from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/tests/unit/test_agent_orchestrator.py'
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
Unit Tests for AgentOrchestrator

测试智能体编排器的核心功能
"""
import os
import unittest
from unittest.mock import patch

from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator


class TestAgentOrchestrator(unittest.TestCase):
    """AgentOrchestrator 单元测试"""

    def setUp(self):
        """测试前准备"""
        self.orchestrator = AgentOrchestrator()

    def tearDown(self):
        """测试后清理"""
        # 停止所有 agents
        self.orchestrator.stop_all()

    def test_initialization(self):
        """测试初始化"""
        self.assertIsNotNone(self.orchestrator)
        self.assertIsInstance(self.orchestrator.archetypes, dict)

    def test_load_archetypes(self):
        """测试加载原型"""
        # 应该加载了 20 个 workers
        self.assertEqual(len(self.orchestrator.archetypes), 20)
        print(f"Loaded {len(self.orchestrator.archetypes)} worker archetypes")

    def test_load_archetypes_ignores_runtime_bos_root(self):
        """静态 archetype 应从仓库根目录加载，而非 runtime BOS_ROOT。"""
        with patch.dict(os.environ, {"BOS_ROOT": "/tmp/sharedbrain-test"}):
            orchestrator = AgentOrchestrator()
        self.addCleanup(orchestrator.stop_all)
        self.assertEqual(len(orchestrator.archetypes), 20)

    def test_get_status_empty(self):
        """测试获取空状态"""
        status = self.orchestrator.get_status()
        self.assertIsInstance(status, dict)
        self.assertEqual(status["total"], 0)
        self.assertEqual(status["running"], 0)
        self.assertEqual(status["idle"], 0)

    def test_start_nonexistent_agent(self):
        """测试启动不存在的 agent"""
        with self.assertRaises(ValueError):
            self.orchestrator.start_agent("nonexistent-agent")

    def test_stop_nonexistent_agent(self):
        """测试停止不存在的 agent"""
        result = self.orchestrator.stop_agent("nonexistent-agent")
        self.assertFalse(result)

    def test_capability_matching(self):
        """测试能力匹配"""
        # 测试通配符匹配
        self.assertTrue(self.orchestrator._capability_matches("code.generation", "code.*"))
        self.assertTrue(self.orchestrator._capability_matches("code.refactoring", "code.*"))
        self.assertFalse(self.orchestrator._capability_matches("testing.unit", "code.*"))

        # 测试精确匹配
        self.assertTrue(self.orchestrator._capability_matches("code.generation", "code.generation"))
        self.assertFalse(
            self.orchestrator._capability_matches("code.generation", "code.refactoring")
        )

    def test_assign_task_no_agents(self):
        """测试在没有运行 agent 时分配任务"""
        task = {"phase": 1, "capabilities": ["theoretical.*"]}
        agent_id = self.orchestrator.assign_task(task)
        self.assertIsNone(agent_id)

    def test_validate_internal_state(self):
        """测试内部状态验证"""
        self.assertTrue(self.orchestrator.validate_internal_state())


if __name__ == "__main__":
    unittest.main()
