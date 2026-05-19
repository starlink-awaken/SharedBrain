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
# Test Crystallization Gate ≡ Test
# 内涵 ≝ {Test, Crystallization, Gate}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestCrystallizationGate)}
# 功能 ⊢ {Test_Crystallization, Crystallization_Gate, Gate_Init}
# =============================================================================

"""
Comprehensive unit tests for CrystallizationGate.

Covers: evaluate, propose, commit (approved/unapproved/path-outside-tree/
fast-track/writer-failure), commit_with_bundle, fingerprint deduplication,
and validate_internal_state.
"""
import builtins
import importlib
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

BOS_ROOT = Path(os.getcwd())


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", str(BOS_ROOT))

# ── Mock ImmunityGuard BEFORE importing crystallization_gate ──────────────────
# The ImmunityGuard module activates sqlite3 audit hooks that fail in tests
# because they try to write to a path that does not exist.
_IMMUNITY_MOCK_KEYS = [
    "organs.D_Immunity",
    "organs.D_Immunity.organs",
    "organs.D_Immunity.organs.immunity_guard",
]
_mock_guard_module = MagicMock()
# Save any pre-existing real modules so we can restore after import
_saved_modules = {k: sys.modules[k] for k in _IMMUNITY_MOCK_KEYS if k in sys.modules}
# Install mocks only for the duration of crystallization_gate import
for _k in _IMMUNITY_MOCK_KEYS:
    sys.modules[_k] = _mock_guard_module

import organs.D_Genesis.organs.crystallization_gate as _cgate  # noqa: E402
from organs.D_Genesis.organs.crystallization_gate import (  # noqa: E402
    CrystallizationGate,
    _build_fingerprint,
)

# Restore real D-Immunity modules (or remove mocks) so later tests are unaffected
for _k in _IMMUNITY_MOCK_KEYS:
    if _k in _saved_modules:
        sys.modules[_k] = _saved_modules[_k]
    else:
        sys.modules.pop(_k, None)
del _saved_modules, _mock_guard_module, _IMMUNITY_MOCK_KEYS, _k

from nucleus.Z_Spore.interfaces.swarm import (  # noqa: E402
    CrystalProposal,
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)
from organs.D_Genesis.organs.performance_scorer import FAST_TRACK_THRESHOLD  # noqa: E402

# ── helpers ────────────────────────────────────────────────────────────────────


def _make_handle(
    worker_id: str = "wk-1", spore_id: str = "sp-1", capabilities: list | None = None
) -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=12345,
        state=WorkerState.ACTIVE,
        eu_budget=100.0,
        eu_consumed=20.0,
        capabilities=capabilities or ["cap-a", "cap-b"],
    )


def _make_task_result(
    task_id: str = "t1", success: bool = True, quality: float = 0.85
) -> TaskResult:
    return TaskResult(
        task_id=task_id,
        worker_id="wk-1",
        success=success,
        quality_score=quality,
    )


def _make_bundle(
    worker_id: str = "wk-1", successful: int = 8, total: int = 10, eu: float = 50.0
) -> WorkerBundle:
    handle = _make_handle(worker_id)
    results = [_make_task_result(f"t{i}", i < successful) for i in range(total)]
    return WorkerBundle(
        handle=handle,
        task_results=results,
        total_eu_consumed=eu,
        total_tasks=total,
        successful_tasks=successful,
    )


def _make_gate(omega: float = 0.75, meets: bool = True) -> CrystallizationGate:
    scorer = MagicMock()
    scorer.score.return_value = omega
    scorer.meets_threshold.return_value = meets
    writer = MagicMock()
    writer.write.return_value = f"{_cgate._ARCHETYPE_BASE}/crystallized_test.yaml"
    return CrystallizationGate(scorer=scorer, writer=writer)


# ── Test classes ───────────────────────────────────────────────────────────────


