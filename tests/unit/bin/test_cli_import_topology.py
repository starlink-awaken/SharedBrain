"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
Summary: Guard the Wave 3 CLI import-topology convergence slice.
---
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_CLI_ROOT = _PROJECT_ROOT / "bin" / "bos_cli"
_TARGET_MODULES = (
    "avatar.py",
    "committee.py",
    "conductor_cmd.py",
    "harness.py",
    "roles.py",
    "status.py",
    "tenant.py",
    "workflow_cmd.py",
)


def test_cli_bootstrap_module_exposes_shared_project_root_helper() -> None:
    bootstrap = import_module("bin.bos_cli.bootstrap")

    assert getattr(bootstrap, "PROJECT_ROOT", None) == _PROJECT_ROOT
    assert callable(getattr(bootstrap, "ensure_project_root_on_sys_path", None))


def test_cli_modules_use_shared_bootstrap_instead_of_inline_sys_path_mutation() -> None:
    for module_name in _TARGET_MODULES:
        source = (_CLI_ROOT / module_name).read_text(encoding="utf-8")
        assert "_project_root = Path(__file__).resolve().parents[2]" not in source
        assert "sys.path.insert(0, str(_project_root))" not in source
        assert "from .bootstrap import" in source
        assert "ensure_project_root_on_sys_path()" in source
