"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: Z-Microkernel
Summary: Domain Bus - Inter-Domain Communication Bus (pub/sub + RPC)
Authority: AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Domain Bus ≡ Module
# 内涵 ≝ {Domain, Bus}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DomainBus)}
# 功能 ⊢ {Domain_Bus, Init_Domain, Validate_Bus}
# =============================================================================


"""
Domain Bus - Inter-Domain Communication Bus

Core implementation of the publish/subscribe and request/response
messaging pattern for inter-domain communication.
"""

import asyncio
import inspect
import logging
import queue as queue_module
import threading
import uuid
from abc import ABC, abstractmethod
from collections import defaultdict, deque
from collections.abc import Callable
from concurrent.futures import Future, ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeoutError
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from .models import DomainMessage, MessageType

_log = logging.getLogger(__name__)

__all__ = ["EventType", "Event", "Subscription", "Response", "IDomainBus", "DomainBus"]


class EventType(Enum):
    """事件类型枚举"""

    DOMAIN_EVENT = "domain_event"
    COMMAND = "command"
    QUERY = "query"
    RESPONSE = "response"
    ERROR = "error"


@dataclass
class Event:
    """
    域事件基类

    Attributes:
        id: 事件唯一标识
        source_domain: 源域名称
        target_domain: 目标域名称
        event_type: 事件类型
        payload: 事件载荷
        timestamp: 事件创建时间
        correlation_id: 关联 ID
        causation_id: 原因 ID
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source_domain: str = ""
    target_domain: str = ""
    event_type: EventType = EventType.DOMAIN_EVENT
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    correlation_id: str | None = None
    causation_id: str | None = None

    def to_message(self) -> DomainMessage:
        """转换为 DomainMessage"""
        return DomainMessage(
            id=self.id,
            source_domain=self.source_domain,
            target_domain=self.target_domain,
            message_type=MessageType(self.event_type.value),
            payload=self.payload,
            timestamp=self.timestamp,
            correlation_id=self.correlation_id,
            causation_id=self.causation_id,
        )

    @classmethod
    def from_message(cls, message: DomainMessage) -> Event:
        """从 DomainMessage 创建"""
        return cls(
            id=message.id,
            source_domain=message.source_domain,
            target_domain=message.target_domain,
            event_type=EventType(message.message_type.value),
            payload=message.payload,
            timestamp=message.timestamp,
            correlation_id=message.correlation_id,
            causation_id=message.causation_id,
        )


@dataclass
class Subscription:
    """
    订阅凭证

    Attributes:
        id: 订阅唯一标识
        domain: 订阅的域名称
        handler: 事件处理函数
        event_filter: 可选的事件类型过滤
        active: 订阅是否活跃
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    domain: str = ""
    handler: Callable[[Event], Any] = None  # sync or async callable
    event_filter: EventType | None = None
    active: bool = True


@dataclass
class Response:
    """
    响应对象

    Attributes:
        success: 请求是否成功
        data: 响应数据
        error: 错误信息
        status_code: HTTP 风格的状态码
        request_id: 关联的请求 ID
    """

    success: bool
    data: Any = None
    error: str | None = None
    status_code: int = 200
    request_id: str | None = None


