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
# Microkernel Bus Adapter ≡ Module
# 内涵 ≝ {Microkernel, Bus, Adapter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MicrokernelBusAdapter)}
# 功能 ⊢ {Microkernel_Bus, Bus_Adapter, Adapter_Init}
# =============================================================================

"""
---
Type: Infrastructure
Layer: L2 (Shared Core)
Status: ACTIVE
Version: 1.0.0
Summary: Z-Microkernel EventBus → IEventBus 适配器 — M-D M1
---
[ADAPTER] MicrokernelBusAdapter — 将 Z-Microkernel EventBus 适配至 IEventBus

将 Z-Microkernel 的 BosEvent + EventType 转换为标准 BOSEvent，
使 Z-Microkernel 总线可通过 IEventBus 接口被统一调用。

适配策略:
    BosEvent → BOSEvent: event_type.value 作为 uri，payload/trace_id 直接映射
    EventType 订阅    → fnmatch uri pattern 订阅（event_type.value 作为 pattern）
"""


import inspect
import logging
import threading
import time
from collections.abc import Callable
from typing import Any

_log = logging.getLogger(__name__)

# [TD-23] uri → EventType 索引（O(1)查找替代O(n)遍历）
# [P2-FIX P2-08] _URI_TO_EVENTTYPE_CACHE protected by _index_lock to prevent concurrent dict mutation.
# [P3-FIX W1-P3-1] 缓存支持 TTL 失效：解决动态 organ 加载后 EventType 枚举扩展的场景。
# TTL=0 表示永不过期（向后兼容）。当 EventType 在运行时动态扩展时，
# 缓存会在 TTL 到达后自动重建以反映新枚举值。
_URI_TO_EVENTTYPE_CACHE: dict[str, Any] = {}
_index_lock = threading.Lock()  # [P2-FIX P2-08]
_CACHE_TTL_S: float = 300.0  # [P3-FIX W1-P3-1] 缓存 TTL（秒），0=永不过期
_cache_build_time: float = 0.0  # [P3-FIX W1-P3-1] 缓存构建时间戳（monotonic），用于 TTL 失效检测


def _is_cache_expired() -> bool:
    """[P3-FIX W1-P3-1] 检查 URI→EventType 缓存是否已过期。

    TTL=0 表示永不过期（向后兼容）。使用 monotonic 时间避免系统时钟调整干扰。
    """
    if _CACHE_TTL_S <= 0.0:
        return False
    return (time.monotonic() - _cache_build_time) > _CACHE_TTL_S


def _build_eventtype_index():
    """构建 uri string → EventType enum 的索引表（TTL-aware 初始化）。

    [P2-FIX P2-08] Uses _index_lock to protect dict mutation during concurrent initialization.
    [P3-FIX W1-P3-1] 缓存过期后自动重建，支持动态 organ 加载时 EventType 枚举扩展的场景。
    """
    global _URI_TO_EVENTTYPE_CACHE, _cache_build_time
    if _URI_TO_EVENTTYPE_CACHE and not _is_cache_expired():
        return
    with _index_lock:
        # Double-check after acquiring lock (covers both empty and expired cases)
        if _URI_TO_EVENTTYPE_CACHE and not _is_cache_expired():
            return
        try:
            from nucleus.Z_Microkernel.organs.event_bus import EventType

            _URI_TO_EVENTTYPE_CACHE.clear()
            for et in EventType:
                _URI_TO_EVENTTYPE_CACHE[et.value] = et
            _cache_build_time = time.monotonic()
            _log.debug(
                "[MicrokernelBusAdapter] EventType index rebuilt (%d entries, TTL=%.0fs)",
                len(_URI_TO_EVENTTYPE_CACHE),
                _CACHE_TTL_S,
            )
        except ImportError as exc:
            _log.warning("[MicrokernelBusAdapter] Could not build EventType index (EventType unavailable): %s", exc)

# [P1-FIX TD-12] _ZMK_BUS/_wildcard_registered 移入 MicrokernelBusAdapter 单例管理


