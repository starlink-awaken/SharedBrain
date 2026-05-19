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
# Harvest Bus Adapter ≡ Module
# 内涵 ≝ {Harvest, Bus, Adapter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HarvestBusAdapter)}
# 功能 ⊢ {Harvest_Bus, Bus_Adapter, Adapter_Init}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L2 (Shared Core)
Status: ACTIVE
Version: 1.0.0
Summary: D-Harvest KnowledgeSyncEventBus → IEventBus 适配器 — M-D M1
---
[ADAPTER] HarvestBusAdapter — 将 D-Harvest KnowledgeSyncEventBus 适配至 IEventBus

将 D-Harvest 的 KnowledgeCreatedEvent 等转换为标准 BOSEvent，
使 D-Harvest 总线可通过 IEventBus 接口被统一调用。

适配策略:
    KnowledgeEvent → BOSEvent: event_type 作为 uri，payload 保留原内容
    IKnowledgeSubscriber → fnmatch pattern 订阅
"""


import asyncio
import fnmatch
import inspect
import logging
import threading
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Harvest.integration.events import KnowledgeEvent

_log = logging.getLogger(__name__)

# [P1-FIX P1-04] _HARVEST_HANDLERS等模块级多例移入实例管理
# 使用类变量替代模块级全局变量，避免跨线程/异步不安全

# [P3-09] 提取魔法数字为命名常量
_HARVEST_BUS_INIT_RETRIES: int = 3   # 初始化重试次数
_HARVEST_BUS_INIT_DELAY: float = 0.5  # 重试延迟（秒）


class _HarvestBusState:
    """[P1-FIX] 单例状态管理器：替代模块级全局变量。

    [P1-FIX V6-总线层-14] 将单一全局锁拆分为细粒度锁：
    - _instance_lock：保护单例创建（类级别）
    - _handlers_lock：保护 handlers 读写（热点路径，高并发）

    [P1-03 FIX] Fork-safety concern: _HarvestBusState is a singleton scoped to the
    process. In a forked/tenant handler model (e.g. multi-tenant HTTP servers that
    fork per request), each fork inherits the parent's singleton state — handlers
    registered in the parent will be visible in all forked children, and any state
    mutations (subscribe/unsubscribe) will race across fork boundaries. The current
    singleton pattern is acceptable for single-process use but is NOT fork-safe.
    For multi-process/tenant deployments, each process must obtain its own
    _HarvestBusState instance rather than sharing the global singleton.
    """
    _instance: _HarvestBusState | None = None
    _instance_lock = threading.Lock()  # 保护单例创建

    def __init__(self):
        self._handlers_lock = threading.Lock()  # [P1-FIX V6-总线层-14] handlers 专用锁
        self.adapter_instance: HarvestBusAdapter | None = None
        self.handlers: dict[str, list[Callable]] = {}  # [P1-FIX] 实例属性
        self.bridge: Any = None  # _HarvestBridgeSubscriber 实例
        self.init_retries: int = _HARVEST_BUS_INIT_RETRIES  # [P3-09] 使用命名常量
        self.init_delay: float = _HARVEST_BUS_INIT_DELAY  # [P3-09] 使用命名常量

    @classmethod
    def get_instance(cls) -> _HarvestBusState:
        # [P1-FIX V6-总线层-14] 使用类级锁保护单例创建
        if cls._instance is None:
            with cls._instance_lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance


# [ADAPTER] 内部订阅者：接收 KnowledgeEvent → 转换为 BOSEvent → 转发
# [P2-FIX P2-07] 提升为模块级类，添加 __slots__ 减少内存开销
class _HarvestBridgeSubscriber:
    """[ADAPTER] 内部桥接订阅者，将 KnowledgeEvent 转发到 pattern handler。"""

    __slots__ = ("_id",)

    def __init__(self) -> None:
        self._id: str = "HarvestBusAdapter_bridge"

    @property
    def subscriber_id(self) -> str:
        return self._id

    async def on_event(self, event: KnowledgeEvent) -> None:
        """[ADAPTER] KnowledgeEvent → BOSEvent → 路由到 pattern handler。"""
        BOSEvent_cls = _bosevent_cls()

        # [ADAPTER] KnowledgeEvent → BOSEvent 转换
        event_uri = event.event_type  # e.g. "knowledge_created"
        bosevent = BOSEvent_cls(
            uri=f"bos://harvest/{event_uri}",
            source=event.source,
            payload=event.payload,
            trace_id=str(getattr(event, "trace_id", "") or ""),
            parent_id=None,
            cause_uri=None,
        )

        # [P1-FIX P1-04] 使用单例状态管理器
        state = _HarvestBusState.get_instance()
        for pattern, handlers in state.handlers.items():
            if fnmatch.fnmatch(event_uri, pattern) or fnmatch.fnmatch(
                f"bos://harvest/{event_uri}", pattern
            ):
                for handler in handlers:
                    if inspect.iscoroutinefunction(handler):
                        await handler(bosevent)
                    else:
                        handler(bosevent)

    async def on_knowledge_created(self, event: KnowledgeEvent) -> None:
        await self.on_event(event)

    async def on_knowledge_updated(self, event: KnowledgeEvent) -> None:
        await self.on_event(event)

    async def on_knowledge_deleted(self, event: KnowledgeEvent) -> None:
        await self.on_event(event)

    async def on_knowledge_batch(self, event: KnowledgeEvent) -> None:
        await self.on_event(event)


def _get_harvest_bus():
    """懒加载 D-Harvest KnowledgeSyncEventBus 单例，带重试机制。"""
    import time as _time

    from organs.D_Harvest.integration.sync_event_bus import KnowledgeSyncEventBus

    state = _HarvestBusState.get_instance()
    last_error: Exception | None = None
    for attempt in range(1, state.init_retries + 1):
        try:
            bus = KnowledgeSyncEventBus.get_instance()
            if bus is not None:
                _log.debug("[HarvestBusAdapter] Harvest bus loaded (attempt %d)", attempt)
                return bus
        except (ImportError, RuntimeError, AttributeError) as e:
            # [W2-P2-1 FIX] Replaced bare `except Exception` with specific types.
            # ImportError: module not available; RuntimeError: bus initialization failed;
            # AttributeError: missing expected interface on bus object.
            last_error = e
            _log.warning("[HarvestBusAdapter] Init attempt %d failed: %s", attempt, e)
            if attempt < state.init_retries:
                _time.sleep(state.init_delay * attempt)

    _log.error("[HarvestBusAdapter] Failed after %d attempts: %s",
               state.init_retries, last_error)
    raise RuntimeError(
        f"HarvestBusAdapter: cannot reach KnowledgeSyncEventBus after {state.init_retries} retries"
    ) from last_error


def _bosevent_cls():
    """懒加载标准 BOSEvent。"""
    from nucleus.shared.bus.event_bus import BOSEvent

    return BOSEvent


class HarvestBusAdapter:
    """
    [ADAPTER] D-Harvest KnowledgeSyncEventBus → IEventBus 适配器

    包装 organs/D_Harvest/integration/sync_event_bus.py 的 KnowledgeSyncEventBus，
    对外暴露 IEventBus 接口。

    [P1-FIX P1-09] HarvestBusAdapter 现在强制单例：禁止直接实例化。
    请使用 get_harvest_bus_adapter() 获取单例，以避免 handlers 状态分散。

    使用示例:
        from nucleus.shared.bus.adapters.harvest_bus_adapter import get_harvest_bus_adapter

        adapter = get_harvest_bus_adapter()
        await adapter.publish(bosevent)  # BOSEvent 发布到 KnowledgeSync 总线
        adapter.subscribe("knowledge.*", handler)  # URI pattern 订阅

    已知局限:
        - KnowledgeSyncEventBus 有领域专用发布 API（publish_knowledge_created 等），
          通用 publish() 仅能处理已转换为 BOSEvent 的事件
        - 标记 [NOT_PRODUCTION_READY]，此适配器仅用于统一接口层，不修复原总线问题
    """

    _instance: HarvestBusAdapter | None = None

    def __new__(cls) -> HarvestBusAdapter:
        """[P1-FIX P1-09] 强制单例：禁止多实例导致 handlers 状态分散。"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def subscribe(self, pattern: str, callback: Callable[[Any], Any]) -> None:
        """
        [ADAPTER] 通过 URI pattern 订阅。

        由于 KnowledgeSyncEventBus 使用 IKnowledgeSubscriber 接口，
        我们维护一个模块级 subscriber 来桥接事件。
        """
        # [P1-FIX P1-04] 使用单例状态管理器替代模块级全局变量
        # [P1-FIX P1-04] _HarvestBusState.get_instance() 内部已有锁保护，
        # [P1-FIX V6-总线层-14] 使用细粒度 _handlers_lock 保护 handlers 写操作
        state = _HarvestBusState.get_instance()
        with state._handlers_lock:
            if pattern not in state.handlers:
                state.handlers[pattern] = []
                _ensure_bridge_subscriber()
            state.handlers[pattern].append(callback)
        _log.debug(f"[HarvestBusAdapter] Subscribed to pattern: {pattern}")

    async def publish(self, event: Any) -> None:
        """
        [ADAPTER] 发布事件到 D-Harvest 总线。

        注意: KnowledgeSyncEventBus 使用领域专用 API，无法直接 publish BOSEvent。
        此方法仅转发到已启动的总线，由原总线自行处理（如果事件类型匹配）。

        对于通用事件发布，推荐直接使用 BOSEvent 标准总线。
        """
        bus = _get_harvest_bus()
        running = getattr(bus, '_running', False)
        if not running:
            # [P3-FIX P3-04] Log at warning level so operators notice silent drops in production.
            # CQRS principle: senders deserve feedback. Raise or return status; don't silently swallow.
            _log.warning("[HarvestBusAdapter] Harvest bus not running, event dropped: %s", getattr(event, 'uri', repr(event)))
            return

        # [ADAPTER] BOSEvent → 尝试映射到 KnowledgeEvent
        BOSEvent_cls = _bosevent_cls()
        if isinstance(event, BOSEvent_cls):
            uri = event.uri
            payload = event.payload
            # 尝试根据 uri 路由到专用 API
            if "knowledge_created" in uri or "knowledge.created" in uri:
                await bus.publish_knowledge_created(
                    item_id=payload.get("item_id", 0),
                    uri=payload.get("uri", ""),
                    title=payload.get("title", ""),
                    quality_score=payload.get("quality_score", 0.0),
                    metadata=payload.get("metadata"),
                )
            elif "knowledge_updated" in uri or "knowledge.updated" in uri:
                await bus.publish_knowledge_updated(
                    item_id=payload.get("item_id", 0),
                    uri=payload.get("uri", ""),
                    title=payload.get("title", ""),
                    quality_score=payload.get("quality_score", 0.0),
                    changes=payload.get("changes"),
                    metadata=payload.get("metadata"),
                )
            elif "knowledge_deleted" in uri or "knowledge.deleted" in uri:
                await bus.publish_knowledge_deleted(
                    item_id=payload.get("item_id", 0),
                    uri=payload.get("uri", ""),
                )
            else:
                _log.debug(f"[HarvestBusAdapter] No route for uri '{uri}' on Harvest bus")

    def start(self) -> None:
        """[ADAPTER] 启动 KnowledgeSyncEventBus。

        [P1-FIX V6-总线层-15] _get_harvest_bus() 抛异常时改为 warning log，
        避免静默失败导致生产环境难以诊断总线是否真正启动。
        """
        try:
            bus = _get_harvest_bus()
        except RuntimeError as exc:
            # [P1-FIX V6-总线层-15] Log warning when Harvest bus is unavailable
            _log.warning("[HarvestBusAdapter] start() failed — Harvest bus unavailable: %s", exc)
            return

        if not bus._running:
            try:
                loop = asyncio.get_running_loop()
                bus.start(loop=loop)
            except RuntimeError as exc:
                # [P2-FIX P2-05] RuntimeError 静默 pass 改为 log warning，保留错误信息
                _log.warning("[HarvestBusAdapter] No running event loop to start Harvest bus: %s", exc)
        _log.debug("[HarvestBusAdapter] start() called")

    async def stop(self) -> None:
        """[ADAPTER] 停止 KnowledgeSyncEventBus。"""
        bus = _get_harvest_bus()
        bus.shutdown()
        _log.debug("[HarvestBusAdapter] stop() called")


def _ensure_bridge_subscriber() -> None:
    """[ADAPTER] 确保已注册 KnowledgeSyncSubscriber 桥接器。"""
    # [P1-FIX P1-04] 使用单例状态管理器替代模块级全局变量
    state = _HarvestBusState.get_instance()
    if state.bridge is not None:
        return
    # [P2-FIX P2-07] 使用模块级 _HarvestBridgeSubscriber 类（已定义于上方）
    state.bridge = _HarvestBridgeSubscriber()
    _get_harvest_bus().subscribe(state.bridge)


def get_harvest_bus_adapter() -> HarvestBusAdapter:
    """获取 HarvestBusAdapter 单例。"""
    # [P1-FIX P1-04] 使用单例状态管理器
    state = _HarvestBusState.get_instance()
    if state.adapter_instance is None:
        state.adapter_instance = HarvestBusAdapter()
    return state.adapter_instance


__all__ = ["HarvestBusAdapter", "get_harvest_bus_adapter"]
