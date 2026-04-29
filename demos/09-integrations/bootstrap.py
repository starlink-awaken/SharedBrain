"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for integration-solution demos.
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
---
"""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def ensure_project_root_on_sys_path() -> Path:
    """Insert the repository root once so integration-solution demos can use package imports."""
    project_root_str = str(PROJECT_ROOT)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)
    return PROJECT_ROOT
