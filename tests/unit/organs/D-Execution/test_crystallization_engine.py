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
Summary: Unit tests for CrystallizationEngine — task crystallization, state persistence, quality metrics
Tags:
  - test
  - crystallization
  - execution
  - state-management
  - quality
---

Unit tests for CrystallizationEngine — organs/D-Execution/organs/crystallization_engine.py
"""
import json
import tempfile
import unittest
from pathlib import Path

import pytest

pytest.skip("crystallization_engine not yet implemented (D-Extension Phase 3)", allow_module_level=True)

from organs.D_Execution.organs.crystallization_engine import CrystallizationEngine


class TestCrystallizationEngineInit(unittest.TestCase):
    def test_default_threshold(self):
        engine = CrystallizationEngine()
        self.assertEqual(engine.omega_threshold, 0.85)

    def test_custom_threshold(self):
        engine = CrystallizationEngine(omega_threshold=0.75)
        self.assertEqual(engine.omega_threshold, 0.75)

    def test_roles_path_created(self):
        with tempfile.TemporaryDirectory() as td:
            roles_path = td + "/roles/"
            engine = CrystallizationEngine(roles_path=roles_path)
            self.assertTrue(Path(roles_path).exists())
            self.assertEqual(engine.roles_path, roles_path)


class TestScoreAgent(unittest.TestCase):
    def setUp(self):
        self.engine = CrystallizationEngine()

    def test_perfect_score(self):
        data = {"accuracy": 1.0, "speed": 1.0, "collaboration": 1.0, "creativity": 1.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 1.0)

    def test_zero_score(self):
        data = {"accuracy": 0.0, "speed": 0.0, "collaboration": 0.0, "creativity": 0.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 0.0)

    def test_weights_accuracy_dominant(self):
        data = {"accuracy": 1.0, "speed": 0.0, "collaboration": 0.0, "creativity": 0.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 0.40)

    def test_weights_speed_only(self):
        data = {"accuracy": 0.0, "speed": 1.0, "collaboration": 0.0, "creativity": 0.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 0.20)

    def test_weights_collaboration_only(self):
        data = {"accuracy": 0.0, "speed": 0.0, "collaboration": 1.0, "creativity": 0.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 0.25)

    def test_weights_creativity_only(self):
        data = {"accuracy": 0.0, "speed": 0.0, "collaboration": 0.0, "creativity": 1.0}
        self.assertAlmostEqual(self.engine.score_agent(data), 0.15)

    def test_weighted_sum_example(self):
        data = {"accuracy": 0.8, "speed": 0.6, "collaboration": 0.9, "creativity": 0.7}
        expected = 0.8 * 0.40 + 0.6 * 0.20 + 0.9 * 0.25 + 0.7 * 0.15
        self.assertAlmostEqual(self.engine.score_agent(data), round(expected, 6))

    def test_missing_keys_default_zero(self):
        score = self.engine.score_agent({})
        self.assertAlmostEqual(score, 0.0)

    def test_score_clamped_to_one(self):
        data = {"accuracy": 2.0, "speed": 2.0, "collaboration": 2.0, "creativity": 2.0}
        self.assertLessEqual(self.engine.score_agent(data), 1.0)

    def test_score_clamped_to_zero(self):
        data = {"accuracy": -1.0, "speed": -1.0, "collaboration": -1.0, "creativity": -1.0}
        self.assertGreaterEqual(self.engine.score_agent(data), 0.0)

    def test_partial_keys(self):
        data = {"accuracy": 1.0}
        score = self.engine.score_agent(data)
        self.assertAlmostEqual(score, 0.40)


class TestShouldCrystallize(unittest.TestCase):
    def setUp(self):
        self.engine = CrystallizationEngine(omega_threshold=0.85)

    def test_above_threshold(self):
        self.assertTrue(self.engine.should_crystallize(0.90))

    def test_at_threshold(self):
        self.assertTrue(self.engine.should_crystallize(0.85))

    def test_below_threshold(self):
        self.assertFalse(self.engine.should_crystallize(0.84))

    def test_zero_always_false(self):
        self.assertFalse(self.engine.should_crystallize(0.0))

    def test_one_always_true(self):
        self.assertTrue(self.engine.should_crystallize(1.0))


class TestCrystallize(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.engine = CrystallizationEngine(
            omega_threshold=0.85,
            roles_path=self.tmpdir.name,
        )
        self.high_perf = {
            "accuracy": 0.95,
            "speed": 0.90,
            "collaboration": 0.88,
            "creativity": 0.80,
        }
        self.low_perf = {
            "accuracy": 0.50,
            "speed": 0.40,
            "collaboration": 0.30,
            "creativity": 0.20,
        }

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_crystallize_success(self):
        result = self.engine.crystallize("agent-alpha", self.high_perf, "sentinel")
        self.assertTrue(result["crystallized"])
        self.assertIsNotNone(result["role_file"])
        self.assertGreater(result["omega_score"], 0.0)

    def test_crystallize_failure(self):
        result = self.engine.crystallize("agent-beta", self.low_perf, "generic")
        self.assertFalse(result["crystallized"])
        self.assertIsNone(result["role_file"])

    def test_role_file_written(self):
        result = self.engine.crystallize("agent-gamma", self.high_perf, "architect")
        self.assertTrue(Path(result["role_file"]).exists())

    def test_role_file_content(self):
        result = self.engine.crystallize("agent-delta", self.high_perf, "engineer")
        with open(result["role_file"], encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertEqual(data["agent_id"], "agent-delta")
        self.assertEqual(data["persona"], "engineer")
        self.assertIn("omega_score", data)
        self.assertIn("crystallized_at", data)
        self.assertIn("archetype", data)
        self.assertIn("capabilities", data)

    def test_role_file_capabilities_preserved(self):
        perf = dict(self.high_perf)
        perf["capabilities"] = ["python", "ml"]
        result = self.engine.crystallize("agent-eps", perf, "ml-engineer")
        with open(result["role_file"], encoding="utf-8") as fh:
            data = json.load(fh)
        self.assertIn("python", data["capabilities"])

    def test_result_has_reason(self):
        result = self.engine.crystallize("agent-zeta", self.low_perf, "test")
        self.assertIn("reason", result)

    def test_safe_agent_id_in_filename(self):
        result = self.engine.crystallize("org/agent:v2", self.high_perf, "test")
        self.assertFalse("/" in Path(result["role_file"]).name[:-5])  # no slash in stem

    def test_omega_score_in_result(self):
        result = self.engine.crystallize("agent-eta", self.high_perf, "test")
        expected = self.engine.score_agent(self.high_perf)
        self.assertAlmostEqual(result["omega_score"], expected)


class TestPropagateArchetype(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.engine = CrystallizationEngine(
            omega_threshold=0.85,
            roles_path=self.tmpdir.name,
        )
        high_perf = {
            "accuracy": 0.95,
            "speed": 0.90,
            "collaboration": 0.88,
            "creativity": 0.80,
        }
        result = self.engine.crystallize("agent-prop", high_perf, "visionary")
        self.role_file = result["role_file"]

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_propagate_returns_dict(self):
        updated = self.engine.propagate_archetype(self.role_file, {})
        self.assertIsInstance(updated, dict)

    def test_propagate_sets_persona(self):
        updated = self.engine.propagate_archetype(self.role_file, {})
        self.assertEqual(updated["persona"], "visionary")

    def test_propagate_sets_omega_score(self):
        updated = self.engine.propagate_archetype(self.role_file, {})
        self.assertIn("omega_score", updated)
        self.assertGreater(updated["omega_score"], 0.0)

    def test_propagate_preserves_existing_keys(self):
        base_dna = {"node_id": "n1", "layer": "L3"}
        updated = self.engine.propagate_archetype(self.role_file, base_dna)
        self.assertEqual(updated["node_id"], "n1")
        self.assertEqual(updated["layer"], "L3")

    def test_propagate_sets_archetype(self):
        updated = self.engine.propagate_archetype(self.role_file, {})
        self.assertIn("archetype", updated)

    def test_propagate_does_not_mutate_original(self):
        base_dna = {"key": "value"}
        _ = self.engine.propagate_archetype(self.role_file, base_dna)
        self.assertEqual(base_dna, {"key": "value"})


class TestAnalyzeAndCrystallize(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.engine = CrystallizationEngine(
            omega_threshold=0.70,
            roles_path=self.tmpdir.name,
        )

    def tearDown(self):
        self.tmpdir.cleanup()

    def test_with_agent_list(self):
        agents = [
            {
                "agent_id": "a1",
                "performance_data": {
                    "accuracy": 0.9,
                    "speed": 0.8,
                    "collaboration": 0.85,
                    "creativity": 0.75,
                },
                "persona": "p1",
            },
            {
                "agent_id": "a2",
                "performance_data": {
                    "accuracy": 0.3,
                    "speed": 0.2,
                    "collaboration": 0.2,
                    "creativity": 0.1,
                },
                "persona": "p2",
            },
        ]
        results = self.engine.analyze_and_crystallize(agents)
        self.assertEqual(len(results), 2)
        statuses = {r["crystallized"] for r in results}
        self.assertIn(True, statuses)
        self.assertIn(False, statuses)

    def test_returns_list(self):
        results = self.engine.analyze_and_crystallize([])
        self.assertIsInstance(results, list)

    def test_none_scans_roles_path(self):
        # Pre-seed a crystal file
        crystal = {
            "agent_id": "seeded",
            "persona": "p",
            "omega_score": 0.90,
            "accuracy": 0.90,
            "speed": 0.90,
            "collaboration": 0.90,
            "creativity": 0.90,
            "capabilities": [],
            "archetype": "analyst",
            "crystallized_at": "2025-01-01T00:00:00+00:00",
        }
        seed_path = Path(self.tmpdir.name) / "seeded_crystal.json"
        seed_path.write_text(json.dumps(crystal), encoding="utf-8")

        results = self.engine.analyze_and_crystallize(None)
        self.assertIsInstance(results, list)
        self.assertGreater(len(results), 0)

    def test_none_skips_non_json_files(self):
        # Add a non-JSON file — should not crash
        (Path(self.tmpdir.name) / "readme.md").write_text("ignore me", encoding="utf-8")
        results = self.engine.analyze_and_crystallize(None)
        self.assertIsInstance(results, list)

    def test_each_result_has_required_keys(self):
        agents = [
            {
                "agent_id": "a3",
                "performance_data": {
                    "accuracy": 0.8,
                    "speed": 0.7,
                    "collaboration": 0.75,
                    "creativity": 0.6,
                },
                "persona": "p3",
            }
        ]
        results = self.engine.analyze_and_crystallize(agents)
        for r in results:
            for key in ("crystallized", "omega_score", "role_file", "reason"):
                self.assertIn(key, r)


class TestArchetypeDerivation(unittest.TestCase):
    """Test that _derive_archetype picks the dominant dimension."""

    def setUp(self):
        self.engine = CrystallizationEngine()

    def test_accuracy_dominant_is_analyst(self):
        data = {"accuracy": 0.9, "speed": 0.1, "collaboration": 0.1, "creativity": 0.1}
        self.assertEqual(self.engine._derive_archetype(data), "analyst")

    def test_speed_dominant_is_executor(self):
        data = {"accuracy": 0.1, "speed": 0.9, "collaboration": 0.1, "creativity": 0.1}
        self.assertEqual(self.engine._derive_archetype(data), "executor")

    def test_collaboration_dominant_is_collaborator(self):
        data = {"accuracy": 0.1, "speed": 0.1, "collaboration": 0.9, "creativity": 0.1}
        self.assertEqual(self.engine._derive_archetype(data), "collaborator")

    def test_creativity_dominant_is_innovator(self):
        data = {"accuracy": 0.1, "speed": 0.1, "collaboration": 0.1, "creativity": 0.9}
        self.assertEqual(self.engine._derive_archetype(data), "innovator")


if __name__ == "__main__":
    unittest.main()
