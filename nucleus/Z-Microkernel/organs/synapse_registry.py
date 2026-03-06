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
    SynapseRecord,
    SynapseRegistry,
    SynapseStatus,
    get_synapse_registry,
)

__all__ = [
    "SynapseRecord",
    "SynapseRegistry",
    "SynapseStatus",
    "get_synapse_registry",
]
