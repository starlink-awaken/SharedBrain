"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for nested D-Economy unit tests.
Authority: tests/AGENTS.md
---
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Insert the selected project root once so nested economy tests can use package imports."""
    resolved_root = Path(project_root or PROJECT_ROOT).resolve()
    project_root_str = str(resolved_root)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)
    os.environ.setdefault("BOS_ROOT", project_root_str)
    return resolved_root


def ensure_economy_organs_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Ensure flat D-Economy imports resolve to the canonical D-Economy organs directory first."""
    resolved_root = ensure_project_root_on_sys_path(project_root)
    economy_organs = resolved_root / "organs" / "D-Economy" / "organs"
    economy_organs_str = str(economy_organs)
    if economy_organs_str in sys.path:
        sys.path.remove(economy_organs_str)
    sys.path.insert(0, economy_organs_str)
    return economy_organs
