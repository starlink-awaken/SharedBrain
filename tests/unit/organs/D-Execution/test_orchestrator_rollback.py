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
# Test Orchestrator Rollback ≡ Test
# 内涵 ≝ {Test, Orchestrator, Rollback}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestOrchestratorRollback)}
# 功能 ⊢ {Test_Orchestrator, Orchestrator_Rollback, Rollback_Init}
# =============================================================================

import os
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator


class TestOrchestratorRollback(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        from organs.D_Memory.organs.fact_graph import Graph
        self._orig_bos_root = os.environ.get("BOS_ROOT")
        self._orig_graph_db = Graph.db_path
        self.test_root = Path("tmp_rollback_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        # Initialize FactGraph schema
        Graph.db_path = str(self.test_root / "fact_graph.db")
        Graph._init_db()

        self.orchestrator = ArterialOrchestrator()

    async def asyncTearDown(self):
        from organs.D_Memory.organs.fact_graph import Graph
        # Restore singleton and environment to avoid polluting other tests
        Graph.db_path = self._orig_graph_db
        if self._orig_bos_root is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = self._orig_bos_root
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    @patch("nucleus.Z_Microkernel.engine.workspace_manager.Manager.rollback_workspace")
    async def test_perform_rollback(self, mock_rollback):
        """验证 Orchestrator 是否能正确触发工作区回滚"""
        mock_rollback.return_value = {"status": "success", "path": "/tmp/mock"}

        vision_id = "VIS-ROLLBACK-001"
        success = await self.orchestrator.perform_rollback(vision_id, to_phase="Anchoring")

        self.assertTrue(success)
        mock_rollback.assert_called_once_with(task_id=vision_id)
        print("✅ Orchestrator time-travel rollback verified.")

if __name__ == "__main__":
    unittest.main()
