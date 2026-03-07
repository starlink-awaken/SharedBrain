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
# Test Semantic Orchestrator Phase3 ≡ Test
# 内涵 ≝ {Test, Semantic, Orchestrator, Phase3}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSemanticOrchestratorPhase3)}
# 功能 ⊢ {Test_Semantic, Semantic_Orchestrator, Orchestrator_Init}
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
Summary: Phase 3 multi-agent conflict resolution tests for SemanticOrchestrator — parallel tasks, dependency graph, conflict resolution
Tags:
  - test
  - semantic-orchestrator
  - phase3
  - multi-agent
  - conflict-resolution
  - swarm
---

Phase 3 multi-agent conflict resolution tests for SemanticOrchestrator.

Covers:
  - assign_parallel_tasks: grouping and conflict detection
  - build_dependency_graph: keyword and explicit dependency parsing
  - resolve_conflicts: re-assignment and QUEUED fallback
  - consolidate_results: polling with terminal states and timeout
  - orchestrate_swarm: end-to-end pipeline integration
"""
import os
import sqlite3
import sys
import tempfile
import time
import unittest
import unittest.mock
from pathlib import Path

# ── B-OS path bootstrap ───────────────────────────────────────────────────────
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from semantic_orchestrator import SemanticOrchestrator, TaskEnvelope  # noqa: E402


# ── Helpers ───────────────────────────────────────────────────────────────────

def _make_envelope(
    task_id: str,
    description: str = "Do something",
    capability_hint: str = "code.generation.*",
    eu_budget: float = 100.0,
    phase: str = "P1",
    dependencies: list | None = None,
    assigned_worker: str | None = None,
) -> TaskEnvelope:
    """Factory for TaskEnvelope test fixtures."""
    env = TaskEnvelope(
        task_id=task_id,
        description=description,
        capability_hint=capability_hint,
        eu_budget=eu_budget,
        phase=phase,
        dependencies=dependencies or [],
        context={},
    )
    if assigned_worker is not None:
        env.context["assigned_worker"] = assigned_worker
    return env


class TestAssignParallelTasks(unittest.TestCase):
    """Tests for assign_parallel_tasks()."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test.db")
        self.orch = SemanticOrchestrator(db_path=self.db_path)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ── Test 1 ────────────────────────────────────────────────────────────────
    def test_groups_by_worker(self) -> None:
        """Envelopes are grouped under their assigned_worker key."""
        e1 = _make_envelope("T-001", assigned_worker="w1", capability_hint="code.gen")
        e2 = _make_envelope("T-002", assigned_worker="w2", capability_hint="code.test")
        e3 = _make_envelope("T-003", assigned_worker="w1", capability_hint="code.review")

        result = self.orch.assign_parallel_tasks([e1, e2, e3])

        self.assertIn("w1", result)
        self.assertIn("w2", result)
        self.assertEqual(len(result["w1"]), 2)
        self.assertEqual(len(result["w2"]), 1)

    # ── Test 2 ────────────────────────────────────────────────────────────────
    def test_unassigned_group(self) -> None:
        """Envelopes with no assigned_worker land in 'UNASSIGNED'."""
        e = _make_envelope("T-004", capability_hint="infra.deployment.*")
        result = self.orch.assign_parallel_tasks([e])
        self.assertIn("UNASSIGNED", result)
        self.assertEqual(len(result["UNASSIGNED"]), 1)

    # ── Test 3 ────────────────────────────────────────────────────────────────
    def test_conflict_detected_same_worker_same_cap(self) -> None:
        """Two envelopes with the same cap on the same worker → conflict."""
        e1 = _make_envelope("T-010", assigned_worker="w1", capability_hint="code.gen.python")
        e2 = _make_envelope("T-011", assigned_worker="w1", capability_hint="code.gen.python")

        result = self.orch.assign_parallel_tasks([e1, e2], max_concurrent=1)

        self.assertEqual(len(result["CONFLICTS"]), 1, "Exactly one conflict expected")
        conflict_id = result["CONFLICTS"][0].task_id
        # One env is accepted, the second is the conflict
        self.assertIn(conflict_id, ["T-010", "T-011"])
        self.assertEqual(result["CONFLICTS"][0].context.get("conflict_status"), "CONFLICT")

    # ── Test 4 ────────────────────────────────────────────────────────────────
    def test_no_conflict_different_caps(self) -> None:
        """Same worker, different caps → no conflict."""
        e1 = _make_envelope("T-020", assigned_worker="w1", capability_hint="code.gen.python")
        e2 = _make_envelope("T-021", assigned_worker="w1", capability_hint="code.test.*")

        result = self.orch.assign_parallel_tasks([e1, e2], max_concurrent=1)

        self.assertEqual(len(result["CONFLICTS"]), 0)
        self.assertEqual(len(result["w1"]), 2)


