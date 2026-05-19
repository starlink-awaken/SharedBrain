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
# Test Symphony Gamma Full ≡ Test
# 内涵 ≝ {Test, Symphony, Gamma, Full}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSymphonyGammaFull)}
# 功能 ⊢ {Test_Symphony, Symphony_Gamma, Gamma_Init}
# =============================================================================
import asyncio
import os
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

BOS_ROOT = Path(__file__).parent.parent.parent.resolve()

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.arbitrator import ConflictArbitrator
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from organs.D_Execution.organs.intent_particle import IntentParticle
from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry
from organs.D_Memory.organs.role_profile import (
    Permissions,
    Personality,
    RoleProfile,
    RoleState,
    RoleType,
)


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(BOS_ROOT))


class TestSymphonyGammaFull(unittest.TestCase):
    def setUp(self):
        print("🏗️ [System] 正在搭建 Symphony Gamma 集成测试环境...")
        self.test_lock_db = "/tmp/system_symphony_locks.db"
        self.test_task_db = "/tmp/system_symphony_tasks.db"

        for db in [self.test_lock_db, self.test_task_db]:
            if os.path.exists(db):
                os.remove(db)

        self.lock_registry = ResourceLockRegistry(db_path=self.test_lock_db)

        self.mock_role_manager = MagicMock()
        self.arbitrator = ConflictArbitrator(role_manager=self.mock_role_manager)

        self.orchestrator = ArterialOrchestrator()
        self.orchestrator.db_path = self.test_task_db
        self.orchestrator._ensure_schema()

        self.coordinator = ExecutionCoordinator()
        self.coordinator.lock_registry = self.lock_registry

    def tearDown(self):
        for db in [self.test_lock_db, self.test_task_db]:
            if os.path.exists(db):
                os.remove(db)

    def test_full_symphony_gamma_cycle(self):
        """测试分布式协作与冲突仲裁全链路"""
        print("🏆 [System] 启动 Symphony Gamma 社会化协作校验...")

        # 1. 资源锁定校验 (Resource Isolation)
        uri = "bos://tool/genesis/perform_surgery"
        print(f"🔒 [Step 1] Agent-1 尝试锁定核心器官: {uri}")
        success = asyncio.run(self.lock_registry.acquire(uri, "agent-1"))
        self.assertTrue(success)

        print("🚫 [Step 2] Agent-2 尝试调用已锁定的器官...")
        mock_dispatcher = MagicMock()
        self.coordinator.tool_dispatcher = mock_dispatcher
        res = asyncio.run(
            self.coordinator.agent_call_tool("agent-2", "genesis", "perform_surgery", {})
        )
        self.assertEqual(res["status"], "error")
        self.assertIn("locked", res["message"])
        mock_dispatcher.call.assert_not_called()
        print("✅ [Isolation] 语义锁拦截跨 Agent 并发修改成功")

        # 2. 自动仲裁校验 (Arbitration)
        print("⚖️ [Step 3] 触发权限冲突仲裁 (Architect vs Developer)")
        arch_role = RoleProfile(
            role_id="arch-1",
            name="Architect",
            type=RoleType.ARCHITECT,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality([], "", "", [], ""),
            permissions=Permissions(
                access_level=10, allowed_operations=[], resource_quota={}, domain_access=[]
            ),
            state=RoleState(None, None, datetime.now(), 0, "active"),
        )
        dev_role = RoleProfile(
            role_id="dev-1",
            name="Developer",
            type=RoleType.DEVELOPER,
            version="1.0.0",
            created_at=datetime.now(),
            updated_at=datetime.now(),
            personality=Personality([], "", "", [], ""),
            permissions=Permissions(
                access_level=5, allowed_operations=[], resource_quota={}, domain_access=[]
            ),
            state=RoleState(None, None, datetime.now(), 0, "active"),
        )
        self.mock_role_manager.get_role.side_effect = lambda rid: {
            "arch-1": arch_role,
            "dev-1": dev_role,
        }.get(rid)

        winner, action = self.arbitrator.resolve(uri, ["arch-1", "dev-1"])
        self.assertEqual(winner, "arch-1")
        self.assertEqual(action, "GRANT")
        print("✅ [Arbitration] 基于 access_level 的自动仲裁成功")

        # 3. 主权委派校验 (Sovereignty)
        print("🚨 [Step 4] 触发同级冲突 -> 委派至 @Prime")
        winner, action = self.arbitrator.resolve(
            uri, ["dev-1", "dev-other"]
        )  # dev-other 不存在，但在实现中同级会触发
        # 修正：我们需要两个真实角色来触发同级
        self.mock_role_manager.get_role.side_effect = lambda rid: dev_role
        winner, action = self.arbitrator.resolve(uri, ["dev-1", "dev-2"])
        self.assertIsNone(winner)
        self.assertEqual(action, "DELEGATE_TO_PRIME")

        request = self.arbitrator.create_arbitration_request(
            uri, ["dev-1", "dev-2"], "Equal Priority"
        )
        self.assertIsInstance(request, IntentParticle)
        print("✅ [Sovereignty] 复杂冲突成功委派至主权意图粒子")

        # 4. 并行分发校验 (Parallelism)
        print("🚀 [Step 5] 验证 ArterialOrchestrator 并行任务分发...")
        vision_id = self.orchestrator.receive_vision("Parallel Symphony Test")
        self.orchestrator.decompose_vision(vision_id)

        with (
            patch(
                "nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge.agent_send_envelope"
            ) as mock_send,
            patch.object(self.orchestrator, "_resolve_target", return_value="worker-swarm"),
        ):
            asyncio.run(self.orchestrator.dispatch_tasks(vision_id))
            # 验证分发次数
            self.assertTrue(mock_send.call_count >= 2)
        print("✅ [Parallelism] 任务群落异步分发校验通过")


if __name__ == "__main__":
    unittest.main()
