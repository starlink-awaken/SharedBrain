from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for config_bus.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Bus ≡ Module
# 内涵 ≝ {Config, Bus}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConfigBus)}
# 功能 ⊢ {Config_Bus, Init_Config, Validate_Bus}
# =============================================================================


"""
配置变更总线 v1.0.0
基于发布 - 订阅模式的事件总线
"""

import logging
import threading
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import datetime
from queue import Empty, Queue
from typing import Any

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


@dataclass
class Event:
    """事件对象"""

    topic: str
    data: Any
    timestamp: datetime = field(default_factory=datetime.now)
    source: str | None = None

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "source": self.source,
        }


class Subscription:
    """订阅"""

    def __init__(
        self,
        topic: str,
        handler: Callable[[Event], None],
        once: bool = False,
    ):
        self.topic = topic
        self.handler = handler
        self.once = once  # 是否只执行一次
        self.cancelled = False

    def execute(self, event: Event) -> None:
        """执行处理器"""
        if self.cancelled:
            return
        try:
            self.handler(event)
            if self.once:
                self.cancelled = True
        except Exception as e:  # noqa: BLE001
            logger.error(f"Subscription handler error: {e}")

    def cancel(self) -> None:
        """取消订阅"""
        self.cancelled = True


class ConfigBus:
    """
    配置总线

    功能:
    - 发布事件到主题
    - 订阅主题接收事件
    - 异步事件处理
    - 支持一次性订阅
    """

    def __init__(self, async_mode: bool = True):
        """
        初始化配置总线

        Args:
            async_mode: 是否启用异步处理
        """
        self.async_mode = async_mode

        # 订阅：topic -> list[Subscription]
        self._subscriptions: dict[str, list[Subscription]] = defaultdict(list)

        # 事件队列 (异步模式)
        self._event_queue: Queue[Event] = Queue()

        # 后台线程
        self._running = False
        self._worker_thread: threading.Thread | None = None

        # 锁
        self._lock = threading.Lock()

        if self.async_mode:
            self._start_worker()

    def publish(self, event: Event) -> None:
        """
        发布事件

        Args:
            event: 事件对象
        """
        if self.async_mode:
            self._event_queue.put(event)
        else:
            self._dispatch_event(event)

    def subscribe(
        self,
        topic: str,
        handler: Callable[[Event], None],
        once: bool = False,
    ) -> Subscription:
        """
        订阅主题

        Args:
            topic: 主题名称
            handler: 处理函数
            once: 是否只执行一次

        Returns:
            Subscription: 订阅对象，可用于取消
        """
        subscription = Subscription(topic, handler, once)

        with self._lock:
            self._subscriptions[topic].append(subscription)

        logger.info(f"Subscribed to topic: {topic}")
        return subscription

    def unsubscribe(self, subscription: Subscription) -> None:
        """取消订阅"""
        subscription.cancel()
        logger.info(f"Unsubscribed from topic: {subscription.topic}")

    def _dispatch_event(self, event: Event) -> None:
        """分发事件给订阅者"""
        with self._lock:
            subscriptions = self._subscriptions.get(event.topic, []).copy()

        # 支持通配符订阅
        with self._lock:
            wildcard_subs = self._subscriptions.get("*", [])

        for subscription in subscriptions + wildcard_subs:
            if not subscription.cancelled:
                subscription.execute(event)

    def _start_worker(self) -> None:
        """启动后台工作线程"""
        self._running = True

        def worker() -> None:
            while self._running:
                try:
                    event = self._event_queue.get(timeout=0.1)
                    self._dispatch_event(event)
                except Empty:
                    continue
                except Exception as e:  # noqa: BLE001
                    logger.error(f"Worker error: {e}")

        self._worker_thread = threading.Thread(target=worker, daemon=True)
        self._worker_thread.start()
        logger.info("ConfigBus worker started")

    def stop(self) -> None:
        """停止总线"""
        self._running = False
        if self._worker_thread:
            self._worker_thread.join(timeout=5)
        logger.info("ConfigBus stopped")

    def get_subscriber_count(self, topic: str) -> int:
        """获取主题订阅者数量"""
        with self._lock:
            return len(self._subscriptions.get(topic, []))

    def list_topics(self) -> list[str]:
        """列出所有有订阅的主题"""
        with self._lock:
            return list(self._subscriptions.keys())

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()