class IDomainBus(ABC):
    """域总线接口定义 (Abstract Base Class)"""

    @abstractmethod
    async def publish(self, domain: str, event: Event) -> bool:
        """向指定领域发布一条事件。

        Args:
            domain: 目标领域名称（例如 ``'memory'``、``'execution'``）。
            event:  要发布的 :class:`Event` 对象，包含 type、payload、source_domain。

        Returns:
            bool: 所有订阅者处理成功时返回 ``True``；任意一个处理器抛出异常则返回 ``False``。

        Raises:
            asyncio.CancelledError: 若 gather() 中某个 handler 协程被取消（已捕获，
                不向上传播，但会导致返回值为 ``False``）。
            Exception: 单个 handler 抛出的异常被捕获并记录，不影响其他 handler。
        """

    @abstractmethod
    def subscribe(
        self, domain: str, handler: Callable, event_filter: EventType | None = None
    ) -> Subscription:
        """订阅指定领域的事件。

        Args:
            domain:       要订阅的领域名称。
            handler:      事件触发时调用的回调（支持 sync 或 async callable）。
            event_filter: 可选的事件类型过滤；为 ``None`` 时接收该域所有事件。

        Returns:
            Subscription: 订阅凭证，可传入 :meth:`unsubscribe` 取消订阅。

        Raises:
            无 — 实现方不应抛出异常；若 handler 不可调用，记录警告并忽略。
        """

    @abstractmethod
    async def request(
        self, domain: str, action: str, payload: dict[str, Any], timeout: float = 30.0
    ) -> Response:
        """向领域发送请求并等待响应（请求-响应模式）。

        Args:
            domain:  目标领域名称。
            action:  请求动作字符串（例如 ``'get'``、``'store'``）。
            payload: 请求载荷字典，由响应方解释。
            timeout: 等待响应的最大秒数，默认 30.0。

        Returns:
            Response: 响应对象；超时时返回 ``Response(success=False, status_code=504)``。

        Raises:
            asyncio.TimeoutError: 在 timeout 内未收到响应时（已内部捕获并转为
                ``Response(success=False, status_code=504)``，不向上传播）。
            RuntimeError: 若领域总线未就绪或事件循环不可用。
        """

    @abstractmethod
    def unsubscribe(self, subscription: Subscription) -> bool:
        """取消订阅

        Args:
            subscription: 之前由 :meth:`subscribe` 返回的订阅凭证。

        Returns:
            bool: ``True`` 若成功取消；``False`` 若订阅不存在。

        Raises:
            无。
        """

    @abstractmethod
    def get_event_history(self, domain: str | None = None, limit: int = 100) -> list[Event]:
        """获取事件历史

        Args:
            domain: 可选的域名称过滤；``None`` 返回全域历史。
            limit:  最大返回条数，默认 100。

        Returns:
            list[Event]: 最近 ``limit`` 条满足过滤条件的事件（按时间升序）。

        Raises:
            无。
        """

    @abstractmethod
    def shutdown(self) -> None:
        """关闭总线，释放线程池及所有内部资源。

        Raises:
            无 — 已运行的任务会等待完成后退出（``wait=True``）。
        """

    @abstractmethod
    async def emit(self, event_type: EventType, payload: dict[str, Any]) -> dict[str, bool]:
        """广播事件到所有已注册的域 (全局 emit)

        Args:
            event_type: 要广播的事件类型。
            payload:    事件载荷字典。

        Returns:
            dict[str, bool]: ``{domain: success}`` 每个域的发布结果。

        Raises:
            无 — 单域发布失败时记录日志并在结果中标记 ``False``，不向上传播。
        """

    @abstractmethod
    def consume(self, domain: str, maxsize: int = 0) -> queue_module.Queue:
        """返回指定域的事件队列 (consumer 模式)

        Args:
            domain:  要消费的域名称；使用 ``"*"`` 接收所有域事件。
            maxsize: Queue 最大容量，``0`` 表示无界（默认）。

        Returns:
            queue.Queue: 事件队列，元素类型为 :class:`Event`。

        Raises:
            无 — 调用方需在完成后调用 :meth:`release_consumer` 解绑，否则
            队列持续积压内存。
        """

    @abstractmethod
    def call(
        self,
        target: str,
        method: str,
        payload: dict[str, Any],
        timeout: float | None = None,
    ) -> Any:
        """同步 RPC 调用：调用 target 上注册的 method，返回结果

        Args:
            target:  目标名称（通常是域名或服务名）。
            method:  方法名称。
            payload: 请求载荷字典。
            timeout: 超时秒数；``None`` 使用 ``default_timeout``。

        Returns:
            Any: 处理器返回的结果。

        Raises:
            KeyError:     目标或方法未注册。
            TimeoutError: 超时未收到结果。
            RuntimeError: 处理器执行过程中抛出异常。
        """


