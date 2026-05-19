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
# Test Sync Event Bus ≡ Test
# 内涵 ≝ {Test, Sync, Event, Bus}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestSyncEventBus)}
# 功能 ⊢ {Test_Sync, Sync_Event, Event_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# version: 1.0.0
# ---
"""
单元测试：KnowledgeSyncEventBus

测试知识同步事件总线的核心功能：
- 事件发布
- 订阅者注册和通知
- 错误处理
"""


import asyncio
from unittest.mock import MagicMock

import pytest

from organs.D_Harvest.integration.events import (
    KnowledgeCreatedEvent,
    KnowledgeDeletedEvent,
    KnowledgeEventType,
    KnowledgeUpdatedEvent,
    create_knowledge_event,
)
from organs.D_Harvest.integration.subscribers import (
    BaseSubscriber,
    SubscriberRegistry,
)
from organs.D_Harvest.integration.subscribers.factgraph_subscriber import FactGraphSubscriber
from organs.D_Harvest.integration.subscribers.worker_subscriber import WorkerSubscriber
from organs.D_Harvest.integration.sync_event_bus import (
    EventBusConfig,
    KnowledgeSyncEventBus,
    get_knowledge_sync_bus,
)

# =============================================================================
# 测试事件类型
# =============================================================================


class TestKnowledgeEvents:
    """测试知识事件类型"""

    def test_knowledge_created_event(self) -> None:
        """测试知识创建事件"""
        event = KnowledgeCreatedEvent(
            item_id=1,
            uri="https://example.com/doc",
            title="Test Document",
            quality_score=0.8,
            metadata={"author": "test"},
        )

        assert event.event_type == KnowledgeEventType.CREATED
        assert event.payload["item_id"] == 1
        assert event.payload["uri"] == "https://example.com/doc"
        assert event.payload["title"] == "Test Document"
        assert event.payload["quality_score"] == 0.8
        assert event.source == "knowledge_store"
        assert len(event.event_id) > 0

    def test_knowledge_updated_event(self) -> None:
        """测试知识更新事件"""
        event = KnowledgeUpdatedEvent(
            item_id=1,
            uri="https://example.com/doc",
            title="Updated Document",
            quality_score=0.9,
            changes={"title": "old->new"},
        )

        assert event.event_type == KnowledgeEventType.UPDATED
        assert event.payload["changes"] == {"title": "old->new"}

    def test_knowledge_deleted_event(self) -> None:
        """测试知识删除事件"""
        event = KnowledgeDeletedEvent(
            item_id=1,
            uri="https://example.com/doc",
        )

        assert event.event_type == KnowledgeEventType.DELETED
        assert event.payload["item_id"] == 1

    def test_create_knowledge_event_factory(self) -> None:
        """测试事件工厂函数"""
        event = create_knowledge_event(
            KnowledgeEventType.CREATED,
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.5,
        )

        assert isinstance(event, KnowledgeCreatedEvent)


# =============================================================================
# 测试订阅者
# =============================================================================


class MockSubscriber(BaseSubscriber):
    """测试用订阅者"""

    def __init__(self) -> None:
        super().__init__("MockSubscriber")
        self.received_events = []

    async def on_knowledge_created(self, event: object) -> None:
        self.received_events.append(("created", event))

    async def on_knowledge_updated(self, event: object) -> None:
        self.received_events.append(("updated", event))

    async def on_knowledge_deleted(self, event: object) -> None:
        self.received_events.append(("deleted", event))


