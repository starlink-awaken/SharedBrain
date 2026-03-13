from __future__ import annotations

"""
---
Type: Infrastructure
Status: DEPRECATED_SHIM
Version: 2.0.0
Owner: '@Prime'
Summary: Canonical shim for BaseMembrane. Re-exports authoritative implementation from nucleus.Z_Spore.init.
Layer: L3
---
"""

# [ARCH-01] 消除冗余实现：统一指向权威源 nucleus/Z-Spore/init/base_membrane.py
from nucleus.Z_Spore.init.base_membrane import (
    BaseMembrane,
    _TRACE_CONTEXT,
    register_membrane_runtime_hook,
)

# 保持兼容性 re-exports
__all__ = ["BaseMembrane", "_TRACE_CONTEXT", "register_membrane_runtime_hook"]
