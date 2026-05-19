from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for standalone unit-test scripts.
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap ≡ Module
# 内涵 ≝ {Bootstrap}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, Bootstrap)}
# 功能 ⊢ {Init_Bootstrap, Execute_Bootstrap, Validate_Bootstrap}
# =============================================================================



import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_LEGACY_TEST_DOMAINS: tuple[str, ...] = ()


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Insert the selected project root once so unit-test scripts can use package imports."""
    resolved_root = Path(project_root or PROJECT_ROOT).resolve()
    project_root_str = str(resolved_root)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)
    os.environ.setdefault("BOS_ROOT", project_root_str)
    return resolved_root


def _move_path_to_front(path: Path) -> Path:
    resolved_path = path.resolve()
    path_str = str(resolved_path)
    if path_str in sys.path:
        sys.path.remove(path_str)
    sys.path.insert(0, path_str)
    return resolved_path


def ensure_nucleus_paths_on_sys_path(
    project_root: Path | str | None = None,
) -> tuple[Path, Path, Path]:
    """Front-load canonical nucleus paths so tests don't shadow the real nucleus package."""
    resolved_root = ensure_project_root_on_sys_path(project_root)
    paths = (
        resolved_root,
        resolved_root / "nucleus" / "Z-Microkernel",
        resolved_root / "nucleus" / "Z-Microkernel" / "infrastructure",
    )
    for path in paths:
        path_str = str(path)
        if path_str in sys.path:
            sys.path.remove(path_str)
        sys.path.insert(0, path_str)
    return paths


def ensure_legacy_test_paths_on_sys_path(
    project_root: Path | str | None = None,
    *,
    domains: tuple[str, ...] = DEFAULT_LEGACY_TEST_DOMAINS,
) -> tuple[Path, ...]:
    """Preserve the legacy tests/ sys.path contract via a single helper."""
    resolved_root = ensure_project_root_on_sys_path(project_root)
    static_paths = [
        resolved_root,
    ]
    domain_paths = [resolved_root / "organs" / domain / "organs" for domain in domains]

    ordered_inputs = [*static_paths, *domain_paths]
    for path in reversed(ordered_inputs):
        _move_path_to_front(path)
    return tuple(path.resolve() for path in ordered_inputs)


def load_module_from_path(module_name: str, module_path: Path | str) -> ModuleType:
    """Load a Python module from a file path using shared bootstrap import hygiene."""
    resolved_path = Path(module_path).resolve()
    spec = importlib.util.spec_from_file_location(module_name, resolved_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module {module_name} from {resolved_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module
