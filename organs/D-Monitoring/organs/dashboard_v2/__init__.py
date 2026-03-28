"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Subdomain: dashboard_v2
Status: ACTIVE
Version: 2.0.0
Summary: Dashboard 2.0 - Real-time metrics and alerting system
Authority: D-Monitoring/AGENTS.md
---
"""

from .metrics_collector import MetricsCollector, MetricPoint
from .alert_engine import AlertEngine, AlertRule, Alert, AlertSeverity
from .dashboard_v2 import DashboardV2
from .frontend_components import DashboardFrontend
from .web_dashboard_integration import WebDashboardIntegration, get_dashboard_integration
from .continuity_integration import (
    ContinuitySnapshotIntegration,
    AutoSnapshotManager,
    SnapshotMetadata
)
from .performance_optimizer import (
    PerformanceOptimizer,
    LazyLoader,
    ConnectionPool,
    optimize_dashboard_for_fast_load
)
from .performance_profiler import DashboardProfiler, PerformanceMetrics

__all__ = [
    "MetricsCollector",
    "MetricPoint",
    "AlertEngine",
    "AlertRule",
    "Alert",
    "AlertSeverity",
    "DashboardV2",
    "DashboardFrontend",
    "WebDashboardIntegration",
    "get_dashboard_integration",
    "ContinuitySnapshotIntegration",
    "AutoSnapshotManager",
    "SnapshotMetadata",
    "PerformanceOptimizer",
    "LazyLoader",
    "ConnectionPool",
    "optimize_dashboard_for_fast_load",
    "DashboardProfiler",
    "PerformanceMetrics",
]
