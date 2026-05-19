from __future__ import annotations

# ---
# domain: tests
# layer: unit
# status: active
# ---
"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Layer: tests/unit
Summary: Wave 1 guardrail for M4-T1 broad exception reduction.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M4 Exception Governance Wave1 ≡ Test
# 内涵 ≝ {Test, M4, Exception, Governance, Wave1}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM4ExceptionGovernanceWave1)}
# 功能 ⊢ {Test_M4, M4_Exception, Exception_Init}
# =============================================================================



import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

WAVE1_TARGETS = (
    "organs/D-Execution/organs/llm_provider.py",
    "nucleus/Z-Microkernel/orchestrator/quick_exec.py",
    "bin/bos_cli/main.py",
    "bin/bos_cli/status.py",
    "tests/unit/organs/D-Economy/test_m22_economy_smoke.py",
    "tests/unit/nucleus/test_m22_security_smoke.py",
)

WAVE2_TARGETS = (
    "tests/unit/organs/D-Logos/test_meta_validate_coverage.py",
    "organs/D-Execution/organs/swarm_lifecycle_manager.py",
    "organs/D-Genesis/organs/learning_evolution_bridge.py",
    "organs/D-Memory/organs/session_storage.py",
)

WAVE3_TARGETS = (
    "tests/unit/organs/D-Execution/test_ils_engine_coverage.py",
    "tests/architecture/test_architecture_conformance.py",
    "tests/unit/test_module_imports_coverage.py",
)

WAVE4_TARGETS = (
    "tests/chaos/test_knowledge_harvest_resilience.py",
    "tests/chaos/__init__.py",
    "organs/D_Harvest/tests/integration_test.py",
    "organs/D_Harvest/scheduler/bridge.py",
    "docs/archive/legacy_20260428/demos/examples/demos/feedback_loop_demo.py",
)

WAVE5_TARGETS = (
    "tests/unit/nucleus/test_spore_health_coverage.py",
    "tests/unit/organs/D-Memory/test_nks_monitor_comprehensive.py",
    "tests/fuzz/__init__.py",
    "scripts/collect_baseline.py",
    "organs/D_Harvest/verification.py",
)

WAVE6_TARGETS = ("organs/D_Harvest/cli.py",)

WAVE7_TARGETS = (
    "organs/D-Genesis/organs/organ_incubator.py",
    "nucleus/Z-Microkernel/infrastructure/bos_daemon/health_controller.py",
    "docs/archive/legacy_20260428/demos/examples/demos/activation_demo.py",
)

# Round15 addition: /immunity/threat-scores endpoint graceful degradation boundary
WAVE7_ALLOWED_BOUNDARIES: set[tuple[str, int]] = {
    ("nucleus/Z-Microkernel/infrastructure/bos_daemon/health_controller.py", 688),
}

WAVE8_TARGETS = ("docs/archive/legacy_20260428/demos/examples/demos/committee_flow_demo.py",)

WAVE9_TARGETS = ("nucleus/Z-Microkernel/organs/domain/di_container.py",)

WAVE10_TARGETS = ("organs/D-Gateway/organs/integrations.py",)

WAVE11_TARGETS = (
    "organs/D-Governance/organs/harvest_scheduler.py",
    "organs/D_Governance/organs/harvest_scheduler.py",
)

WAVE12_TARGETS = ("organs/D-Genesis/organs/auto_healer.py",)

WAVE13_TARGETS = ("nucleus/Z-Microkernel/organs/unified_control_plane.py",)

WAVE14_TARGETS = ("organs/D_Harvest/integration/vector_sync.py",)

WAVE15_TARGETS = (
    "organs/D-KnowledgeIntegration/api/app.py",
    "organs/D_KnowledgeIntegration/api/app.py",
)

WAVE16_TARGETS = ("organs/D_Harvest/orchestrator/__init__.py",)

WAVE17_TARGETS = ("organs/D_Harvest/integration/auto_patch.py",)

WAVE18_TARGETS = ("organs/D-Monitoring/organs/prometheus_bridge.py",)

WAVE19_TARGETS = ("bin/bos_cli/plugin.py",)

WAVE20_TARGETS = ("bin/bos_cli/conductor_cmd.py",)

WAVE21_TARGETS = ("bin/bos_cli/plugins.py",)

WAVE22_TARGETS = ("bin/bos_cli/immunity.py",)

WAVE23_TARGETS = ("bin/bos_cli/init_cmd.py",)

WAVE24_TARGETS = ("bin/bos_cli/tutorial.py",)

WAVE25_TARGETS = ("bin/bos_cli/questions/__init__.py",)

WAVE26_TARGETS = ("bin/devtools/governance/scanners/stub_scanner.py",)

WAVE27_TARGETS = ("bin/devtools/architecture/cleanup_package/test_runner.py",)

WAVE28_TARGETS = ("bin/devtools/architecture/cleanup_package/orchestrator.py",)

WAVE29_TARGETS = ("bin/examples/nks_demo.py",)

WAVE30_TARGETS = ("bin/devtools/architecture/cleanup_package/config_loader.py",)

WAVE31_TARGETS = ("nucleus/Z-Microkernel/organs/meta_protocol/test_basic.py",)

WAVE32_TARGETS = ("tests/unit/nucleus/test_meta_protocol_coverage.py",)

WAVE33_TARGETS = ("tests/unit/nucleus/test_spore_capability_registry.py",)

WAVE34_TARGETS = ("tests/unit/nucleus/test_harness_infrastructure.py",)

WAVE35_TARGETS = ("tests/unit/nucleus/test_engine_providers.py",)

WAVE36_TARGETS = ("tests/unit/organs/D-Immunity/test_runtime_call_tracker.py",)