class TestCrystallizationGateInit(unittest.TestCase):
    def test_import_fails_fast_without_base_membrane(self):
        module_name = "organs.D_Genesis.organs.crystallization_gate"
        base_module = "nucleus.Z_Microkernel.organs.base_membrane"
        original_import = builtins.__import__
        guard_module = MagicMock()

        def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
            if name == base_module:
                raise ModuleNotFoundError("simulated missing BaseMembrane")
            return original_import(name, globals, locals, fromlist, level)

        with pytest.MonkeyPatch.context() as monkeypatch:
            monkeypatch.delitem(sys.modules, module_name, raising=False)
            monkeypatch.delitem(sys.modules, base_module, raising=False)
            monkeypatch.setattr(builtins, "__import__", guarded_import)
            for key in (
                "organs.D_Immunity",
                "organs.D_Immunity.organs",
                "organs.D_Immunity.organs.immunity_guard",
            ):
                monkeypatch.setitem(sys.modules, key, guard_module)

            with pytest.raises(ModuleNotFoundError, match="simulated missing BaseMembrane"):
                importlib.import_module(module_name)

    def test_init_accepts_mocked_scorer_and_writer(self):
        scorer = MagicMock()
        writer = MagicMock()
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        self.assertIs(gate._scorer, scorer)
        self.assertIs(gate._writer, writer)

    def test_init_uses_module_level_defaults(self):
        # Gate() must not raise; it should fall back to module-level singletons
        gate = CrystallizationGate()
        self.assertIsNotNone(gate._scorer)
        self.assertIsNotNone(gate._writer)

    def test_validate_internal_state_returns_true(self):
        gate = _make_gate()
        self.assertTrue(gate.validate_internal_state())

    def test_scorer_property_exposes_internal_scorer(self):
        scorer = MagicMock()
        gate = CrystallizationGate(scorer=scorer, writer=MagicMock())
        self.assertIs(gate.scorer, scorer)


class TestEvaluate(unittest.TestCase):
    def setUp(self):
        self.scorer = MagicMock()
        self.scorer.score.return_value = 0.77
        self.gate = CrystallizationGate(scorer=self.scorer, writer=MagicMock())

    def test_evaluate_returns_scorer_output(self):
        bundle = _make_bundle()
        result = self.gate.evaluate(bundle)
        self.assertAlmostEqual(result, 0.77)

    def test_evaluate_calls_scorer_score(self):
        bundle = _make_bundle()
        self.gate.evaluate(bundle)
        self.scorer.score.assert_called_once_with(bundle)

    def test_evaluate_returns_float(self):
        bundle = _make_bundle()
        result = self.gate.evaluate(bundle)
        self.assertIsInstance(result, float)


class TestPropose(unittest.TestCase):
    def setUp(self):
        self.scorer = MagicMock()
        self.scorer.meets_threshold.return_value = True
        self.scorer.score.return_value = 0.80
        self.gate = CrystallizationGate(scorer=self.scorer, writer=MagicMock())

    def test_propose_returns_crystal_proposal(self):
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertIsInstance(proposal, CrystalProposal)

    def test_propose_approved_when_threshold_met(self):
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertTrue(proposal.approved)

    def test_propose_not_approved_when_below_threshold(self):
        self.scorer.meets_threshold.return_value = False
        self.scorer.score.return_value = 0.30
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertFalse(proposal.approved)

    def test_propose_sets_omega_score(self):
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertAlmostEqual(proposal.omega_score, 0.80)

    def test_propose_sets_worker_id(self):
        bundle = _make_bundle(worker_id="wk-special")
        proposal = self.gate.propose(bundle)
        self.assertEqual(proposal.worker_id, "wk-special")

    def test_propose_sets_target_path_under_archetype_base(self):
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertIn(_cgate._ARCHETYPE_BASE, proposal.target_path)

    def test_propose_sets_fingerprint(self):
        bundle = _make_bundle()
        proposal = self.gate.propose(bundle)
        self.assertIsInstance(proposal.fingerprint, str)
        self.assertTrue(len(proposal.fingerprint) > 0)


