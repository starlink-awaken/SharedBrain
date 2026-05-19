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
# Possession ≡ Module
# 内涵 ≝ {Possession}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Possession)}
# 功能 ⊢ {Init_Possession, Execute_Possession, Validate_Possession}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.possession import (  # noqa: F401
    IPossessionManager,
    PossessionSession,
    PossessionState,
)
