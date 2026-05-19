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
# Test Architecture Guardrail Waivers ≡ Test
# 内涵 ≝ {Test, Architecture, Guardrail, Waivers}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureGuardrailWaivers)}
# 功能 ⊢ {Test_Architecture, Architecture_Guardrail, Guardrail_Init}
# =============================================================================

# ---
# domain: shared-brain-bos
# layer: tests
# status: active
# ---

import ast
import runpy
from importlib import import_module
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WAIVER_REGISTRY = ROOT / "tests/unit/architecture_waivers.py"

REVIEWED_KERNEL_FILES = (
    "nucleus/Z-Microkernel/infrastructure/oracle/inference_oracle.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/main.py",
    "nucleus/Z-Microkernel/engine/self_healer.py",
    "nucleus/Z-Microkernel/orchestrator/quick_exec.py",
    "nucleus/Z-Microkernel/orchestrator/legacy_bridge.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py",
)

REVIEWED_CROSS_ORGAN_FILES = (
    "organs/D-Genesis/organs/evolution_feedback_bridge.py",
)

REVIEWED_INTERFACE_PENETRATION_FILES = (
    "nucleus/Z-Spore/init/base_membrane.py",
    "nucleus/Z-Microkernel/utilities/output_reshaper.py",
    "nucleus/Z-Microkernel/syscall/security_manager.py",
    "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py",
    "nucleus/Z-Microkernel/gateways/uri_router.py",
    "nucleus/Z-Microkernel/syscall/sovereign_shield.py",
    "nucleus/Z-Microkernel/infrastructure/config/config_loader.py",
    "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py",
    "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py",
    "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py",
    "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py",
    "nucleus/Z-Microkernel/organs/meta_protocol/worker.py",
    "organs/D-Immunity/organs/immunity_guard.py",
    "organs/D-Memory/organs/output_reshaper.py",
)

