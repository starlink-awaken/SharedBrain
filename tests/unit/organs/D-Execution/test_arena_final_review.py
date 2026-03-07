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
# Test Arena Final Review ≡ Test
# 内涵 ≝ {Test, Arena, Final, Review}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestArenaFinalReview)}
# 功能 ⊢ {Test_Arena, Arena_Final, Final_Init}
# =============================================================================

import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Memory/organs"))
sys.path.insert(0, str(BOS_ROOT / "bin/devtools"))

from agent_orchestrator import ArterialOrchestrator


class TestArenaFinalReview(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "test.db")
        self.fg_db_path = os.path.join(self.test_dir.name, "fg.db")

        # Initialize FactGraph for testing
        from fact_graph import FactGraph

        self.test_graph = FactGraph(db_path=self.fg_db_path)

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

        # Inject test graph into Arena
        if self.orchestrator._arena:
            self.orchestrator._arena._get_fact_graph = lambda: self.test_graph

    async def asyncTearDown(self):
        self.test_dir.cleanup()

    async def test_execute_symphony_triggers_review(self):
        """验证 Symphony 执行结束时是否触发了 Arena 的全局审议并计算了分数"""
        if self.orchestrator._arena is None:
            self.skipTest("ArenaEngine not available in test environment — skipping")

        vision_id = self.orchestrator.receive_vision("Strategic System Upgrade")

        # 1. 模拟在 FactGraph 中注入一些执行事实，形成链条
        # vision -> produces -> artifact
        self.test_graph.add_fact(vision_id, "produces", "ART-CODE-001", {"type": "code"})

        # vision -> has_task -> task -> learned -> experience
        task_id = "TASK-PROTOTYPE-001"
        self.test_graph.add_fact(vision_id, "has_task", task_id, {})
        self.test_graph.add_fact(task_id, "learned", "EXP-001", {"type": "experience"})

        # 2. 执行 Symphony (会触发 review)
        await self.orchestrator.execute_symphony(vision_id)

        # 3. 检查 Arena 审议逻辑
        report = self.orchestrator._arena.perform_final_review(vision_id)
        self.assertEqual(report["vision_id"], vision_id)
        self.assertEqual(report["metrics"]["artifact_count"], 1)
        self.assertEqual(report["metrics"]["experience_count"], 1)
        self.assertGreater(report["metrics"]["holographic_score"], 0)


if __name__ == "__main__":
    unittest.main()
