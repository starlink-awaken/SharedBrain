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
Summary: "Boundary protocols - safety mechanisms and fuses"
---

Boundary Protocols Package

Safety mechanisms to prevent infinite loops, unauthorized changes,
and system degradation.
"""

from nucleus.Z_Microkernel.organs.meta_protocol.boundary.manager import (
    BoundaryProtocolManager,
    ErrorTracker,
    PermissionManager,
)

__all__ = [
    "BoundaryProtocolManager",
    "ErrorTracker",
    "PermissionManager",
]
