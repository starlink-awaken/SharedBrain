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
from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Insert the selected project root once so unit-test scripts can use package imports."""
    resolved_root = Path(project_root or PROJECT_ROOT).resolve()
    project_root_str = str(resolved_root)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)
    os.environ.setdefault("BOS_ROOT", project_root_str)
    return resolved_root


def ensure_nucleus_paths_on_sys_path(project_root: Path | str | None = None) -> tuple[Path, Path, Path]:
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
