from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guardrail for canonical runtime imports in Genesis and Economy organs.
Tags:
  - tests
  - unit
  - genesis
  - economy
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Genesis Economy Runtime Import Hygiene ≡ Test
# 内涵 ≝ {Test, Genesis, Economy, Runtime, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenesisEconomyRuntimeImportHygiene)}
# 功能 ⊢ {Test_Genesis, Genesis_Economy, Economy_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
TARGETS = [
    "organs/D-Genesis/organs/refactoring_engine.py",
    "organs/D-Genesis/organs/performance_scorer.py",
    "organs/D-Genesis/organs/archetype_writer.py",
    "organs/D-Genesis/organs/archetype_extractor.py",
    "organs/D-Genesis/organs/crystallization_gate.py",
    "organs/D-Genesis/organs/demo_cellularized_organ.py",
    "organs/D-Genesis/organs/gene_stitcher.py",
    "organs/D-Genesis/organs/phagocyte.py",
    "organs/D-Genesis/organs/primordial_toolkit.py",
    "organs/D-Economy/organs/main_controller.py",
    "organs/D-Economy/organs/quality_judge.py",
    "organs/D-Economy/organs/nectar_engine.py",
    "organs/D-Economy/organs/economic_governor.py",
    "organs/D-Economy/organs/energy_optimizer.py",
    "organs/D-Economy/organs/sync_usage_to_eu.py",
    "organs/D-Economy/organs/economy_synapse_adapter.py",
]

CANONICAL_RUNTIME_IMPORT_TARGETS = {
    "organs/D-Genesis/organs/phagocyte.py": [
        "from nucleus.Z_Microkernel.gateways import get_spore_gateway",
        "from organs.D_Genesis.organs.primordial_toolkit import Toolkit",
    ],
    "organs/D-Genesis/organs/primordial_toolkit.py": [
        'importlib.import_module("organs.D_Execution.organs.engine.cognitive_bus")',
    ],
}

TOPOLOGY_IMPORT_TARGETS = {
    "organs/D-Logos/organs/tool_factory.py": {
        "forbidden": [
            "from organs.D_Genesis.organs.evolution_forge import",
            "from organs.D_Execution.organs.tool_registry import",
        ],
        "required": [
            'importlib.import_module("organs.D_Genesis.organs.evolution_forge")',
            'importlib.import_module("organs.D_Execution.organs.tool_registry")',
        ],
    },
    "organs/D-Genesis/organs/evolution_forge.py": {
        "forbidden": [
            "from organs.D_Memory.organs.fact_graph import",
            "from organs.D_Logos.organs.tool_factory import",
        ],
        "required": [
            'importlib.import_module("organs.D_Memory.organs.fact_graph")',
            'importlib.import_module("organs.D_Logos.organs.tool_factory")',
        ],
    },
}

GENESIS_CANONICAL_BASE_MEMBRANE_TARGETS = [
    "organs/D-Genesis/organs/autonomous_evolver.py",
    "organs/D-Genesis/organs/primordial_toolkit.py",
    "organs/D-Genesis/organs/organ_incubator.py",
    "organs/D-Genesis/organs/memrl/memrl_engine.py",
    "organs/D-Genesis/organs/evolution_forge.py",
    "organs/D-Genesis/organs/reinforcement_learning_engine.py",
    "organs/D-Genesis/organs/life_compiler.py",
    "organs/D-Genesis/organs/evolution_scheduler.py",
    "organs/D-Genesis/organs/performance_scorer.py",
    "organs/D-Genesis/organs/learning_orchestrator.py",
    "organs/D-Genesis/organs/learning_evolution_bridge.py",
    "organs/D-Genesis/organs/archetype_extractor.py",
    "organs/D-Genesis/organs/phagocyte.py",
    "organs/D-Genesis/organs/assembler.py",
    "organs/D-Genesis/organs/gene_stitcher.py",
    "organs/D-Genesis/organs/exploration_engine.py",
    "organs/D-Genesis/organs/archetype_writer.py",
    "organs/D-Genesis/organs/knowledge_archetype_bridge.py",
    "organs/D-Genesis/organs/spore_distiller.py",
    "organs/D-Genesis/organs/demo_cellularized_organ.py",
    "organs/D-Genesis/organs/refactoring_engine.py",
    "organs/D-Genesis/organs/meta_learning_engine.py",
    "organs/D-Genesis/organs/crystallization_gate.py",
]

