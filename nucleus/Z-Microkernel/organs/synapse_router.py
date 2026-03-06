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
