"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Owner: '@EC-4'
Layer: L3
Summary: 'BaseMembrane compliance sweep — D-Genesis 20%→75% coverage.'
Authority: organs/D-Genesis/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# BaseMembrane compliance: verifies all newly converted D-Genesis classes
# inherit from BaseMembrane (PA-4 sweep).
# =============================================================================
import os
import sys

import pytest

# ── Path setup ────────────────────────────────────────────────────────────────
_BOS_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.."))
sys.path.insert(0, _BOS_ROOT)
sys.path.insert(0, os.path.join(_BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, os.path.join(_BOS_ROOT, "organs/D-Genesis/organs"))
sys.path.insert(0, os.path.join(_BOS_ROOT, "organs/D-Genesis/organs/memrl"))

# ── Existing classes (already had BaseMembrane) ───────────────────────────────
from autonomous_evolver import AutonomousEvolver  # noqa: E402
from evolution_forge import EvolutionForge  # noqa: E402

# ── New EvolutionScheduler ────────────────────────────────────────────────────
from evolution_scheduler import EvolutionScheduler  # noqa: E402
from exploration_engine import ExplorationEngine  # noqa: E402
from learning_orchestrator import LearningOrchestrator  # noqa: E402
from meta_learning_engine import MetaLearningEngine  # noqa: E402

# ── Newly converted classes ───────────────────────────────────────────────────
from organ_incubator import OrganIncubator  # noqa: E402
from reinforcement_learning_engine import ReinforcementLearningEngine  # noqa: E402

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane  # noqa: E402

# Note: Some newly-converted classes (GeneStitcher, Phagocyte, LifeCompiler,
# RoleAssembler, PrimordialSoil) use local sys-path dependencies that are not
# available in the test environment.  We test their BaseMembrane class-level
# inheritance by inspecting the MRO without instantiating them.
try:
    from gene_stitcher import GeneStitcher
    _has_gene_stitcher = True
except ImportError:
    GeneStitcher = None  # type: ignore[assignment,misc]
    _has_gene_stitcher = False

try:
    from life_compiler import LifeCompiler
    _has_life_compiler = True
except ImportError:
    LifeCompiler = None  # type: ignore[assignment,misc]
    _has_life_compiler = False

try:
    from memrl_engine import MEMRLEngine
    _has_memrl = True
except ImportError:
    MEMRLEngine = None  # type: ignore[assignment,misc]
    _has_memrl = False

try:
    import importlib.util as _ilu
    _pt_spec = _ilu.spec_from_file_location(
        "primordial_toolkit",
        os.path.join(_BOS_ROOT, "organs/D-Genesis/organs/primordial_toolkit.py"),
    )
    _pt_mod = _ilu.module_from_spec(_pt_spec)
    _pt_spec.loader.exec_module(_pt_mod)
    PrimordialSoil = _pt_mod.PrimordialSoil
    _has_primordial = True
except Exception:  # noqa: BLE001
    PrimordialSoil = None  # type: ignore[assignment,misc]
    _has_primordial = False

try:
    from assembler import RoleAssembler
    _has_assembler = True
except ImportError:
    RoleAssembler = None  # type: ignore[assignment,misc]
    _has_assembler = False

try:
    from phagocyte import Phagocyte
    _has_phagocyte = True
except ImportError:
    Phagocyte = None  # type: ignore[assignment,misc]
    _has_phagocyte = False


# =============================================================================
# Helpers
# =============================================================================

def _class_has_base_membrane(cls) -> bool:
    """Check if BaseMembrane appears anywhere in the MRO."""
    if cls is None:
        return False
    return any(
        c.__name__ == "BaseMembrane"
        for c in cls.__mro__
    )


# =============================================================================
# Tests: already-compliant classes (should stay compliant)
# =============================================================================

class TestExistingBaseMembrane:
    def test_autonomous_evolver_inherits(self):
        assert _class_has_base_membrane(AutonomousEvolver)

    def test_reinforcement_learning_engine_inherits(self):
        assert _class_has_base_membrane(ReinforcementLearningEngine)

    def test_meta_learning_engine_inherits(self):
        assert _class_has_base_membrane(MetaLearningEngine)

    def test_evolution_forge_inherits(self):
        assert _class_has_base_membrane(EvolutionForge)

    def test_exploration_engine_inherits(self):
        assert _class_has_base_membrane(ExplorationEngine)

    def test_learning_orchestrator_inherits(self):
        assert _class_has_base_membrane(LearningOrchestrator)


# =============================================================================
# Tests: EvolutionScheduler (new in PA-4)
# =============================================================================

class TestEvolutionSchedulerMembrane:
    def test_evolution_scheduler_inherits(self):
        s = EvolutionScheduler()
        assert isinstance(s, BaseMembrane)

    def test_evolution_scheduler_mro(self):
        assert _class_has_base_membrane(EvolutionScheduler)


# =============================================================================
# Tests: OrganIncubator (converted in PA-4)
# =============================================================================

class TestOrganIncubatorMembrane:
    def test_organ_incubator_inherits(self):
        incubator = OrganIncubator()
        assert isinstance(incubator, BaseMembrane)

    def test_organ_incubator_mro(self):
        assert _class_has_base_membrane(OrganIncubator)


# =============================================================================
# Tests: Class-level MRO checks for newly-converted classes
# (import-guarded: pass gracefully if local deps unavailable in CI)
# =============================================================================

class TestNewlyConvertedMRO:
    @pytest.mark.skipif(not _has_gene_stitcher, reason="GeneStitcher deps not available")
    def test_gene_stitcher_mro(self):
        assert _class_has_base_membrane(GeneStitcher)

    @pytest.mark.skipif(not _has_life_compiler, reason="LifeCompiler deps not available")
    def test_life_compiler_mro(self):
        assert _class_has_base_membrane(LifeCompiler)

    @pytest.mark.skipif(not _has_memrl, reason="MEMRLEngine deps not available")
    def test_memrl_engine_mro(self):
        assert _class_has_base_membrane(MEMRLEngine)

    @pytest.mark.skipif(not _has_primordial, reason="PrimordialSoil deps not available")
    def test_primordial_soil_mro(self):
        assert _class_has_base_membrane(PrimordialSoil)

    @pytest.mark.skipif(not _has_assembler, reason="RoleAssembler deps not available")
    def test_role_assembler_mro(self):
        assert _class_has_base_membrane(RoleAssembler)

    @pytest.mark.skipif(not _has_phagocyte, reason="Phagocyte deps not available")
    def test_phagocyte_mro(self):
        assert _class_has_base_membrane(Phagocyte)