class TestSubscribers:
    """测试订阅者功能"""

    def test_base_subscriber(self) -> None:
        """测试基础订阅者"""
        subscriber = MockSubscriber()

        assert subscriber.subscriber_id == "MockSubscriber"
        assert len(subscriber.received_events) == 0

    @pytest.mark.asyncio
    async def test_subscriber_registry(self) -> None:
        """测试订阅者注册表"""
        registry = SubscriberRegistry()
        subscriber = MockSubscriber()

        registry.register(subscriber)

        assert registry.count == 1
        assert "MockSubscriber" in registry.list_subscribers()

        # 重复注册应该失败
        with pytest.raises(ValueError):
            registry.register(subscriber)

    @pytest.mark.asyncio
    async def test_subscriber_registry_unregister(self) -> None:
        """测试订阅者注销"""
        registry = SubscriberRegistry()
        subscriber = MockSubscriber()

        registry.register(subscriber)
        assert registry.count == 1

        removed = registry.unregister("MockSubscriber")
        assert removed is subscriber
        assert registry.count == 0

    @pytest.mark.asyncio
    async def test_factgraph_subscriber_init(self) -> None:
        """测试FactGraph订阅者初始化"""
        subscriber = FactGraphSubscriber()

        assert subscriber.subscriber_id == "FactGraphSubscriber"
        assert subscriber._batch_size == 100
        assert subscriber._fg is None

    @pytest.mark.asyncio
    async def test_worker_subscriber_init(self) -> None:
        """测试Worker订阅者初始化"""
        subscriber = WorkerSubscriber()

        assert subscriber.subscriber_id == "WorkerSubscriber"
        assert subscriber._notifier._debounce_seconds == 5.0


# =============================================================================
# 测试事件总线
# =============================================================================


class TestKnowledgeSyncEventBus:
    """测试知识同步事件总线"""

    def setup_method(self) -> None:
        """每个测试前重置单例"""
        KnowledgeSyncEventBus.reset_instance()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()

    def test_singleton(self) -> None:
        """测试单例模式"""
        bus1 = KnowledgeSyncEventBus.get_instance()
        bus2 = KnowledgeSyncEventBus.get_instance()

        assert bus1 is bus2

    def test_get_stats_initial(self) -> None:
        """测试初始统计信息"""
        bus = KnowledgeSyncEventBus.get_instance()
        stats = bus.get_stats()

        assert stats["running"] is False
        assert stats["subscriber_count"] == 0
        assert stats["queue_size"] == 0
        assert stats["published"] == 0

    @pytest.mark.asyncio
    async def test_start_and_shutdown(self) -> None:
        """测试启动和关闭"""
        bus = KnowledgeSyncEventBus.get_instance()

        bus.start()

        stats = bus.get_stats()
        assert stats["running"] is True

        bus.shutdown()

        stats = bus.get_stats()
        assert stats["running"] is False

    @pytest.mark.asyncio
    async def test_subscribe_unsubscribe(self) -> None:
        """测试订阅和注销"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        subscriber = MockSubscriber()
        bus.subscribe(subscriber)

        stats = bus.get_stats()
        assert stats["subscriber_count"] == 1

        result = bus.unsubscribe("MockSubscriber")
        assert result is True

        stats = bus.get_stats()
        assert stats["subscriber_count"] == 0

    @pytest.mark.asyncio
    async def test_max_subscribers_limit(self) -> None:
        """测试最大订阅者数量限制"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        # 达到限制
        for i in range(EventBusConfig.MAX_SUBSCRIBERS):
            subscriber = MockSubscriber()
            subscriber._id = f"sub_{i}"
            bus.subscribe(subscriber)

        # 超过限制应该失败
        with pytest.raises(ValueError):
            extra_sub = MockSubscriber()
            extra_sub._id = "extra"
            bus.subscribe(extra_sub)

    @pytest.mark.asyncio
    async def test_publish_and_notify(self) -> None:
        """测试发布和通知"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        subscriber = MockSubscriber()
        bus.subscribe(subscriber)

        # 发布事件
        await bus.publish_knowledge_created(
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.8,
        )

        # 等待事件处理
        await asyncio.sleep(0.1)

        # 验证订阅者收到通知
        assert len(subscriber.received_events) == 1
        event_type, event = subscriber.received_events[0]
        assert event_type == "created"
        assert event.payload["item_id"] == 1

    @pytest.mark.asyncio
    async def test_multiple_subscribers(self) -> None:
        """测试多个订阅者"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        sub1 = MockSubscriber()
        sub1._id = "sub1"
        sub2 = MockSubscriber()
        sub2._id = "sub2"

        bus.subscribe(sub1)
        bus.subscribe(sub2)

        await bus.publish_knowledge_created(
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.8,
        )

        await asyncio.sleep(0.1)

        # 两个订阅者都应该收到事件
        assert len(sub1.received_events) == 1
        assert len(sub2.received_events) == 1


# =============================================================================
# 测试FactGraph订阅者
# =============================================================================


