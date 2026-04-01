"""
---
domain: D-Immunity
layer: organ
status: active
Version: 1.0.0
Owner: '@Copilot'
Summary: ThreatResponseHandler - subscribes to THREAT_DETECTED and executes response strategies.
---

威胁响应处理器 - 订阅 THREAT_DETECTED 事件，根据严重等级执行响应策略
"""

from __future__ import annotations

import logging
import uuid
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventBus,
    EventType,
)

_log = logging.getLogger(__name__)

__all__ = ["ThreatResponseHandler"]


class ThreatResponseHandler(BaseMembrane):
    """威胁响应处理器 - 订阅 THREAT_DETECTED 事件"""

    _instance: ThreatResponseHandler | None = None

    # 威胁响应策略映射
    RESPONSE_STRATEGIES: dict[str, str] = {
        "low": "log_only",
        "medium": "alert_and_log",
        "high": "block_and_alert",
        "critical": "isolate_and_block",
    }

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/threat_response.py")
        self._response_count: dict[str, int] = {}
        self._setup_subscriptions()

    @classmethod
    def get_instance(cls) -> ThreatResponseHandler:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _setup_subscriptions(self) -> None:
        """订阅威胁检测事件"""
        event_bus = EventBus()
        event_bus.subscribe(
            EventType.THREAT_DETECTED,
            self._on_threat_detected,
        )
        _log.info("[ThreatResponseHandler] Subscribed to THREAT_DETECTED events")

    def _on_threat_detected(self, event: BosEvent) -> None:
        """处理威胁检测事件"""
        threat_level = event.payload.get("severity", "low")
        strategy = self.RESPONSE_STRATEGIES.get(threat_level, "log_only")

        # 记录响应次数
        self._response_count[strategy] = self._response_count.get(strategy, 0) + 1

        _log.warning(
            "[ThreatResponseHandler] Threat detected: level=%s, strategy=%s, payload=%s",
            threat_level,
            strategy,
            event.payload,
        )

        # 执行响应策略
        if strategy == "block_and_alert":
            self._block_threat_source(event.payload)
            self._send_alert(event)
        elif strategy == "alert_and_log":
            self._send_alert(event)
        elif strategy == "isolate_and_block":
            self._block_threat_source(event.payload)
            self._isolate_and_block(event.payload)
            self._send_alert(event, severity="critical")

        # 发布响应事件
        self._publish_response_event(event, strategy)

    def _block_threat_source(self, payload: dict[str, Any]) -> None:
        """阻止威胁源"""
        source_id = payload.get("source_id", payload.get("source", "unknown"))
        threat_type = payload.get("type", "unknown")

        _log.warning(
            "[ThreatResponseHandler] Blocking threat source: %s (type: %s)",
            source_id,
            threat_type,
        )

        # 尝试使用现有的安全组件
        try:
            from organs.D_Immunity.organs.immunity_guard import ImmunityGuard

            guard = ImmunityGuard()
            guard.block_source(source_id)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("[ThreatResponseHandler] Security operation failed (ImmunityGuard): %s", e)

    def _isolate_and_block(self, payload: dict[str, Any]) -> None:
        """隔离并阻止威胁"""
        source_id = payload.get("source_id", payload.get("source", "unknown"))
        trace_id = payload.get("trace_id")

        _log.critical(
            "[ThreatResponseHandler] Isolating threat source: %s (trace: %s)",
            source_id,
            trace_id,
        )

        # 尝试使用 TraceAnalyzer 进行隔离
        try:
            from organs.D_Immunity.organs.trace_analyzer import TraceAnalyzer

            if trace_id:
                TraceAnalyzer().quarantine(trace_id)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error("[ThreatResponseHandler] Security operation failed (quarantine): %s", e)

    def _send_alert(self, event: BosEvent, severity: str = "warning") -> None:
        """发送安全告警"""
        alert_payload = {
            "alert_id": str(uuid.uuid4()),
            "source": "ThreatResponseHandler",
            "severity": severity,
            "threat_event": event.payload,
            "trace_id": event.trace_id,
        }

        _log.warning(
            "[ThreatResponseHandler] ALERT: severity=%s, event=%s",
            severity,
            event.payload,
        )

        # 发布告警事件
        try:
            from nucleus.Z_Microkernel.organs.event_bus import BosEvent

            event_bus = EventBus()
            alert_event = BosEvent(
                event_type=EventType.ALERT_TRIGGERED,
                source="threat_response_handler",
                target="monitoring",
                payload=alert_payload,
                trace_id=event.trace_id,
            )
            event_bus.publish_sync(alert_event)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[ThreatResponseHandler] Could not publish alert event: %s", e)

    def _publish_response_event(self, event: BosEvent, strategy: str) -> None:
        """发布响应完成事件"""
        try:
            from nucleus.Z_Microkernel.organs.event_bus import BosEvent

            event_bus = EventBus()
            response_event = BosEvent(
                event_type=EventType.AUDIT_LOGGED,
                source="threat_response_handler",
                payload={
                    "original_event": event.payload,
                    "strategy_executed": strategy,
                    "trace_id": event.trace_id,
                },
                trace_id=event.trace_id,
            )
            event_bus.publish_sync(response_event)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[ThreatResponseHandler] Could not publish response event: %s", e)

    def get_response_summary(self) -> dict[str, int]:
        """获取响应统计"""
        return dict(self._response_count)
