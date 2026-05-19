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
# Test Domain Bus ≡ Test
# 内涵 ≝ {Test, Domain, Bus}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDomainBus)}
# 功能 ⊢ {Test_Domain, Domain_Bus, Bus_Init}
# =============================================================================

"""
Tests for Domain Bus
"""

import asyncio
import threading

import pytest

from nucleus.Z_Microkernel.organs.domain.domain_bus import (
    DomainBus,
    Event,
    EventType,
    Response,
    Subscription,
)
from nucleus.Z_Microkernel.organs.domain.models import DomainMessage, MessageType


class TestEvent:
    """Event 数据模型测试"""

    def test_event_creation(self):
        """测试事件创建"""
        event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
            payload={"action": "store", "key": "test"},
        )

        assert event.source_domain == "execution"
        assert event.target_domain == "memory"
        assert event.event_type == EventType.COMMAND
        assert event.payload == {"action": "store", "key": "test"}
        assert event.id is not None
        assert len(event.id) > 0

    def test_event_default_values(self):
        """测试事件默认值"""
        event = Event()

        assert event.source_domain == ""
        assert event.target_domain == ""
        assert event.event_type == EventType.DOMAIN_EVENT
        assert event.payload == {}
        assert event.correlation_id is None
        assert event.causation_id is None

    def test_event_to_message(self):
        """测试事件转换为消息"""
        event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
            payload={"key": "value"},
        )

        message = event.to_message()

        assert message.source_domain == "execution"
        assert message.target_domain == "memory"
        assert message.message_type == MessageType.COMMAND
        assert message.payload == {"key": "value"}

    def test_event_from_message(self):
        """测试消息转换为事件"""
        message = DomainMessage(
            source_domain="memory",
            target_domain="execution",
            message_type=MessageType.QUERY,
            payload={"query": "test"},
        )

        event = Event.from_message(message)

        assert event.source_domain == "memory"
        assert event.target_domain == "execution"
        assert event.event_type == EventType.QUERY
        assert event.payload == {"query": "test"}


class TestSubscription:
    """Subscription 测试"""

    def test_subscription_creation(self):
        """测试订阅创建"""

        def handler(e):
            return None

        sub = Subscription(
            domain="memory",
            handler=handler,
            event_filter=EventType.COMMAND,
        )

        assert sub.domain == "memory"
        assert sub.handler == handler
        assert sub.event_filter == EventType.COMMAND
        assert sub.active is True
        assert sub.id is not None

    def test_subscription_default_values(self):
        """测试订阅默认值"""

        def handler(e):
            return None

        sub = Subscription(domain="test", handler=handler)

        assert sub.event_filter is None
        assert sub.active is True


class TestResponse:
    """Response 测试"""

    def test_response_success(self):
        """测试成功响应"""
        response = Response(success=True, data={"result": "ok"})

        assert response.success is True
        assert response.data == {"result": "ok"}
        assert response.error is None
        assert response.status_code == 200

    def test_response_error(self):
        """测试失败响应"""
        response = Response(
            success=False,
            error="Something went wrong",
            status_code=500,
        )

        assert response.success is False
        assert response.error == "Something went wrong"
        assert response.status_code == 500
        assert response.data is None


