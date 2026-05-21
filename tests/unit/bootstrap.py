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


def ensure_organs_paths_on_sys_path(
    project_root: Path | str | None = None,
) -> tuple[Path, Path]:
    """Front-load canonical organs paths and clear shadowed test-package imports."""
    resolved_root = ensure_project_root_on_sys_path(project_root)
    paths = (
        resolved_root,
        resolved_root / "organs",
    )
    for path in paths:
        _move_path_to_front(path)

    test_organs_root = (resolved_root / "tests" / "unit" / "organs").resolve()
    for module_name, module in list(sys.modules.items()):
        if module_name != "organs" and not module_name.startswith("organs."):
            continue
        module_file = getattr(module, "__file__", None)
        if not module_file:
            continue
        try:
            module_path = Path(module_file).resolve()
        except OSError:
            continue
        if module_path.is_relative_to(test_organs_root):
            sys.modules.pop(module_name, None)

    organs_package = resolved_root / "organs" / "__init__.py"
    current_organs = sys.modules.get("organs")
    current_organs_file = getattr(current_organs, "__file__", None)
    if current_organs is None or (
        current_organs_file
        and Path(current_organs_file).resolve().is_relative_to(test_organs_root)
    ):
        spec = importlib.util.spec_from_file_location(
            "organs",
            organs_package,
            submodule_search_locations=[str((resolved_root / "organs").resolve())],
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load runtime organs package from {organs_package}")
        module = importlib.util.module_from_spec(spec)
        sys.modules["organs"] = module
        spec.loader.exec_module(module)

    runtime_organs_root = (resolved_root / "organs").resolve()
    for package_dir in runtime_organs_root.iterdir():
        if not package_dir.is_dir() or not package_dir.name.startswith("D_"):
            continue
        module_name = f"organs.{package_dir.name}"
        current_module = sys.modules.get(module_name)
        current_file = getattr(current_module, "__file__", None)
        if current_module is not None and current_file:
            try:
                current_path = Path(current_file).resolve()
            except OSError:
                current_path = None
            if current_path is not None and not current_path.is_relative_to(test_organs_root):
                continue

        spec = importlib.util.spec_from_loader(module_name, loader=None, is_package=True)
        if spec is None:
            raise ImportError(f"Cannot create runtime organs subpackage spec for {module_name}")
        spec.submodule_search_locations = [str(package_dir)]
        module = ModuleType(module_name)
        module.__file__ = str(package_dir / "__init__.py")
        module.__path__ = [str(package_dir)]
        module.__package__ = module_name
        module.__spec__ = spec
        sys.modules[module_name] = module

    return paths


def ensure_runtime_organs_subpackage(
    subpackage: str,
    project_root: Path | str | None = None,
) -> None:
    """Bind a canonical runtime ``organs.<subpackage>`` package into ``sys.modules``."""
    resolved_root = ensure_project_root_on_sys_path(project_root)
    ensure_organs_paths_on_sys_path(resolved_root)

    test_organs_root = (resolved_root / "tests" / "unit" / "organs").resolve()
    module_name = f"organs.{subpackage}"
    current_module = sys.modules.get(module_name)
    current_file = getattr(current_module, "__file__", None)
    if current_module is not None and current_file:
        try:
            current_path = Path(current_file).resolve()
        except OSError:
            current_path = None
        if current_path is not None and not current_path.is_relative_to(test_organs_root):
            return

    package_dir = (resolved_root / "organs" / subpackage).resolve()
    spec = importlib.util.spec_from_loader(
        module_name,
        loader=None,
        is_package=True,
    )
    if spec is None:
        raise ImportError(f"Cannot create runtime organs subpackage spec for {module_name}")
    spec.submodule_search_locations = [str(package_dir)]
    module = ModuleType(module_name)
    module.__file__ = str(package_dir / "__init__.py")
    module.__path__ = [str(package_dir)]
    module.__package__ = module_name
    module.__spec__ = spec
    sys.modules[module_name] = module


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


def load_adjacent_bootstrap_helper(module_file: str) -> object:
    """Load ``ensure_project_root_on_sys_path`` from a sibling bootstrap module."""
    bootstrap_path = Path(module_file).with_name("bootstrap.py").resolve()
    module_name = f"tests_unit_bootstrap_{bootstrap_path.parent.name}_{bootstrap_path.stem}"
    bootstrap_module = load_module_from_path(module_name, bootstrap_path)
    helper = getattr(bootstrap_module, "ensure_project_root_on_sys_path", None)
    if not callable(helper):
        raise ImportError(f"{bootstrap_path} does not export ensure_project_root_on_sys_path")
    return helper
