from __future__ import annotations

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
