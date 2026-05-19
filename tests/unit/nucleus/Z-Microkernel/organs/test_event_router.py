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
# Test Event Router ≡ Test
# 内涵 ≝ {Test, Event, Router}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestEventRouter)}
# 功能 ⊢ {Test_Event, Event_Router, Router_Init}
# =============================================================================

"""
---
Type: Unit Test
Layer: L3
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Summary: Unit tests for EventRouter.
---

Unit tests for EventRouter - B-OS 事件路由器
"""

import json
import time

from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventType,
    reset_event_bus,
)
from nucleus.Z_Microkernel.organs.event_router import (
    DeadLetter,
    SubscriptionRule,
    get_event_router,
    reset_event_router,
)


class TestEventRouterBasics:
    """EventRouter 基础功能测试"""

    def setup_method(self):
        reset_event_router()
        reset_event_bus()

    def teardown_method(self):
        reset_event_router()
        reset_event_bus()

    def test_singleton_pattern(self):
        """测试单例模式"""
        router1 = get_event_router()
        router2 = get_event_router()
        assert router1 is router2

    def test_stats_initialization(self):
        """测试统计初始化"""
        router = get_event_router()
        stats = router.get_stats()
        assert stats["dlq_size"] == 0
        assert stats["total_subscriptions"] == 0
        assert stats["event_types_with_subscribers"] == 0

    def test_dlq_operations(self):
        """测试死信队列操作"""
        router = get_event_router()
        assert router.get_dlq_size() == 0

        # 清空不存在的 DLQ
        count = router.clear_dlq()
        assert count == 0

    def test_reset_stats(self):
        """测试统计重置"""
        router = get_event_router()
        router.reset_stats()
        stats = router.get_stats()
        # reset_stats clears only the _stats dict, but get_stats() still includes
        # computed fields (dlq_size, total_subscriptions, event_types_with_subscribers)
        assert stats.get("dlq_size") == 0
        assert stats.get("total_subscriptions") == 0


class TestEventRouterRegistration:
    """订阅注册测试"""

    def setup_method(self):
        reset_event_router()
        reset_event_bus()

    def teardown_method(self):
        reset_event_router()
        reset_event_bus()

    def test_register_handler(self):
        """测试注册事件处理器"""
        router = get_event_router()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        router.register(
            EventType.MEMORY_WRITTEN,
            handler,
            description="test_handler",
        )

        stats = router.get_stats()
        assert stats["total_subscriptions"] == 1
        assert stats["event_types_with_subscribers"] == 1

    def test_register_and_dispatch(self):
        """测试注册后事件分发"""
        router = get_event_router()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        router.register(
            EventType.MEMORY_WRITTEN,
            handler,
            description="test_handler",
        )

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
            payload={"key": "value"},
        )

        router._rules[EventType.MEMORY_WRITTEN][0].handler(event)
        assert len(received) == 1
        assert received[0].payload["key"] == "value"

    def test_get_subscriptions(self):
        """测试获取订阅信息"""
        router = get_event_router()

        def handler1(event: BosEvent):
            pass

        def handler2(event: BosEvent):
            pass

        router.register(EventType.MEMORY_WRITTEN, handler1, "handler1")
        router.register(EventType.MEMORY_WRITTEN, handler2, "handler2")

        subs = router.get_subscriptions()
        assert subs[EventType.MEMORY_WRITTEN.value] == 2

    def test_disable_enable(self):
        """测试禁用/启用订阅规则"""
        router = get_event_router()
        received = []

        def handler(event: BosEvent):
            received.append(event)

        router.register(
            EventType.MEMORY_WRITTEN,
            handler,
            description="toggleable_handler",
        )

        # 获取规则
        rule = router._rules[EventType.MEMORY_WRITTEN][0]
        assert rule.enabled is True

        # 禁用
        router.disable(EventType.MEMORY_WRITTEN, "toggleable_handler")
        assert rule.enabled is False

        # 启用
        router.enable(EventType.MEMORY_WRITTEN, "toggleable_handler")
        assert rule.enabled is True


class TestEventRouterDLQ:
    """死信队列测试"""

    def setup_method(self):
        reset_event_router()
        reset_event_bus()

    def teardown_method(self):
        reset_event_router()
        reset_event_bus()

    def test_send_to_dlq(self):
        """测试发送失败事件到 DLQ"""
        router = get_event_router()

        def failing_handler(event: BosEvent):
            raise ValueError("Test error")

        router.register(
            EventType.MEMORY_WRITTEN,
            failing_handler,
            "failing_handler",
        )

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
            payload={},
        )

        # 通过路由器处理器触发失败
        rule = router._rules[EventType.MEMORY_WRITTEN][0]
        router_handler = router._create_router_handler(rule)
        router_handler(event)

        assert router.get_dlq_size() == 1
        dlq = router.get_dlq()[0]
        assert dlq.failed_handler == "failing_handler"
        assert "Test error" in dlq.error

    def test_dlq_persistence(self):
        """测试 DLQ 持久化"""
        router = get_event_router()

        event = BosEvent(
            event_type=EventType.MEMORY_WRITTEN,
            source="test",
            payload={"test": "data"},
        )

        rule = SubscriptionRule(
            event_type=EventType.MEMORY_WRITTEN,
            handler=lambda e: None,
            description="test_rule",
        )

        router._send_to_dlq(event, rule, "test error")

        # 检查文件是否创建
        dlq_files = list(router._dlq_path.glob("dlq-*.json"))
        assert len(dlq_files) >= 1

        # 读取并验证
        with open(dlq_files[0]) as f:
            data = json.load(f)
        assert data["failed_handler"] == "test_rule"
        assert data["error"] == "test error"
        assert data["original_event"]["source"] == "test"


class TestDeadLetterDataclass:
    """DeadLetter 数据类测试"""

    def test_dead_letter_to_dict(self):
        """测试 DeadLetter 序列化"""
        event = BosEvent(
            event_type=EventType.TASK_FAILED,
            source="execution",
            payload={"task_id": "123", "error": "timeout"},
        )

        dl = DeadLetter(
            dlq_id="dlq-test123",
            original_event=event,
            failed_handler="TaskHandler",
            error="Handler exception",
            created_at=1234567890.0,
            retry_count=0,
        )

        data = dl.to_dict()
        assert data["dlq_id"] == "dlq-test123"
        assert data["failed_handler"] == "TaskHandler"
        assert data["error"] == "Handler exception"
        assert data["retry_count"] == 0
        assert data["original_event"]["event_type"] == "task.failed"
        assert data["original_event"]["payload"]["task_id"] == "123"

    def test_retry_count_increment(self):
        """测试重试计数增加"""
        event = BosEvent(
            event_type=EventType.TASK_FAILED,
            source="test",
        )

        dl = DeadLetter(
            dlq_id="dlq-retry",
            original_event=event,
            failed_handler="handler",
            error="error",
            created_at=time.time(),
            retry_count=0,
        )

        dl.retry_count += 1
        assert dl.retry_count == 1
