"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Cloud
Summary: API Gateway components for B-OS Cloud.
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


"""API Gateway components for B-OS Cloud."""

from .auth import JWTAuth
from .rate_limiter import CloudRateLimiter
from .router import Route, Router
from .server import APIGateway
from .types import AuthResult, GatewayConfig, Request, Response

__all__ = [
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
