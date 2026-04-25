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

from __future__ import annotations

from importlib import import_module
from types import ModuleType
from typing import Any

def __getattr__(name: str) -> Any:
    """Lazily resolve package attributes to avoid pre-import side effects."""
    if name == "main":
        return import_module("bin.bos_cli.main")
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


def main_entry(*args: object, **kwargs: object) -> int:
    """CLI entrypoint proxy that avoids importing main at package import time."""
    main_module: ModuleType = import_module("bin.bos_cli.main")
    main_callable = getattr(main_module, "main")
    return int(main_callable(*args, **kwargs))

__all__ = ["main", "main_entry"]