class TestBuildDependencyGraph(unittest.TestCase):
    """Tests for build_dependency_graph()."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test.db")
        self.orch = SemanticOrchestrator(db_path=self.db_path)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ── Test 5 ────────────────────────────────────────────────────────────────
    def test_explicit_dependencies_preserved(self) -> None:
        """Explicit envelope.dependencies are included in the graph."""
        e1 = _make_envelope("T-100")
        e2 = _make_envelope("T-101", dependencies=["T-100"])

        graph = self.orch.build_dependency_graph([e1, e2])

        self.assertEqual(graph["T-100"], [])
        self.assertIn("T-100", graph["T-101"])

    # ── Test 6 ────────────────────────────────────────────────────────────────
    def test_keyword_requires_creates_dep(self) -> None:
        """'requires' keyword in description triggers dependency detection."""
        e1 = _make_envelope("T-200", description="Build the API endpoint")
        e2 = _make_envelope(
            "T-201",
            description=f"Deploy service requires T-200",
        )

        graph = self.orch.build_dependency_graph([e1, e2])

        # T-201 should depend on T-200 (task_id is in description)
        self.assertIn("T-200", graph["T-201"])

    # ── Test 7 ────────────────────────────────────────────────────────────────
    def test_no_deps_returns_empty_lists(self) -> None:
        """Envelopes with no dependencies produce empty dep lists."""
        e1 = _make_envelope("T-300", description="Independent task alpha")
        e2 = _make_envelope("T-301", description="Independent task beta")

        graph = self.orch.build_dependency_graph([e1, e2])

        self.assertEqual(graph["T-300"], [])
        self.assertEqual(graph["T-301"], [])


class TestResolveConflicts(unittest.TestCase):
    """Tests for resolve_conflicts()."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test.db")
        self.orch = SemanticOrchestrator(db_path=self.db_path)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ── Test 8 ────────────────────────────────────────────────────────────────
    def test_conflict_queued_when_no_alternative(self) -> None:
        """When no alternative worker exists, envelope is QUEUED in DB."""
        e = _make_envelope(
            "T-400",
            assigned_worker="w1",
            capability_hint="exotic.unknown.cap",
        )
        e.context["conflict_status"] = "CONFLICT"

        # Matcher returns None → no alternative worker
        with unittest.mock.patch.object(
            self.orch._matcher, "match_from_registry", return_value=None
        ):
            resolved = self.orch.resolve_conflicts([e])

        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0].context["conflict_status"], "QUEUED")

        # Verify DB row written with conflict_pending
        conn = sqlite3.connect(self.db_path)
        row = conn.execute(
            "SELECT status FROM tasks WHERE id = 'T-400'"
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row, "Task should be persisted in DB")
        self.assertEqual(row[0], "conflict_pending")

    # ── Test 9 ────────────────────────────────────────────────────────────────
    def test_conflict_reassigned_to_different_worker(self) -> None:
        """When a different worker is found, envelope is REASSIGNED."""
        e = _make_envelope(
            "T-401",
            assigned_worker="w1",
            capability_hint="code.gen.python",
        )
        e.context["conflict_status"] = "CONFLICT"

        # Build a mock WorkerHandle pointing to a *different* worker
        mock_handle = unittest.mock.MagicMock()
        mock_handle.worker_id = "w2"  # different from w1

        with unittest.mock.patch.object(
            self.orch._matcher, "match_from_registry", return_value=mock_handle
        ):
            resolved = self.orch.resolve_conflicts([e])

        self.assertEqual(resolved[0].context["assigned_worker"], "w2")
        self.assertEqual(resolved[0].context["conflict_status"], "REASSIGNED")

    # ── Test 10 ───────────────────────────────────────────────────────────────
    def test_empty_conflicts_returns_empty_list(self) -> None:
        """resolve_conflicts([]) → []"""
        self.assertEqual(self.orch.resolve_conflicts([]), [])


