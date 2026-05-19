from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Gateway
Summary: Growth domain organs for dashboard and analytics APIs.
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



# Export main classes
from .dashboard_api import DashboardAPI, DashboardCache, ResponseMetrics
from .mail_api_routes import (
    TARGET_RESPONSE_MS,
    DatabaseIndexManager,
    MailAPIRoutes,
    OptimizedCache,
    create_mail_router,
    performance_monitored,
)

__all__ = [
    "DashboardAPI",
    "DashboardCache",
    "ResponseMetrics",
    "MailAPIRoutes",
    "OptimizedCache",
    "DatabaseIndexManager",
    "performance_monitored",
    "create_mail_router",
    "TARGET_RESPONSE_MS",
]
