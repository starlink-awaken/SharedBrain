from __future__ import annotations

"""
---
Type: Package
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: B-OS CLI package init — exposes the bos command-line interface.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



from importlib import import_module
from types import ModuleType
from typing import Any


def __getattr__(name: str) -> Any:
    """Lazily resolve package attributes to avoid pre-import side effects."""
    if name == "main":
        return import_module("bin.bos_cli.main")
    if name == "governance":
        return import_module("bin.bos_cli.governance")
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


def main_entry(*args: object, **kwargs: object) -> int:
    """CLI entrypoint proxy that avoids importing main at package import time."""
    main_module: ModuleType = import_module("bin.bos_cli.main")
    main_callable = main_module.main
    return int(main_callable(*args, **kwargs))

__all__ = ["main", "governance", "main_entry"]
