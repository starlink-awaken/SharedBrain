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
# Synapse Router ≡ Router
# 内涵 ≝ {Synapse, Router}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapseRouter)}
# 功能 ⊢ {Synapse_Router, Init_Synapse, Validate_Router}
# =============================================================================

"""
---
Type: Backward Compatibility Shim
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Backward compatibility re-export for SynapseRouter'
---

Backward compatibility shim for SynapseRouter.
New code should import from: nucleus.Z_Microkernel.mesh.synapse.router
"""

from nucleus.Z_Microkernel.mesh.synapse.router import (
    RoutingRule,
    RoutingStrategy,
    SynapseRouter,
    get_synapse_router,
)

__all__ = [
    "RoutingRule",
    "RoutingStrategy",
    "SynapseRouter",
    "get_synapse_router",
]
