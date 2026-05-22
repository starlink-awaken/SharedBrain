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



from pathlib import Path

from tests.unit.bootstrap import (
    ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path,
)

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def ensure_project_root_on_sys_path(project_root: Path | str | None = None) -> Path:
    """Delegate nested governance bootstrap path setup to the shared unit helper."""
    return _ensure_project_root_on_sys_path(project_root or PROJECT_ROOT)
