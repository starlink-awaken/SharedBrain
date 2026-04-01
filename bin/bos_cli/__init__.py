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

# Expose the canonical submodule without shadowing it with the callable entrypoint.
main = import_module("bin.bos_cli.main")
main_entry = main.main

__all__ = ["main", "main_entry"]