WAVE38_TARGETS = ("tests/unit/organs/D-Memory/nks/layer_m/test_agentfs.py",)

WAVE39_TARGETS = ("tests/unit/organs/D-Execution/conftest.py",)

WAVE40_TARGETS = ("tests/journey_r4_mega.py",)

WAVE41_TARGETS = ("tests/integration/test_vision_lifecycle.py",)

WAVE42_TARGETS = ("tests/integration/test_e2e_fullchain_scenarios.py",)

WAVE43_TARGETS = ("organs/D_Harvest/utils/concurrent.py",)

WAVE44_TARGETS = ("organs/D_Harvest/tests/working_test.py",)

WAVE45_TARGETS = ("tests/stress/test_cognitive_cell_concurrent.py",)

WAVE46_TARGETS = ("bin/devtools/governance/compliance_dashboard.py",)

WAVE1_ALLOWED_BOUNDARIES: set[tuple[str, int]] = set()
WAVE1_ALLOWED_DYNAMIC_BOUNDARY_FILES = {
    "bin/bos_cli/main.py",  # Main entry point top-level exception handler
}


def _is_broad_exception(handler: ast.ExceptHandler) -> bool:
    caught = handler.type
    if caught is None:
        return True
    if isinstance(caught, ast.Name):
        return caught.id in {"Exception", "BaseException"}
    if isinstance(caught, ast.Tuple):
        return any(
            isinstance(element, ast.Name) and element.id in {"Exception", "BaseException"}
            for element in caught.elts
        )
    return False


def _is_dunder_main_guard(node: ast.If) -> bool:
    test = node.test
    return (
        isinstance(test, ast.Compare)
        and isinstance(test.left, ast.Name)
        and test.left.id == "__name__"
        and len(test.ops) == 1
        and isinstance(test.ops[0], ast.Eq)
        and len(test.comparators) == 1
        and isinstance(test.comparators[0], ast.Constant)
        and test.comparators[0].value == "__main__"
    )


def _is_allowed_dynamic_boundary(
    relative_path: str,
    tree: ast.AST,
    handler: ast.ExceptHandler,
) -> bool:
    if relative_path not in WAVE1_ALLOWED_DYNAMIC_BOUNDARY_FILES or not isinstance(tree, ast.Module):
        return False

    for node in tree.body:
        if not isinstance(node, ast.If) or not _is_dunder_main_guard(node):
            continue
        for stmt in node.body:
            if isinstance(stmt, ast.Try) and handler in stmt.handlers and _is_broad_exception(handler):
                return True
        return False

    return False


def test_wave1_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE1_TARGETS, WAVE1_ALLOWED_BOUNDARIES)


def test_wave2_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE2_TARGETS)


def test_wave3_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE3_TARGETS)


def test_wave4_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE4_TARGETS)


def test_wave5_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE5_TARGETS)


def test_wave6_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE6_TARGETS)


def test_wave7_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE7_TARGETS, WAVE7_ALLOWED_BOUNDARIES)


def test_wave8_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE8_TARGETS)


def test_wave9_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE9_TARGETS)


def test_wave10_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE10_TARGETS)


def test_wave11_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE11_TARGETS)


def test_wave12_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE12_TARGETS)


def test_wave13_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE13_TARGETS)


def test_wave14_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE14_TARGETS)


def test_wave15_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE15_TARGETS)


def test_wave16_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE16_TARGETS)


def test_wave17_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE17_TARGETS)


def test_wave18_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE18_TARGETS)


def test_wave19_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE19_TARGETS)


def test_wave20_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE20_TARGETS)


def test_wave21_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE21_TARGETS)


def test_wave22_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE22_TARGETS)


def test_wave23_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE23_TARGETS)


def test_wave24_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE24_TARGETS)


def test_wave25_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE25_TARGETS)


def test_wave26_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE26_TARGETS)


def test_wave27_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE27_TARGETS)


def test_wave28_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE28_TARGETS)


def test_wave29_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE29_TARGETS)


def test_wave30_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE30_TARGETS)


def test_wave31_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE31_TARGETS)


def test_wave32_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE32_TARGETS)


def test_wave33_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE33_TARGETS)


def test_wave34_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE34_TARGETS)


def test_wave35_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE35_TARGETS)


def test_wave36_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE36_TARGETS)


def test_wave38_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE38_TARGETS)


def test_wave39_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE39_TARGETS)


def test_wave40_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE40_TARGETS)


def test_wave41_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE41_TARGETS)


def test_wave42_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE42_TARGETS)


def test_wave43_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE43_TARGETS)


def test_wave44_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE44_TARGETS)


def test_wave45_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE45_TARGETS)


def test_wave46_targets_avoid_broad_exception_handlers() -> None:
    _assert_targets_avoid_broad_handlers(WAVE46_TARGETS)


def _assert_targets_avoid_broad_handlers(
    targets: tuple[str, ...],
    allowed_boundaries: set[tuple[str, int]] | None = None,
) -> None:
    violations: list[str] = []
    allowed = allowed_boundaries or set()

    for relative_path in targets:
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        tree = ast.parse(source, filename=relative_path)

        for node in ast.walk(tree):
            if not isinstance(node, ast.Try):
                continue
            for handler in node.handlers:
                if (
                    _is_broad_exception(handler)
                    and (
                        relative_path,
                        handler.lineno,
                    )
                    not in allowed
                    and not _is_allowed_dynamic_boundary(relative_path, tree, handler)
                ):
                    violations.append(f"{relative_path}:{handler.lineno}")

    assert not violations, "Broad exception handlers remain:\n" + "\n".join(violations)
