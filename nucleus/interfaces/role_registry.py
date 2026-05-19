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
# Role Registry ≡ Module
# 内涵 ≝ {Role, Registry}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RoleRegistry)}
# 功能 ⊢ {Role_Registry, Init_Role, Validate_Registry}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.role_registry import (  # noqa: F401
    AgentRole,
    RoleRegistry,
    _parse_frontmatter,
    get_role_registry,
)
