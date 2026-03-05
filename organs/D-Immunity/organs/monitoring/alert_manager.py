"""
告警管理器

负责管理告警规则、评估告警条件和发送告警通知。
"""

import logging
from typing import Dict, Any, List, Optional, Callable
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class AlertSeverity(Enum):
    """告警严重程度"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class AlertState(Enum):
    """告警状态"""
    PENDING = "pending"
    FIRING = "firing"
    RESOLVED = "resolved"


class Alert:
    """告警定义"""

    def __init__(
        self,
        name: str,
        severity: AlertSeverity,
        condition: Callable[[Dict[str, Any]], bool],
        description: str = "",
        for_duration: int = 0
    ):
        self.name = name
        self.severity = severity
        self.condition = condition
        self.description = description
        self.for_duration = for_duration  # 持续时间 (秒)
        self.state = AlertState.PENDING
        self.triggered_at: Optional[datetime] = None
        self.resolved_at: Optional[datetime] = None

    def evaluate(self, context: Dict[str, Any]) -> bool:
        """评估告警条件"""
        return self.condition(context)

    def fire(self) -> None:
        """触发告警"""
        self.state = AlertState.FIRING
        self.triggered_at = datetime.now()
        logger.warning(f"告警触发：{self.name} - {self.description}")

    def resolve(self) -> None:
        """解除告警"""
        self.state = AlertState.RESOLVED
        self.resolved_at = datetime.now()
        logger.info(f"告警解除：{self.name}")


class AlertManager:
    """
    告警管理器

    职责:
    1. 注册和管理告警规则
    2. 评估告警条件
    3. 发送告警通知
    4. 记录告警历史
    """

    def __init__(self):
        self._alerts: Dict[str, Alert] = {}
        self._history: List[Dict[str, Any]] = []
        self._callbacks: Dict[AlertSeverity, List[Callable]] = {
            severity: [] for severity in AlertSeverity
        }

    def register_alert(self, alert: Alert) -> None:
        """注册告警"""
        self._alerts[alert.name] = alert
        logger.info(f"告警规则已注册：{alert.name}")

    def unregister_alert(self, name: str) -> None:
        """注销告警"""
        if name in self._alerts:
            del self._alerts[name]
            logger.info(f"告警规则已注销：{name}")

    def evaluate_all(self, context: Dict[str, Any]) -> List[Alert]:
        """评估所有告警"""
        fired_alerts = []

        for alert in self._alerts.values():
            if alert.state == AlertState.RESOLVED:
                continue

            if alert.evaluate(context):
                alert.fire()
                fired_alerts.append(alert)
                self._notify(alert)
                self._record_history(alert, context)

        return fired_alerts

    def register_callback(
        self,
        severity: AlertSeverity,
        callback: Callable[[Alert], None]
    ) -> None:
        """注册告警回调"""
        self._callbacks[severity].append(callback)

    def _notify(self, alert: Alert) -> None:
        """发送告警通知"""
        callbacks = self._callbacks.get(alert.severity, [])
        for callback in callbacks:
            try:
                callback(alert)
            except Exception as e:
                logger.error(f"告警通知失败：{e}")

    def _record_history(
        self,
        alert: Alert,
        context: Dict[str, Any]
    ) -> None:
        """记录告警历史"""
        self._history.append({
            "name": alert.name,
            "severity": alert.severity.value,
            "triggered_at": alert.triggered_at.isoformat() if alert.triggered_at else None,
            "context": context
        })

        # 限制历史记录大小
        if len(self._history) > 1000:
            self._history = self._history[-500:]

    def get_active_alerts(self) -> List[Alert]:
        """获取活跃告警"""
        return [
            alert for alert in self._alerts.values()
            if alert.state == AlertState.FIRING
        ]

    def get_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """获取告警历史"""
        return self._history[-limit:]

    def get_status(self) -> Dict[str, Any]:
        """获取告警管理器状态"""
        return {
            "total_alerts": len(self._alerts),
            "active_alerts": len(self.get_active_alerts()),
            "history_count": len(self._history)
        }


# 预定义告警规则

def create_critical_alerts() -> List[Alert]:
    """创建 P0 严重告警"""
    return [
        Alert(
            name="ServiceDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("service_up", True) is False,
            description="服务宕机",
            for_duration=60
        ),
        Alert(
            name="DatabaseDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("database_up", True) is False,
            description="数据库不可用",
            for_duration=60
        ),
        Alert(
            name="RedisDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("redis_up", True) is False,
            description="Redis 不可用",
            for_duration=60
        )
    ]


def create_warning_alerts() -> List[Alert]:
    """创建 P1 高优先级告警"""
    return [
        Alert(
            name="HighLatency",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("p99_latency", 0) > 5000,
            description="P99 延迟超过 5 秒",
            for_duration=300
        ),
        Alert(
            name="HighErrorRate",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("error_rate", 0) > 0.05,
            description="错误率超过 5%",
            for_duration=300
        ),
        Alert(
            name="HighCPU",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("cpu_percent", 0) > 80,
            description="CPU 使用率超过 80%",
            for_duration=300
        ),
        Alert(
            name="HighMemory",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("memory_percent", 0) > 90,
            description="内存使用率超过 90%",
            for_duration=300
        )
    ]


def create_info_alerts() -> List[Alert]:
    """创建 P3 低优先级告警"""
    return [
        Alert(
            name="LowTestCoverage",
            severity=AlertSeverity.INFO,
            condition=lambda ctx: ctx.get("test_coverage", 100) < 80,
            description="测试覆盖率低于 80%",
            for_duration=3600
        ),
        Alert(
            name="HighDebt",
            severity=AlertSeverity.INFO,
            condition=lambda ctx: ctx.get("tech_debt_count", 0) > 10,
            description="技术债务数量超过 10",
            for_duration=3600
        )
    ]