class TestDomainBus:
    """DomainBus 核心功能测试"""

    def test_bus_creation(self):
        """测试总线创建"""
        bus = DomainBus(max_workers=5, max_history=500, default_timeout=60.0)

        assert bus.is_running() is True
        assert bus._max_history == 500
        assert bus._default_timeout == 60.0
        assert bus._executor._max_workers == 5

        bus.shutdown()

    def test_bus_shutdown(self):
        """测试总线关闭"""
        bus = DomainBus()
        assert bus.is_running() is True

        bus.shutdown()
        assert bus.is_running() is False

    def test_domain_registration(self):
        """测试域注册"""
        bus = DomainBus()

        bus.register_domain("memory")
        bus.register_domain("execution")

        assert bus.is_domain_registered("memory") is True
        assert bus.is_domain_registered("execution") is True
        assert bus.is_domain_registered("nonexistent") is False

        domains = bus.get_registered_domains()
        assert "memory" in domains
        assert "execution" in domains

        bus.unregister_domain("memory")
        assert bus.is_domain_registered("memory") is False

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_publish_and_subscribe(self):
        """测试发布订阅"""
        bus = DomainBus()
        received_events = []

        async def handler(event: Event):
            received_events.append(event)

        # 订阅
        sub = bus.subscribe("memory", handler, EventType.COMMAND)

        # 发布
        event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
            payload={"action": "test"},
        )
        result = await bus.publish("memory", event)

        assert result is True
        assert len(received_events) == 1
        assert received_events[0].payload == {"action": "test"}

        bus.unsubscribe(sub)
        bus.shutdown()

    @pytest.mark.asyncio
    async def test_publish_with_filter(self):
        """测试带过滤器的事件订阅"""
        bus = DomainBus()
        command_events = []
        query_events = []

        async def command_handler(event: Event):
            command_events.append(event)

        async def query_handler(event: Event):
            query_events.append(event)

        # 订阅不同类型的事件
        bus.subscribe("memory", command_handler, EventType.COMMAND)
        bus.subscribe("memory", query_handler, EventType.QUERY)

        # 发布命令事件
        cmd_event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
        )
        await bus.publish("memory", cmd_event)

        # 发布查询事件
        query_event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.QUERY,
        )
        await bus.publish("memory", query_event)

        assert len(command_events) == 1
        assert len(query_events) == 1

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_request_response(self):
        """测试请求响应模式"""
        bus = DomainBus()

        async def handler(event: Event):
            # 处理请求并发送响应
            request_id = event.payload.get("request_id")
            response = Response(
                success=True,
                data={"result": "processed"},
                request_id=request_id,
            )
            bus.handle_response(request_id, response)

        # 订阅
        bus.subscribe("memory", handler, EventType.QUERY)

        # 请求
        response = await bus.request(
            domain="memory",
            action="get",
            payload={"key": "test"},
            timeout=5.0,
        )

        assert response.success is True
        assert response.data == {"result": "processed"}

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_request_timeout(self):
        """测试请求超时"""
        bus = DomainBus()

        # 不订阅，让请求超时
        response = await bus.request(
            domain="nonexistent",
            action="get",
            payload={},
            timeout=0.1,
        )

        assert response.success is False
        assert "timeout" in response.error.lower()
        assert response.status_code == 504

        bus.shutdown()

    def test_unsubscribe(self):
        """测试取消订阅"""
        bus = DomainBus()
        call_count = 0

        def handler(event: Event):
            nonlocal call_count
            call_count += 1

        sub = bus.subscribe("memory", handler)

        # 取消订阅
        result = bus.unsubscribe(sub)
        assert result is True

        # 再次取消应该返回 False
        result = bus.unsubscribe(sub)
        assert result is False

        bus.shutdown()

    def test_event_history(self):
        """测试事件历史"""
        bus = DomainBus(max_history=10)

        # 发布多个事件
        for i in range(15):
            event = Event(
                source_domain="execution",
                target_domain="memory",
                event_type=EventType.COMMAND,
                payload={"index": i},
            )
            asyncio.run(bus.publish("memory", event))

        # 检查历史记录 (应该只有最新的 10 个)
        history = bus.get_event_history()
        assert len(history) == 10

        # 检查第一个事件的索引 (应该是 5，因为最早的 5 个被丢弃了)
        assert history[0].payload["index"] == 5

        # 按域过滤
        domain_history = bus.get_event_history(domain="memory")
        assert len(domain_history) == 10

        bus.clear_event_history()
        assert len(bus.get_event_history()) == 0

        bus.shutdown()

    def test_get_stats(self):
        """测试统计信息"""
        bus = DomainBus(max_workers=5, max_history=100)

        bus.register_domain("memory")
        bus.register_domain("execution")

        def handler(e):
            pass

        bus.subscribe("memory", handler)
        bus.subscribe("execution", handler)

        stats = bus.get_stats()

        assert stats["registered_domains"] == 2
        assert stats["total_subscriptions"] == 2
        assert stats["max_history"] == 100
        assert stats["max_workers"] == 5

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_publish_no_subscribers(self):
        """测试没有订阅者时发布"""
        bus = DomainBus()

        event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
        )

        result = await bus.publish("memory", event)
        assert result is True

        bus.shutdown()

    def test_thread_safety(self):
        """测试线程安全"""
        bus = DomainBus(max_workers=20)
        event_count = 0
        lock = threading.Lock()

        def handler(event: Event):
            nonlocal event_count
            with lock:
                event_count += 1

        # 多个线程同时订阅
        def subscribe_task(domain_name):
            bus.subscribe(domain_name, handler)

        threads = []
        for i in range(10):
            t = threading.Thread(target=subscribe_task, args=(f"domain_{i}",))
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        stats = bus.get_stats()
        assert stats["total_subscriptions"] == 10

        bus.shutdown()


class TestDomainBusAsync:
    """DomainBus 异步功能测试"""

    @pytest.mark.asyncio
    async def test_async_handler(self):
        """测试异步处理器"""
        bus = DomainBus()
        results = []

        async def async_handler(event: Event):
            await asyncio.sleep(0.01)
            results.append(event.payload)

        bus.subscribe("memory", async_handler)

        event = Event(
            source_domain="execution",
            target_domain="memory",
            event_type=EventType.COMMAND,
            payload={"test": "async"},
        )

        await bus.publish("memory", event)

        assert len(results) == 1
        assert results[0] == {"test": "async"}

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """测试并发请求"""
        bus = DomainBus()

        async def handler(event: Event):
            request_id = event.payload.get("request_id")
            await asyncio.sleep(0.01)
            response = Response(
                success=True,
                data={"id": request_id},
                request_id=request_id,
            )
            bus.handle_response(request_id, response)

        bus.subscribe("memory", handler)

        # 并发发送多个请求
        tasks = [bus.request("memory", "get", {"key": f"test_{i}"}) for i in range(5)]
        responses = await asyncio.gather(*tasks)

        assert len(responses) == 5
        for _i, response in enumerate(responses):
            assert response.success is True

        bus.shutdown()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
