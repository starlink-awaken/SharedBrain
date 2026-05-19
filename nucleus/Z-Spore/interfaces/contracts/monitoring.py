from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Monitoring ≡ Monitor
# 内涵 ≝ {Monitoring}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Monitoring)}
# 功能 ⊢ {Init_Monitoring, Execute_Monitoring, Validate_Monitoring}
# =============================================================================

"""
---
Type: Interface
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Keywords: [monitoring, slo, alert, contract]
---
D-Monitoring API Contracts — authoritative signatures for monitoring organs.
"""


# ---------------------------------------------------------------------------
# SLORecorder  (organs/D-Monitoring/slo_recorder.py)
# ---------------------------------------------------------------------------
#
#   .record(endpoint: str, latency_ms: float, success: bool) -> None
#   .get_slo_status() -> dict[str, SLOStatus]   ← NO endpoint argument!
#
# SLOStatus fields:
#   {endpoint, p95_ms, availability, sample_count, p95_ok, availability_ok, slo_ok}

# ---------------------------------------------------------------------------
# AlertRouter  (organs/D-Monitoring/alert_router.py)
# ---------------------------------------------------------------------------
#
#   .evaluate(metric_stats: list[MetricStats], slo_status: dict) -> list[Alert]
#
# Alert fields:
#   {level (AlertLevel enum), domain, endpoint, message, timestamp, suppressed_until}
#
# AlertLevel enum values (numeric):
#   INFO=0, WARNING=1, CRITICAL=2, EMERGENCY=3

# ---------------------------------------------------------------------------
# MetricStats  (organs/D-Monitoring/metric_collector.py)
# ---------------------------------------------------------------------------
#
# MetricStats fields:
#   {endpoint, p50_ms, p95_ms, p99_ms, success_rate, sample_count, window_start}

# ---------------------------------------------------------------------------
# RLTrainingHistory  (organs/D-Monitoring/rl_dashboard.py)
# ---------------------------------------------------------------------------
#
# IMPORTANT: import from organs.D_Monitoring.rl_dashboard — NOT the organs subpackage root
#
#   .record_step(step, state, action, reward, q_value, epsilon) -> TrainingStep
#                ^^^^  ^^^^^  ^^^^^^  ^^^^^^  ^^^^^^^  ^^^^^^^
#                 1      2      3       4        5        6   ← 6 positional args, in order
#   .get_recent(limit=20) -> list[TrainingStep]


class MonitoringContract:
    """
    Namespace sentinel — import this class to signal that a module depends on
    the D-Monitoring contract surface documented above.

    Not instantiated directly; serves as a documentation anchor and allows
    ``from ..contracts import MonitoringContract`` to be used
    as a guard import in tests and type annotations.
    """

    #: AlertLevel numeric values for callers that cannot import the enum directly
    ALERT_LEVELS: dict[str, int] = {
        "INFO": 0,
        "WARNING": 1,
        "CRITICAL": 2,
        "EMERGENCY": 3,
    }

    #: SLORecorder note: get_slo_status() takes NO arguments
    SLO_STATUS_NO_ARG: bool = True

    #: RLTrainingHistory.record_step positional arg order
    RL_RECORD_STEP_ARGS: list[str] = ["step", "state", "action", "reward", "q_value", "epsilon"]
