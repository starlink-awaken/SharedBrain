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
# Test Test Env Purity Contract ≡ Test
# 内涵 ≝ {Test, Test, Env, Purity, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTestEnvPurityContract)}
# 功能 ⊢ {Test_Test, Test_Env, Env_Init}
# =============================================================================


import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _has_module_scope_setdefault(path: Path, env_key: str) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))

    def _is_os_environ_target(node: ast.AST) -> bool:
        if isinstance(node, ast.Attribute):
            return (
                node.attr == "environ"
                and isinstance(node.value, ast.Name)
                and node.value.id == "os"
            )
        if isinstance(node, ast.Subscript):
            return _is_os_environ_target(node.value)
        return False

    for node in tree.body:
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Call):
            call = node.value
            if (
                isinstance(call.func, ast.Attribute)
                and _is_os_environ_target(call.func.value)
                and call.func.attr in {"setdefault", "update", "pop", "popitem", "clear"}
            ):
                return True
            if (
                isinstance(call.func, ast.Attribute)
                and isinstance(call.func.value, ast.Name)
                and call.func.value.id == "os"
                and call.func.attr in {"putenv", "unsetenv"}
                and call.args
                and isinstance(call.args[0], ast.Constant)
                and call.args[0].value == env_key
            ):
                return True
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Subscript) and _is_os_environ_target(target.value)
            for target in node.targets
        ):
            return True
        if isinstance(node, ast.AugAssign) and _is_os_environ_target(node.target):
            return True
        if isinstance(node, ast.Delete) and any(_is_os_environ_target(target) for target in node.targets):
            return True
    return False


def _has_module_scope_call(path: Path, call_name: str) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        func = node.value.func
        if isinstance(func, ast.Name) and func.id == call_name:
            return True
    return False


def test_gateway_interface_contracts_has_no_module_scope_cluster_key_mutation() -> None:
    path = PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_interface_contracts.py"
    assert not _has_module_scope_setdefault(path, "BOS_CLUSTER_KEY")


def test_daemon_worker_wire_has_no_module_scope_bos_root_mutation() -> None:
    path = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_daemon_worker_wire.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")


def test_e2e_fullchain_scenarios_has_no_module_scope_env_mutation() -> None:
    path = PROJECT_ROOT / "tests/integration/test_e2e_fullchain_scenarios.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")


def test_control_plane_e2e_has_no_module_scope_env_mutation() -> None:
    path = PROJECT_ROOT / "tests/integration/test_control_plane_e2e.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")


def test_daemon_api_compat_has_no_module_scope_env_mutation() -> None:
    path = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_daemon_api_compat.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")


def test_dgenesis_evolution_has_no_module_scope_env_mutation() -> None:
    path = PROJECT_ROOT / "tests/integration/test_p12_dgenesis_evolution.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")


def test_global_conftest_has_no_module_scope_env_mutation() -> None:
    path = PROJECT_ROOT / "tests/conftest.py"
    assert not _has_module_scope_setdefault(path, "BOS_TEST_MODE")


def test_global_conftest_has_no_module_scope_legacy_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "tests/conftest.py"
    assert not _has_module_scope_call(path, "ensure_legacy_test_paths_on_sys_path")


def test_unit_conftest_has_no_module_scope_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "tests/unit/conftest.py"
    assert not _has_module_scope_call(path, "ensure_project_root_on_sys_path")


def test_integration_conftest_has_no_module_scope_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "tests/integration/conftest.py"
    assert not _has_module_scope_call(path, "ensure_project_root_on_sys_path")


def test_nucleus_conftest_has_no_module_scope_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "tests/unit/nucleus/conftest.py"
    assert not _has_module_scope_call(path, "ensure_nucleus_paths_on_sys_path")


def test_z_microkernel_conftest_has_no_module_scope_bootstrap_invocation() -> None:
    path = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/conftest.py"
    assert not _has_module_scope_call(path, "ensure_nucleus_paths_on_sys_path")


def test_demo_experiment_tests_have_no_module_scope_prime_token_mutation() -> None:
    paths = (
        PROJECT_ROOT / "demos/experiments/test_ego_engine.py",
        PROJECT_ROOT / "demos/experiments/tests/test_federated_inference.py",
        PROJECT_ROOT / "demos/experiments/tests/test_privilege_bypass.py",
        PROJECT_ROOT / "demos/experiments/tests/test_reputation_selection.py",
        PROJECT_ROOT / "demos/experiments/tests/test_resource_motivation.py",
    )
    for path in paths:
        assert not _has_module_scope_setdefault(path, "BOS_PRIME_TOKEN"), str(path)
