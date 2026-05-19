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
# Threat Response ≡ Module
# 内涵 ≝ {Threat, Response}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ThreatResponse)}
# 功能 ⊢ {Threat_Response, Init_Threat, Validate_Response}
# =============================================================================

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

    # 威胁等级排序（用于 highest_level 计算）
    _LEVEL_RANK: dict[str, int] = {"low": 1, "medium": 2, "high": 3, "critical": 4}

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/threat_response.py")
        self._response_count: dict[str, int] = {}
        self._source_threat_history: dict[str, list[str]] = {}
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

        # 记录响应次数（按策略）
        self._response_count[strategy] = self._response_count.get(strategy, 0) + 1

        # 记录每个来源的威胁历史（用于 get_threat_score）
        source_id = event.payload.get("source_id", event.payload.get("source", "unknown"))
        if source_id not in self._source_threat_history:
            self._source_threat_history[source_id] = []
        self._source_threat_history[source_id].append(threat_level)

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

    def get_threat_score(self, source_id: str) -> dict[str, Any]:
        """返回指定来源的威胁评分摘要。

        Args:
            source_id: 威胁来源标识符（与 event.payload["source_id"] 对应）

        Returns:
            包含以下字段的字典：
            - response_count: 该来源触发响应的总次数
            - highest_level: 历史最高威胁等级（"low"/"medium"/"high"/"critical"）
            - level_breakdown: 各等级出现次数 dict
            - dominant_strategy: 最高等级对应的响应策略
        """
        history = self._source_threat_history.get(source_id, [])
        if not history:
            return {
                "source_id": source_id,
                "response_count": 0,
                "highest_level": None,
                "level_breakdown": {},
                "dominant_strategy": None,
            }

        level_breakdown: dict[str, int] = {}
        for level in history:
            level_breakdown[level] = level_breakdown.get(level, 0) + 1

        highest_level = max(history, key=lambda lvl: self._LEVEL_RANK.get(lvl, 0))
        dominant_strategy = self.RESPONSE_STRATEGIES.get(highest_level, "log_only")

        return {
            "source_id": source_id,
            "response_count": len(history),
            "highest_level": highest_level,
            "level_breakdown": level_breakdown,
            "dominant_strategy": dominant_strategy,
        }

    def top_threat_sources(self, n: int = 5) -> list[dict[str, Any]]:
        """返回威胁评分最高的前 N 个来源，按 (highest_level_rank, response_count) 降序排列。

        Args:
            n: 返回的来源数量，默认 5。

        Returns:
            最多 n 个 get_threat_score() 结果的列表，已排序。
        """
        all_sources = list(self._source_threat_history.keys())
        scored = [self.get_threat_score(src) for src in all_sources]
        scored.sort(
            key=lambda s: (
                self._LEVEL_RANK.get(s["highest_level"] or "", 0),
                s["response_count"],
            ),
            reverse=True,
        )
        return scored[:n]
