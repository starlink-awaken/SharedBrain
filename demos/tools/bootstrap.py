from __future__ import annotations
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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap ≡ Module
# 内涵 ≝ {Bootstrap}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, Bootstrap)}
# 功能 ⊢ {Init_Bootstrap, Execute_Bootstrap, Validate_Bootstrap}
# =============================================================================



import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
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
