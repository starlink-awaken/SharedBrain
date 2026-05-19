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
#  Compat Loader ≡ Loader
# 内涵 ≝ {, Compat, Loader}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, CompatLoader)}
# 功能 ⊢ {Compat_Loader, Init_Compat, Validate_Loader}
# =============================================================================

# ---
# domain: shared-brain-bos
# layer: test
# status: active
# ---

import importlib.util
import sys
from importlib import import_module
from pathlib import Path


def load_dash_named_test_module(wrapper_file: str, dash_domain: str, target_filename: str) -> None:
    wrapper_path = Path(wrapper_file).resolve()
    target_path = wrapper_path.parents[1] / dash_domain / target_filename
    if not target_path.exists():
        raise ImportError(f"Cannot find dash-named test module: {target_path}")

    module_name = f"_compat_{dash_domain.replace('-', '_')}_{target_path.stem}"
    spec = importlib.util.spec_from_file_location(module_name, target_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load dash-named test module from {target_path}")

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)


def resolve_local_bootstrap_helper(
    module_file: str,
    package_name: str | None,
):
    if package_name in {None, ""}:
        bootstrap_path = Path(module_file).with_name("bootstrap.py")
        spec = importlib.util.spec_from_file_location(
            "tests_unit_organs_bootstrap",
            bootstrap_path,
        )
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
        bootstrap_module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bootstrap_module)
        return bootstrap_module.ensure_project_root_on_sys_path

    return import_module(f"{package_name}.bootstrap").ensure_project_root_on_sys_path
