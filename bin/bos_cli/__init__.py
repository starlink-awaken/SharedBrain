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

# B-OS CLI Package
# 导出main入口点，让runpy.run_module能找到bin.bos_cli.main
from .main import main  # noqa: F401

__all__ = ["main"]
