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
# Rbac ≡ Module
# 内涵 ≝ {Rbac}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Rbac)}
# 功能 ⊢ {Init_Rbac, Execute_Rbac, Validate_Rbac}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.rbac import (  # noqa: F401
    ROLE_ADMIN,
    ROLE_OPERATOR,
    ROLE_PLUGIN_DEV,
    ROLE_VIEWER,
    AccessDeniedError,
    Permission,
    Principal,
    RBACManager,
    Role,
    get_rbac_manager,
)

