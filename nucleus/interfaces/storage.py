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
# Storage ≡ Module
# 内涵 ≝ {Storage}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Storage)}
# 功能 ⊢ {Init_Storage, Execute_Storage, Validate_Storage}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.storage import (  # noqa: F401
    IBlobProvider,
    IRelationalProvider,
)

