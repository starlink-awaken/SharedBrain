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
# Test Symphony Master ≡ Test
# 内涵 ≝ {Test, Symphony, Master}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSymphonyMaster)}
# 功能 ⊢ {Test_Symphony, Symphony_Master, Master_Init}
# =============================================================================

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from agent_orchestrator import ArterialOrchestrator


class DummyWorker:
    def __init__(self, wid):
        self.worker_id = wid
        self.capabilities = ["symphony_master"]


class DummyMatcher:
    def match_from_registry(self, hint):
        if "symphony_master" in hint:
            return DummyWorker("W-MASTER-001")
        return None


class DummySemOrch:
    def __init__(self, db_path):
        self.db_path = db_path
        self._matcher = DummyMatcher()

    def decompose_vision_compat(self, vision_id):
        return []


class TestSymphonyMaster(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "test.db")

        # Initialize tasks.db schema
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS visions (id TEXT PRIMARY KEY, content TEXT, status TEXT, created_at REAL)"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, parent_id TEXT, summary TEXT, capability_req TEXT, assigned_worker TEXT, status TEXT, eu_cost REAL DEFAULT 0.0, feedback TEXT, created_at REAL, updated_at REAL)"
        )
        conn.commit()
        conn.close()

        self.orchestrator = ArterialOrchestrator()
        self.orchestrator.db_path = self.db_path
        self.orchestrator._semantic_orchestrator = DummySemOrch(self.db_path)

    async def asyncTearDown(self):
        self.test_dir.cleanup()

    @patch("nucleus.Z_Microkernel.organs.uri_router.Router.call")
    async def test_symphony_master_recruitment(self, mock_router_call):
        """验证在执行 Symphony 时，是否成功招募了 Master 角色并调用了审议接口"""
        # Mock Master approval
        mock_router_call.return_value = {"status": "success", "approved": True, "reason": "Looks good"}

        vision_id = self.orchestrator.receive_vision("Build AI Kernel")
        await self.orchestrator.execute_symphony(vision_id)
        self.assertEqual(
            self.orchestrator._master_worker, "W-MASTER-001", "Master role should be recruited"
        )
        # Should be called 4 times (one for each phase)
        self.assertEqual(mock_router_call.call_count, 4)
        print("✅ Symphony Master recruited and approval flow verified.")


if __name__ == "__main__":
    unittest.main()
