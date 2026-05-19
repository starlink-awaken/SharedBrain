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
# Synapse Registry ≡ Module
# 内涵 ≝ {Synapse, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SynapseRegistry)}
# 功能 ⊢ {Synapse_Registry, Init_Synapse, Validate_Registry}
# =============================================================================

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
