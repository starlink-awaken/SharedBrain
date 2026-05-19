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
# Sync Event Bus ≡ Module
# 内涵 ≝ {Sync, Event, Bus}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SyncEventBus)}
# 功能 ⊢ {Sync_Event, Event_Bus, Bus_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# version: 1.0.0
# ---
"""
Knowledge Sync Event Bus — 知识同步事件总线

提供实时知识变更的发布-订阅机制，连接KnowledgeStore、FactGraph和Workers。

核心特性：
- 异步事件发布，不阻塞主流程
- 有界队列防止内存溢出
- 订阅者隔离，单个失败不影响其他
- 线程安全，支持并发订阅
"""


import asyncio
import logging
import threading
import time
from dataclasses import dataclass
from typing import Any

_log = logging.getLogger(__name__)
_EVENT_BUS_EXCEPTIONS = (AttributeError, OSError, RuntimeError, TypeError, ValueError)


# =============================================================================
# 导入事件类型和订阅者
# =============================================================================

from .events import (
    KnowledgeCreatedEvent,
    KnowledgeDeletedEvent,
    KnowledgeEvent,
    KnowledgeUpdatedEvent,
)
from .subscribers import IKnowledgeSubscriber, SubscriberRegistry

# =============================================================================
# 配置常量
# =============================================================================

class EventBusConfig:
    """事件总线配置"""

    # 队列大小限制
    MAX_QUEUE_SIZE: int = 1000

    # 最大订阅者数量
    MAX_SUBSCRIBERS: int = 50

    # 事件发布超时（秒）
    PUBLISH_TIMEOUT: float = 1.0

    # 批量处理配置
    BATCH_SIZE: int = 100
    BATCH_TIMEOUT: float = 1.0  # 秒

    # 重试配置
    MAX_RETRY_COUNT: int = 3
    RETRY_DELAY_MS: int = 100


# =============================================================================
# 事件统计
# =============================================================================

@dataclass
class EventStats:
    """事件统计"""
    published_count: int = 0
    delivered_count: int = 0
    failed_count: int = 0
    dropped_count: int = 0
    last_event_time: float = 0.0
    last_event_type: str = ""


# =============================================================================
# KnowledgeSyncEventBus
# =============================================================================

