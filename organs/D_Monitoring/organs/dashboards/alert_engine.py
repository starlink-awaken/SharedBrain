from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Monitoring
Status: ACTIVE
Version: 2.0.0
Summary: Intelligent alerting rule engine with cooldown and severity levels
Authority: D-Monitoring/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Alert Engine ≡ Engine
# 内涵 ≝ {Alert, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AlertEngine)}
# 功能 ⊢ {Alert_Engine, Init_Alert, Validate_Engine}
# =============================================================================



import logging
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum

logger = logging.getLogger(__name__)


class AlertSeverity(StrEnum):
    """Alert severity levels."""
    CRITICAL = "critical"
    WARNING = "warning"
    INFO = "info"


@dataclass
class AlertRule:
    """Alert rule configuration."""
    rule_id: str
    name: str
    metric_path: str
    operator: str
    threshold: float
    severity: AlertSeverity
    cooldown_seconds: int = 300
    enabled: bool = True
    last_triggered: float | None = None


@dataclass
class Alert:
    """Triggered alert."""
    alert_id: str
    rule_id: str
    name: str
    severity: AlertSeverity
    message: str
    metric_value: float
    threshold: float
    timestamp: float = field(default_factory=time.time)
    acknowledged: bool = False


class AlertEngine:
    """Intelligent alerting rule engine."""

    def __init__(self) -> None:
        self._rules: dict[str, AlertRule] = {}
        self._alerts: list[Alert] = []
        self._handlers: list[Callable] = []

    def register_rule(self, rule: AlertRule) -> None:
        """Register an alert rule."""
        self._rules[rule.rule_id] = rule
        logger.info("[Alert] Registered rule: %s (%s)", rule.name, rule.severity.value)

    def add_handler(self, handler: Callable) -> None:
        """Add alert handler callback."""
        self._handlers.append(handler)

    def evaluate(self, metric_path: str, value: float) -> list[Alert]:
        """Evaluate all rules against a metric value."""
        triggered = []
        now = time.time()

        for rule in self._rules.values():
            if not rule.enabled:
                continue

            if rule.metric_path != metric_path:
                continue

            if rule.last_triggered and (now - rule.last_triggered) < rule.cooldown_seconds:
                continue

            triggered_alert = self._evaluate_rule(rule, value)
            if triggered_alert:
                triggered.append(triggered_alert)
                rule.last_triggered = now
                self._alerts.append(triggered_alert)

                for handler in self._handlers:
                    try:
                        handler(triggered_alert)
                    except (ValueError, TypeError, RuntimeError) as e:
                        logger.error("[Alert] Handler error: %s", str(e))

        return triggered

    def _evaluate_rule(self, rule: AlertRule, value: float) -> Alert | None:
        """Evaluate a single rule."""
        triggered = False

        ops = {
            ">": lambda v, t: v > t,
            ">=": lambda v, t: v >= t,
            "<": lambda v, t: v < t,
            "<=": lambda v, t: v <= t,
            "==": lambda v, t: v == t,
            "!=": lambda v, t: v != t,
        }

        if rule.operator in ops:
            triggered = ops[rule.operator](value, rule.threshold)

        if triggered:
            return Alert(
                alert_id=f"alert-{int(time.time() * 1000)}",
                rule_id=rule.rule_id,
                name=rule.name,
                severity=rule.severity,
                message=f"{rule.name}: {value} {rule.operator} {rule.threshold}",
                metric_value=value,
                threshold=rule.threshold
            )

        return None

    def get_active_alerts(self, severity: AlertSeverity | None = None) -> list[Alert]:
        """Get active (unacknowledged) alerts."""
        alerts = [a for a in self._alerts if not a.acknowledged]
        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        return alerts

    def acknowledge_alert(self, alert_id: str) -> bool:
        """Acknowledge an alert."""
        for alert in self._alerts:
            if alert.alert_id == alert_id:
                alert.acknowledged = True
                logger.info("[Alert] Acknowledged: %s", alert_id)
                return True
        return False

    def clear_resolved(self, max_age_seconds: float = 3600) -> int:
        """Clear old acknowledged alerts."""
        now = time.time()
        original_count = len(self._alerts)
        self._alerts = [
            a for a in self._alerts
            if not a.acknowledged or (now - a.timestamp) < max_age_seconds
        ]
        return original_count - len(self._alerts)
