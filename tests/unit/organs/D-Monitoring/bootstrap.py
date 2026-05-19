from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for nested D-Monitoring unit tests.
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap ≡ Module
# 内涵 ≝ {Bootstrap}
# 外延 ≝ {e | e ∈ D-Monitoring ∧ implements(e, Bootstrap)}
# 功能 ⊢ {Init_Bootstrap, Execute_Bootstrap, Validate_Bootstrap}
# =============================================================================



import runpy
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


try:
    from tests.unit.bootstrap import (
        ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path,
    )
except ModuleNotFoundError as exc:
    if exc.name not in {"tests", "tests.unit", "tests.unit.bootstrap"}:
        raise

    bootstrap_path = PROJECT_ROOT / "tests" / "unit" / "bootstrap.py"
    namespace = runpy.run_path(str(bootstrap_path))
    load_module_from_path = namespace.get("load_module_from_path")
    if not callable(load_module_from_path):
        raise ImportError(f"Shared bootstrap module missing load_module_from_path: {bootstrap_path}") from exc
    module = load_module_from_path("tests_unit_bootstrap", bootstrap_path)
    helper = getattr(module, "ensure_project_root_on_sys_path", None)
    if not callable(helper):
        raise ImportError(
            f"Shared bootstrap module missing ensure_project_root_on_sys_path: {bootstrap_path}"
        ) from exc
    _ensure_project_root_on_sys_path = helper


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Delegate nested monitoring bootstrap path setup to the shared unit helper."""
    return _ensure_project_root_on_sys_path(project_root or PROJECT_ROOT)
