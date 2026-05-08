"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for standalone integration scripts.
Authority: tests/AGENTS.md
---
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Callable

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _resolve_shared_bootstrap_helper() -> Callable[[Path | str | None], Path]:
    try:
        from tests.unit.bootstrap import (
            ensure_project_root_on_sys_path as ensure_project_root_on_sys_path_helper,
        )
    except ModuleNotFoundError as exc:
        if exc.name not in {"tests", "tests.unit", "tests.unit.bootstrap"}:
            raise

        bootstrap_path = PROJECT_ROOT / "tests" / "unit" / "bootstrap.py"
        spec = importlib.util.spec_from_file_location("tests_unit_bootstrap", bootstrap_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load shared bootstrap module: {bootstrap_path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        helper = getattr(module, "ensure_project_root_on_sys_path", None)
        if not callable(helper):
            raise ImportError(
                f"Shared bootstrap module missing ensure_project_root_on_sys_path: {bootstrap_path}"
            )
        return helper

    return ensure_project_root_on_sys_path_helper


_ensure_project_root_on_sys_path = _resolve_shared_bootstrap_helper()


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Delegate integration bootstrap path setup to the shared unit bootstrap helper."""
    return _ensure_project_root_on_sys_path(project_root or PROJECT_ROOT)
