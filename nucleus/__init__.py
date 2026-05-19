from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "nucleus package root — B-OS core: Z-Spore (DNA), Z-Core (governance), Z-Microkernel (routing)"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


import nucleus.Z_Core as _ZC
import nucleus.Z_Microkernel as _ZM

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
# B-OS Nucleus Package
# Import via canonical paths: nucleus.Z_Spore, nucleus.Z_Microkernel
# NOTE: Legacy underscore paths maintained for backward compatibility.
# Preferred paths use hyphens: nucleus."Z-Spore", nucleus."Z-Microkernel"
# Sub-package aliases — use these for canonical imports:
#   from nucleus import ZSpore, ZCore, ZMicrokernel
#   from nucleus import AgentCard, CapabilityRegistry, TaskRequest
import nucleus.Z_Spore as _ZS

ZSpore = _ZS
ZCore = _ZC
ZMicrokernel = _ZM

# Canonical re-exports for nucleus-level API surface
from nucleus.Z_Microkernel.organs.capability_registry import (
    AgentCard,
    CapabilityRegistry,
    QueueFullError,
    TaskRequest,
)

__all__ = [
    # Sub-package aliases
    "ZSpore",
    "ZCore",
    "ZMicrokernel",
    # Core nucleus API
    "AgentCard",
    "CapabilityRegistry",
    "QueueFullError",
    "TaskRequest",
]
