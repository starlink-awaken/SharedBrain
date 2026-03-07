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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Capability Mesh - 能力网格通讯总线"
---

Capability Mesh Module

提供统一的通讯总线、服务发现和协议支持。
这是微内核三大能力之一。
"""

# Synapse Architecture
from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry
from nucleus.Z_Microkernel.mesh.synapse.router import SynapseRouter

# Hub is in D-Execution, import from actual location
try:
    from organs.D_Execution.organs.engine.synapse_hub import Hub as SynapseHub
except ImportError:
    SynapseHub = None

# Bus
try:
    from organs.D_Execution.organs.engine.cognitive_bus import CognitiveBus
except ImportError:
    CognitiveBus = None

# Discovery
from nucleus.Z_Microkernel.mesh.discovery import CapabilityRegistry
from nucleus.Z_Microkernel.mesh.discovery.node_registry import NodeRegistry

# Protocols
from nucleus.Z_Microkernel.mesh.protocols import A2AProtocol

__all__ = [
    # Synapse
    "SynapseRegistry",
    "SynapseRouter",
    "SynapseHub",
    # Bus
    "CognitiveBus",
    # Discovery
    "NodeRegistry",
    "CapabilityRegistry",
    # Protocols
    "A2AProtocol",
]
