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
# Tenant ≡ Module
# 内涵 ≝ {Tenant}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Tenant)}
# 功能 ⊢ {Init_Tenant, Execute_Tenant, Validate_Tenant}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.tenant import (  # noqa: F401
    QuotaExceededError,
    Tenant,
    TenantManager,
    get_tenant_manager,
)