ECONOMY_CANONICAL_BASE_MEMBRANE_TARGETS = [
    "organs/D-Economy/organs/main_controller.py",
    "organs/D-Economy/organs/quality_judge.py",
    "organs/D-Economy/organs/nectar_engine.py",
    "organs/D-Economy/organs/economic_governor.py",
    "organs/D-Economy/organs/energy_optimizer.py",
    "organs/D-Economy/organs/sync_usage_to_eu.py",
    "organs/D-Economy/organs/economy_synapse_adapter.py",
    "organs/D-Economy/organs/energy_distributor.py",
    "organs/D-Economy/organs/energy_ledger.py",
    "organs/D-Economy/organs/economy_controller.py",
    "organs/D-Economy/organs/eu_monitor.py",
    "organs/D-Economy/organs/eu_visualizer.py",
    "organs/D-Economy/organs/federation_ledger.py",
    "organs/D-Economy/organs/federated_amm.py",
    "organs/D-Economy/organs/market/nectar_market.py",
    "organs/D-Economy/organs/metabolism.py",
    "organs/D-Economy/organs/market/utility_scorer.py",
    "organs/D-Economy/organs/utility_scorer.py",
    "organs/D-Economy/organs/reputation_ledger.py",
    "organs/D-Economy/organs/reward_bridge.py",
    "organs/D-Economy/organs/reward_engine.py",
    "organs/D-Economy/organs/amm_controller.py",
]

FAIL_FAST_BASE_MEMBRANE_TARGETS = {
    "organs/D-Genesis/organs/life_compiler.py": [
        "BaseMembrane = object",
        "BaseMembrane if BaseMembrane is not object else object",
        "if BaseMembrane is not object:",
    ],
    "organs/D-Genesis/organs/archetype_writer.py": [
        "BaseMembrane if BaseMembrane is not object else object",
        "if BaseMembrane is not object:",
    ],
}


def test_genesis_and_economy_runtime_modules_avoid_path_injection() -> None:
    for relative_path in TARGETS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "sys.path.insert" not in source, relative_path
        assert "sys.path.append" not in source, relative_path


def test_economy_organs_use_canonical_base_membrane_imports() -> None:
    for relative_path in ECONOMY_CANONICAL_BASE_MEMBRANE_TARGETS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert (
            "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in source
            or "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane" in source
        ), f"{relative_path} missing canonical BaseMembrane import"


def test_genesis_organs_use_canonical_base_membrane_imports() -> None:
    for relative_path in GENESIS_CANONICAL_BASE_MEMBRANE_TARGETS:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in source


def test_selected_genesis_writeback_organs_fail_fast_on_basemembrane_imports() -> None:
    for relative_path, forbidden_snippets in FAIL_FAST_BASE_MEMBRANE_TARGETS.items():
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        for forbidden in forbidden_snippets:
            assert forbidden not in source, relative_path


def test_selected_runtime_modules_use_canonical_imports() -> None:
    for relative_path, expected_snippets in CANONICAL_RUNTIME_IMPORT_TARGETS.items():
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        for expected in expected_snippets:
            assert expected in source, relative_path


def test_selected_modules_avoid_direct_cross_organ_imports() -> None:
    for relative_path, expectations in TOPOLOGY_IMPORT_TARGETS.items():
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        for forbidden in expectations["forbidden"]:
            assert forbidden not in source, relative_path
        for required in expectations["required"]:
            assert required in source, relative_path


def test_gene_stitcher_avoids_missing_legacy_backend_imports() -> None:
    source = (PROJECT_ROOT / "organs/D-Genesis/organs/gene_stitcher.py").read_text(encoding="utf-8")
    assert "from entropy_monitor import" not in source
    assert "from os_proxy.syscall_gateway import" not in source
