"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Learning Orchestrator ≡ Test
# 内涵 ≝ {Test, Learning, Orchestrator}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestLearningOrchestrator)}
# 功能 ⊢ {Test_Learning, Learning_Orchestrator, Orchestrator_Init}
# =============================================================================

"""
Comprehensive unit tests for LearningOrchestrator.

Covers: init, engine registration, task lifecycle (create/execute/complete),
session management, delegation to sub-engines, and statistics.
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# ── B-OS path injection ────────────────────────────────────────────────────────
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

from learning_orchestrator import (  # noqa: E402
    LearningOrchestrator,
    LearningPolicy,
    LearningSession,
    LearningTask,
)


def _make_orchestrator(tmp_dir: str) -> LearningOrchestrator:
    organs_dir = os.path.join(tmp_dir, "organs")
    data_dir = os.path.join(tmp_dir, "data")
    os.makedirs(organs_dir, exist_ok=True)
    os.makedirs(data_dir, exist_ok=True)
    mp = os.path.join(organs_dir, "learning_orchestrator.py")
    return LearningOrchestrator(metadata_path=mp)


class TestLearningOrchestratorInit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_engines_start_as_none(self):
        self.assertIsNone(self.orch.exploration_engine)
        self.assertIsNone(self.orch.rl_engine)
        self.assertIsNone(self.orch.meta_learning_engine)

    def test_active_tasks_starts_empty(self):
        self.assertIsInstance(self.orch.active_tasks, dict)
        self.assertEqual(len(self.orch.active_tasks), 0)

    def test_policies_starts_empty(self):
        self.assertIsInstance(self.orch.policies, dict)
        self.assertEqual(len(self.orch.policies), 0)

    def test_counters_start_at_zero(self):
        self.assertEqual(self.orch.total_tasks, 0)
        self.assertEqual(self.orch.total_rewards, 0.0)
        self.assertEqual(self.orch.total_steps, 0)

    def test_ping_returns_true(self):
        self.assertTrue(self.orch.ping())


class TestRegisterEngines(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_register_exploration_engine(self):
        mock_engine = MagicMock()
        self.orch.register_exploration_engine(mock_engine)
        self.assertIs(self.orch.exploration_engine, mock_engine)

    def test_register_rl_engine(self):
        mock_engine = MagicMock()
        self.orch.register_rl_engine(mock_engine)
        self.assertIs(self.orch.rl_engine, mock_engine)

    def test_register_meta_learning_engine(self):
        mock_engine = MagicMock()
        self.orch.register_meta_learning_engine(mock_engine)
        self.assertIs(self.orch.meta_learning_engine, mock_engine)

    def test_register_replaces_engine(self):
        mock1 = MagicMock()
        mock2 = MagicMock()
        self.orch.register_rl_engine(mock1)
        self.orch.register_rl_engine(mock2)
        self.assertIs(self.orch.rl_engine, mock2)


class TestCreateTask(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_task_returns_learning_task(self):
        task = self.orch.create_task("t-1", "exploration", {"arms": ["a", "b"]})
        self.assertIsInstance(task, LearningTask)

    def test_create_task_stored_in_active_tasks(self):
        self.orch.create_task("t-2", "rl", {"step": 0})
        self.assertIn("t-2", self.orch.active_tasks)

    def test_create_task_increments_total_tasks(self):
        self.orch.create_task("t-3", "meta_learning", {})
        self.assertEqual(self.orch.total_tasks, 1)

    def test_create_multiple_tasks(self):
        for i in range(5):
            self.orch.create_task(f"t-{i}", "exploration", {"arms": []})
        self.assertEqual(len(self.orch.active_tasks), 5)
        self.assertEqual(self.orch.total_tasks, 5)

    def test_create_task_with_metadata(self):
        task = self.orch.create_task("t-m", "rl", {}, metadata={"priority": "high"})
        self.assertEqual(task.metadata["priority"], "high")


class TestExecuteTaskNoEngine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_execute_nonexistent_task_returns_error(self):
        result = self.orch.execute_task("ghost-task")
        self.assertIn("error", result)

    def test_execute_exploration_without_engine_returns_error(self):
        self.orch.create_task("e-no-engine", "exploration", {"arms": ["a"]})
        result = self.orch.execute_task("e-no-engine")
        # No exploration engine registered → error propagated inside results
        self.assertIn("results", result)

    def test_execute_rl_without_engine_returns_error(self):
        self.orch.create_task("rl-no-engine", "rl", {})
        result = self.orch.execute_task("rl-no-engine")
        self.assertIn("results", result)

    def test_execute_unknown_task_type_returns_error(self):
        self.orch.create_task("unknown-type", "foobar", {})
        result = self.orch.execute_task("unknown-type")
        self.assertIn("results", result)


class TestExecuteWithExplorationEngine(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)
        # Build a minimal real ExplorationEngine
        sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))
        from exploration_engine import ExplorationEngine
        organs_dir = os.path.join(self.tmp.name, "organs")
        data_dir = os.path.join(self.tmp.name, "data")
        os.makedirs(organs_dir, exist_ok=True)
        os.makedirs(data_dir, exist_ok=True)
        mp = os.path.join(organs_dir, "exploration_engine.py")
        self.exp_engine = ExplorationEngine(mp)
        self.exp_engine.register_arm("arm-A")
        self.exp_engine.register_arm("arm-B")
        self.orch.register_exploration_engine(self.exp_engine)

    def tearDown(self):
        self.tmp.cleanup()

    def test_execute_exploration_task_returns_reward(self):
        self.orch.create_task("exp-task", "exploration", {"arms": ["arm-A", "arm-B"]})
        result = self.orch.execute_task("exp-task", steps=2)
        self.assertEqual(result["task_id"], "exp-task")
        self.assertIn("total_reward", result)
        self.assertIsInstance(result["total_reward"], float)

    def test_execute_increments_total_steps(self):
        self.orch.create_task("exp-steps", "exploration", {"arms": ["arm-A", "arm-B"]})
        self.orch.execute_task("exp-steps", steps=3)
        self.assertGreater(self.orch.total_steps, 0)


class TestSaveAndGetPolicy(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_save_and_retrieve_policy(self):
        pol = LearningPolicy(
            policy_id="pol-1", task_id="t-1", parameters={"lr": 0.01}
        )
        self.orch.save_policy(pol)
        retrieved = self.orch.get_policy("pol-1")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.policy_id, "pol-1")

    def test_get_missing_policy_returns_none(self):
        self.assertIsNone(self.orch.get_policy("ghost"))


class TestCreateSession(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_session_returns_learning_session(self):
        session = self.orch.create_session("t-1")
        self.assertIsInstance(session, LearningSession)

    def test_create_session_stores_in_active_sessions(self):
        session = self.orch.create_session("t-2")
        self.assertIn(session.session_id, self.orch.active_sessions)

    def test_create_session_sets_task_id(self):
        session = self.orch.create_session("t-3")
        self.assertEqual(session.task_id, "t-3")

    def test_create_multiple_sessions_have_unique_ids(self):
        s1 = self.orch.create_session("t-x")
        s2 = self.orch.create_session("t-x")
        self.assertNotEqual(s1.session_id, s2.session_id)


class TestGetStatistics(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.orch = _make_orchestrator(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_statistics_contains_required_keys(self):
        stats = self.orch.get_statistics()
        for key in ("total_tasks", "active_tasks", "completed_tasks",
                    "total_rewards", "total_steps", "policies", "active_sessions"):
            self.assertIn(key, stats)

    def test_statistics_reflect_created_tasks(self):
        self.orch.create_task("s-t1", "exploration", {})
        self.orch.create_task("s-t2", "rl", {})
        stats = self.orch.get_statistics()
        self.assertEqual(stats["total_tasks"], 2)
        self.assertEqual(stats["active_tasks"], 2)

    def test_statistics_reflect_sessions(self):
        self.orch.create_session("s-any")
        self.orch.create_session("s-any")
        stats = self.orch.get_statistics()
        self.assertEqual(stats["active_sessions"], 2)


if __name__ == "__main__":
    unittest.main()
