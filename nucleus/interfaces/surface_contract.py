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
# Surface Contract ≡ Module
# 内涵 ≝ {Surface, Contract}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SurfaceContract)}
# 功能 ⊢ {Surface_Contract, Init_Surface, Validate_Contract}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.surface_contract import (  # noqa: F401
    SurfaceContract,
    SurfaceContractError,
    SurfaceIngressKind,
    SurfaceRole,
)

