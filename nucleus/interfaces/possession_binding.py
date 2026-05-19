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
# Possession Binding ≡ Module
# 内涵 ≝ {Possession, Binding}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PossessionBinding)}
# 功能 ⊢ {Possession_Binding, Init_Possession, Validate_Binding}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.possession_binding import (  # noqa: F401
    CockpitSession,
    PossessionBinding,
)

