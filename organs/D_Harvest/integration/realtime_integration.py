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
# Realtime Integration ≡ Module
# 内涵 ≝ {Realtime, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RealtimeIntegration)}
# 功能 ⊢ {Realtime_Integration, Init_Realtime, Validate_Integration}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# version: 1.0.0
# ---
"""
Real-time FactGraph Integration — 实时FactGraph集成启动器

启动知识同步事件总线，并注册FactGraph订阅者，实现实时推送。

使用示例：
    from organs.D_Harvest.integration.realtime_integration import start_realtime_sync

    # 启动实时同步
    await start_realtime_sync(factgraph=fg, knowledge_store=store)
"""


import asyncio
import logging
from types import TracebackType
from typing import Any

from .subscribers.factgraph_subscriber import FactGraphSubscriber
from .subscribers.worker_subscriber import WorkerSubscriber
from .sync_event_bus import get_knowledge_sync_bus

_log = logging.getLogger(__name__)


# =============================================================================
# 全局状态
# =============================================================================

_realtime_sync_running = False
_sync_task: asyncio.Task | None = None
_fg_subscriber: Any = None
_worker_subscriber: Any = None


# =============================================================================
# 启动函数
# =============================================================================

async def start_realtime_sync(
    factgraph: object,
    knowledge_store: object | None = None,
    enable_worker_notifications: bool = True,
    batch_size: int = 100,
    batch_timeout: float = 1.0,
) -> None:
    """
    启动实时知识同步

    此函数启动事件总线并注册订阅者，实现：
    - KnowledgeStore → FactGraph 实时同步
    - Workers 缓存失效通知

    Args:
        factgraph: FactGraph实例
        knowledge_store: KnowledgeStore实例（可选，用于标记同步状态）
        enable_worker_notifications: 是否启用Workers通知
        batch_size: 批量导入大小
        batch_timeout: 批量超时（秒）

    Raises:
        RuntimeError: 如果实时同步已在运行
    """
    global _realtime_sync_running, _sync_task, _fg_subscriber, _worker_subscriber

    if _realtime_sync_running:
        raise RuntimeError("Real-time sync is already running")

    _log.info("Starting real-time knowledge sync...")

    # 获取事件总线
    bus = get_knowledge_sync_bus()

    # 启动事件总线
    loop = asyncio.get_event_loop()
    bus.start(loop=loop)

    # 注册FactGraph订阅者
    _fg_subscriber = FactGraphSubscriber(
        factgraph=factgraph,
        knowledge_store=knowledge_store,
        batch_size=batch_size,
        batch_timeout=batch_timeout,
    )
    bus.subscribe(_fg_subscriber)
    _log.info("FactGraph subscriber registered")

    # 注册Workers订阅者
    _worker_subscriber = None
    if enable_worker_notifications:
        _worker_subscriber = WorkerSubscriber()
        bus.subscribe(_worker_subscriber)
        _log.info("Worker subscriber registered")

    _realtime_sync_running = True
    _log.info("Real-time knowledge sync started successfully")


def stop_realtime_sync() -> None:
    """
    停止实时知识同步

    关闭事件总线，清理订阅者。
    """
    global _realtime_sync_running, _sync_task, _fg_subscriber, _worker_subscriber

    if not _realtime_sync_running:
        _log.warning("Real-time sync is not running")
        return

    _log.info("Stopping real-time knowledge sync...")

    # 注销订阅者（防止泄漏）
    bus = get_knowledge_sync_bus()
    if _fg_subscriber is not None:
        bus.unsubscribe(_fg_subscriber.subscriber_id)
        _log.info("FactGraph subscriber unsubscribed")
    if _worker_subscriber is not None:
        bus.unsubscribe(_worker_subscriber.subscriber_id)
        _log.info("Worker subscriber unsubscribed")

    # 关闭事件总线
    bus.shutdown()

    # 重置状态
    _realtime_sync_running = False
    _fg_subscriber = None
    _worker_subscriber = None
    if _sync_task and not _sync_task.done():
        _sync_task.cancel()

    _log.info("Real-time knowledge sync stopped")


def is_realtime_sync_running() -> bool:
    """检查实时同步是否正在运行"""
    return _realtime_sync_running


# =============================================================================
# 便捷启动类
# =============================================================================

class RealtimeSyncManager:
    """
    实时同步管理器

    提供上下文管理器接口，便于在daemon启动时使用。

    使用示例：
        manager = RealtimeSyncManager(factgraph=fg, store=store)
        await manager.start()
        ...
        await manager.stop()
    """

    def __init__(
        self,
        factgraph: object,
        knowledge_store: object | None = None,
        enable_worker_notifications: bool = True,
        batch_size: int = 100,
        batch_timeout: float = 1.0,
    ) -> None:
        """
        初始化管理器

        Args:
            factgraph: FactGraph实例
            knowledge_store: KnowledgeStore实例
            enable_worker_notifications: 是否启用Workers通知
            batch_size: 批量导入大小
            batch_timeout: 批量超时
        """
        self.factgraph = factgraph
        self.knowledge_store = knowledge_store
        self.enable_worker_notifications = enable_worker_notifications
        self.batch_size = batch_size
        self.batch_timeout = batch_timeout

    async def start(self) -> None:
        """启动实时同步"""
        await start_realtime_sync(
            factgraph=self.factgraph,
            knowledge_store=self.knowledge_store,
            enable_worker_notifications=self.enable_worker_notifications,
            batch_size=self.batch_size,
            batch_timeout=self.batch_timeout,
        )

    async def stop(self) -> None:
        """停止实时同步"""
        stop_realtime_sync()

    async def __aenter__(self) -> RealtimeSyncManager:
        """异步上下文管理器入口"""
        await self.start()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """异步上下文管理器出口"""
        await self.stop()

    def get_stats(self) -> dict[str, Any]:
        """获取同步统计信息"""
        bus = get_knowledge_sync_bus()
        return {
            "running": is_realtime_sync_running(),
            "event_bus": bus.get_stats(),
            "subscribers": bus.list_subscribers(),
        }


__all__ = [
    "start_realtime_sync",
    "stop_realtime_sync",
    "is_realtime_sync_running",
    "RealtimeSyncManager",
]
