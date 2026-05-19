from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Genesis Basemembrane ≡ Test
# 内涵 ≝ {Test, Genesis, Basemembrane}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestGenesisBasemembrane)}
# 功能 ⊢ {Test_Genesis, Genesis_Basemembrane, Basemembrane_Init}
# =============================================================================



# =============================================================================
# BaseMembrane compliance: verifies all newly converted D-Genesis classes
# inherit from BaseMembrane (PA-4 sweep).
# =============================================================================
import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Genesis.organs.autonomous_evolver import AutonomousEvolver
from organs.D_Genesis.organs.evolution_forge import EvolutionForge
from organs.D_Genesis.organs.evolution_scheduler import EvolutionScheduler
from organs.D_Genesis.organs.exploration_engine import ExplorationEngine
from organs.D_Genesis.organs.gene_stitcher import GeneStitcher
from organs.D_Genesis.organs.learning_orchestrator import LearningOrchestrator
from organs.D_Genesis.organs.meta_learning_engine import MetaLearningEngine
from organs.D_Genesis.organs.organ_incubator import OrganIncubator
from organs.D_Genesis.organs.reinforcement_learning_engine import ReinforcementLearningEngine

# Note: Some newly-converted classes (Phagocyte, LifeCompiler,
# RoleAssembler, PrimordialSoil) use local sys-path dependencies that are not
# available in the test environment.  We test their BaseMembrane class-level
# inheritance by inspecting the MRO without instantiating them.
try:
    from organs.D_Genesis.organs.life_compiler import LifeCompiler

    _has_life_compiler = True
except ImportError:
    LifeCompiler = None  # type: ignore[assignment,misc]
    _has_life_compiler = False

try:
    from organs.D_Genesis.organs.memrl.memrl_engine import MEMRLEngine

    _has_memrl = True
except ImportError:
    MEMRLEngine = None  # type: ignore[assignment,misc]
    _has_memrl = False

try:
    from organs.D_Genesis.organs.primordial_toolkit import PrimordialSoil

    _has_primordial = True
except Exception:  # noqa: BLE001
    PrimordialSoil = None  # type: ignore[assignment,misc]
    _has_primordial = False

try:
    from organs.D_Genesis.organs.assembler import RoleAssembler

    _has_assembler = True
except ImportError:
    RoleAssembler = None  # type: ignore[assignment,misc]
    _has_assembler = False

try:
    from organs.D_Genesis.organs.phagocyte import Phagocyte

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
    return any(c.__name__ == "BaseMembrane" for c in cls.__mro__)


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


class TestGeneStitcherMembrane:
    def test_gene_stitcher_mro(self):
        assert _class_has_base_membrane(GeneStitcher)

    def test_gene_stitcher_fails_explicitly_without_legacy_backends(self):
        stitcher = GeneStitcher()

        with pytest.raises(RuntimeError, match="monitor and gateway backends"):
            stitcher.heal_system()


# =============================================================================
# Tests: Class-level MRO checks for newly-converted classes
# (import-guarded: pass gracefully if local deps unavailable in CI)
# =============================================================================


class TestNewlyConvertedMRO:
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
