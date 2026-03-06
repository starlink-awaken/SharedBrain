"""
---
Type: Backward Compatibility Shim
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Backward compatibility re-export for SynapseRegistry'
---

Backward compatibility shim for SynapseRegistry.
New code should import from: nucleus.Z_Microkernel.mesh.synapse.registry
"""

from nucleus.Z_Microkernel.mesh.synapse.registry import (
    SynapseRegistry,
    get_synapse_registry,
)

__all__ = [
    "SynapseRegistry",
    "get_synapse_registry",
]
