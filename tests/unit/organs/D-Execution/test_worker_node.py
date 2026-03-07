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
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Layer: L3-Execution
Version: 1.0.0
Owner: '@Kiro'
Authority: organs/D-Execution/AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: Unit tests for WorkerNode — initialization, state management, task execution, lifecycle control
Tags:
  - test
  - worker-node
  - state-machine
  - lifecycle
  - execution
---

Unit tests for WorkerNode — organs/D-Execution/organs/worker_node.py
"""
import json
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path

# ---------------------------------------------------------------------------
# Path setup — makes organs/D-Execution/organs importable regardless of cwd
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[4]  # SharedBrain root
sys.path.insert(0, str(ROOT / "organs" / "D-Execution" / "organs"))

from worker_node import WorkerNode, WorkerState  # noqa: E402


class TestWorkerNodeInit(unittest.TestCase):
    """Initialisation and capability loading."""

    def test_default_init(self):
        wn = WorkerNode("node-1")
        self.assertEqual(wn.node_id, "node-1")
        self.assertIsInstance(wn.capabilities, list)
        self.assertTrue(len(wn.capabilities) > 0)
        self.assertEqual(wn._state, WorkerState.DEAD)

    def test_custom_capabilities(self):
        wn = WorkerNode("node-2", capabilities=["python", "ml"])
        self.assertEqual(wn.capabilities, ["python", "ml"])

    def test_spore_template_json_string(self):
        template = json.dumps({"capabilities": ["rust", "wasm"], "persona": "systems"})
        wn = WorkerNode("node-3", spore_template=template)
        self.assertIn("rust", wn.capabilities)
        self.assertEqual(wn.persona, "systems")

    def test_spore_template_file(self):
        data = {"capabilities": ["go", "grpc"], "persona": "backend"}
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".json", delete=False
        ) as fh:
            json.dump(data, fh)
            fpath = fh.name
        wn = WorkerNode("node-4", spore_template=fpath)
        self.assertIn("go", wn.capabilities)
        self.assertEqual(wn.persona, "backend")

    def test_spore_template_invalid_graceful(self):
        # Bad template should not crash — falls back to defaults
        wn = WorkerNode("node-5", spore_template="not_a_real_file_and_not_json")
        self.assertIsInstance(wn.capabilities, list)

    def test_legacy_alias(self):
        from worker_node import Worker_node  # noqa: N811

        self.assertIs(Worker_node, WorkerNode)


class TestCapabilityDeclarations(unittest.TestCase):
    def setUp(self):
        self.wn = WorkerNode("cap-node", capabilities=["python", "task_execution"])

    def test_declare_capabilities_shape(self):
        result = self.wn.declare_capabilities()
        self.assertIn("cap-node", result)
        self.assertIsInstance(result["cap-node"], list)

    def test_declare_capabilities_content(self):
        result = self.wn.declare_capabilities()
        self.assertIn("python", result["cap-node"])

    def test_can_handle_exact(self):
        self.assertTrue(self.wn.can_handle("python"))

    def test_can_handle_partial(self):
        self.assertTrue(self.wn.can_handle("pyth"))

    def test_can_handle_superset(self):
        self.assertTrue(self.wn.can_handle("task_execution_v2"))

    def test_cannot_handle_unknown(self):
        self.assertFalse(self.wn.can_handle("fortran"))

    def test_get_load_score_idle(self):
        self.assertEqual(self.wn.get_load_score(), 0.0)

    def test_get_load_score_partial(self):
        self.wn._active_tasks["t1"] = {}
        score = self.wn.get_load_score()
        self.assertGreater(score, 0.0)
        self.assertLessEqual(score, 1.0)

    def test_get_load_score_saturated(self):
        for i in range(WorkerNode.MAX_CONCURRENT + 5):
            self.wn._active_tasks[f"t{i}"] = {}
        self.assertEqual(self.wn.get_load_score(), 1.0)


class TestTaskAssignment(unittest.TestCase):
    def setUp(self):
        self.wn = WorkerNode("assign-node", capabilities=["python"])
        self.wn.start()

    def tearDown(self):
        self.wn._state = WorkerState.DRAINING
        self.wn._active_tasks.clear()
        self.wn.stop()

    def test_accept_valid_task(self):
        result = self.wn.assign_task({"task_id": "t1", "capability": "python"})
        self.assertEqual(result["status"], "ACCEPTED")

    def test_reject_unknown_capability(self):
        result = self.wn.assign_task({"task_id": "t2", "capability": "cobol"})
        self.assertEqual(result["status"], "REJECTED")
        self.assertIn("cobol", result["reason"])

    def test_reject_when_capacity_full(self):
        for i in range(WorkerNode.MAX_CONCURRENT):
            self.wn._active_tasks[f"t{i}"] = {}
        result = self.wn.assign_task({"task_id": "overflow", "capability": "python"})
        self.assertEqual(result["status"], "REJECTED")

    def test_reject_when_draining(self):
        self.wn._state = WorkerState.DRAINING
        result = self.wn.assign_task({"task_id": "t3", "capability": "python"})
        self.assertEqual(result["status"], "REJECTED")

    def test_reject_when_dead(self):
        wn2 = WorkerNode("dead-node", capabilities=["python"])
        # state defaults to DEAD without start()
        result = wn2.assign_task({"task_id": "t4", "capability": "python"})
        self.assertEqual(result["status"], "REJECTED")

    def test_state_becomes_busy_on_accept(self):
        self.wn.assign_task({"task_id": "t5", "capability": "python"})
        self.assertEqual(self.wn._state, WorkerState.BUSY)

    def test_task_stored_in_active(self):
        self.wn.assign_task({"task_id": "t6", "capability": "python"})
        self.assertIn("t6", self.wn._active_tasks)

    def test_complete_task_removes_from_active(self):
        self.wn.assign_task({"task_id": "t7", "capability": "python"})
        self.wn.complete_task("t7", {"output": "done"})
        self.assertNotIn("t7", self.wn._active_tasks)

    def test_complete_task_returns_to_idle(self):
        self.wn.assign_task({"task_id": "t8", "capability": "python"})
        self.wn.complete_task("t8", {})
        self.assertEqual(self.wn._state, WorkerState.IDLE)

    def test_complete_unknown_task_safe(self):
        # Should not raise
        self.wn.complete_task("nonexistent", {})

    def test_accept_without_capability_hint(self):
        result = self.wn.assign_task({"task_id": "t9"})
        self.assertEqual(result["status"], "ACCEPTED")

    def test_metrics_increment_on_reject(self):
        before = self.wn._rejected_tasks
        self.wn.assign_task({"task_id": "t10", "capability": "cobol"})
        self.assertEqual(self.wn._rejected_tasks, before + 1)

    def test_metrics_increment_on_complete(self):
        self.wn.assign_task({"task_id": "t11", "capability": "python"})
        before = self.wn._completed_tasks
        self.wn.complete_task("t11", {})
        self.assertEqual(self.wn._completed_tasks, before + 1)


class TestLifecycle(unittest.TestCase):
    def test_start_sets_idle(self):
        wn = WorkerNode("life-1")
        wn.start()
        self.assertEqual(wn._state, WorkerState.IDLE)
        wn.stop()

    def test_stop_sets_dead(self):
        wn = WorkerNode("life-2")
        wn.start()
        wn.stop()
        self.assertEqual(wn._state, WorkerState.DEAD)

    def test_heartbeat_keys(self):
        wn = WorkerNode("life-3", capabilities=["x"])
        wn.start()
        hb = wn.heartbeat()
        for key in ("node_id", "state", "active_tasks", "capabilities", "timestamp"):
            self.assertIn(key, hb)
        wn.stop()

    def test_heartbeat_node_id(self):
        wn = WorkerNode("life-4")
        wn.start()
        self.assertEqual(wn.heartbeat()["node_id"], "life-4")
        wn.stop()

    def test_stop_drains_active_tasks(self):
        wn = WorkerNode("life-5", capabilities=["python"])
        wn.start()
        wn.assign_task({"task_id": "drain-t", "capability": "python"})

        # Complete the task in a background thread after a brief delay
        def _finish():
            time.sleep(0.05)
            wn.complete_task("drain-t", {})

        t = threading.Thread(target=_finish, daemon=True)
        t.start()
        wn.stop()
        self.assertEqual(wn._state, WorkerState.DEAD)

    def test_heartbeat_thread_is_daemon(self):
        wn = WorkerNode("life-6")
        wn.start()
        self.assertTrue(wn._heartbeat_thread.daemon)
        wn.stop()


class TestDifferentiate(unittest.TestCase):
    def test_differentiate_capabilities(self):
        wn = WorkerNode("diff-1", capabilities=["old"])
        wn.differentiate({"capabilities": ["new_cap_a", "new_cap_b"]})
        self.assertEqual(wn.capabilities, ["new_cap_a", "new_cap_b"])

    def test_differentiate_persona(self):
        wn = WorkerNode("diff-2")
        wn.differentiate({"persona": "architect"})
        self.assertEqual(wn.persona, "architect")

    def test_differentiate_partial_update(self):
        wn = WorkerNode("diff-3", capabilities=["original"])
        wn.differentiate({"persona": "engineer"})
        self.assertIn("original", wn.capabilities)
        self.assertEqual(wn.persona, "engineer")

    def test_differentiate_empty_dna(self):
        wn = WorkerNode("diff-4", capabilities=["keep"])
        wn.differentiate({})
        self.assertIn("keep", wn.capabilities)


if __name__ == "__main__":
    unittest.main()
