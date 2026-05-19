from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Legacy Test Import Hygiene ≡ Test
# 内涵 ≝ {Test, Legacy, Test, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLegacyTestImportHygiene)}
# 功能 ⊢ {Test_Legacy, Legacy_Test, Test_Init}
# =============================================================================



import ast
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
LEGACY_TEST_IMPORT_TARGETS = {
    PROJECT_ROOT / "tests/organs/test_organ_incubator_spawn.py": (
        "tests.organs.test_organ_incubator_spawn"
    ),
    PROJECT_ROOT / "tests/benchmark/cognitive_functions_benchmark.py": (
        "tests.benchmark.cognitive_functions_benchmark"
    ),
    PROJECT_ROOT / "tests/security/test_quantum_crypto_pycryptodome.py": (
        "tests.security.test_quantum_crypto_pycryptodome"
    ),
    PROJECT_ROOT / "tests/unit/monitoring/test_alert_rules.py": (
        "tests.unit.monitoring.test_alert_rules"
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_security_policies.py": (
        "tests.unit.organs.D_Immunity.test_security_policies"
    ),
    PROJECT_ROOT / "tests/integration/test_e2e_fullchain_scenarios.py": (
        "tests.integration.test_e2e_fullchain_scenarios"
    ),
}

LEGACY_BOOTSTRAP_IMPORT_GUARDS: dict[Path, tuple[str, ...]] = {
    PROJECT_ROOT / "tests/security/test_quantum_crypto_pycryptodome.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_delivery_demo_slice.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/scripts/test_collect_baseline.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/scripts/test_generate_evaluation_hub.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/scripts/test_generate_phase6_release_plan.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/scripts/test_generate_protocol_compatibility.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/scripts/test_run_round11_longcycle_validation.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_holographic_routing.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_cognitive_cell_concurrent_exception_governance.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_m11c_harvest_scheduler_boundaries.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D_Harvest/test_working_test_exception_governance.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT
    / "tests/unit/organs/D-Memory/nks/layer_m/test_agentfs_runner_exception_governance.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/test_conftest_bootstrap_containment.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_conftest_exception_governance.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/nucleus/test_harness_metrics_fallback_typehints.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_economy_import_fail_fast.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Economy/test_eu_monitor.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Memory/test_memory_import_fail_fast.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Memory/test_memory_crystallization_gate.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_planner_state_path_alignment.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_behavioral_fingerprint.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Immunity/test_resource_guard.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/test_devtools_catalog.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/bin/test_bos_cli.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/sdk/test_bos_plugin_sdk_cli.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Execution/test_universal_worker.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Genesis/test_archetype_writer_runtime_import.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Genesis/test_life_compiler_writeback.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
    PROJECT_ROOT / "tests/unit/organs/D-Genesis/test_m10_retrotranscription.py": (
        "spec_from_file_location(",
        "module_from_spec(",
    ),
}


def _iter_sys_path_mutations(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    methods = {"insert", "append", "extend", "pop"}
    hits: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        if (
            isinstance(func, ast.Attribute)
            and isinstance(func.value, ast.Attribute)
            and isinstance(func.value.value, ast.Name)
            and func.value.value.id == "sys"
            and func.value.attr == "path"
            and func.attr in methods
        ):
            hits.append((node.lineno, func.attr))
    return hits


def test_legacy_tests_avoid_root_path_injection() -> None:
    for path in LEGACY_TEST_IMPORT_TARGETS:
        source = path.read_text(encoding="utf-8")
        lines = source.splitlines()
        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines), path.as_posix()
        assert not any(line.lstrip().startswith("sys.path.append(") for line in lines), path.as_posix()


def test_legacy_tests_avoid_ad_hoc_bootstrap_importlib_blocks() -> None:
    for path, forbidden_snippets in LEGACY_BOOTSTRAP_IMPORT_GUARDS.items():
        source = path.read_text(encoding="utf-8")
        for forbidden in forbidden_snippets:
            assert forbidden not in source, f"{path.as_posix()} still contains: {forbidden}"


def test_legacy_tests_import_cleanly_via_package_paths() -> None:
    for module_name in LEGACY_TEST_IMPORT_TARGETS.values():
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_legacy_sys_path_mutations_are_scoped_to_bootstrap_helpers() -> None:
    allowed_files = {path.resolve() for path in (PROJECT_ROOT / "tests").glob("**/bootstrap.py")}
    offenders: list[str] = []

    for path in (PROJECT_ROOT / "tests").rglob("*.py"):
        resolved = path.resolve()
        if resolved in allowed_files:
            continue
        for lineno, method in _iter_sys_path_mutations(path):
            offenders.append(f"{path.as_posix()}:{lineno} -> sys.path.{method}")

    assert not offenders, "sys.path mutations must stay inside shared bootstrap helpers:\n" + "\n".join(
        offenders
    )
