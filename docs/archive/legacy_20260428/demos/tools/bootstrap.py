"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for demo entrypoints.
Authority: AGENTS.md
---
"""

from __future__ import annotations

import sys
from pathlib import Path


def _find_project_root(start: Path) -> Path:
    for candidate in (start, *start.parents):
        if (candidate / "pyproject.toml").exists() and (candidate / "organs").exists():
            return candidate
    return start.parents[2]


PROJECT_ROOT = _find_project_root(Path(__file__).resolve())
DEMO_DOMAINS = (
    "D-Economy",
    "D-Execution",
    "D-Genesis",
    "D-Immunity",
    "D-Memory",
    "D-Excretion",
    "D-Gateway",
)


def _prepend_sys_path(path: Path) -> None:
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)


def configure_demo_imports() -> Path:
    """Prepare import paths used by legacy demo entrypoints."""
    _prepend_sys_path(PROJECT_ROOT)
    _prepend_sys_path(PROJECT_ROOT / "config")

    for domain in DEMO_DOMAINS:
        _prepend_sys_path(PROJECT_ROOT / "organs" / domain / "organs")

    _prepend_sys_path(PROJECT_ROOT / "nucleus")
    return PROJECT_ROOT