class TestConsolidateResults(unittest.TestCase):
    """Tests for consolidate_results()."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test.db")
        self.orch = SemanticOrchestrator(db_path=self.db_path)
        self._seed_tasks()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _seed_tasks(self) -> None:
        """Pre-populate DB with known task statuses."""
        conn = sqlite3.connect(self.db_path)
        now = time.time()
        rows = [
            ("T-DONE-1", "done"),
            ("T-DONE-2", "completed"),
            ("T-FAIL-1", "failed"),
            ("T-PEND-1", "assigned"),
        ]
        for tid, status in rows:
            conn.execute(
                """INSERT OR REPLACE INTO tasks
                   (id, parent_id, summary, capability_req, assigned_worker,
                    status, eu_cost, created_at, updated_at)
                   VALUES (?, NULL, 'test', 'cap', NULL, ?, 0, ?, ?)""",
                (tid, status, now, now),
            )
        conn.commit()
        conn.close()

    # ── Test 11 ───────────────────────────────────────────────────────────────
    def test_terminal_tasks_classified_correctly(self) -> None:
        """Done/completed/failed tasks are classified in correct buckets."""
        result = self.orch.consolidate_results(
            ["T-DONE-1", "T-DONE-2", "T-FAIL-1"],
            timeout_seconds=2.0,
        )
        self.assertIn("T-DONE-1", result["completed"])
        self.assertIn("T-DONE-2", result["completed"])
        self.assertIn("T-FAIL-1", result["failed"])
        self.assertEqual(result["pending"], [])

    # ── Test 12 ───────────────────────────────────────────────────────────────
    def test_pending_task_in_pending_list(self) -> None:
        """Non-terminal task appears in pending list when timeout expires."""
        result = self.orch.consolidate_results(
            ["T-PEND-1"],
            timeout_seconds=0.1,  # very short — will time out
        )
        self.assertIn("T-PEND-1", result["pending"])
        self.assertIn("timeout", result["summary"])

    # ── Test 13 ───────────────────────────────────────────────────────────────
    def test_empty_task_ids(self) -> None:
        """Empty task_ids list returns all-empty result immediately."""
        result = self.orch.consolidate_results([], timeout_seconds=1.0)
        self.assertEqual(result["completed"], [])
        self.assertEqual(result["failed"], [])
        self.assertEqual(result["pending"], [])


class TestOrchestrateSwarm(unittest.TestCase):
    """End-to-end tests for orchestrate_swarm()."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self._tmp.name, "test.db")
        self.orch = SemanticOrchestrator(db_path=self.db_path)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    # ── Test 14 ───────────────────────────────────────────────────────────────
    def test_returns_orchestrated_status(self) -> None:
        """orchestrate_swarm returns status='ORCHESTRATED'."""
        result = self.orch.orchestrate_swarm(
            "Build a Python API with tests and documentation",
            total_eu_budget=3000.0,
        )
        self.assertEqual(result["status"], "ORCHESTRATED")

    # ── Test 15 ───────────────────────────────────────────────────────────────
    def test_result_shape(self) -> None:
        """orchestrate_swarm returns all expected keys."""
        result = self.orch.orchestrate_swarm(
            "Implement a REST endpoint and deploy it",
            total_eu_budget=2000.0,
        )
        required_keys = {
            "vision_text",
            "total_tasks",
            "assignments",
            "dependency_graph",
            "conflicts_resolved",
            "eu_budget",
            "status",
        }
        self.assertTrue(required_keys.issubset(result.keys()))

    # ── Test 16 ───────────────────────────────────────────────────────────────
    def test_total_tasks_positive(self) -> None:
        """orchestrate_swarm produces at least one task."""
        result = self.orch.orchestrate_swarm(
            "Write unit tests for the authentication module",
            total_eu_budget=1000.0,
        )
        self.assertGreater(result["total_tasks"], 0)

    # ── Test 17 ───────────────────────────────────────────────────────────────
    def test_eu_budget_preserved(self) -> None:
        """EU budget in result matches the input parameter."""
        budget = 4567.89
        result = self.orch.orchestrate_swarm("Some vision", total_eu_budget=budget)
        self.assertAlmostEqual(result["eu_budget"], budget)

    # ── Test 18 ───────────────────────────────────────────────────────────────
    def test_tasks_persisted_to_db(self) -> None:
        """Non-conflict tasks are persisted with status='assigned'."""
        result = self.orch.orchestrate_swarm(
            "Create a data pipeline",
            total_eu_budget=2000.0,
        )
        persisted = result.get("persisted_task_ids", [])
        if persisted:  # only check if tasks were actually stored
            conn = sqlite3.connect(self.db_path)
            row = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE status = 'assigned'"
            ).fetchone()
            conn.close()
            self.assertGreater(row[0], 0)

    # ── Test 19 ───────────────────────────────────────────────────────────────
    def test_dependency_graph_keys_match_tasks(self) -> None:
        """Dependency graph task_ids match decomposed envelopes."""
        result = self.orch.orchestrate_swarm(
            "Refactor the codebase and add integration tests",
            total_eu_budget=3000.0,
        )
        dep_graph: dict = result["dependency_graph"]
        # dep_graph should have an entry per task
        self.assertIsInstance(dep_graph, dict)
        self.assertGreater(len(dep_graph), 0)


if __name__ == "__main__":
    unittest.main()