NORMALIZED_INTERFACE_FACADE_IMPORTS = frozenset(
    {
        ("nucleus/Z-Spore/init/base_membrane.py", "nucleus.Z_Spore.init.organ_protocol"),
        ("nucleus/Z-Spore/init/base_membrane.py", "nucleus.Z_Spore.init.trace_context"),
        (
            "nucleus/Z-Microkernel/utilities/output_reshaper.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/syscall/security_manager.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/orchestrator/lifecycle/health_monitor.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/gateways/uri_router.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/syscall/sovereign_shield.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/infrastructure/config/config_loader.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/infrastructure/monitoring/metabolic_monitor.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/infrastructure/monitoring/system_logger.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/mesh/bus/domain_bus_client.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/infrastructure/monitoring/metrics_collector.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
        (
            "nucleus/Z-Microkernel/organs/meta_protocol/worker.py",
            "nucleus.Z_Microkernel.organs.meta_protocol.contracts",
        ),
        (
            "organs/D-Immunity/organs/immunity_guard.py",
            "nucleus.Z_Microkernel.organs.security_protocol",
        ),
        (
            "organs/D-Memory/organs/output_reshaper.py",
            "nucleus.Z_Microkernel.organs.organ_protocol",
        ),
    }
)


def _load_waivers() -> tuple[set[tuple[str, str]], set[tuple[str, str]], set[tuple[str, str]]]:
    if not WAIVER_REGISTRY.exists():
        return set(), set(), set()
    namespace = runpy.run_path(str(WAIVER_REGISTRY))
    return (
        set(namespace.get("KERNEL_TO_ORGAN_IMPORT_WAIVERS", set())),
        set(namespace.get("CROSS_ORGAN_DEEP_IMPORT_WAIVERS", set())),
        set(namespace.get("INTERFACE_LAYER_PENETRATION_WAIVERS", set())),
    )


def _iter_import_targets(relative_path: str) -> set[tuple[str, str]]:
    tree = ast.parse((ROOT / relative_path).read_text(encoding="utf-8"))
    findings: set[tuple[str, str]] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("organs.D_"):
            findings.add((relative_path, node.module))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("organs.D_"):
                    findings.add((relative_path, alias.name))

    return findings


def _kernel_to_organ_findings() -> set[tuple[str, str]]:
    findings: set[tuple[str, str]] = set()
    for relative_path in REVIEWED_KERNEL_FILES:
        findings.update(_iter_import_targets(relative_path))
    return findings


def _cross_organ_deep_import_findings() -> set[tuple[str, str]]:
    findings: set[tuple[str, str]] = set()

    for relative_path in REVIEWED_CROSS_ORGAN_FILES:
        source_domain = Path(relative_path).parts[1].replace("-", "_")
        for finding in _iter_import_targets(relative_path):
            _path, target = finding
            parts = target.split(".")
            if len(parts) < 4:
                continue
            if parts[0] != "organs":
                continue
            target_domain = parts[1]
            if target_domain != source_domain:
                findings.add(finding)

    return findings


def test_intent_auditor_cross_organ_waiver_retired() -> None:
    _, cross_organ_waivers, _ = _load_waivers()

    assert (
        "organs/D-Immunity/organs/intent_auditor.py",
        "organs.D_Execution.organs.llm.provider",
    ) not in cross_organ_waivers
    assert (
        "organs/D-Immunity/organs/intent_auditor.py",
        "organs.D_Execution.organs.llm.provider_factory",
    ) not in cross_organ_waivers


def _direct_nucleus_interfaces_findings() -> set[tuple[str, str]]:
    findings: set[tuple[str, str]] = set()

    for relative_path in REVIEWED_INTERFACE_PENETRATION_FILES:
        tree = ast.parse((ROOT / relative_path).read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith(
                "nucleus.interfaces"
            ):
                findings.add((relative_path, node.module))
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name.startswith("nucleus.interfaces"):
                        findings.add((relative_path, alias.name))

    return findings


def _iter_all_import_modules(relative_path: str) -> set[tuple[str, str]]:
    tree = ast.parse((ROOT / relative_path).read_text(encoding="utf-8"))
    findings: set[tuple[str, str]] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            findings.add((relative_path, node.module))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                findings.add((relative_path, alias.name))

    return findings


def test_reviewed_kernel_to_organ_imports_are_waived_or_removed() -> None:
    current_findings = _kernel_to_organ_findings()
    kernel_waivers, _cross_domain_waivers, _interface_waivers = _load_waivers()

    assert current_findings == kernel_waivers, (
        "Reviewed nucleus -> organ imports changed.\n"
        f"Current: {sorted(current_findings)}\n"
        f"Waivers: {sorted(kernel_waivers)}\n"
        "Update the waiver registry only for pre-existing debt, or remove stale entries when debt is fixed."
    )


def test_reviewed_cross_organ_deep_imports_are_waived_or_removed() -> None:
    current_findings = _cross_organ_deep_import_findings()
    _kernel_waivers, cross_domain_waivers, _interface_waivers = _load_waivers()

    assert current_findings == cross_domain_waivers, (
        "Reviewed cross-organ deep imports changed.\n"
        f"Current: {sorted(current_findings)}\n"
        f"Waivers: {sorted(cross_domain_waivers)}\n"
        "Update the waiver registry only for pre-existing debt, or remove stale entries when debt is fixed."
    )


def test_d_memory_organs_exports_reviewed_fact_graph_public_seam() -> None:
    memory_organs = import_module("organs.D_Memory.organs")
    fact_graph = import_module("organs.D_Memory.organs.fact_graph")
    fact_graph_health = import_module("organs.D_Memory.organs.fact_graph_health")

    assert memory_organs.FactGraph is fact_graph.FactGraph
    assert memory_organs.get_fact_graph is fact_graph.get_fact_graph
    assert (
        memory_organs.get_fact_graph_health_checker
        is fact_graph_health.get_fact_graph_health_checker
    )


def test_d_execution_organs_exports_reviewed_llm_factory_public_seam() -> None:
    execution_organs = import_module("organs.D_Execution.organs")
    legacy_llm_provider = import_module("organs.D_Execution.organs.llm_provider")

    assert execution_organs.LLMProviderFactory is legacy_llm_provider.LLMProviderFactory


def test_reviewed_interface_penetrations_are_waived_or_removed() -> None:
    current_findings = _direct_nucleus_interfaces_findings()
    _kernel_waivers, _cross_domain_waivers, interface_waivers = _load_waivers()

    assert current_findings == interface_waivers, (
        "Reviewed nucleus.interfaces penetrations changed.\n"
        f"Current: {sorted(current_findings)}\n"
        f"Waivers: {sorted(interface_waivers)}\n"
        "Update the waiver registry only for pre-existing reviewed debt, or remove stale entries when debt is fixed."
    )


def test_reviewed_interface_slice_uses_normalized_facades() -> None:
    current_imports: set[tuple[str, str]] = set()

    for relative_path in REVIEWED_INTERFACE_PENETRATION_FILES:
        current_imports.update(_iter_all_import_modules(relative_path))

    missing_imports = NORMALIZED_INTERFACE_FACADE_IMPORTS - current_imports

    assert not missing_imports, (
        "Reviewed interface slice is not consistently routed through sanctioned facade imports.\n"
        f"Missing facade imports: {sorted(missing_imports)}\n"
        "Normalize the reviewed slice to the sanctioned facade paths before removing waivers."
    )
