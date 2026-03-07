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
Summary: "Synapse Architecture - ISynapseWorker统一执行总线"
---

Synapse Architecture Module

实现Universal Synapse Architecture,提供统一的Worker注册、路由和适配。
"""

from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry
from nucleus.Z_Microkernel.mesh.synapse.router import SynapseRouter

# Hub is in D-Execution, import from actual location
try:
    from organs.D_Execution.organs.engine.synapse_hub import Hub as SynapseHub
except ImportError:
    try:
        from organs.D_Execution.organs.engine.synapse_hub import Hub as SynapseHub
    except ImportError:
        SynapseHub = None

__all__ = [
    "SynapseRegistry",
    "SynapseRouter",
    "SynapseHub",
]
