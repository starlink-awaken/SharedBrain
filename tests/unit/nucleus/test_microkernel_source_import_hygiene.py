from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for selected Z-Microkernel runtime modules.
Tags:
  - tests
  - nucleus
  - microkernel
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Microkernel Source Import Hygiene ≡ Test
# 内涵 ≝ {Test, Microkernel, Source, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMicrokernelSourceImportHygiene)}
# 功能 ⊢ {Test_Microkernel, Microkernel_Source, Source_Init}
# =============================================================================



import importlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]

TARGETS = {
    "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py": (
        "nucleus.Z_Microkernel.mesh.bus.domain_bus_client"
    ),
    "nucleus/Z-Microkernel/utilities/output_reshaper.py": (
        "nucleus.Z_Microkernel.utilities.output_reshaper"
    ),
    "nucleus/Z-Microkernel/infrastructure/config/config_loader.py": (
        "nucleus.Z_Microkernel.infrastructure.config.config_loader"
    ),
    "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py": (
        "nucleus.Z_Microkernel.orchestrator.lifecycle.health_monitor"
    ),
    "nucleus/Z-Microkernel/orchestrator/lifecycle/metabolic_watchdog.py": (
        "nucleus.Z_Microkernel.orchestrator.lifecycle.metabolic_watchdog"
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py": (
        "nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor"
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py": (
        "nucleus.Z_Microkernel.infrastructure.monitoring.system_logger"
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py": (
        "nucleus.Z_Microkernel.infrastructure.monitoring.metrics_collector"
    ),
    "nucleus/Z-Microkernel/organs/microkernel/llm_provider.py": (
        "nucleus.Z_Microkernel.organs.microkernel.llm_provider"
    ),
}

IMPORTABLE_TARGETS = (
    "nucleus.Z_Microkernel.mesh.bus.domain_bus_client",
    "nucleus.Z_Microkernel.utilities.output_reshaper",
    "nucleus.Z_Microkernel.infrastructure.config.config_loader",
    "nucleus.Z_Microkernel.orchestrator.lifecycle.health_monitor",
    "nucleus.Z_Microkernel.orchestrator.lifecycle.metabolic_watchdog",
    "nucleus.Z_Microkernel.infrastructure.monitoring.metabolic_monitor",
    "nucleus.Z_Microkernel.infrastructure.monitoring.system_logger",
    "nucleus.Z_Microkernel.organs.microkernel.llm_provider",
)

CANONICAL_INTERFACE_IMPORTS = {
    "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/utilities/output_reshaper.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/infrastructure/config/config_loader.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/orchestrator/lifecycle/metabolic_watchdog.py": (
        "from nucleus.Z_Spore.interfaces.swarm import ("
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
    "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py": (
        "from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan"
    ),
}


def test_selected_microkernel_sources_do_not_mutate_sys_path() -> None:
    for rel_path in TARGETS:
        source = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8")
        assert "sys.path.insert" not in source
        assert "sys.path.append" not in source


def test_selected_microkernel_sources_use_canonical_interface_imports() -> None:
    for rel_path, expected_import in CANONICAL_INTERFACE_IMPORTS.items():
        source = (PROJECT_ROOT / rel_path).read_text(encoding="utf-8")
        assert expected_import in source


def test_selected_microkernel_sources_import_cleanly() -> None:
    for module_name in IMPORTABLE_TARGETS:
        importlib.import_module(module_name)
