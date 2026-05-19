"""
---
Type: Submodule
Status: ACTIVE
Version: 1.0.0
Owner: "@CloudArchitect"
Layer: L3
Domain: D-Cloud
Summary: "Tenant management submodule for D-Cloud."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


"""Tenant management submodule."""

from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.middleware import TenantMiddleware
from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer

__all__ = [
    "Tenant",
    "TenantTier",
    "ResourceQuota",
    "TenantManager",
    "QuotaEnforcer",
    "TenantMiddleware",
]
