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

from organs.D_Cloud.organs.gateway.auth import JWTAuth
from organs.D_Cloud.organs.gateway.rate_limiter import CloudRateLimiter
from organs.D_Cloud.organs.gateway.router import Router, Route
from organs.D_Cloud.organs.gateway.server import APIGateway
from organs.D_Cloud.organs.gateway.types import AuthResult, GatewayConfig, Request, Response
from organs.D_Cloud.organs.tenant.manager import TenantManager
from organs.D_Cloud.organs.tenant.middleware import TenantMiddleware
from organs.D_Cloud.organs.tenant.models import ResourceQuota, Tenant, TenantTier
from organs.D_Cloud.organs.tenant.quota_enforcer import QuotaEnforcer

__version__ = "1.0.0"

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
