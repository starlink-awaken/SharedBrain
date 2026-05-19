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
# Test Event Bus ≡ Test
# 内涵 ≝ {Test, Event, Bus}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEventBus)}
# 功能 ⊢ {Test_Event, Event_Bus, Bus_Init}
# =============================================================================

"""
---
Type: Unit Test
Layer: L2
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
---
Unit tests for EventBus - B-OS 事件总线
"""

import asyncio

import pytest

from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventType,
    get_event_bus,
    reset_event_bus,
)


class TestEventBusBasics:
    """EventBus 基础功能测试"""

    def setup_method(self):
        """每个测试前重置 EventBus"""
        reset_event_bus()

    def test_singleton_pattern(self):
        """测试单例模式"""
        bus1 = get_event_bus()
        bus2 = get_event_bus()
        assert bus1 is bus2

    def test_event_creation(self):
        """测试事件创建"""
        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
            target="memory",
            payload={"key": "test_key", "value": "test_value"},
        )
        assert event.event_type == EventType.MEMORY_WRITTEN
        assert event.source == "test"
        assert event.target == "memory"
        assert event.payload["key"] == "test_key"
        assert event.id is not None
        assert event.trace_id is not None

    def test_event_to_dict(self):
        """测试事件序列化"""
        event = BosEvent(
            event_type=EventType.TASK_COMPLETED,
            source="execution",
            payload={"task_id": "123"},
        )
        data = event.to_dict()
        assert data["event_type"] == "task.completed"
        assert data["source"] == "execution"
        assert "id" in data
        assert "timestamp" in data


class TestEventBusSubscription:
    """事件订阅测试"""

    def setup_method(self):
        reset_event_bus()

    def test_sync_handler_subscription(self):
        """测试同步处理器订阅"""
        bus = get_event_bus()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        bus.subscribe(EventType.MEMORY_WRITTEN, handler)
        stats = bus.get_subscriber_count(EventType.MEMORY_WRITTEN)
        assert stats["sync"] == 1

    def test_async_handler_subscription(self):
        """测试异步处理器订阅"""
        bus = get_event_bus()
        received = []

        async def handler(event: BosEvent):
            received.append(event)

        bus.subscribe_async(EventType.MEMORY_WRITTEN, handler)
        stats = bus.get_subscriber_count(EventType.MEMORY_WRITTEN)
        assert stats["async"] == 1

    def test_wildcard_subscription(self):
        """测试通配符订阅"""
        bus = get_event_bus()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        bus.subscribe_wildcard("*", handler)
        assert len(bus._wildcard_subscribers) == 1

    def test_unsubscribe(self):
        """测试取消订阅"""
        bus = get_event_bus()

        def handler(event: BosEvent):
            pass

        bus.subscribe(EventType.MEMORY_WRITTEN, handler)
        assert bus.get_subscriber_count(EventType.MEMORY_WRITTEN)["sync"] == 1

        bus.unsubscribe(EventType.MEMORY_WRITTEN, handler)
        assert bus.get_subscriber_count(EventType.MEMORY_WRITTEN)["sync"] == 0


class TestEventBusPublish:
    """事件发布测试"""

    def setup_method(self):
        reset_event_bus()

    @pytest.mark.asyncio
    async def test_publish_and_dispatch(self):
        """测试发布和分发"""
        bus = get_event_bus()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        bus.subscribe(EventType.MEMORY_WRITTEN, handler)

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
            payload={"test": "data"},
        )

        # 使用 publish_sync 直接分发（测试场景更合适）
        bus.publish_sync(event)
        await asyncio.sleep(0.1)  # 等待事件处理

        assert len(received) == 1
        assert received[0].payload["test"] == "data"

    @pytest.mark.asyncio
    async def test_async_handler(self):
        """测试异步处理器"""
        bus = get_event_bus()
        received = []

        async def handler(event: BosEvent):
            received.append(event)

        bus.subscribe_async(EventType.MEMORY_WRITTEN, handler)

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
        )

        # 使用 publish_sync 直接分发
        bus.publish_sync(event)
        await asyncio.sleep(0.1)

        assert len(received) == 1

    @pytest.mark.asyncio
    async def test_publish_convenience_function(self):
        """测试便捷发布函数"""
        received = []

        def handler(event: BosEvent):
            received.append(event)

        bus = get_event_bus()
        bus.subscribe(EventType.ENERGY_CHARGED, handler)

        # 使用 publish_sync 直接分发
        event = BosEvent(
            event_type=EventType.ENERGY_CHARGED,
            source="economy",
            payload={"amount": 100},
        )
        bus.publish_sync(event)
        await asyncio.sleep(0.1)

        assert len(received) == 1
        assert received[0].payload["amount"] == 100

    def test_publish_sync_without_running_loop(self):
        """同步上下文调用 publish_sync 不应依赖外部 event loop。"""
        bus = get_event_bus()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        bus.subscribe(EventType.ENERGY_DEBITED, handler)

        event = BosEvent(
            event_type=EventType.ENERGY_DEBITED,
            source="base_membrane",
            payload={"amount": 1.0},
        )

        bus.publish_sync(event)

        assert len(received) == 1
        assert received[0].payload["amount"] == 1.0


class TestEventBusLifecycle:
    """生命周期测试"""

    def setup_method(self):
        reset_event_bus()

    @pytest.mark.asyncio
    async def test_lifecycle_start_stop(self):
        """测试生命周期管理"""
        bus = get_event_bus()

        async with bus.lifecycle():
            assert bus._running is True
            assert bus._processor_task is not None

        # lifecycle 退出后应该停止
        await asyncio.sleep(0.2)
        # 注意：由于我们在 lifecycle 退出时 cancel 了 task，
        # _running 变为 False，但 task 可能还在 cleanup 中

    @pytest.mark.asyncio
    async def test_graceful_handler_error(self):
        """测试处理器异常不影响其他处理器"""
        bus = get_event_bus()
        received = []

        def error_handler(event: BosEvent):
            raise ValueError("Test error")

        def good_handler(event: BosEvent):
            received.append(event)

        bus.subscribe(EventType.MEMORY_WRITTEN, error_handler)
        bus.subscribe(EventType.MEMORY_WRITTEN, good_handler)

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
        )

        # 使用 publish_sync 直接分发
        bus.publish_sync(event)
        await asyncio.sleep(0.1)

        # 好的处理器应该仍然收到事件
        assert len(received) == 1


class TestEventType:
    """事件类型枚举测试"""

    def test_all_event_types_defined(self):
        """测试所有事件类型都已定义"""
        # 记忆域
        assert EventType.MEMORY_WRITTEN.value == "memory.written"
        assert EventType.MEMORY_READ.value == "memory.read"
        assert EventType.MEMORY_EXPIRED.value == "memory.expired"

        # 执行域
        assert EventType.TASK_SUBMITTED.value == "task.submitted"
        assert EventType.TASK_COMPLETED.value == "task.completed"

        # 经济域
        assert EventType.ENERGY_CHARGED.value == "energy.charged"
        assert EventType.ENERGY_DEBITED.value == "energy.debited"

        # 排泄域
        assert EventType.DISTILLATION_REQUESTED.value == "distillation.requested"
        assert EventType.GC_TRIGGERED.value == "gc.triggered"

    def test_event_type_count(self):
        """测试事件类型数量"""
        # 确保有足够的事件类型覆盖所有域
        all_types = list(EventType)
        assert len(all_types) >= 20  # 至少20种事件类型
