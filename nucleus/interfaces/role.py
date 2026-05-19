from __future__ import annotations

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
# Role ≡ Module
# 内涵 ≝ {Role}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Role)}
# 功能 ⊢ {Init_Role, Execute_Role, Validate_Role}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces.

This module exists for backward compatibility during the nucleus.interfaces
→ nucleus.Z_Spore.interfaces migration (TD-023).
New code should import from nucleus.Z_Spore.interfaces.role directly.
"""


from nucleus.Z_Spore.interfaces.role import (  # noqa: F401
    ActionType,
    IRole,
    Permission,
    Role,
    SoulSchema,
)
