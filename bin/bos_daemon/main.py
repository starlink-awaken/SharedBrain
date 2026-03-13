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

if __name__ == "__main__" and __package__ is None:
    import os as _os
    import runpy as _runpy
    import sys as _sys

    _repo = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
    _sys.path.insert(0, _repo)
    _runpy.run_module("bin.bos_daemon.main", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

from nucleus.Z_Microkernel.infrastructure.bos_daemon.api import app  # noqa: F401
