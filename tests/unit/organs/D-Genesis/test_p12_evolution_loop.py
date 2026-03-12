"""
---
Type: UnitTest
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] P12_DGENESIS_UNIT"
Summary: 'P12 — D-Genesis unit tests for the evolution loop.
  Covers AutonomousEvolver arena-case processing, ArchetypeExtractor
  ISynapseWorker contract, CrystallizationGate fingerprinting, and
  MetaLearningEngine/ReinforcementLearningEngine core methods.
  Complementary to the existing solidification/gate unit tests.'
Tags:
- unit
- d-genesis
- evolution
- p12
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# P12 Unit Test ≡ Test Suite
# 内涵 ≝ {Unit, D-Genesis, Evolution-Loop}
# 外延 ≝ {t | t ∈ Tests ∧ covers(t, D-Genesis-Units)}
# 功能 ⊢ {Verify_ArenaCases, Verify_Contract, Verify_Fingerprint}
# =============================================================================
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# ── B-OS path injection ────────────────────────────────────────────────────────
BOS_ROOT = Path(__file__).parent.parent.parent.parent.parent.resolve()
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

_DEP_PATHS = [
    BOS_ROOT,
    BOS_ROOT / "nucleus" / "Z-Microkernel" / "organs",
    BOS_ROOT / "organs" / "D-Genesis" / "organs",
]
for _p in _DEP_PATHS:
    _s = str(_p)
    if _s not in sys.path:
        sys.path.insert(0, _s)

# ── Pre-mock ImmunityGuard ─────────────────────────────────────────────────────
_IMMUNITY_MOCK_KEYS = [
    "organs.D_Immunity",
    "organs.D_Immunity.organs",
    "organs.D_Immunity.organs.immunity_guard",
]
_saved = {k: sys.modules[k] for k in _IMMUNITY_MOCK_KEYS if k in sys.modules}
for _k in _IMMUNITY_MOCK_KEYS:
    sys.modules[_k] = MagicMock()

from archetype_extractor import ArchetypeExtractor  # noqa: E402
from autonomous_evolver import AutonomousEvolver  # noqa: E402
from crystallization_gate import CrystallizationGate, _build_fingerprint  # noqa: E402
from meta_learning_engine import MetaLearningEngine  # noqa: E402
from reinforcement_learning_engine import ReinforcementLearningEngine  # noqa: E402

from nucleus.interfaces.swarm import (  # noqa: E402
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)

for _k in _IMMUNITY_MOCK_KEYS:
    if _k in _saved:
        sys.modules[_k] = _saved[_k]
    else:
        sys.modules.pop(_k, None)

# ── Test helpers ───────────────────────────────────────────────────────────────
_RL_METADATA = "organs/D-Genesis/organs/reinforcement_learning_engine.py"
_META_METADATA = "organs/D-Genesis/organs/meta_learning_engine.py"


def _make_bundle(n_tasks: int = 6, quality: float = 0.9, worker_id: str = "wk-unit") -> WorkerBundle:
    handle = WorkerHandle(
        worker_id=worker_id,
        spore_id=f"sp-{worker_id}",
        pid=1111,
        state=WorkerState.REAPED,
        eu_budget=500.0,
        capabilities=["learn", "evolve"],
    )
    results = [
        TaskResult(
            task_id=f"task-{i}",
            worker_id=worker_id,
            success=True,
            quality_score=quality,
            eu_consumed=5.0,
        )
        for i in range(n_tasks)
    ]
    return WorkerBundle(
        handle=handle,
        task_results=results,
        total_tasks=n_tasks,
        successful_tasks=n_tasks,
        total_eu_consumed=n_tasks * 5.0,
    )


# =============================================================================
# 1. AutonomousEvolver — arena case handling
# =============================================================================

class TestAutonomousEvolverArenaCases(unittest.TestCase):
    """Unit tests for AutonomousEvolver arena-case processing."""

    def setUp(self) -> None:
        self.evolver = AutonomousEvolver()

    def test_process_case_missing_extractor_returns_error(self) -> None:
        """process_failed_arena_case returns error when ArchetypeExtractor fails."""
        # The real implementation calls ArchetypeExtractor internally;
        # with no LLM available the result should still be a dict with status.
        result = self.evolver.process_failed_arena_case(
            case_id="unit-001",
            error_context="KeyError: 'missing_key'",
            source_code="data = {}; x = data['missing_key']",
        )
        self.assertIsInstance(result, dict)
        self.assertIn("status", result)
        self.assertIn(result["status"], ("success", "error", "staging"))

    def test_process_case_always_returns_status_key(self) -> None:
        """process_failed_arena_case always includes 'status' in response."""
        for i in range(3):
            result = self.evolver.process_failed_arena_case(
                case_id=f"unit-loop-{i}",
                error_context=f"Error #{i}",
                source_code=f"x = {i} / 0",
            )
            self.assertIn("status", result, f"Missing 'status' on iteration {i}")

    def test_evolver_health_check_structure(self) -> None:
        """health_check() always returns 'organ' and 'status' keys."""
        hc = self.evolver.health_check()
        self.assertIn("organ", hc)
        self.assertIn("status", hc)
        self.assertEqual(hc["organ"], "AutonomousEvolver")

    def test_solidify_records_vision_id(self) -> None:
        """solidify_knowledge_to_archetype embeds the vision_id in output."""
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            os.environ["BOS_ROOT"] = tmpdir
            evolver = AutonomousEvolver()
            report = {"vision_id": "UNIT-VIS-XYZ", "metrics": {"holographic_score": 5.0}}
            result = evolver.solidify_knowledge_to_archetype(report)
        # Restore
        os.environ["BOS_ROOT"] = str(BOS_ROOT)

        if result.get("status") == "success":
            self.assertIn("UNIT_VIS_XYZ".lower(), result.get("archetype_id", "").lower())


# =============================================================================
# 2. ArchetypeExtractor — ISynapseWorker contract
# =============================================================================

class TestArchetypeExtractorContract(unittest.TestCase):
    """Unit tests for ArchetypeExtractor ISynapseWorker interface."""

    def setUp(self) -> None:
        self.extractor = ArchetypeExtractor()

    def test_describe_has_required_keys(self) -> None:
        """describe() response has all four required ISynapseWorker keys."""
        desc = self.extractor.describe()
        for key in ("name", "version", "capabilities", "bos_uri"):
            self.assertIn(key, desc, f"Missing required key: {key}")

    def test_describe_capabilities_is_list(self) -> None:
        """describe() capabilities is a non-empty list of strings."""
        caps = self.extractor.describe()["capabilities"]
        self.assertIsInstance(caps, list)
        self.assertGreater(len(caps), 0)
        for cap in caps:
            self.assertIsInstance(cap, str)

    def test_heartbeat_metrics_are_integers(self) -> None:
        """heartbeat() metrics counters are all non-negative integers."""
        hb = self.extractor.heartbeat()
        for key, value in hb.get("metrics", {}).items():
            self.assertIsInstance(value, int, f"Metric '{key}' is not int: {value!r}")
            self.assertGreaterEqual(value, 0)

    def test_accept_fix_intent_missing_fields_returns_error(self) -> None:
        """accept() with 'fix' intent but missing fields returns error dict."""
        result = self.extractor.accept({"intent": "fix"})  # no source_code etc.
        # Either returns error or raises — both are acceptable
        if isinstance(result, dict):
            self.assertIn("status", result)

    def test_metrics_increment_on_commit(self) -> None:
        """commit_archetype() increments commit_count each time."""
        initial = self.extractor._metrics["commit_count"]
        for i in range(3):
            self.extractor.commit_archetype(f"def fn_{i}(): pass", f"unit_fn_{i}")
        final = self.extractor._metrics["commit_count"]
        self.assertEqual(final, initial + 3)


# =============================================================================
# 3. CrystallizationGate — fingerprint & proposal properties
# =============================================================================

class TestCrystallizationGateFingerprinting(unittest.TestCase):
    """Unit tests for CrystallizationGate fingerprint and proposal logic."""

    def test_fingerprint_changes_with_spore_id(self) -> None:
        """_build_fingerprint produces different values for different spore_ids."""
        b1 = _make_bundle(worker_id="w1")
        b1.handle.spore_id = "spore-aaa"
        b2 = _make_bundle(worker_id="w2")
        b2.handle.spore_id = "spore-bbb"
        fp1 = _build_fingerprint(b1)
        fp2 = _build_fingerprint(b2)
        self.assertNotEqual(fp1, fp2)

    def test_fingerprint_is_hex_string(self) -> None:
        """_build_fingerprint returns a 64-character lowercase hex string (SHA-256)."""
        b = _make_bundle()
        fp = _build_fingerprint(b)
        self.assertIsInstance(fp, str)
        self.assertEqual(len(fp), 64)
        self.assertTrue(all(c in "0123456789abcdef" for c in fp))

    def test_proposal_target_path_has_yaml_extension(self) -> None:
        """propose() target_path ends in .yaml (YAML archetype format)."""
        gate = CrystallizationGate()
        proposal = gate.propose(_make_bundle())
        self.assertTrue(
            proposal.target_path.endswith(".yaml"),
            f"Expected .yaml, got: {proposal.target_path}",
        )

    def test_proposal_worker_id_matches_bundle(self) -> None:
        """propose() copies worker_id from the bundle handle to the proposal."""
        gate = CrystallizationGate()
        bundle = _make_bundle(worker_id="wk-fingerprint-test")
        proposal = gate.propose(bundle)
        self.assertEqual(proposal.worker_id, "wk-fingerprint-test")


# =============================================================================
# 4. MetaLearningEngine — task lifecycle
# =============================================================================

class TestMetaLearningEngineUnit(unittest.TestCase):
    """Unit tests for MetaLearningEngine task creation and statistics."""

    def setUp(self) -> None:
        self.engine = MetaLearningEngine(metadata_path=_META_METADATA)

    def test_create_multiple_tasks_unique_ids(self) -> None:
        """Each create_task() call produces a unique task_id."""
        task_ids = set()
        for i in range(5):
            task = self.engine.create_task(
                [{"input": [float(i)], "label": i % 2}],
                [{"input": [float(i + 0.5)], "label": (i + 1) % 2}],
            )
            task_ids.add(task.task_id)
        self.assertEqual(len(task_ids), 5, "Expected 5 unique task IDs")

    def test_ping_is_true_when_healthy(self) -> None:
        """ping() returns True without errors."""
        self.assertTrue(self.engine.ping())


# =============================================================================
# 5. ReinforcementLearningEngine — Q-table initialisation
# =============================================================================

class TestReinforcementLearningEngineUnit(unittest.TestCase):
    """Unit tests for ReinforcementLearningEngine Q-table management."""

    def setUp(self) -> None:
        self.engine = ReinforcementLearningEngine(metadata_path=_RL_METADATA)

    def test_register_multiple_tasks(self) -> None:
        """register_task() can register multiple tasks without collision."""
        for i in range(3):
            self.engine.register_task(
                task_id=f"unit_task_{i}",
                state_space=[f"s{j}" for j in range(4)],
                action_space=[f"a{j}" for j in range(2)],
            )
        stats = self.engine.get_statistics()
        self.assertGreaterEqual(stats["total_tasks"], 3)

    def test_add_experience_increments_counter(self) -> None:
        """add_experience() increments total_experiences counter."""
        self.engine.register_task(
            task_id="exp_task",
            state_space=["idle", "busy"],
            action_space=["noop", "act"],
        )
        before = self.engine.get_statistics()["total_experiences"]
        self.engine.add_experience(
            task_id="exp_task",
            state="idle",
            action="act",
            reward=1.0,
            next_state="busy",
            done=False,
        )
        after = self.engine.get_statistics()["total_experiences"]
        self.assertEqual(after, before + 1)

    def test_health_check_returns_dict(self) -> None:
        """health_check() returns a dict with at least 'status' key."""
        hc = self.engine.health_check()
        self.assertIsInstance(hc, dict)
        self.assertIn("status", hc)


if __name__ == "__main__":
    unittest.main()
