"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Domain: D-Gateway
Summary: Growth domain organs for dashboard and analytics APIs.
---
"""

from __future__ import annotations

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
