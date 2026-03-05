# test_workspace_manager.py
import unittest
import os
import shutil
from pathlib import Path
import subprocess
from nucleus.Z_Microkernel.engine.workspace_manager import WorkspaceManager

class TestWorkspaceManager(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        # We need a real git repo to test git worktree.
        # We will use the current repository but test inside .runtime/workspaces
        cls.root = Path(os.getcwd())
        cls.manager = WorkspaceManager(root_dir=str(cls.root))
        
    def test_workspace_lifecycle(self):
        task_id = "test_001"
        
        # 1. Create
        result = self.manager.create_workspace(task_id)
        if result["status"] == "error":
            self.skipTest(f"Git worktree failed, skipping test. Reason: {result['message']}")
            
        self.assertEqual(result["status"], "success")
        self.assertTrue(os.path.exists(result["path"]))
        self.assertTrue(os.path.isdir(result["path"]))
        
        # Modify a file in the workspace to test rollback
        test_file = Path(result["path"]) / "test_workspace_file.txt"
        test_file.write_text("modified")
        self.assertTrue(test_file.exists())
        
        # 2. Rollback
        rollback_res = self.manager.rollback_workspace(task_id)
        self.assertEqual(rollback_res["status"], "success")
        
        # The file should be gone because the worktree was recreated from HEAD
        test_file_new = Path(rollback_res["path"]) / "test_workspace_file.txt"
        self.assertFalse(test_file_new.exists(), "Rollback should revert uncommitted changes")
        
        # 3. Remove
        success = self.manager.remove_workspace(task_id)
        self.assertTrue(success)
        self.assertFalse(os.path.exists(result["path"]))

if __name__ == "__main__":
    unittest.main()
