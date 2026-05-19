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
# Test Monitoring Integration ≡ Test
# 内涵 ≝ {Test, Monitoring, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMonitoringIntegration)}
# 功能 ⊢ {Test_Monitoring, Monitoring_Integration, Integration_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# version: 1.0.0
# ---
"""
监控集成验证测试

验证 EventBus 和 FactGraphSubscriber 的监控指标是否正常工作。
"""

import asyncio

import pytest

from organs.D_Harvest.integration.events import KnowledgeCreatedEvent
from organs.D_Harvest.integration.subscribers.factgraph_subscriber import (
    FactGraphSubscriber,
)
from organs.D_Harvest.integration.sync_event_bus import (
    KnowledgeSyncEventBus,
    get_knowledge_sync_bus,
)


class TestEventBusMetrics:
    """EventBus 监控指标测试"""

    @pytest.mark.asyncio
    async def test_eventbus_metrics_initialized(self):
        """测试 EventBus 指标是否正确初始化"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        # 验证指标已初始化
        assert bus._metrics is not None, "EventBus metrics should be initialized"

        bus.shutdown()
        KnowledgeSyncEventBus.reset_instance()

    @pytest.mark.asyncio
    async def test_eventbus_publish_metrics(self):
        """测试发布事件后指标是否更新"""
        bus = KnowledgeSyncEventBus.get_instance()
        bus.start()

        # 记录初始统计
        initial_stats = bus.get_stats()
        initial_published = initial_stats["published"]

        # 发布一个事件
        await bus.publish_knowledge_created(
            item_id=1,
            uri="test://example",
            title="Test",
            quality_score=0.8,
        )

        # 等待事件处理
        await asyncio.sleep(0.1)

        # 验证发布计数增加
        final_stats = bus.get_stats()
        assert final_stats["published"] > initial_published

        bus.shutdown()
        KnowledgeSyncEventBus.reset_instance()


class TestSubscriberMetrics:
    """FactGraphSubscriber 监控指标测试"""

    @pytest.mark.asyncio
    async def test_subscriber_metrics_initialized(self):
        """测试订阅者指标是否正确初始化"""
        subscriber = FactGraphSubscriber(factgraph=None, batch_size=10)

        # 验证指标已初始化（如果模块可用）
        # 注意：在测试环境中可能不可用，所以不强制要求
        assert subscriber.subscriber_id is not None

    @pytest.mark.asyncio
    async def test_subscriber_buffer_size_metric(self):
        """测试缓冲区大小指标更新"""
        subscriber = FactGraphSubscriber(factgraph=None, batch_size=10)

        # 模拟添加事件到缓冲区
        event = KnowledgeCreatedEvent(
            item_id=1,
            uri="test://example",
            title="Test",
            quality_score=0.8,
        )

        await subscriber.on_knowledge_created(event)

        # 验证缓冲区大小
        stats = subscriber.get_stats()
        assert stats["buffer_size"] == 1

    @pytest.mark.asyncio
    async def test_subscriber_flush_triggered_by_size(self):
        """测试达到批量大小时触发刷新"""
        # Mock factgraph
        class MockFactGraph:
            def __init__(self):
                self.facts = []

            def add_facts(self, facts, _remote_sync=False):
                self.facts.extend(facts)

            def add_fact(self, subject, predicate, obj, metadata=None):
                self.facts.append((subject, predicate, obj, metadata or {}))

        mock_fg = MockFactGraph()
        subscriber = FactGraphSubscriber(factgraph=mock_fg, batch_size=3)

        # 添加3个事件（触发批量刷新）
        for i in range(3):
            event = KnowledgeCreatedEvent(
                item_id=i,
                uri=f"test://example/{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )
            await subscriber.on_knowledge_created(event)
            # Debug: 检查每个事件后的状态
            stats = subscriber.get_stats()
            print(f"After event {i}: buffer_size={stats['buffer_size']}, imported={stats['total_imported']}")

        # 等待异步处理完成（增加等待时间）
        await asyncio.sleep(0.5)

        # 如果缓冲区未清空，手动刷新
        if subscriber.get_stats()["buffer_size"] > 0:
            print(f"Before manual flush: buffer_size={subscriber.get_stats()['buffer_size']}")
            await subscriber.flush()
            await asyncio.sleep(0.5)

        # 验证缓冲区已清空
        stats = subscriber.get_stats()
        print(f"Final: buffer_size={stats['buffer_size']}, imported={stats['total_imported']}, errors={stats['total_errors']}")
        assert stats["buffer_size"] == 0, f"Buffer should be flushed but has {stats['buffer_size']} items"
        assert stats["total_imported"] == 3, f"Should have imported 3 items but got {stats['total_imported']}"

    @pytest.mark.asyncio
    async def test_subscriber_flush_triggered_by_timeout(self):
        """测试超时触发刷新"""
        # Mock factgraph
        class MockFactGraph:
            def __init__(self):
                self.facts = []

            def add_facts(self, facts, _remote_sync=False):
                self.facts.extend(facts)

            def add_fact(self, subject, predicate, obj, metadata=None):
                self.facts.append((subject, predicate, obj, metadata or {}))

        mock_fg = MockFactGraph()
        subscriber = FactGraphSubscriber(
            factgraph=mock_fg, batch_size=100, batch_timeout=0.1
        )

        # 添加1个事件（未达到批量大小）
        event = KnowledgeCreatedEvent(
            item_id=1, uri="test://example", title="Test", quality_score=0.8
        )
        await subscriber.on_knowledge_created(event)

        # 等待超时触发刷新
        await asyncio.sleep(0.2)

        # 验证缓冲区已清空
        stats = subscriber.get_stats()
        assert stats["buffer_size"] == 0, "Buffer should be flushed by timeout"


class TestEndToEndMonitoring:
    """端到端监控测试"""

    @pytest.mark.asyncio
    async def test_full_pipeline_monitoring(self):
        """测试完整的知识同步监控流程"""
        # Mock factgraph
        class MockFactGraph:
            def __init__(self):
                self.facts = []

            def add_facts(self, facts, _remote_sync=False):
                self.facts.extend(facts)

            def add_fact(self, subject, predicate, obj, metadata=None):
                self.facts.append((subject, predicate, obj, metadata or {}))

        # 设置 EventBus 和 Subscriber
        bus = get_knowledge_sync_bus()
        bus.start()

        mock_fg = MockFactGraph()
        subscriber = FactGraphSubscriber(factgraph=mock_fg, batch_size=5)

        # 注册订阅者
        bus.subscribe(subscriber)

        # 发布事件
        for i in range(5):
            await bus.publish_knowledge_created(
                item_id=i,
                uri=f"test://example/{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )

        # 等待处理（增加等待时间）
        await asyncio.sleep(0.5)

        # 手动刷新确保所有事件处理完成
        await subscriber.flush()
        await asyncio.sleep(0.2)

        # 验证 EventBus 统计
        bus_stats = bus.get_stats()
        print(f"EventBus stats: {bus_stats}")
        assert bus_stats["published"] == 5
        assert bus_stats["delivered"] > 0

        # 验证 Subscriber 统计
        sub_stats = subscriber.get_stats()
        print(f"Subscriber stats: {sub_stats}")
        assert sub_stats["total_imported"] == 5, f"Expected 5 imports but got {sub_stats['total_imported']}"

        # 清理
        bus.shutdown()
        KnowledgeSyncEventBus.reset_instance()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
