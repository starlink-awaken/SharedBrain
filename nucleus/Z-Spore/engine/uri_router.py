"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 3.0.0
Owner: '@Kiro'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L1
Constraint: "[!!] URI_ROUTER_HOLOGRAPHIC"
Summary: 'URI Router - delegates to nucleus.Z_Microkernel.shared.router.URIRouter'
Tags:
- uri
- routing
- bos
---

URI Router - BOS-URI 路由器 (Z-Spore 层代理)

职责:
- 代理 nucleus.Z_Microkernel.shared.router.URIRouter
- 消除重复实现，统一使用 Microkernel 共享路由基础设施

作者: Kiro (Phase 3 - T3.4), migrated Phase 4
"""

import logging

_log = logging.getLogger(__name__)

# Delegate to the canonical shared implementation in the Microkernel layer.
# This eliminates the duplicated URIRouter that previously lived in this file
# and removes the fragile sys.path.insert(0, "D-Execution/organs") hack.
try:
    from nucleus.Z_Microkernel.mesh.routing.uri_router import URIRouter
except ImportError:
    # Fallback for environments where nucleus package is not on sys.path
    try:
        from shared.router.uri_router import URIRouter  # type: ignore[no-redef]
    except ImportError:
        _log.warning(
            "nucleus.Z_Microkernel.shared.router unavailable — "
            "URIRouter will be None; routing calls will fail gracefully."
        )
        URIRouter = None  # type: ignore[assignment,misc]

# Module-level singleton (matches previous API: `from uri_router import Router`)
Router = URIRouter() if URIRouter is not None else None

__all__ = ["URIRouter", "Router"]
