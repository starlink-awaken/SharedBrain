from __future__ import annotations

import ast
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _has_module_scope_setdefault(path: Path, env_key: str) -> bool:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    for node in tree.body:
        if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Call):
            continue
        call = node.value
        if not isinstance(call.func, ast.Attribute) or call.func.attr != "setdefault":
            continue
        if not call.args or not isinstance(call.args[0], ast.Constant):
            continue
        if call.args[0].value != env_key:
            continue
        base = call.func.value
        if (
            isinstance(base, ast.Attribute)
            and base.attr == "environ"
            and isinstance(base.value, ast.Name)
            and base.value.id == "os"
        ):
            return True
    return False


def test_gateway_interface_contracts_has_no_module_scope_cluster_key_mutation() -> None:
    path = PROJECT_ROOT / "tests/unit/organs/D-Gateway/test_interface_contracts.py"
    assert not _has_module_scope_setdefault(path, "BOS_CLUSTER_KEY")


def test_daemon_worker_wire_has_no_module_scope_bos_root_mutation() -> None:
    path = PROJECT_ROOT / "tests/unit/nucleus/Z-Microkernel/organs/test_daemon_worker_wire.py"
    assert not _has_module_scope_setdefault(path, "BOS_ROOT")
