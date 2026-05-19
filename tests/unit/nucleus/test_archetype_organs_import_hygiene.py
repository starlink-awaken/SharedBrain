from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for selected Z-Spore archetype organs.
Tags:
  - tests
  - nucleus
  - z-spore
  - archetypes
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Archetype Organs Import Hygiene ≡ Test
# 内涵 ≝ {Test, Archetype, Organs, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchetypeOrgansImportHygiene)}
# 功能 ⊢ {Test_Archetype, Archetype_Organs, Organs_Init}
# =============================================================================



import importlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

TARGETS = {
    "nucleus/Z-Spore/archetypes/organs/agent_daemon_base.py": (
        "nucleus.Z_Spore.archetypes.organs.agent_daemon_base"
    ),
    "nucleus/Z-Spore/archetypes/organs/task_manager.py": (
        "nucleus.Z_Spore.archetypes.organs.task_manager"
    ),
    "nucleus/Z-Spore/archetypes/organs/membrane_gateway.py": (
        "nucleus.Z_Spore.archetypes.organs.membrane_gateway"
    ),
    "nucleus/Z-Spore/archetypes/organs/execution_scheduler.py": (
        "nucleus.Z_Spore.archetypes.organs.execution_scheduler"
    ),
    "nucleus/Z-Spore/archetypes/organs/energy_ledger.py": (
        "nucleus.Z_Spore.archetypes.organs.energy_ledger"
    ),
    "nucleus/Z-Spore/archetypes/organs/capability_registry.py": (
        "nucleus.Z_Spore.archetypes.organs.capability_registry"
    ),
    "nucleus/Z-Spore/archetypes/organs/cognitive_gateway.py": (
        "nucleus.Z_Spore.archetypes.organs.cognitive_gateway"
    ),
    "nucleus/Z-Spore/archetypes/organs/synapse_ollama.py": (
        "nucleus.Z_Spore.archetypes.organs.synapse_ollama"
    ),
    "nucleus/Z-Spore/archetypes/organs/holo_memory.py": (
        "nucleus.Z_Spore.archetypes.organs.holo_memory"
    ),
    "nucleus/Z-Spore/archetypes/organs/immunity_guard.py": (
        "nucleus.Z_Spore.archetypes.organs.immunity_guard"
    ),
    "nucleus/Z-Spore/archetypes/organs/ils_engine.py": (
        "nucleus.Z_Spore.archetypes.organs.ils_engine"
    ),
    "nucleus/Z-Spore/archetypes/organs/kiro_adapter.py": (
        "nucleus.Z_Spore.archetypes.organs.kiro_adapter"
    ),
}


def test_selected_archetype_organs_use_canonical_basemembrane_import() -> None:
    for rel_path in TARGETS:
        source = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8")
        assert "from base_membrane import BaseMembrane" not in source
        assert (
            'sys.path.append(os.path.join(os.getcwd(), "nucleus/Z-Microkernel/organs"))'
            not in source
        )

        if rel_path.endswith("kiro_adapter.py"):
            continue

        if rel_path.endswith("agent_daemon_base.py"):
            assert "from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase" in source
            continue

        if rel_path.endswith("task_manager.py"):
            assert "from nucleus.Z_Spore.engine.task_manager import TM, TaskManager" in source
            continue

        if rel_path.endswith("capability_registry.py"):
            assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in source
            continue

        if rel_path.endswith(
            (
                "energy_ledger.py",
                "holo_memory.py",
                "execution_scheduler.py",
                "cognitive_gateway.py",
                "immunity_guard.py",
                "synapse_ollama.py",
            )
        ):
            assert "from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane" in source
            continue

        if rel_path.endswith("membrane_gateway.py"):
            assert (
                "from nucleus.Z_Spore.engine.membrane_gateway import Gateway, MembraneGateway"
                in source
            )
            continue

        if rel_path.endswith("ils_engine.py"):
            assert "organs.D_Economy" not in source
            assert "importlib.import_module(" not in source
            assert "from energy_ledger import" not in source
            assert "from taste_scanner import" not in source
            assert "sys.path.append(" not in source
            continue

        assert "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane" in source

    synapse_ollama_source = (
        PROJECT_ROOT / "nucleus/Z-Spore/archetypes/organs/synapse_ollama.py"
    ).read_text(encoding="utf-8")
    assert "from cognitive_gateway import Gateway" not in synapse_ollama_source
    assert (
        "from nucleus.Z_Spore.archetypes.organs.cognitive_gateway import Gateway"
        in synapse_ollama_source
    )

    kiro_adapter_source = (
        PROJECT_ROOT / "nucleus/Z-Spore/archetypes/organs/kiro_adapter.py"
    ).read_text(encoding="utf-8")
    assert "spec_from_file_location" not in kiro_adapter_source
    assert "load_module(" not in kiro_adapter_source
    assert "from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase" in (
        kiro_adapter_source
    )

    immunity_guard_source = (
        PROJECT_ROOT / "nucleus/Z-Spore/archetypes/organs/immunity_guard.py"
    ).read_text(encoding="utf-8")
    assert "spec_from_file_location" not in immunity_guard_source
    assert "importlib.import_module(" in immunity_guard_source
    assert '"nucleus.Z_Spore.archetypes.organs.energy_ledger"' in immunity_guard_source


def test_selected_archetype_organs_import_cleanly() -> None:
    for module_name in TARGETS.values():
        importlib.import_module(module_name)