class TestCommit(unittest.TestCase):
    def _approved_proposal(self, omega: float = 0.80, worker_id: str = "wk-c") -> CrystalProposal:
        return CrystalProposal(
            worker_id=worker_id,
            spore_id="sp-c",
            omega_score=omega,
            approved=True,
            target_path=f"{_cgate._ARCHETYPE_BASE}/crystallized_abc12345.yaml",
            fingerprint="abc12345" + "0" * 56,
        )

    def test_commit_unapproved_raises_value_error(self):
        gate = _make_gate()
        bad = CrystalProposal(approved=False, omega_score=0.1)
        with self.assertRaises(ValueError):
            gate.commit(bad)

    def test_commit_path_outside_archetype_tree_raises_permission_error(self):
        gate = _make_gate(omega=0.95, meets=True)
        bad_proposal = CrystalProposal(
            worker_id="wk-bad",
            approved=True,
            omega_score=0.95,
            target_path="/etc/passwd",
            fingerprint="deadbeef",
        )
        with self.assertRaises(PermissionError):
            gate.commit(bad_proposal)

    def test_commit_fast_track_bypasses_guard_and_calls_writer(self):
        writer = MagicMock()
        writer.write.return_value = f"{_cgate._ARCHETYPE_BASE}/fast.yaml"
        scorer = MagicMock()
        scorer.score.return_value = FAST_TRACK_THRESHOLD + 0.01
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        proposal = self._approved_proposal(omega=FAST_TRACK_THRESHOLD + 0.01)
        with patch.object(_cgate, "_guard", None):
            result = gate.commit(proposal)
        self.assertTrue(result)
        writer.write.assert_called_once()

    def test_commit_writer_failure_returns_false(self):
        writer = MagicMock()
        writer.write.side_effect = OSError("disk full")
        scorer = MagicMock()
        scorer.score.return_value = FAST_TRACK_THRESHOLD + 0.05
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        proposal = self._approved_proposal(omega=FAST_TRACK_THRESHOLD + 0.05)
        with patch.object(_cgate, "_guard", None):
            result = gate.commit(proposal)
        self.assertFalse(result)

    def test_commit_with_guard_denied_returns_false(self):
        writer = MagicMock()
        writer.write.return_value = f"{_cgate._ARCHETYPE_BASE}/ok.yaml"
        scorer = MagicMock()
        scorer.score.return_value = 0.50  # below fast-track
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        proposal = self._approved_proposal(omega=0.50)
        guard = MagicMock()
        guard.check_permission.return_value = False
        with patch.object(_cgate, "_guard", guard):
            result = gate.commit(proposal)
        self.assertFalse(result)

    def test_commit_with_guard_approved_calls_writer(self):
        writer = MagicMock()
        writer.write.return_value = f"{_cgate._ARCHETYPE_BASE}/ok.yaml"
        scorer = MagicMock()
        scorer.score.return_value = 0.60
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        proposal = self._approved_proposal(omega=0.60)
        guard = MagicMock()
        guard.check_permission.return_value = True
        with patch.object(_cgate, "_guard", guard):
            result = gate.commit(proposal)
        self.assertTrue(result)
        writer.write.assert_called_once()


class TestCommitWithBundle(unittest.TestCase):
    def _approved_proposal(self) -> CrystalProposal:
        return CrystalProposal(
            worker_id="wk-wb",
            spore_id="sp-wb",
            omega_score=FAST_TRACK_THRESHOLD + 0.02,
            approved=True,
            target_path=f"{_cgate._ARCHETYPE_BASE}/bundle_test.yaml",
            fingerprint="bndl" + "0" * 60,
        )

    def test_commit_with_bundle_unapproved_raises(self):
        gate = _make_gate()
        bad = CrystalProposal(approved=False)
        with self.assertRaises(ValueError):
            gate.commit_with_bundle(bad, _make_bundle())

    def test_commit_with_bundle_calls_writer_with_bundle(self):
        writer = MagicMock()
        writer.write.return_value = f"{_cgate._ARCHETYPE_BASE}/wb.yaml"
        scorer = MagicMock()
        scorer.score.return_value = FAST_TRACK_THRESHOLD + 0.05
        gate = CrystallizationGate(scorer=scorer, writer=writer)
        proposal = self._approved_proposal()
        bundle = _make_bundle()
        with patch.object(_cgate, "_guard", None):
            result = gate.commit_with_bundle(proposal, bundle)
        self.assertTrue(result)
        call_args = writer.write.call_args
        self.assertIs(call_args[0][1], bundle)


class TestBuildFingerprint(unittest.TestCase):
    def test_fingerprint_is_64_char_hex(self):
        bundle = _make_bundle()
        fp = _build_fingerprint(bundle)
        self.assertEqual(len(fp), 64)
        int(fp, 16)  # must be valid hex

    def test_fingerprint_is_deterministic(self):
        bundle = _make_bundle()
        fp1 = _build_fingerprint(bundle)
        fp2 = _build_fingerprint(bundle)
        self.assertEqual(fp1, fp2)

    def test_different_spore_ids_yield_different_fingerprints(self):
        b1 = _make_bundle("wk-1")
        b1.handle.spore_id = "sp-A"
        b2 = _make_bundle("wk-2")
        b2.handle.spore_id = "sp-B"
        self.assertNotEqual(_build_fingerprint(b1), _build_fingerprint(b2))


if __name__ == "__main__":
    unittest.main()