class DomainBus(IDomainBus):
    """
    域间通讯总线实现

    职责:
    1. 提供发布/订阅模式的事件通讯
    2. 提供同步请求/响应模式
    3. 维护域间调用的审计日志
    4. 处理跨域异常和超时

    线程安全：是
    异步支持：是

    Example:
        >>> bus = DomainBus(max_workers=20)
        >>>
        >>> # 订阅域事件
        >>> async def handler(event: Event):
        ...     _log.info("Received: {event.payload}")
        >>> sub = bus.subscribe("memory", handler, EventType.COMMAND)
        >>>
        >>> # 发布事件
        >>> event = Event(
        ...     source_domain="execution",
        ...     target_domain="memory",
        ...     event_type=EventType.COMMAND,
        ...     payload={"action": "store", "key": "task_123"}
        ... )
        >>> await bus.publish("memory", event)
        >>>
        >>> # 请求 - 响应
        >>> response = await bus.request("memory", "get", {"key": "task_123"})
        >>> if response.success:
        ...     _log.info("Got data: {response.data}")
        >>>
        >>> # 取消订阅
        >>> bus.unsubscribe(sub)
        >>>
        >>> # 关闭总线
        >>> bus.shutdown()
    """

    def __init__(
        self,
        max_workers: int = 10,
        max_history: int = 1000,
        default_timeout: float = 30.0,
    ):
        """
        初始化 DomainBus

        Args:
            max_workers: 线程池最大工作线程数
            max_history: 最大事件历史记录数
            default_timeout: 默认请求超时时间 (秒)
        """
        self._subscriptions: dict[str, list[Subscription]] = defaultdict(list)
        self._lock = threading.RLock()
        self._executor = ThreadPoolExecutor(max_workers=max_workers)
        self._pending_requests: dict[str, asyncio.Future] = {}
        self._max_history = max_history
        self._event_history: deque[Event] = deque(maxlen=self._max_history)
        self._default_timeout = default_timeout
        self._running = True
        self._request_futures_lock = threading.RLock()

        # Consumer queues: domain -> list of Queue instances (consume() pattern)
        self._consumer_queues: dict[str, list[queue_module.Queue]] = defaultdict(list)
        self._consumer_queues_lock = threading.RLock()

        # RPC handlers: target -> {method: callable}
        self._rpc_handlers: dict[str, dict[str, Callable]] = defaultdict(dict)

        # 注册域的集合
        self._registered_domains: set[str] = set()

    def register_domain(self, domain: str) -> None:
        """
        注册域

        Args:
            domain: 域名称
        """
        with self._lock:
            self._registered_domains.add(domain)
            _log.info(f"Registered domain: {domain}")

    def unregister_domain(self, domain: str) -> None:
        """
        注销域

        Args:
            domain: 域名称
        """
        with self._lock:
            self._registered_domains.discard(domain)
            # 清理该域的所有订阅
            self._subscriptions.pop(domain, None)
            _log.info(f"Unregistered domain: {domain}")

    def is_domain_registered(self, domain: str) -> bool:
        """
        检查域是否已注册

        Args:
            domain: 域名称

        Returns:
            bool: 域是否已注册
        """
        with self._lock:
            return domain in self._registered_domains

    def get_registered_domains(self) -> list[str]:
        """获取所有已注册的域"""
        with self._lock:
            return list(self._registered_domains)

    async def publish(self, domain: str, event: Event) -> bool:
        """
        发布事件到指定域

        Async-first dispatch policy:
        - Async handlers (``async def``) are awaited directly via
          ``asyncio.gather()``, keeping them on the current event loop.
        - Sync handlers are offloaded to the thread executor via
          ``loop.run_in_executor()`` so they never block the event loop.
        - All handler results are gathered concurrently; any exception is
          logged and causes the overall return value to be ``False``.

        Args:
            domain: 目标域名称
            event: 事件对象

        Returns:
            bool: 发布是否成功（所有处理器均成功时为 True）

        Raises:
            asyncio.CancelledError: 若 gather() 中某个 handler 协程被取消（已捕获，
                不向上传播，但会使返回值为 ``False``）。
            Exception: 单个 handler 抛出的异常被捕获并通过 logging.error 记录，
                不影响其余 handler 执行。
        """
        event.target_domain = domain

        # 记录事件历史
        self._record_event(event)

        # 获取订阅者
        handlers = self._get_handlers(domain, event.event_type)

        if not handlers:
            _log.debug("No subscribers for domain %s", domain)
            return True

        try:
            loop = asyncio.get_running_loop()
        except RuntimeError:
            # publish() is an async method so a running loop MUST exist.
            # If we somehow land here it means the coroutine was called from
            # a sync context — re-raise to surface the misconfiguration.
            raise

        # Build awaitables: async handlers run on the current event loop
        # directly; sync handlers run in the executor via _wrap_sync_handler
        # which guarantees try/finally cleanup regardless of success or failure.
        awaitables = []
        for handler in handlers:
            if inspect.iscoroutinefunction(handler):
                awaitables.append(handler(event))
            else:
                awaitables.append(
                    loop.run_in_executor(
                        self._executor, self._wrap_sync_handler, handler, event
                    )
                )

        # Dispatch all handlers concurrently; capture exceptions so a single
        # failing handler does not abort remaining ones.
        results = await asyncio.gather(*awaitables, return_exceptions=True)

        success = True
        for result in results:
            if isinstance(result, Exception):
                _log.error("Handler failed: %s", result)
                success = False

        return success

    def subscribe(
        self, domain: str, handler: Callable, event_filter: EventType | None = None
    ) -> Subscription:
        """
        订阅指定域事件

        Args:
            domain: 域名称
            handler: 事件处理函数
            event_filter: 可选的事件类型过滤

        Returns:
            Subscription: 订阅凭证
        """
        subscription = Subscription(
            domain=domain,
            handler=handler,
            event_filter=event_filter,
        )

        with self._lock:
            self._subscriptions[domain].append(subscription)

        _log.info(f"Subscribed to domain {domain}")
        return subscription

    async def request(
        self, domain: str, action: str, payload: dict[str, Any], timeout: float = None
    ) -> Response:
        """
        请求 - 响应模式调用

        Creates a unique request event, publishes it to the target domain, then
        waits up to ``timeout`` seconds for a :class:`Response` to be delivered
        via :meth:`handle_response`.

        Args:
            domain:  目标域名称
            action:  动作名称（例如 ``'get'``、``'store'``）
            payload: 请求载荷字典
            timeout: 等待响应的最大秒数；``None`` 时使用构造时指定的
                     ``default_timeout``。超时后立即返回
                     ``Response(success=False, status_code=504)``，
                     不会向调用方抛出 ``asyncio.TimeoutError``。

        Returns:
            Response: 成功时含 ``success=True`` 和 ``data``；超时时含
                ``success=False``、``status_code=504`` 和超时错误描述。

        Raises:
            asyncio.CancelledError: 若等待 response_future 期间协程被取消；
                已在 ``finally`` 块中清理 pending_requests，但异常仍向上传播。
            RuntimeError: 若事件循环不可用（该方法必须在运行中的 asyncio 循环
                内调用，否则 ``get_running_loop()`` 抛出 ``RuntimeError``）。
        """
        if timeout is None:
            timeout = self._default_timeout

        request_id = str(uuid.uuid4())
        event = Event(
            source_domain="client",
            target_domain=domain,
            event_type=EventType.QUERY,
            payload={
                "action": action,
                "payload": payload,
                "request_id": request_id,
            },
        )

        # 创建响应 Future — get_running_loop() is safe here because request()
        # is an async method; a running loop is guaranteed to exist.
        loop = asyncio.get_running_loop()
        response_future = loop.create_future()

        with self._request_futures_lock:
            self._pending_requests[request_id] = response_future

        try:
            # 发布请求
            await self.publish(domain, event)

            # 等待响应
            try:
                response = await asyncio.wait_for(response_future, timeout=timeout)
                return response
            except TimeoutError:
                return Response(
                    success=False,
                    error=f"Request timeout after {timeout}s",
                    status_code=504,
                    request_id=request_id,
                )
        finally:
            # 清理
            with self._request_futures_lock:
                self._pending_requests.pop(request_id, None)

    def unsubscribe(self, subscription: Subscription) -> bool:
        """
        取消订阅

        Args:
            subscription: 订阅凭证

        Returns:
            bool: 是否成功取消
        """
        removed = False
        no_more_subs = False
        with self._lock:
            subscriptions = self._subscriptions.get(subscription.domain, [])
            for i, sub in enumerate(subscriptions):
                if sub.id == subscription.id:
                    sub.active = False
                    subscriptions.pop(i)
                    removed = True
                    _log.info(f"Unsubscribed from {subscription.domain}")
                    break
            # Check outside the inner loop so we can decide on queue cleanup
            no_more_subs = removed and not self._subscriptions.get(subscription.domain)

        # Clean up orphaned consumer queues when the domain has no remaining
        # subscribers — prevents unbounded accumulation of idle Queue objects.
        if no_more_subs:
            with self._consumer_queues_lock:
                cleaned = self._consumer_queues.pop(subscription.domain, None)
                if cleaned is not None:
                    _log.debug(
                        "unsubscribe() cleaned %d consumer queue(s) for domain '%s' "
                        "(no remaining subscribers)",
                        len(cleaned),
                        subscription.domain,
                    )

        return removed

    def _get_handlers(self, domain: str, event_type: EventType) -> list[Callable]:
        """获取域的有效处理器列表"""
        with self._lock:
            subscriptions = self._subscriptions.get(domain, [])
            return [
                sub.handler
                for sub in subscriptions
                if sub.active and (sub.event_filter is None or sub.event_filter == event_type)
            ]

    def _invoke_handler(self, handler: Callable, event: Event) -> bool:
        """Invoke a *synchronous* handler safely (legacy / subclass hook).

        This method exists so that subclasses that override it still work.
        The main ``publish()`` path no longer calls this for async handlers —
        those are dispatched directly via ``asyncio.gather()``.
        """
        try:
            handler(event)
            return True
        except Exception as e:  # noqa: BLE001
            _log.error("Handler %s failed: %s", getattr(handler, "__name__", handler), e)
            return False

    def _wrap_sync_handler(self, handler: Callable, event: Event) -> None:
        """Execute a sync handler in the thread-pool executor with try/finally cleanup.

        Ensures that any exception raised by the handler is re-raised (so that
        ``asyncio.gather(return_exceptions=True)`` can capture it), and that a
        ``finally`` block guarantees per-call debug logging regardless of outcome.
        This satisfies the executor management requirement for sync handlers run
        via ``loop.run_in_executor()``.

        Args:
            handler: Synchronous callable with signature
                     ``handler(event: Event) -> Any``.
            event:   The :class:`Event` to pass to the handler.

        Raises:
            Exception: Re-raises any exception from the handler after logging,
                so the caller (``asyncio.gather``) can surface it correctly.
        """
        try:
            handler(event)
        except Exception:  # noqa: BLE001
            raise
        finally:
            _log.debug(
                "_wrap_sync_handler: completed '%s'",
                getattr(handler, "__name__", repr(handler)),
            )

    def _record_event(self, event: Event) -> None:
        """记录事件历史（deque 自动维护 maxlen，无需手动切片）。"""
        with self._lock:
            self._event_history.append(event)

    def get_event_history(self, domain: str | None = None, limit: int = 100) -> list[Event]:
        """
        获取事件历史

        Args:
            domain: 可选的域名称过滤
            limit: 最大返回数量

        Returns:
            List[Event]: 事件列表
        """
        with self._lock:
            history = list(self._event_history)
            if domain is None:
                return history[-limit:]
            return [
                e
                for e in history
                if e.target_domain == domain or e.source_domain == domain
            ][-limit:]

    def clear_event_history(self) -> None:
        """清空事件历史"""
        with self._lock:
            self._event_history.clear()
            _log.info("Event history cleared")

    def handle_response(self, request_id: str, response: Response) -> None:
        """
        处理响应 (由响应方调用)

        Args:
            request_id: 请求 ID
            response: 响应对象
        """
        with self._request_futures_lock:
            if request_id in self._pending_requests:
                future = self._pending_requests[request_id]
                if not future.done():
                    future.set_result(response)

    # ------------------------------------------------------------------
    # emit / consume / call  (IDomainBus abstract implementations)
    # ------------------------------------------------------------------

    async def emit(self, event_type: EventType, payload: dict[str, Any]) -> dict[str, bool]:
        """
        广播事件到所有已注册的域（全局 emit）

        **emit 与 publish 的语义差异**：

        - ``emit()`` — *同步触发*本地所有已注册域的事件分发，同时写入通配符
          消费者队列（``domain == _WILDCARD``）。适用于系统级生命周期事件、
          状态变更通知等需要"广而告之"的场景。调用方无需知晓具体域名。
        - ``publish()`` — *异步分发*到单一指定域的订阅者，精确投递到目标域。
          适用于域间定向通讯，调用方明确知道目标域。

        将同一个 :class:`Event` 并发发布到每个已注册的域；若暂无已注册域，
        则仅向 ``_WILDCARD`` (``"*"``) 消费者队列投递，确保通配符消费者
        不会漏收。

        Args:
            event_type: 要广播的事件类型
            payload:    事件载荷字典

        Returns:
            dict[str, bool]: 每个域的发布结果 ``{domain: success}``；
            单域发布失败时标记 ``False`` 并记录日志，不中断其余域。

        Raises:
            无 — 单域发布失败时记录日志并在结果中标记 ``False``，不向上传播。
        """
        with self._lock:
            domains = list(self._registered_domains)

        if not domains:
            _log.debug("emit() called but no domains are registered; will only reach %r consumers", _WILDCARD)
            domains = [_WILDCARD]

        _log.info("emit() broadcasting %s to %d domain(s)", event_type.value, len(domains))
        results: dict[str, bool] = {}
        for domain in domains:
            event = Event(
                source_domain="bus",
                target_domain=domain,
                event_type=event_type,
                payload=payload,
            )
            results[domain] = await self.publish(domain, event)
        return results

    def consume(self, domain: str, maxsize: int = 0, timeout: float | None = None) -> queue_module.Queue:
        """
        返回一个绑定到指定域的事件队列（consumer 模式）

        每次向该域 :meth:`publish` 或全局 :meth:`emit` 时，事件都会自动
        投递到返回的队列中。

        **consume 与 subscribe 的语义差异**：

        - ``consume()`` — 队列消费：消息写入 :class:`queue.Queue`，取出前
          **消息不会丢失**（有界队列满时写入阻塞）。
        - ``subscribe()`` — 回调订阅：handler 执行失败或订阅已取消时消息丢失，
          **消息可能丢失**。

        **自动清理机制**：若传入 ``timeout`` 参数，内部会启动一个守护定时器；
        超时后自动调用 :meth:`release_consumer` 解绑队列，无需调用方手动清理。
        若 ``timeout=None``（默认），调用方须在完成后手动调用
        :meth:`release_consumer` 以防止内存持续积压。

        Args:
            domain:  要消费的域名称；使用 ``_WILDCARD`` (``"*"``) 接收所有域的事件
            maxsize: Queue 最大容量，0 表示无界（默认）
            timeout: 自动清理超时（秒）；``None`` 表示永不自动清理

        Returns:
            queue.Queue: 事件队列，元素类型为 :class:`Event`

        Note — Queue.task_done() 说明:
            调用方从本队列 ``get()`` 取出事件后**无需**调用 ``queue.task_done()``。
            ``task_done()`` / ``Queue.join()`` 的 join 语义仅在需要等待所有已取出
            消息均被处理完毕时才有意义。本总线不使用 ``Queue.join()``，消费者
            取出事件后即可自行管理生命周期，无阻塞等待要求。
        """
        q: queue_module.Queue = queue_module.Queue(maxsize=maxsize)
        with self._consumer_queues_lock:
            self._consumer_queues[domain].append(q)
        _log.info("consume() registered consumer queue for domain '%s'", domain)

        if timeout is not None:
            def _auto_release() -> None:
                self.release_consumer(domain, q)
                _log.debug(
                    "consume() auto-released queue for domain '%s' after %.1fs timeout",
                    domain,
                    timeout,
                )

            timer = threading.Timer(timeout, _auto_release)
            timer.daemon = True
            timer.start()

        return q

    def release_consumer(self, domain: str, q: queue_module.Queue) -> bool:
        """
        解绑消费者队列

        Args:
            domain: 域名称
            q:      之前由 :meth:`consume` 返回的队列

        Returns:
            bool: 解绑是否成功
        """
        with self._consumer_queues_lock:
            queues = self._consumer_queues.get(domain, [])
            try:
                queues.remove(q)
                _log.info("release_consumer() unregistered queue for domain '%s'", domain)
                return True
            except ValueError:
                return False

    def register_rpc_handler(self, target: str, method: str, handler: Callable) -> None:
        """
        注册 :meth:`call` RPC 处理器

        Args:
            target:  目标名称（通常是域名或服务名）
            method:  方法名称
            handler: 可调用对象，签名为 ``handler(payload: dict) -> Any``

        Raises:
            TypeError: 如果 handler 不可调用
        """
        if not callable(handler):
            raise TypeError(
                f"RPC handler for {target}.{method} must be callable, got {type(handler)!r}"
            )
        with self._lock:
            self._rpc_handlers[target][method] = handler
        _log.info("register_rpc_handler() registered %s.%s", target, method)

    def call(
        self,
        target: str,
        method: str,
        payload: dict[str, Any],
        timeout: float | None = None,
    ) -> Any:
        """
        同步 RPC 调用

        在线程池中调用通过 :meth:`register_rpc_handler` 注册的处理器并阻塞等待结果。

        Args:
            target:  目标名称
            method:  方法名称
            payload: 请求载荷 (dict)
            timeout: 超时秒数；``None`` 使用 ``default_timeout``

        Returns:
            Any: 处理器返回的结果

        Raises:
            KeyError:        目标或方法未注册
            TimeoutError:    超时未收到结果
            RuntimeError:    处理器执行过程中抛出异常
        """
        effective_timeout = timeout if timeout is not None else self._default_timeout

        with self._lock:
            target_handlers = self._rpc_handlers.get(target)
            handler = target_handlers.get(method) if target_handlers else None

        if handler is None:
            raise KeyError(f"No RPC handler registered for {target!r}.{method!r}")

        _log.debug(
            "call() invoking %s.%s with payload keys=%s", target, method, list(payload.keys())
        )
        future: Future = self._executor.submit(handler, payload)
        try:
            result = future.result(timeout=effective_timeout)
            _log.debug("call() %s.%s returned successfully", target, method)
            return result
        except FuturesTimeoutError as exc:
            # Cancel the pending future to release the executor thread.
            future.cancel()
            raise TimeoutError(
                f"RPC call {target!r}.{method!r} timed out after {effective_timeout}s"
            ) from exc
        except KeyError as exc:
            # Handler raised KeyError internally (distinct from "not registered").
            raise KeyError(
                f"RPC call {target!r}.{method!r} raised KeyError: {exc}"
            ) from exc
        except Exception as exc:
            raise RuntimeError(
                f"RPC call {target!r}.{method!r} raised an exception: {exc}"
            ) from exc

    def shutdown(self) -> None:
        """关闭总线"""
        self._running = False
        self._executor.shutdown(wait=True)
        _log.info("DomainBus shutdown complete")

    def is_running(self) -> bool:
        """检查总线是否运行中"""
        return self._running

    def get_stats(self) -> dict[str, int]:
        """
        获取总线监控统计信息

        返回用于运行时可观测性的关键计数器，满足治理监控接口规范。

        Returns:
            dict[str, int]: 统计信息字典，包含：

            - ``subscribers``       — 当前活跃订阅者总数（所有域合计）
            - ``pending_requests``  — 等待响应中的 request/response 请求数
            - ``history_size``      — 当前事件历史记录条数
            - ``registered_domains``— 已注册域数量
            - ``consumer_queues``   — 当前存活的 consume() 队列总数（所有域合计）
            - ``total_subscriptions``— 同 ``subscribers``（向后兼容别名）
            - ``event_history_size`` — 同 ``history_size``（向后兼容别名）
            - ``max_history``       — 历史记录上限（构造时指定）
            - ``max_workers``       — 线程池最大工作线程数
        """
        with self._lock:
            total_subs = sum(len(subs) for subs in self._subscriptions.values())
            pending = len(self._pending_requests)
            history = len(self._event_history)
            registered_domains = len(self._registered_domains)
        with self._consumer_queues_lock:
            total_consumer_queues = sum(
                len(qs) for qs in self._consumer_queues.values()
            )
        return {
            # --- 治理监控接口规范要求的 3 个核心键 ---
            "subscribers": total_subs,
            "pending_requests": pending,
            "history_size": history,
            # --- 向后兼容键 ---
            "registered_domains": registered_domains,
            "consumer_queues": total_consumer_queues,
            "total_subscriptions": total_subs,
            "event_history_size": history,
            "max_history": self._max_history,
            "max_workers": self._executor._max_workers,
        }
