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
# Event Bus ≡ Module
# 内涵 ≝ {Event, Bus}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EventBus)}
# 功能 ⊢ {Event_Bus, Init_Event, Validate_Bus}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L2
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: nucleus/Z-Microkernel/AGENTS.md
Keywords: [event, pubsub, decoupling, cross-organ, message-bus]
---

# B-OS 事件总线 (EventBus)

跨域通信解耦基础设施，支持发布/订阅模式，解耦器官间直接依赖。

## 与 EventStore 的区别

- **EventBus**: 轻量级、内存中、实时 pub/sub，用于运行时跨域通信
- **EventStore**: 持久化存储、审计回放、事件溯源，用于事件持久化

## 使用示例

```python
from nucleus.Z_Microkernel.organs.event_bus import get_event_bus, EventType, BosEvent

# 订阅事件
async def on_memory_written(event: BosEvent):
    print(f"Memory written: {event.payload}")

get_event_bus().subscribe(EventType.MEMORY_WRITTEN, on_memory_written)

# 发布事件
await get_event_bus().publish(BosEvent(
    event_type=EventType.MEMORY_WRITTEN,
    source="gateway",
    target="memory",
    payload={"key": "test", "value": "hello"}
))
```
"""


import asyncio
import logging
import uuid
from collections import defaultdict
from collections.abc import Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)


class EventType(Enum):
    """B-OS 核心事件类型枚举"""

    # 🧠 记忆域
    MEMORY_WRITTEN = "memory.written"
    MEMORY_READ = "memory.read"
    MEMORY_EXPIRED = "memory.expired"
    MEMORY_CONSOLIDATED = "memory.consolidated"
    MEMORY_FORGOTTEN = "memory.forgotten"
    MEMORY_SYNC_REQUESTED = "memory.sync.requested"

    # ⚙️ 执行域
    TASK_SUBMITTED = "task.submitted"
    TASK_CREATED = "task.created"
    TASK_STARTED = "task.started"
    TASK_COMPLETED = "task.completed"
    TASK_FAILED = "task.failed"
    TASK_CANCELLED = "task.cancelled"

    # 💰 经济域
    ENERGY_CHARGED = "energy.charged"
    ENERGY_DEBITED = "energy.debited"
    ENERGY_CRISIS = "energy.crisis"
    ENERGY_LOW_WARNING = "energy.low_warning"

    # 🧹 排泄域
    DISTILLATION_REQUESTED = "distillation.requested"
    DISTILLATION_COMPLETED = "distillation.completed"
    GC_TRIGGERED = "gc.triggered"
    ARCHIVE_COMPLETED = "archive.completed"

    # 📊 监控域
    METRIC_RECORDED = "metric.recorded"
    ALERT_TRIGGERED = "alert.triggered"
    SLO_BREACH = "slo.breach"

    # 🛡️ 安全域
    THREAT_DETECTED = "threat.detected"
    PERMISSION_DENIED = "permission.denied"
    AUDIT_LOGGED = "audit.logged"

    # 🌱 创世域
    ORGAN_REGISTERED = "organ.registered"
    ORGAN_INCUBATED = "organ.incubated"
    EVOLUTION_PROPOSED = "evolution.proposed"
    EVOLUTION_APPLIED = "evolution.applied"

    # 🌾 收获域
    HARVEST_COMPLETED = "harvest.completed"
    FINDING_INGESTED = "finding.ingested"

    # 📝 D-Logos 文档域
    DOC_BEFORE_UPDATE = "doc.before_update"
    DOC_AFTER_UPDATE = "doc.after_update"

    # 🔄 系统域
    SYSTEM_STARTED = "system.started"
    SYSTEM_SHUTDOWN = "system.shutdown"
    CONFIG_CHANGED = "config.changed"
    MODULE_RELOADED = "system.module_reloaded"


@dataclass
class BosEvent:
    """B-OS 跨域事件"""

    event_type: EventType
    source: str  # 事件来源域 (如 "gateway", "memory", "execution")
    target: str | None = None  # 目标域，None 表示广播
    payload: dict[str, Any] = field(default_factory=dict)
    trace_id: str | None = None  # 跨域追踪 ID
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))

    # 内部字段
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        if self.trace_id is None:
            self.trace_id = f"{self.source}-{self.id[:8]}"

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "event_type": self.event_type.value,
            "source": self.source,
            "target": self.target,
            "payload": self.payload,
            "trace_id": self.trace_id,
            "timestamp": self.timestamp.isoformat(),
        }


# 事件处理器类型
EventHandler = Callable[[BosEvent], Any]
AsyncEventHandler = Callable[[BosEvent], Any]


class EventBus:
    """B-OS 事件总线 - 解耦跨域通信

    特性:
    - 单例模式，确保全局唯一
    - 支持同步/异步处理器混合
    - 支持通配符订阅
    - 优雅降级（处理器异常不阻断其他处理器）
    """

    # 类属性声明 (Pyright 需要)
    _instance: EventBus | None = None
    _subscribers: dict[EventType, list[EventHandler]]
    _async_subscribers: dict[EventType, list[AsyncEventHandler]]
    _wildcard_subscribers: list[tuple[str, EventHandler]]
    _event_queue: asyncio.Queue
    _running: bool
    _processor_task: asyncio.Task | None
    _lock: asyncio.Lock

    def __new__(cls) -> EventBus:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # 初始化实例属性
            cls._instance._subscribers = defaultdict(list)
            cls._instance._async_subscribers = defaultdict(list)
            cls._instance._wildcard_subscribers = []
            cls._instance._event_queue = asyncio.Queue(maxsize=1000)
            cls._instance._running = False
            cls._instance._processor_task = None
            cls._instance._lock = asyncio.Lock()
            _log.info("[EventBus] Singleton instance created")
        return cls._instance

    @asynccontextmanager
    async def lifecycle(self):
        """生命周期管理器"""
        async with self._lock:
            if not self._running:
                self._running = True
                self._processor_task = asyncio.create_task(self._process_events())
                _log.info("[EventBus] Started event processor")
        yield
        async with self._lock:
            self._running = False
            if self._processor_task:
                self._processor_task.cancel()
                try:
                    await self._processor_task
                except asyncio.CancelledError:
                    pass
            _log.info("[EventBus] Stopped event processor")

    async def _process_events(self):
        """异步事件处理器"""
        while self._running:
            try:
                event = await asyncio.wait_for(self._event_queue.get(), timeout=1.0)
                await self._dispatch_event(event)
            except TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.error("[EventBus] Error processing event: %s", e)

    async def _dispatch_event(self, event: BosEvent):
        """分发事件到所有订阅者"""
        # 1. 按事件类型分发
        handlers = self._subscribers.get(event.event_type, [])
        async_handlers = self._async_subscribers.get(event.event_type, [])

        # 2. 同步处理器
        for handler in handlers:
            try:
                result = handler(event)
                if asyncio.iscoroutine(result):
                    await result
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.warning(
                    "[EventBus] Handler error for %s: %s",
                    event.event_type.value,
                    e,
                )

        # 3. 异步处理器
        for handler in async_handlers:
            try:
                await handler(event)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.warning(
                    "[EventBus] Async handler error for %s: %s",
                    event.event_type.value,
                    e,
                )

        # 4. 通配符订阅（target 为 None 或匹配）
        for target_pattern, handler in self._wildcard_subscribers:
            if event.target is None or target_pattern == "*" or event.target == target_pattern:
                try:
                    result = handler(event)
                    if asyncio.iscoroutine(result):
                        await result
                except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                    _log.warning("[EventBus] Wildcard handler error: %s", e)

    def subscribe(
        self,
        event_type: EventType,
        handler: EventHandler,
    ) -> None:
        """订阅同步事件

        Args:
            event_type: 事件类型
            handler: 同步处理器函数
        """
        self._subscribers[event_type].append(handler)
        _log.debug(
            "[EventBus] Subscribed sync handler to %s (total: %d)",
            event_type.value,
            len(self._subscribers[event_type]),
        )

    def subscribe_async(
        self,
        event_type: EventType,
        handler: AsyncEventHandler,
    ) -> None:
        """订阅异步事件

        Args:
            event_type: 事件类型
            handler: 异步处理器函数 (async def)
        """
        self._async_subscribers[event_type].append(handler)
        _log.debug(
            "[EventBus] Subscribed async handler to %s (total: %d)",
            event_type.value,
            len(self._async_subscribers[event_type]),
        )

    def subscribe_wildcard(
        self,
        target_pattern: str,
        handler: EventHandler,
    ) -> None:
        """订阅所有目标域的事件（通配符）

        Args:
            target_pattern: 目标域模式 ("*" 匹配所有, 或具体域如 "memory")
            handler: 处理器函数
        """
        self._wildcard_subscribers.append((target_pattern, handler))
        _log.debug(
            "[EventBus] Subscribed wildcard handler to '%s'",
            target_pattern,
        )

    def unsubscribe(
        self,
        event_type: EventType,
        handler: EventHandler,
    ) -> bool:
        """取消订阅（同步处理器）

        Args:
            event_type: 事件类型
            handler: 要移除的处理器

        Returns:
            是否成功移除
        """
        if handler in self._subscribers[event_type]:
            self._subscribers[event_type].remove(handler)
            _log.debug("[EventBus] Unsubscribed handler from %s", event_type.value)
            return True
        return False

    def unsubscribe_async(
        self,
        event_type: EventType,
        handler: AsyncEventHandler,
    ) -> bool:
        """取消订阅（异步处理器）

        Args:
            event_type: 事件类型
            handler: 要移除的异步处理器

        Returns:
            是否成功移除
        """
        if handler in self._async_subscribers[event_type]:
            self._async_subscribers[event_type].remove(handler)
            _log.debug("[EventBus] Unsubscribed async handler from %s", event_type.value)
            return True
        return False

    def unsubscribe_wildcard(
        self,
        target_pattern: str,
        handler: EventHandler,
    ) -> bool:
        """取消订阅（通配符处理器）

        Args:
            target_pattern: 目标域模式
            handler: 要移除的处理器

        Returns:
            是否成功移除
        """
        entry = (target_pattern, handler)
        if entry in self._wildcard_subscribers:
            self._wildcard_subscribers.remove(entry)
            _log.debug("[EventBus] Unsubscribed wildcard handler from '%s'", target_pattern)
            return True
        return False

    async def publish(self, event: BosEvent) -> None:
        """发布事件（异步）

        Args:
            event: 要发布的事件
        """
        _log.debug(
            "[EventBus] Publishing %s from %s to %s",
            event.event_type.value,
            event.source,
            event.target or "broadcast",
        )
        await self._event_queue.put(event)

    def publish_sync(self, event: BosEvent) -> None:
        """发布事件（同步，直接处理）

        Args:
            event: 要发布的事件
        """
        _log.debug(
            "[EventBus] Publishing sync %s from %s",
            event.event_type.value,
            event.source,
        )
        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            asyncio.run(self._dispatch_event(event))
            return

        loop.create_task(self._dispatch_event(event))

    def get_subscriber_count(self, event_type: EventType) -> dict[str, int]:
        """获取订阅者统计

        Returns:
            包含同步/异步/通配符订阅者数量的字典
        """
        return {
            "sync": len(self._subscribers.get(event_type, [])),
            "async": len(self._async_subscribers.get(event_type, [])),
            "wildcard": len(self._wildcard_subscribers),
        }

    def clear_all_subscribers(self) -> None:
        """清除所有订阅者（用于测试）"""
        self._subscribers.clear()
        self._async_subscribers.clear()
        self._wildcard_subscribers.clear()
        _log.info("[EventBus] All subscribers cleared")


# ---------------------------------------------------------------------------
# 全局单例访问
# ---------------------------------------------------------------------------

def get_event_bus() -> EventBus:
    return EventBus()  # Returns the __new__ singleton


def reset_event_bus() -> None:
    """重置 EventBus 单例（主要用于测试）"""
    bus = EventBus()
    bus.clear_all_subscribers()
    EventBus._instance = None
    _log.info("[EventBus] Singleton reset")


# ---------------------------------------------------------------------------
# 便捷函数
# ---------------------------------------------------------------------------

async def publish_event(
    event_type: EventType,
    source: str,
    payload: dict[str, Any] | None = None,
    target: str | None = None,
    trace_id: str | None = None,
) -> None:
    """便捷函数：发布事件

    Args:
        event_type: 事件类型
        source: 来源域
        payload: 事件载荷
        target: 目标域（可选）
        trace_id: 追踪 ID（可选）
    """
    event = BosEvent(
        event_type=event_type,
        source=source,
        target=target,
        payload=payload or {},
        trace_id=trace_id,
    )
    await get_event_bus().publish(event)
