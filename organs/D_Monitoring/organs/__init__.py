from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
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

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-15
Authority: 5
Keywords: [monitoring, metrics, slo, alerting, tracing, rl, dashboard]
---

D-Monitoring organs — observability pipeline public API.

Exports the four core monitoring organs:
- MetricsCollector: TraceContext ingestion, P50/P95/P99 aggregation
- SLORecorder: SLO recording and compliance evaluation (fixes TD-015)
- AlertRouter: 4-level alerting with 5-minute suppression
- TraceIntegrator: AOP bridge between uri_router and the monitoring pipeline
- CognitiveTrigger: AOP bridge between AlertRouter and CognitiveLoop (M11)
- RLDashboard / RLTrainingHistory / TrainingStep: RL training history (M10C-2)
"""


from organs.D_Monitoring.organs.alerting import Alert, AlertLevel, AlertRouter, CognitiveTrigger
from organs.D_Monitoring.organs.exporters import MetricsCollector, MetricStats
from organs.D_Monitoring.organs.slos import SLORecorder, SLOStatus
from organs.D_Monitoring.organs.tracing import TraceIntegrator
from organs.D_Monitoring.organs.unified_metrics_facade import UnifiedMetricsFacade
from organs.D_Monitoring.rl_dashboard import RLDashboard, RLTrainingHistory, TrainingStep

__all__ = [
    # MetricsCollector
    "MetricsCollector",
    "MetricStats",
    # SLORecorder
    "SLORecorder",
    "SLOStatus",
    # AlertRouter
    "AlertRouter",
    "Alert",
    "AlertLevel",
    # TraceIntegrator
    "TraceIntegrator",
    # CognitiveTrigger (M11)
    "CognitiveTrigger",
    # RL Dashboard (M10C-2)
    "RLDashboard",
    "RLTrainingHistory",
    "TrainingStep",
    # Unified metrics facade
    "UnifiedMetricsFacade",
]
