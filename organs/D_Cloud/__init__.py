"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@CloudArchitect"
Layer: L3
Domain: D-Cloud
Summary: "D-Cloud — Multi-tenant cloud infrastructure for B-OS."
Authority: organs/D-Cloud/AGENTS.md
---
"""

"""D-Cloud: Multi-tenant cloud infrastructure for B-OS."""

__version__ = "1.0.0"

from organs.D_Cloud.organs.tenant.models import Tenant, TenantTier, ResourceQuota
from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer
from organs.D_Cloud.organs.tenant.middleware import TenantMiddleware

__all__ = [
    "Tenant",
    "TenantTier",
    "ResourceQuota",
    "TenantManager",
    "QuotaEnforcer",
    "TenantMiddleware",
]