class KnowledgeSyncEventBus:
    """
    知识同步事件总线

    单例模式，提供进程级的事件发布和订阅服务。

    使用示例：
        bus = KnowledgeSyncEventBus.get_instance()

        # 发布事件
        await bus.publish_knowledge_created(item_id=1, uri="...", title="...", quality_score=0.8)

        # 订阅事件
        class MySubscriber(BaseSubscriber):
            async def on_knowledge_created(self, event):
                print(f"New knowledge: {event.payload['title']}")

        bus.subscribe(MySubscriber("my_sub"))
    """

    # 单例状态
    _instance: KnowledgeSyncEventBus | None = None
    _class_lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._registry = SubscriberRegistry()
        self._event_queue: asyncio.Queue | None = None
        self._stats = EventStats()
        self._running = False
        self._worker_task: asyncio.Task | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        # 监控指标集成（延迟导入避免循环依赖）
        self._metrics: Any | None = None

    # -------------------------------------------------------------------------
    # 单例工厂
    # -------------------------------------------------------------------------

    @classmethod
    def get_instance(cls) -> KnowledgeSyncEventBus:
        """获取单例实例"""
        if cls._instance is None:
            with cls._class_lock:
                if cls._instance is None:
                    cls._instance = cls()
                    _log.info("KnowledgeSyncEventBus singleton created")
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """
        重置单例（仅用于测试）

        .. warning::
            不要在生产代码中调用
        """
        with cls._class_lock:
            if cls._instance is not None:
                cls._instance.shutdown()
            cls._instance = None

    # -------------------------------------------------------------------------
    # 生命周期管理
    # -------------------------------------------------------------------------

    def start(self, loop: asyncio.AbstractEventLoop | None = None) -> None:
        """
        启动事件总线

        Args:
            loop: 事件循环，如果为None则自动获取
        """
        with self._lock:
            if self._running:
                _log.warning("KnowledgeSyncEventBus already running")
                return

            self._loop = loop or asyncio.get_event_loop()
            self._event_queue = asyncio.Queue(maxsize=EventBusConfig.MAX_QUEUE_SIZE)
            self._running = True

            # 启动处理协程
            self._worker_task = self._loop.create_task(self._process_events())

            # 初始化监控指标发布器（延迟导入）
            try:
                from .eventbus_metrics import get_eventbus_metrics
                self._metrics = get_eventbus_metrics()
                _log.info("EventBus metrics initialized")
            except ImportError:
                _log.debug("EventBus metrics not available")

            _log.info("KnowledgeSyncEventBus started")

    def shutdown(self) -> None:
        """关闭事件总线"""
        with self._lock:
            if not self._running:
                return

            self._running = False

            # 取消工作协程
            if self._worker_task and not self._worker_task.done():
                self._worker_task.cancel()

            # 清空队列
            if self._event_queue:
                while not self._event_queue.empty():
                    try:
                        self._event_queue.get_nowait()
                    except asyncio.QueueEmpty:
                        break

            _log.info("KnowledgeSyncEventBus shutdown")

    # -------------------------------------------------------------------------
    # 发布API
    # -------------------------------------------------------------------------

    async def publish_knowledge_created(
        self,
        item_id: int,
        uri: str,
        title: str,
        quality_score: float,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """
        发布知识创建事件

        Args:
            item_id: 知识条目ID
            uri: 资源URI
            title: 标题
            quality_score: 质量分数
            metadata: 元数据

        Returns:
            事件ID
        """
        event = KnowledgeCreatedEvent(
            item_id=item_id,
            uri=uri,
            title=title,
            quality_score=quality_score,
            metadata=metadata,
        )
        await self._publish(event)
        return event.event_id

    async def publish_knowledge_updated(
        self,
        item_id: int,
        uri: str,
        title: str,
        quality_score: float,
        changes: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        """
        发布知识更新事件

        Args:
            item_id: 知识条目ID
            uri: 资源URI
            title: 标题
            quality_score: 质量分数
            changes: 变更内容
            metadata: 元数据

        Returns:
            事件ID
        """
        event = KnowledgeUpdatedEvent(
            item_id=item_id,
            uri=uri,
            title=title,
            quality_score=quality_score,
            changes=changes,
            metadata=metadata,
        )
        await self._publish(event)
        return event.event_id

    async def publish_knowledge_deleted(
        self,
        item_id: int,
        uri: str,
    ) -> str:
        """
        发布知识删除事件

        Args:
            item_id: 知识条目ID
            uri: 资源URI

        Returns:
            事件ID
        """
        event = KnowledgeDeletedEvent(item_id=item_id, uri=uri)
        await self._publish(event)
        return event.event_id

    async def publish_batch(
        self,
        items: list[dict[str, Any]],
    ) -> str:
        """
        发布批量知识事件（高吞吐优化）

        Args:
            items: 知识条目列表

        Returns:
            事件ID
        """
        from .events import KnowledgeBatchCreatedEvent

        event = KnowledgeBatchCreatedEvent(items=items)
        await self._publish(event)
        return event.event_id

    async def _publish(self, event: KnowledgeEvent) -> None:
        """
        内部发布方法

        Args:
            event: 知识事件
        """
        if not self._running:
            _log.warning("EventBus not running, dropping event")
            self._stats.dropped_count += 1
            return

        try:
            # 非阻塞放入队列
            self._event_queue.put_nowait(event)

            self._stats.published_count += 1
            self._stats.last_event_time = time.time()
            self._stats.last_event_type = event.event_type

            _log.debug(
                "Event published",
                extra={
                    "event_type": event.event_type,
                    "event_id": event.event_id,
                    "queue_size": self._event_queue.qsize(),
                },
            )

        except asyncio.QueueFull:
            _log.error(
                "Event queue full, dropping event",
                extra={
                    "event_type": event.event_type,
                    "event_id": event.event_id,
                },
            )
            self._stats.dropped_count += 1

    # -------------------------------------------------------------------------
    # 订阅API
    # -------------------------------------------------------------------------

    def subscribe(self, subscriber: IKnowledgeSubscriber) -> None:
        """
        注册订阅者

        Args:
            subscriber: 订阅者实例

        Raises:
            ValueError: 如果订阅者数量超过限制或ID重复
        """
        with self._lock:
            if self._registry.count >= EventBusConfig.MAX_SUBSCRIBERS:
                raise ValueError(
                    f"Max subscribers ({EventBusConfig.MAX_SUBSCRIBERS}) reached"
                )

            self._registry.register(subscriber)
            _log.info(
                "Subscriber registered",
                extra={"subscriber_id": subscriber.subscriber_id},
            )

    def unsubscribe(self, subscriber_id: str) -> bool:
        """
        注销订阅者

        Args:
            subscriber_id: 订阅者ID

        Returns:
            是否成功注销
        """
        with self._lock:
            subscriber = self._registry.unregister(subscriber_id)
            return subscriber is not None

    def list_subscribers(self) -> list[str]:
        """返回所有订阅者ID列表"""
        return self._registry.list_subscribers()

    # -------------------------------------------------------------------------
    # 事件处理
    # -------------------------------------------------------------------------

    async def _process_events(self) -> None:
        """
        事件处理协程

        从队列中取出事件并分发给所有订阅者。
        """
        _log.info("Event processing worker started")

        # 监控：定期发布指标的事件计数器
        _events_since_last_publish = 0

        while self._running:
            try:
                # 带超时的获取，避免阻塞关闭
                event = await asyncio.wait_for(
                    self._event_queue.get(),
                    timeout=1.0
                )

                # 分发事件
                await self._dispatch_event(event)
                _events_since_last_publish += 1

                # 定期发布监控指标（每处理10个事件或超时时）
                if _events_since_last_publish >= 10:
                    self._publish_metrics()
                    _events_since_last_publish = 0

            except TimeoutError:
                # 超时时也发布一次指标
                self._publish_metrics()
                # 超时是正常的，继续循环
                continue
            except asyncio.CancelledError:
                # 协程被取消，退出
                break
            except _EVENT_BUS_EXCEPTIONS as exc:
                _log.error(f"Event processing error: {exc}", exc_info=True)

        _log.info("Event processing worker stopped")

    async def _dispatch_event(self, event: KnowledgeEvent) -> None:
        """
        分发事件到所有订阅者

        Args:
            event: 知识事件
        """
        subscribers = self._registry.list_subscribers()

        if not subscribers:
            _log.debug(f"No subscribers, dropping event {event.event_id}")
            return

        # 并发通知所有订阅者（隔离失败）
        tasks = []
        for sub_id in subscribers:
            subscriber = self._registry.get_subscriber(sub_id)
            if subscriber:
                task = asyncio.create_task(self._notify_subscriber(subscriber, event))
                tasks.append(task)

        # 等待所有通知完成（或失败）
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _notify_subscriber(
        self,
        subscriber: IKnowledgeSubscriber,
        event: KnowledgeEvent,
    ) -> None:
        """
        通知单个订阅者（带重试）

        Args:
            subscriber: 订阅者实例
            event: 知识事件
        """
        for attempt in range(EventBusConfig.MAX_RETRY_COUNT):
            try:
                await subscriber.on_event(event)
                self._stats.delivered_count += 1
                return

            except _EVENT_BUS_EXCEPTIONS:
                _log.warning(
                    "Notification attempt failed",
                    extra={
                        "subscriber_id": subscriber.subscriber_id,
                        "attempt": attempt + 1,
                        "event_type": event.event_type,
                        "event_id": event.event_id,
                    },
                )

                if attempt < EventBusConfig.MAX_RETRY_COUNT - 1:
                    await asyncio.sleep(EventBusConfig.RETRY_DELAY_MS / 1000.0)
                else:
                    _log.error(
                        "All notification attempts failed",
                        extra={
                            "subscriber_id": subscriber.subscriber_id,
                            "event_type": event.event_type,
                            "event_id": event.event_id,
                        },
                    )
                    self._stats.failed_count += 1

    # -------------------------------------------------------------------------
    # 统计API
    # -------------------------------------------------------------------------

    def get_stats(self) -> dict[str, Any]:
        """
        获取事件总线统计信息

        Returns:
            统计信息字典
        """
        queue_size = 0
        if self._event_queue:
            queue_size = self._event_queue.qsize()

        return {
            "running": self._running,
            "subscriber_count": self._registry.count,
            "queue_size": queue_size,
            "queue_max_size": EventBusConfig.MAX_QUEUE_SIZE,
            "published": self._stats.published_count,
            "delivered": self._stats.delivered_count,
            "failed": self._stats.failed_count,
            "dropped": self._stats.dropped_count,
            "last_event_type": self._stats.last_event_type,
            "last_event_time": self._stats.last_event_time,
        }


# =============================================================================
# 便捷函数
# =============================================================================

def get_knowledge_sync_bus() -> KnowledgeSyncEventBus:
    """获取知识同步事件总线单例"""
    return KnowledgeSyncEventBus.get_instance()


def publish_knowledge_created(**kwargs: object) -> asyncio.Future:
    """
    发布知识创建事件的便捷函数（fire-and-forget with tracked Future）

    如果事件总线未启动，自动启动。

    Args:
        **kwargs: publish_knowledge_created的参数

    Returns:
        asyncio.Future: 追踪future，resolve后value为事件ID字符串。
                       失败时future以exc_info(result)完成，并触发日志记录。
    """
    bus = get_knowledge_sync_bus()

    async def _publish() -> str:
        if not bus._running:
            loop = asyncio.get_running_loop()
            bus.start(loop=loop)
        return await bus.publish_knowledge_created(**kwargs)

    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        # 没有事件循环，同步执行（少见路径）—— 包装为已完成Future
        try:
            event_id = asyncio.run(_publish())
            future_sync: asyncio.Future = asyncio.Future()
            future_sync.set_result(event_id)
            return future_sync
        except _EVENT_BUS_EXCEPTIONS as exc:
            future_sync: asyncio.Future = asyncio.Future()
            future_sync.set_exception(exc)
            return future_sync

    # 创建Future用于追踪
    future: asyncio.Future = loop.create_future()

    async def _run_and_resolve() -> None:
        try:
            event_id = await _publish()
            future.set_result(event_id)
        except _EVENT_BUS_EXCEPTIONS as exc:
            future.set_exception(exc)

    # 失败时记录日志的回调
    def _on_failure(fut: asyncio.Future) -> None:
        if fut.cancelled():
            _log.warning("publish_knowledge_created future was cancelled")
            return
        exc = fut.exception()
        _log.error(
            f"publish_knowledge_created failed: {exc}",
            exc_info=exc,
        )

    asyncio.ensure_future(_run_and_resolve())
    future.add_done_callback(_on_failure)
    return future


__all__ = [
    "KnowledgeSyncEventBus",
    "EventBusConfig",
    "get_knowledge_sync_bus",
    "publish_knowledge_created",
]
