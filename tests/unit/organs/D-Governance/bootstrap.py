from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: L0
Summary: Shared import bootstrap helpers for nested D-Governance unit tests.
Authority: tests/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap ≡ Module
# 内涵 ≝ {Bootstrap}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, Bootstrap)}
# 功能 ⊢ {Init_Bootstrap, Execute_Bootstrap, Validate_Bootstrap}
# =============================================================================



import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Insert the selected project root once so nested governance tests can use package imports."""
    resolved_root = Path(project_root or PROJECT_ROOT).resolve()
    project_root_str = str(resolved_root)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)
    os.environ.setdefault("BOS_ROOT", project_root_str)
    return resolved_root
