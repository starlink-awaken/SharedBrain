from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



from importlib import import_module

__version__ = "1.0.0"

_EXPORT_MAP = {
    # Tenant
    "Tenant": "organs.D_Cloud.organs.tenant.models",
    "TenantTier": "organs.D_Cloud.organs.tenant.models",
    "ResourceQuota": "organs.D_Cloud.organs.tenant.models",
    "TenantManager": "organs.D_Cloud.organs.tenant.manager",
    "QuotaEnforcer": "organs.D_Cloud.organs.tenant.quota_enforcer",
    "TenantMiddleware": "organs.D_Cloud.organs.tenant.middleware",
    # Gateway
    "APIGateway": "organs.D_Cloud.organs.gateway.server",
    "GatewayConfig": "organs.D_Cloud.organs.gateway.types",
    "JWTAuth": "organs.D_Cloud.organs.gateway.auth",
    "AuthResult": "organs.D_Cloud.organs.gateway.types",
    "CloudRateLimiter": "organs.D_Cloud.organs.gateway.rate_limiter",
    "Router": "organs.D_Cloud.organs.gateway.router",
    "Route": "organs.D_Cloud.organs.gateway.router",
    "Request": "organs.D_Cloud.organs.gateway.types",
    "Response": "organs.D_Cloud.organs.gateway.types",
}

__all__ = [
    # Tenant
    "Tenant",
    "TenantTier",
    "ResourceQuota",
    "TenantManager",
    "QuotaEnforcer",
    "TenantMiddleware",
    # Gateway
    "APIGateway",
    "GatewayConfig",
    "JWTAuth",
    "AuthResult",
    "CloudRateLimiter",
    "Router",
    "Route",
    "Request",
    "Response",
]


def __getattr__(name: str) -> object:
    module_name = _EXPORT_MAP.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    module = import_module(module_name)
    value = getattr(module, name)
    globals()[name] = value
    return value
