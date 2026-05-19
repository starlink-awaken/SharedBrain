"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Base Membrane ≡ Module
# 内涵 ≝ {Base, Membrane}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BaseMembrane)}
# 功能 ⊢ {Base_Membrane, Init_Base, Validate_Membrane}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.base_membrane import (  # noqa: F401
    BaseMembrane,
    IBaseMembrane,
)