class _ZmkBusRef:
    """[P1-FIX P1-07] 单例管理器：替代模块级全局变量，
    添加类级初始化锁防止多线程懒加载竞态。"""
    _instance: MicrokernelBusAdapter | None = None
    _zmk_bus: Any | None = None  # 懒加载 Z-Microkernel EventBus
    _wildcard_registered: bool = False  # 防止通配符重复注册
    _init_lock = threading.Lock()  # [P1-FIX P1-07] 保护懒加载初始化

    @classmethod
    def get_zmk_bus(cls):
        # [P1-FIX P1-07] double-check locking pattern
        if cls._zmk_bus is None:
            with cls._init_lock:
                # double-check after acquiring lock
                if cls._zmk_bus is None:
                    from nucleus.Z_Microkernel.organs.event_bus import EventBus as ZMKEventBus
                    # [P2-FIX V6-总线层-11] 所有 ZMKEventBus 初始化必须在锁内完成，
                    # 避免多个线程同时创建实例导致状态不一致
                    zmk_bus = ZMKEventBus()
                    # 写入类属性（写屏障确保对其他线程可见）
                    cls._zmk_bus = zmk_bus
                    _log.debug("[MicrokernelBusAdapter] Z-Microkernel EventBus loaded")
        return cls._zmk_bus


def _get_bosevent():
    """懒加载标准 BOSEvent。"""
    from nucleus.shared.bus.event_bus import BOSEvent

    return BOSEvent


# [ADAPTER] 缓存 BOSEvent 类型引用
_BOSEvent: Any | None = None


def _bosevent_cls():
    global _BOSEvent
    if _BOSEvent is None:
        _BOSEvent = _get_bosevent()
    return _BOSEvent


