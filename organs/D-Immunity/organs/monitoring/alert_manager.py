from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Any

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for alert_manager.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Alert Manager ≡ Manager
# 内涵 ≝ {Alert, Manager}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, AlertManager)}
# 功能 ⊢ {Alert_Manager, Init_Alert, Validate_Manager}
# =============================================================================


"""
告警管理器

负责管理告警规则、评估告警条件和发送告警通知。
修复 DEFECT-M01: AlertManager ↔ ImmunityGuard 集成
"""

_log = logging.getLogger(__name__)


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


class Alert(BaseMembrane):
    """告警定义"""

    def __init__(
        self,
        name: str,
        severity: AlertSeverity,
        condition: Callable[[dict[str, Any]], bool],
        description: str = "",
        for_duration: int = 0,
    ):
        super().__init__()
        self.name = name
        self.severity = severity
        self.condition = condition
        self.description = description
        self.for_duration = for_duration  # 持续时间 (秒)
        self.state = AlertState.PENDING
        self.triggered_at: datetime | None = None
        self.resolved_at: datetime | None = None

    def evaluate(self, context: dict[str, Any]) -> bool:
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


class AlertManager(BaseMembrane):
    """
    告警管理器

    职责:
    1. 注册和管理告警规则
    2. 评估告警条件
    3. 发送告警通知
    4. 记录告警历史
    """

    def __init__(self) -> None:
        super().__init__()
        self._alerts: dict[str, Alert] = {}
        self._history: list[dict[str, Any]] = []
        self._callbacks: dict[AlertSeverity, list[Callable[[Alert], None]]] = {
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

    def evaluate_all(self, context: dict[str, Any]) -> list[Alert]:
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

    def register_callback(self, severity: AlertSeverity, callback: Callable[[Alert], None]) -> None:
        """注册告警回调"""
        self._callbacks[severity].append(callback)

    def _notify(self, alert: Alert) -> None:
        """发送告警通知"""
        callbacks = self._callbacks.get(alert.severity, [])
        for callback in callbacks:
            try:
                callback(alert)
            except (TypeError, ValueError, RuntimeError) as e:
                logger.error(f"告警通知失败：{e}")

    def _record_history(self, alert: Alert, context: dict[str, Any]) -> None:
        """记录告警历史"""
        self._history.append(
            {
                "name": alert.name,
                "severity": alert.severity.value,
                "triggered_at": alert.triggered_at.isoformat() if alert.triggered_at else None,
                "context": context,
            }
        )

        # 限制历史记录大小
        if len(self._history) > 1000:
            self._history = self._history[-500:]

    def get_active_alerts(self) -> list[Alert]:
        """获取活跃告警"""
        return [alert for alert in self._alerts.values() if alert.state == AlertState.FIRING]

    def get_history(self, limit: int = 100) -> list[dict[str, Any]]:
        """获取告警历史"""
        return self._history[-limit:]

    def get_status(self) -> dict[str, Any]:
        """获取告警管理器状态"""
        return {
            "total_alerts": len(self._alerts),
            "active_alerts": len(self.get_active_alerts()),
            "history_count": len(self._history),
        }


# 预定义告警规则


def create_critical_alerts() -> list[Alert]:
    """创建 P0 严重告警"""
    return [
        Alert(
            name="ServiceDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("service_up", True) is False,
            description="服务宕机",
            for_duration=60,
        ),
        Alert(
            name="DatabaseDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("database_up", True) is False,
            description="数据库不可用",
            for_duration=60,
        ),
        Alert(
            name="RedisDown",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("redis_up", True) is False,
            description="Redis 不可用",
            for_duration=60,
        ),
    ]


def create_warning_alerts() -> list[Alert]:
    """创建 P1 高优先级告警"""
    return [
        Alert(
            name="HighLatency",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("p99_latency", 0) > 5000,
            description="P99 延迟超过 5 秒",
            for_duration=300,
        ),
        Alert(
            name="HighErrorRate",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("error_rate", 0) > 0.05,
            description="错误率超过 5%",
            for_duration=300,
        ),
        Alert(
            name="HighCPU",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("cpu_percent", 0) > 80,
            description="CPU 使用率超过 80%",
            for_duration=300,
        ),
        Alert(
            name="HighMemory",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("memory_percent", 0) > 90,
            description="内存使用率超过 90%",
            for_duration=300,
        ),
    ]


def create_info_alerts() -> list[Alert]:
    """创建 P3 低优先级告警"""
    return [
        Alert(
            name="LowTestCoverage",
            severity=AlertSeverity.INFO,
            condition=lambda ctx: ctx.get("test_coverage", 100) < 80,
            description="测试覆盖率低于 80%",
            for_duration=3600,
        ),
        Alert(
            name="HighDebt",
            severity=AlertSeverity.INFO,
            condition=lambda ctx: ctx.get("tech_debt_count", 0) > 10,
            description="技术债务数量超过 10",
            for_duration=3600,
        ),
    ]


# ===========================================================================
# ImmunityGuard 集成 - 安全威胁告警
# ===========================================================================


class ThreatSeverity(Enum):
    """威胁严重程度映射"""

    TL0 = "info"  # 仅记录
    TL1 = "info"  # 日志
    TL2 = "warning"  # 警告
    TL3 = "error"  # 拦截
    TL4 = "critical"  # 阻止
    TL5 = "critical"  # 终止


@dataclass
class SecurityThreat:
    """安全威胁事件"""

    threat_id: str
    agent_id: str
    event: str
    args: tuple[Any, ...]
    threat_level: int
    action_taken: str
    timestamp: float


def create_security_threat_alerts() -> list[Alert]:
    """创建安全威胁告警规则"""
    return [
        Alert(
            name="SacredPathViolation",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("threat_type") == "SACRED_VIOLATION",
            description="神圣路径被篡改尝试",
            for_duration=0,
        ),
        Alert(
            name="RBACViolation",
            severity=AlertSeverity.ERROR,
            condition=lambda ctx: ctx.get("threat_type") == "RBAC_VIOLATION",
            description="RBAC 权限违规",
            for_duration=0,
        ),
        Alert(
            name="UnauthorizedSubprocess",
            severity=AlertSeverity.CRITICAL,
            condition=lambda ctx: ctx.get("threat_type") in ("subprocess.Popen", "os.system"),
            description="未授权的子进程执行",
            for_duration=0,
        ),
        Alert(
            name="UnauthorizedNetwork",
            severity=AlertSeverity.ERROR,
            condition=lambda ctx: ctx.get("threat_type") == "socket.connect",
            description="未授权的网络连接",
            for_duration=0,
        ),
        Alert(
            name="FileSystemTampering",
            severity=AlertSeverity.WARNING,
            condition=lambda ctx: ctx.get("threat_type", "").startswith("os.write"),
            description="文件系统篡改尝试",
            for_duration=0,
        ),
    ]


class ImmunityAlertBridge(BaseMembrane):
    """
    ImmunityGuard ↔ AlertManager 集成桥接

    职责:
    1. 监听 ImmunityGuard 的威胁事件
    2. 将威胁级别映射到告警严重程度
    3. 触发相应的告警通知
    4. 记录安全事件历史
    """

    def __init__(self, alert_manager: AlertManager):
        """
        初始化集成桥接

        Args:
            alert_manager: AlertManager 实例
        """
        super().__init__()
        self._alert_manager = alert_manager
        self._threat_history: list[SecurityThreat] = []
        self._agent_threat_counts: dict[str, int] = {}

        # 注册安全威胁告警规则
        for alert in create_security_threat_alerts():
            self._alert_manager.register_alert(alert)

        logger.info("ImmunityAlertBridge 已初始化")

    def on_threat_detected(
        self,
        agent_id: str,
        event: str,
        args: tuple[Any, ...],
        threat_level: int,
        action_taken: str,
    ) -> None:
        """
        威胁检测回调 - 由 ImmunityGuard 调用

        Args:
            agent_id: Agent ID
            event: 事件类型
            args: 事件参数
            threat_level: 威胁级别 (0-5)
            action_taken: 采取的行动
        """
        threat = SecurityThreat(
            threat_id=f"THREAT-{int(time.time())}-{agent_id[:4]}",
            agent_id=agent_id,
            event=event,
            args=args,
            threat_level=threat_level,
            action_taken=action_taken,
            timestamp=time.time(),
        )

        self._threat_history.append(threat)
        self._agent_threat_counts[agent_id] = self._agent_threat_counts.get(agent_id, 0) + 1

        # TL2 is "log only" in ImmunityGuard. Only escalate TL3+ into alert noise.
        if threat_level >= 3:
            self._trigger_security_alert(threat)

        # 记录指标
        self._record_threat_metrics(threat)

    def _trigger_security_alert(self, threat: SecurityThreat) -> None:
        """触发安全告警"""
        # 确定告警类型
        alert_name = self._classify_threat(threat)

        # 构造上下文
        context = {
            "threat_type": threat.event.split(":")[0] if ":" in threat.event else threat.event,
            "agent_id": threat.agent_id,
            "threat_level": threat.threat_level,
            "action_taken": threat.action_taken,
            "event_details": str(threat.args[:2]) if threat.args else "",
        }

        # 评估告警
        self._alert_manager.evaluate_all(context)

        logger.warning(
            f"安全威胁告警：{alert_name} Agent={threat.agent_id} TL={threat.threat_level}"
        )

    def _classify_threat(self, threat: SecurityThreat) -> str:
        """分类威胁类型"""
        event = threat.event

        if "SACRED_VIOLATION" in event:
            return "SacredPathViolation"
        elif "RBAC_VIOLATION" in event:
            return "RBACViolation"
        elif event in ("subprocess.Popen", "os.system", "os.exec"):
            return "UnauthorizedSubprocess"
        elif event == "socket.connect":
            return "UnauthorizedNetwork"
        elif "write" in event.lower() or "delete" in event.lower():
            return "FileSystemTampering"
        else:
            return "SecurityEvent"

    def _record_threat_metrics(self, threat: SecurityThreat) -> None:
        """记录威胁指标"""
        try:
            from .metrics_collector import MetricsCollector

            metrics = MetricsCollector()

            # 记录威胁数量
            metrics.record_metric(
                "security.threat.count",
                threat.threat_level,
                "counter",
                {
                    "agent_id": threat.agent_id,
                    "event_type": threat.event.split(":")[0]
                    if ":" in threat.event
                    else threat.event,
                },
            )

            # 记录 Agent 威胁评分
            agent_threats = self._agent_threat_counts.get(threat.agent_id, 0)
            metrics.record_metric(
                "security.agent.threat_score",
                agent_threats,
                "gauge",
                {"agent_id": threat.agent_id},
            )

        except (TypeError, ValueError, AttributeError) as e:
            logger.debug(f"记录威胁指标失败：{e}")

    def get_agent_threat_summary(self, agent_id: str) -> dict[str, Any]:
        """获取 Agent 威胁摘要"""
        agent_threats = [t for t in self._threat_history if t.agent_id == agent_id]

        if not agent_threats:
            return {"agent_id": agent_id, "total_threats": 0, "max_threat_level": 0}

        return {
            "agent_id": agent_id,
            "total_threats": len(agent_threats),
            "max_threat_level": max(t.threat_level for t in agent_threats),
            "avg_threat_level": sum(t.threat_level for t in agent_threats) / len(agent_threats),
            "recent_threats": [
                {
                    "threat_id": t.threat_id,
                    "event": t.event,
                    "threat_level": t.threat_level,
                    "timestamp": t.timestamp,
                }
                for t in agent_threats[-10:]
            ],
        }

    def get_threat_history(self, limit: int = 100) -> list[dict[str, Any]]:
        """获取威胁历史"""
        return [
            {
                "threat_id": t.threat_id,
                "agent_id": t.agent_id,
                "event": t.event,
                "threat_level": t.threat_level,
                "action_taken": t.action_taken,
                "timestamp": t.timestamp,
            }
            for t in self._threat_history[-limit:]
        ]

    def get_status(self) -> dict[str, Any]:
        """获取桥接状态"""
        return {
            "total_threats": len(self._threat_history),
            "unique_agents": len(self._agent_threat_counts),
            "active_alerts": len(self._alert_manager.get_active_alerts()),
            "threat_history_count": len(self._threat_history),
        }


# 需要导入 time 用于 threat_id 生成
import time

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass
