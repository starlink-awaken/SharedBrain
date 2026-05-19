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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================


from .alert_engine import Alert, AlertEngine, AlertRule, AlertSeverity
from .continuity_integration import (
    AutoSnapshotManager,
    ContinuitySnapshotIntegration,
    SnapshotMetadata,
)
from .dashboard_v2 import DashboardV2
from .frontend_components import DashboardFrontend
from .metrics_collector import MetricPoint, MetricsCollector
from .performance_optimizer import (
    ConnectionPool,
    LazyLoader,
    PerformanceOptimizer,
    optimize_dashboard_for_fast_load,
)
from .performance_profiler import DashboardProfiler, PerformanceMetrics
from .web_dashboard_integration import WebDashboardIntegration, get_dashboard_integration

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
