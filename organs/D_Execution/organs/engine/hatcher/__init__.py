from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
"""hatcher sub-package: subprocess/thread spawning for Swarm workers."""

from ._events import _emit_hatcher_event
from .core import Hatcher
from .exceptions import HatchError, HatchTimeoutError
from .thread_worker import (
    _INTERNAL_THREAD_EXECUTORS,
    _thread_worker,
    register_internal_executor,
)

__all__ = [
    "Hatcher",
    "HatchError",
    "HatchTimeoutError",
    "register_internal_executor",
    "_INTERNAL_THREAD_EXECUTORS",
    "_thread_worker",
    "_emit_hatcher_event",
]