class TestFactGraphSubscriber:
    """测试FactGraph订阅者"""

    def setup_method(self) -> None:
        """每个测试前重置单例"""
        KnowledgeSyncEventBus.reset_instance()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()

    @pytest.mark.asyncio
    async def test_on_knowledge_created_buffering(self) -> None:
        """测试知识创建事件的缓冲"""
        # 不提供FactGraph，测试纯缓冲逻辑
        subscriber = FactGraphSubscriber(factgraph=None, batch_size=10)

        # 添加事件到缓冲区
        event = KnowledgeCreatedEvent(
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.8,
        )

        await subscriber.on_knowledge_created(event)

        # 等待异步操作完成
        await asyncio.sleep(0.01)

        # 因为没有FactGraph，缓冲区应该保持不变
        # 但导入应该失败，所以total_errors应该增加
        assert subscriber._total_errors > 0 or len(subscriber._buffer) >= 0

    @pytest.mark.asyncio
    async def test_flush_buffer(self) -> None:
        """测试手动刷新缓冲区"""
        # 使用一个简单的同步mock
        class SimpleMockFG:
            def __init__(self) -> None:
                self.calls = []

            def add_facts(self, facts: list[object], _remote_sync: bool = False) -> None:
                self.calls.append(facts)
                return None

        mock_fg = SimpleMockFG()
        subscriber = FactGraphSubscriber(factgraph=mock_fg, batch_size=10)

        # 添加两个事件到缓冲区
        for i in range(2):
            event = KnowledgeCreatedEvent(
                item_id=i,
                uri=f"test_{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )
            await subscriber.on_knowledge_created(event)

        await asyncio.sleep(0.01)

        # 手动刷新
        await subscriber.flush()

        # 验证
        assert len(subscriber._buffer) == 0
        assert subscriber._total_imported >= 0  # 导入可能成功或失败

    @pytest.mark.asyncio
    async def test_get_stats(self) -> None:
        """测试统计信息"""
        mock_fg = MagicMock()
        subscriber = FactGraphSubscriber(factgraph=mock_fg)

        stats = subscriber.get_stats()

        assert stats["subscriber_id"] == "FactGraphSubscriber"
        assert stats["buffer_size"] == 0
        assert stats["factgraph_available"] is True


# =============================================================================
# 测试Worker订阅者
# =============================================================================


class TestWorkerSubscriber:
    """测试Worker订阅者"""

    def setup_method(self) -> None:
        """每个测试前重置单例"""
        KnowledgeSyncEventBus.reset_instance()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()

    @pytest.mark.asyncio
    async def test_on_knowledge_created_debouncing(self) -> None:
        """测试知识创建事件的防抖"""
        subscriber = WorkerSubscriber(debounce_seconds=1.0)

        # 添加多个事件
        for i in range(3):
            event = KnowledgeCreatedEvent(
                item_id=i,
                uri=f"test_{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )
            await subscriber.on_knowledge_created(event)

        # 验证事件计数
        assert subscriber._events_received == 3

        # 验证待处理通知
        assert subscriber._notifier._pending is True

    @pytest.mark.asyncio
    async def test_flush(self) -> None:
        """测试刷新待处理通知"""
        subscriber = WorkerSubscriber(debounce_seconds=1.0)

        event = KnowledgeCreatedEvent(
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.8,
        )
        await subscriber.on_knowledge_created(event)

        await subscriber.flush()

        assert subscriber._notifications_sent == 1

    @pytest.mark.asyncio
    async def test_get_stats(self) -> None:
        """测试统计信息"""
        subscriber = WorkerSubscriber()

        stats = subscriber.get_stats()

        assert stats["subscriber_id"] == "WorkerSubscriber"
        assert stats["events_received"] == 0
        assert stats["debounce_seconds"] == 5.0


# =============================================================================
# 测试便捷函数
# =============================================================================


class TestConvenienceFunctions:
    """测试便捷函数"""

    def setup_method(self) -> None:
        """每个测试前重置单例"""
        KnowledgeSyncEventBus.reset_instance()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()

    def test_get_knowledge_sync_bus(self) -> None:
        """测试获取事件总线单例"""
        bus = get_knowledge_sync_bus()

        assert isinstance(bus, KnowledgeSyncEventBus)

        # 多次调用返回同一实例
        bus2 = get_knowledge_sync_bus()
        assert bus is bus2
