from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Event Router ≡ Router
# 内涵 ≝ {Event, Router}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EventRouter)}
# 功能 ⊢ {Event_Router, Init_Event, Validate_Router}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L3
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: nucleus/Z-Microkernel/AGENTS.md
Keywords: [event, router, subscription, DLQ, dead-letter]
Summary: EventRouter - centralized event subscription management with DLQ support.
---

EventRouter - 事件路由器，统一管理事件订阅和路由

功能:
1. 中心化订阅注册
2. 事件流监控
3. 死信队列 (DLQ)
4. 动态路由配置
"""


import hashlib
import json
import logging
import time
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from threading import Lock
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventBus,
    EventType,
)

_log = logging.getLogger(__name__)


@dataclass
class SubscriptionRule:
    """订阅规则"""
    event_type: EventType
    handler: Callable[[BosEvent], Any]
    description: str
    enabled: bool = True
    created_at: float = field(default_factory=time.time)


@dataclass
class DeadLetter:
    """死信记录"""
    dlq_id: str
    original_event: BosEvent
    failed_handler: str
    error: str
    created_at: float
    retry_count: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "dlq_id": self.dlq_id,
            "original_event": {
                "id": self.original_event.id,
                "event_type": self.original_event.event_type.value,
                "source": self.original_event.source,
                "target": self.original_event.target,
                "payload": self.original_event.payload,
                "trace_id": self.original_event.trace_id,
                "timestamp": self.original_event.timestamp.isoformat(),
            },
            "failed_handler": self.failed_handler,
            "error": self.error,
            "created_at": self.created_at,
            "retry_count": self.retry_count,
        }


class EventRouter:
    """事件路由器 - 中心化事件订阅管理"""

    _instance: EventRouter | None = None
    _lock: Lock = Lock()

    def __new__(cls) -> EventRouter:
        with cls._lock:
            if cls._instance is None:
                cls._instance = super().__new__(cls)
            return cls._instance

    def __init__(self) -> None:
        if hasattr(self, "_initialized"):
            return

        self._initialized = True
        self._rules: dict[EventType, list[SubscriptionRule]] = {}
        self._dlq: list[DeadLetter] = []
        self._dlq_lock = Lock()
        self._stats: dict[str, int] = defaultdict(int)
        self._stats_lock = Lock()

        # 死信队列持久化路径
        self._dlq_path = PathResolver.get_runtime_dir() / "dlq"
        self._dlq_path.mkdir(parents=True, exist_ok=True)

        _log.info("[EventRouter] Initialized")

    # ── 订阅管理 ─────────────────────────────────────────────────────────────

    def register(
        self,
        event_type: EventType,
        handler: Callable[[BosEvent], Any],
        description: str = "",
    ) -> None:
        """注册事件订阅规则"""
        rule = SubscriptionRule(
            event_type=event_type,
            handler=handler,
            description=description,
        )

        with self._lock:
            if event_type not in self._rules:
                self._rules[event_type] = []
            self._rules[event_type].append(rule)

        # 同时订阅到 EventBus
        event_bus = EventBus()
        event_bus.subscribe(event_type, self._create_router_handler(rule))

        _log.info(
            "[EventRouter] Registered handler for %s: %s",
            event_type.value,
            description,
        )

    def _create_router_handler(
        self,
        rule: SubscriptionRule,
    ) -> Callable[[BosEvent], Any]:
        """Create a wrapped event handler with error handling and DLQ support.

        The returned handler checks that the subscription rule is enabled
        before invoking the registered handler. On success it records the
        outcome in statistics. On exception it records the failure and
        forwards the event to the dead-letter queue.

        Args:
            rule: The SubscriptionRule containing the target event type
                and the user-defined handler callable.

        Returns:
            A callable that accepts a BosEvent, applies the rule's handler,
            and routes failures to the DLQ.
        """

        def router_handler(event: BosEvent) -> Any:
            if not rule.enabled:
                return None

            try:
                result = rule.handler(event)
                self._record_success(rule.event_type)
                return result
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.exception(
                    "[EventRouter] Handler failed for %s: %s",
                    rule.event_type.value,
                    e,
                )
                self._record_failure(rule.event_type)
                self._send_to_dlq(event, rule, str(e))

        return router_handler

    def unregister(self, event_type: EventType, handler: Callable[[BosEvent], Any]) -> bool:
        """取消注册事件订阅规则，并从 EventBus 取消订阅"""
        with self._lock:
            if event_type not in self._rules:
                return False
            for i, rule in enumerate(self._rules[event_type]):
                if rule.handler == handler:
                    # 从 EventBus 取消订阅
                    event_bus = EventBus()
                    event_bus.unsubscribe(event_type, self._create_router_handler(rule))
                    # 从规则列表移除
                    self._rules[event_type].pop(i)
                    return True
        return False

    def unsubscribe(self, event_type: EventType, handler: Callable[[BosEvent], Any]) -> bool:
        """显式取消事件订阅（从 EventBus 移除）"""
        return self.unregister(event_type, handler)

    def enable(self, event_type: EventType, description: str) -> None:
        """启用订阅规则"""
        with self._lock:
            if event_type in self._rules:
                for rule in self._rules[event_type]:
                    if rule.description == description:
                        rule.enabled = True

    def disable(self, event_type: EventType, description: str) -> None:
        """禁用订阅规则"""
        with self._lock:
            if event_type in self._rules:
                for rule in self._rules[event_type]:
                    if rule.description == description:
                        rule.enabled = False

    # ── 死信队列 ─────────────────────────────────────────────────────────────

    def _send_to_dlq(
        self,
        event: BosEvent,
        rule: SubscriptionRule,
        error: str,
    ) -> None:
        """发送失败事件到死信队列"""
        dlq_id = f"dlq-{hashlib.sha256(event.id.encode()).hexdigest()[:12]}"

        dead_letter = DeadLetter(
            dlq_id=dlq_id,
            original_event=event,
            failed_handler=rule.description,
            error=error,
            created_at=time.time(),
        )

        with self._dlq_lock:
            self._dlq.append(dead_letter)
            self._persist_dlq(dead_letter)

        _log.warning(
            "[EventRouter] Event sent to DLQ: %s, error: %s",
            dlq_id,
            error,
        )

    def _persist_dlq(self, dead_letter: DeadLetter) -> None:
        """持久化死信到磁盘"""
        dlq_file = self._dlq_path / f"{dead_letter.dlq_id}.json"
        try:
            with open(dlq_file, "w") as f:
                json.dump(dead_letter.to_dict(), f)
        except (OSError, TypeError, ValueError) as e:
            _log.error(
                "[EventRouter] Failed to persist DLQ entry %s: %s",
                dead_letter.dlq_id,
                e,
            )

    def get_dlq(self) -> list[DeadLetter]:
        """获取所有死信"""
        with self._dlq_lock:
            return list(self._dlq)

    def get_dlq_size(self) -> int:
        """获取死信队列大小"""
        with self._dlq_lock:
            return len(self._dlq)

    def retry_dlq(self, dlq_id: str) -> bool:
        """重试死信队列中的事件"""
        with self._dlq_lock:
            for i, dl in enumerate(self._dlq):
                if dl.dlq_id == dlq_id:
                    dl.retry_count += 1
                    # 重新发布事件
                    event_bus = EventBus()
                    event_bus.publish_sync(dl.original_event)
                    # 从内存队列移除（磁盘保留）
                    self._dlq.pop(i)
                    return True
        return False

    def clear_dlq(self) -> int:
        """清空内存中的 DLQ（不清磁盘）"""
        with self._dlq_lock:
            count = len(self._dlq)
            self._dlq.clear()
            return count

    def _load_dlq_from_disk(self) -> None:
        """从磁盘加载死信（启动时调用）"""
        with self._dlq_lock:
            for dlq_file in self._dlq_path.glob("dlq-*.json"):
                try:
                    with open(dlq_file) as f:
                        data = json.load(f)
                    # 重建 BosEvent
                    event_data = data["original_event"]
                    event = BosEvent(
                        event_type=EventType(event_data["event_type"]),
                        source=event_data["source"],
                        target=event_data.get("target"),
                        payload=event_data.get("payload", {}),
                        trace_id=event_data.get("trace_id"),
                    )
                    # BosEvent.__post_init__ 可能覆盖 id，手动设置
                    event.id = event_data["id"]

                    dl = DeadLetter(
                        dlq_id=data["dlq_id"],
                        original_event=event,
                        failed_handler=data["failed_handler"],
                        error=data["error"],
                        created_at=data["created_at"],
                        retry_count=data.get("retry_count", 0),
                    )
                    self._dlq.append(dl)
                except (KeyError, OSError, TypeError, ValueError) as e:
                    _log.warning("[EventRouter] Failed to load DLQ file %s: %s", dlq_file, e)

    # ── 统计 ─────────────────────────────────────────────────────────────────

    def _record_success(self, event_type: EventType) -> None:
        with self._stats_lock:
            self._stats[f"{event_type.value}_success"] += 1

    def _record_failure(self, event_type: EventType) -> None:
        with self._stats_lock:
            self._stats[f"{event_type.value}_failure"] += 1

    def get_stats(self) -> dict[str, Any]:
        """获取路由统计"""
        with self._stats_lock:
            stats = dict(self._stats)

        with self._dlq_lock:
            stats["dlq_size"] = len(self._dlq)

        with self._lock:
            stats["total_subscriptions"] = sum(
                len(rules) for rules in self._rules.values()
            )
            stats["event_types_with_subscribers"] = len(self._rules)

        return stats

    def reset_stats(self) -> None:
        """重置统计"""
        with self._stats_lock:
            self._stats.clear()

    def get_subscriptions(self) -> dict[str, int]:
        """获取所有订阅统计"""
        with self._lock:
            return {
                et.value: len(rules)
                for et, rules in self._rules.items()
            }


# ---------------------------------------------------------------------------
# 全局单例访问
# ---------------------------------------------------------------------------

def get_event_router() -> EventRouter:
    return EventRouter()  # Returns the __new__ singleton


def reset_event_router() -> None:
    """重置 EventRouter 单例（主要用于测试）"""
    EventRouter._instance = None
    _log.info("[EventRouter] Singleton reset")
