from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Router_Module ≡ Unified_URI_Routing
# 内涵 ≝ {URIRouter, LRUCache, Resolution}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ provides(m, URI_Routing)}
# 功能 ⊢ {Route, Resolve, Register}
# =============================================================================

"""
---
Type: Utility Module
Status: ACTIVE
Version: 1.0.0
Owner: '@System'
Layer: L0
Constraint: "[!!] SHARED_UTILITY"
Summary: 'Unified URI Router Module - BOS-URI routing infrastructure'
Tags:
- uri
- routing
- bos
- shared
---

Usage:
    from nucleus.Z_Microkernel.mesh.routing import URIRouter, Router

    # Use singleton
    handler = Router.resolve("bos://execution/coordinator")

    # Or create instance
    router = URIRouter(config={"auto_register": True})
"""

from .lru_cache import LRUCache
from .uri_router import Router, URIRouter

__all__ = [
    "LRUCache",
    "URIRouter",
    "Router",
]
