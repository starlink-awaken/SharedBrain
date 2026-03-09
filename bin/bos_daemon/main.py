from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Main ≡ Module
# 内涵 ≝ {Main}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Main)}
# 功能 ⊢ {Init_Main, Execute_Main, Validate_Main}
# =============================================================================

"""Thin shim — delegates to the canonical bos_daemon.api package.

The full FastAPI application now lives at ``bos_daemon/api.py``.
This file is kept for backward compatibility so existing imports of the form
``from bin.bos_daemon.main import app`` continue to work without change.
"""

# ruff: noqa: F401

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).parent.parent.parent
sys.path.insert(0, str(_REPO_ROOT))
sys.path.insert(0, str(_REPO_ROOT / "nucleus/Z-Microkernel/infrastructure"))

from bos_daemon.api import app  # noqa: F401 — re-exported for backward compat
