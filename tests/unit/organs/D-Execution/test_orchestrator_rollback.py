import os
import shutil
import unittest
from pathlib import Path
from unittest.mock import patch

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator


class TestOrchestratorRollback(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.test_root = Path("tmp_rollback_test").absolute()
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir()
        os.environ["BOS_ROOT"] = str(self.test_root)

        # Initialize FactGraph schema
        from organs.D_Memory.organs.fact_graph import Graph
        Graph.db_path = str(self.test_root / "fact_graph.db")
        Graph._init_db()

        self.orchestrator = ArterialOrchestrator()

    async def asyncTearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

    @patch("nucleus.Z_Microkernel.engine.workspace_manager.WorkspaceManager.rollback_workspace")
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