class MicrokernelBusAdapter:
    """
    [ADAPTER] Z-Microkernel EventBus → IEventBus 适配器

    包装 nucleus/Z_Microkernel/organs/event_bus.py 的 EventBus 单例，
    对外暴露 IEventBus 接口。

    使用示例:
        from nucleus.shared.bus.adapters.microkernel_bus_adapter import MicrokernelBusAdapter

        adapter = MicrokernelBusAdapter()
        await adapter.publish(bosevent)  # BOSEvent 发布到 Z-Microkernel 总线
        adapter.subscribe("task.*", handler)  # URI pattern 订阅

    已知局限:
        - subscribe() 仅支持精确 EventType.value 映射，不支持嵌套通配符
        - 同步处理器通过 asyncio.iscoroutine 混合调用
    """

    _instance: MicrokernelBusAdapter | None = None
    # [ADAPTER] 实例属性类型声明（pyright 需在类体顶层感知）
    _handlers: dict[str, list[Callable]]  # type: ignore[attr-defined]
    _handlers_lock: threading.Lock  # [P2-FIX] 保护 _handlers 读写

    def __new__(cls) -> MicrokernelBusAdapter:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._handlers = {}  # type: ignore[attr-defined]
            cls._instance._handlers_lock = threading.Lock()  # type: ignore[attr-defined]
        return cls._instance

    # -------------------------------------------------------------------------
    # IEventBus 接口实现
    # -------------------------------------------------------------------------

    def subscribe(self, pattern: str, callback: Callable[[Any], Any]) -> None:
        """
        [ADAPTER] 通过 URI pattern 订阅。

        由于 Z-Microkernel EventBus 使用 EventType Enum 订阅，
        我们维护一个本地的 handler 映射，在 Z-Microkernel 事件到达时
        过滤并转发到匹配的 pattern handler。
        """
        with self._handlers_lock:
            if pattern not in self._handlers:
                self._handlers[pattern] = []
                # [P1-FIX W1-P1-1] _wildcard_registered 检查必须在 _init_lock 内，
                # 防止多线程同时通过检查导致重复订阅通配符
                with _ZmkBusRef._init_lock:
                    if not _ZmkBusRef._wildcard_registered:
                        _ZmkBusRef.get_zmk_bus().subscribe_wildcard("*", self._wildcard_forwarder)
                        _ZmkBusRef._wildcard_registered = True
            self._handlers[pattern].append(callback)
        _log.debug(f"[MicrokernelBusAdapter] Subscribed to pattern: {pattern}")

    async def publish(self, event: Any) -> None:
        """
        [ADAPTER] 发布事件到 Z-Microkernel 总线。

        如果 event 是 BOSEvent → 转换为 BosEvent → 发布
        如果 event 已是 BosEvent → 直接发布
        """
        BOSEvent_cls = _bosevent_cls()

        if isinstance(event, BOSEvent_cls):
            # [ADAPTER] BOSEvent → BosEvent 转换
            from nucleus.Z_Microkernel.organs.event_bus import BosEvent, EventType

            # [TD-23] O(1) 索引查找替代 O(n) 遍历
            _build_eventtype_index()
            event_type_str = event.uri
            matched_type: EventType | None = _URI_TO_EVENTTYPE_CACHE.get(event_type_str)

            if matched_type is None:
                _log.warning(
                    f"[MicrokernelBusAdapter] BOSEvent uri '{event_type_str}' "
                    "does not match any EventType, falling back to SYSTEM_STARTED"
                )
                matched_type = EventType.SYSTEM_STARTED

            bos_event = BosEvent(
                event_type=matched_type,
                source=event.source,
                target=None,
                payload=event.payload,
                trace_id=getattr(event, "trace_id", None),
            )
            await _ZmkBusRef.get_zmk_bus().publish(bos_event)
        else:
            # 已是 BosEvent，直接发布
            await _ZmkBusRef.get_zmk_bus().publish(event)

    def start(self) -> None:
        """[ADAPTER] 启动 Z-Microkernel 总线生命周期。

        [P3-FIX V6-总线层-12] 与 EventBus.lifecycle() 的 asynccontextmanager 接口对齐。
        此处为同步接口，直接设置标志；建议调用方使用 lifecycle() 管理总线生命周期。
        """
        _ZmkBusRef.get_zmk_bus().lifetime_started = True  # type: ignore[attr-defined]
        _log.debug("[MicrokernelBusAdapter] start() called — legacy sync flag set")

    async def stop(self) -> None:
        """[ADAPTER] 停止 Z-Microkernel 总线生命周期。"""
        _log.debug("[MicrokernelBusAdapter] stop() called (no-op, Z-MK bus manages its own lifecycle)")

    # -------------------------------------------------------------------------
    # 内部转发逻辑
    # -------------------------------------------------------------------------

    async def _wildcard_forwarder(self, zmk_event: Any) -> None:
        """
        [ADAPTER] 通配符事件转发器。

        当 Z-Microkernel 总线收到事件时，此函数被调用，
        将 BosEvent 转换为 BOSEvent 并分发给匹配的 pattern handler。
        """
        import fnmatch

        # [TD-23] 初始化索引（确保索引已构建）
        _build_eventtype_index()

        BOSEvent_cls = _bosevent_cls()
        event_uri = zmk_event.event_type.value

        # [ADAPTER] BosEvent → BOSEvent 转换
        bosevent = BOSEvent_cls(
            uri=event_uri,
            source=zmk_event.source,
            payload=zmk_event.payload,
            trace_id=zmk_event.trace_id,
            parent_id=None,
            cause_uri=None,
        )

        # [P2-FIX] _handlers 读操作加锁，保持与写操作一致性
        with self._handlers_lock:
            handler_items = list(self._handlers.items())
        for pattern, handlers in handler_items:
            if fnmatch.fnmatch(event_uri, pattern):
                for handler in handlers:
                    if inspect.iscoroutinefunction(handler):
                        await handler(bosevent)
                    else:
                        handler(bosevent)


def get_microkernel_bus_adapter() -> MicrokernelBusAdapter:
    """获取 MicrokernelBusAdapter 单例。"""
    return MicrokernelBusAdapter()


__all__ = ["MicrokernelBusAdapter", "get_microkernel_bus_adapter"]
