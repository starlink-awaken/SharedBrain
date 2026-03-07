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
Summary: "Communication Bus - 通讯总线"
---

Communication Bus Module

提供统一的消息总线和领域通讯客户端。
"""

# CognitiveBus is in D-Execution
try:
    from organs.D_Execution.organs.engine.cognitive_bus import CognitiveBus
except ImportError:
    CognitiveBus = None

from nucleus.Z_Microkernel.mesh.bus.domain_bus_client import DomainBusClient

__all__ = [
    "CognitiveBus",
    "DomainBusClient",
]
