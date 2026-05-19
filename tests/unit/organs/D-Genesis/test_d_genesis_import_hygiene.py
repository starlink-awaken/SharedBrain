from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrail for canonical imports in D-Genesis unit tests.
Tags:
  - tests
  - unit
  - genesis
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test D Genesis Import Hygiene ≡ Test
# 内涵 ≝ {Test, D, Genesis, Import, Hygiene}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestDGenesisImportHygiene)}
# 功能 ⊢ {Test_D, D_Genesis, Genesis_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
GENESIS_ROOT = PROJECT_ROOT / "tests" / "unit" / "organs" / "D-Genesis"
CANONICAL_IMPORT_TARGETS = {
    "test_meta_learning_engine.py": "from organs.D_Genesis.organs.meta_learning_engine import (",
    "test_reinforcement_learning_engine.py": (
        "from organs.D_Genesis.organs.reinforcement_learning_engine import ("
    ),
    "test_exploration_engine.py": (
        "from organs.D_Genesis.organs.exploration_engine import ExplorationArm, ExplorationEngine"
    ),
    "test_archetype_extractor.py": (
        "from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor"
    ),
    "test_evolution_scheduler.py": (
        "from organs.D_Genesis.organs.evolution_scheduler import EvolutionScheduler, EvolutionTrigger"
    ),
    "test_genesis_contracts.py": (
        "from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor"
    ),
    "test_evolver_solidification.py": (
        "from organs.D_Genesis.organs.autonomous_evolver import AutonomousEvolver"
    ),
    "test_genesis.py": (
        "from organs.D_Genesis.organs.demo_cellularized_organ import DemoCellularizedOrgan"
    ),
    "test_learning_orchestrator.py": (
        "from organs.D_Genesis.organs.learning_orchestrator import ("
    ),
    "test_genesis_basemembrane.py": (
        "from organs.D_Genesis.organs.autonomous_evolver import AutonomousEvolver"
    ),
}


def test_d_genesis_selected_tests_avoid_sys_path_injection() -> None:
    targets = [
        GENESIS_ROOT / "conftest.py",
        *(GENESIS_ROOT / name for name in CANONICAL_IMPORT_TARGETS),
    ]
    for path in targets:
        lines = path.read_text(encoding="utf-8").splitlines()
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines), (
            path.as_posix()
        )


def test_d_genesis_selected_tests_use_canonical_imports() -> None:
    for name, expected_import in CANONICAL_IMPORT_TARGETS.items():
        source = (GENESIS_ROOT / name).read_text(encoding="utf-8")
        assert expected_import in source, name
