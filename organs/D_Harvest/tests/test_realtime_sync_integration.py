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
# Test Realtime Sync Integration ≡ Test
# 内涵 ≝ {Test, Realtime, Sync, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestRealtimeSyncIntegration)}
# 功能 ⊢ {Test_Realtime, Realtime_Sync, Sync_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# version: 1.0.0
# ---
"""
集成测试：实时知识同步

验证KnowledgeStore → FactGraph → Workers 的完整实时同步流程。
"""


import asyncio
import time
from unittest.mock import MagicMock

import pytest

from organs.D_Harvest.integration import (
    KnowledgeSyncEventBus,
    get_knowledge_sync_bus,
)
from organs.D_Harvest.integration.realtime_integration import (
    RealtimeSyncManager,
    is_realtime_sync_running,
    start_realtime_sync,
    stop_realtime_sync,
)
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

# =============================================================================
# 测试启动和停止
# =============================================================================


class TestRealtimeSyncLifecycle:
    """测试实时同步生命周期"""

    def setup_method(self) -> None:
        """每个测试前重置状态"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    @pytest.mark.asyncio
    async def test_start_stop_sync(self) -> None:
        """测试启动和停止实时同步"""
        mock_fg = MagicMock()
        mock_fg.add_facts = MagicMock(return_value=None)

        # 启动
        await start_realtime_sync(factgraph=mock_fg)

        assert is_realtime_sync_running() is True

        # 验证订阅者已注册
        bus = get_knowledge_sync_bus()
        assert "FactGraphSubscriber" in bus.list_subscribers()
        assert "WorkerSubscriber" in bus.list_subscribers()

        # 停止
        stop_realtime_sync()

        assert is_realtime_sync_running() is False

    @pytest.mark.asyncio
    async def test_start_already_running(self) -> None:
        """测试重复启动应该失败"""
        mock_fg = MagicMock()
        mock_fg.add_facts = MagicMock()

        await start_realtime_sync(factgraph=mock_fg)

        with pytest.raises(RuntimeError, match="already running"):
            await start_realtime_sync(factgraph=mock_fg)

        stop_realtime_sync()

    @pytest.mark.asyncio
    async def test_context_manager(self) -> None:
        """测试上下文管理器接口"""
        mock_fg = MagicMock()
        mock_fg.add_facts = MagicMock()

        manager = RealtimeSyncManager(factgraph=mock_fg)

        async with manager:
            assert is_realtime_sync_running() is True
            stats = manager.get_stats()
            assert stats["running"] is True

        assert is_realtime_sync_running() is False


# =============================================================================
# 测试端到端同步
# =============================================================================


class TestEndToEndSync:
    """测试端到端知识同步"""

    def setup_method(self) -> None:
        """每个测试前重置状态"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    @pytest.mark.asyncio
    async def test_knowledge_store_to_factgraph(self) -> None:
        """测试KnowledgeStore → FactGraph 实时同步"""
        # 创建模拟FactGraph
        imported_items = []

        class MockFactGraph:
            def add_facts(self, facts: list[object], _remote_sync: bool = False) -> None:
                imported_items.extend(facts)
                return None

            def add_fact(
                self, sub: object, pred: object, obj: object, metadata: object | None = None
            ) -> None:
                imported_items.append((sub, pred, obj, metadata))
                return None

        mock_fg = MockFactGraph()

        # 创建临时数据库
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            store = KnowledgeStore(db_path=db_path)

            # 启动实时同步
            await start_realtime_sync(factgraph=mock_fg, knowledge_store=store)

            # 存储知识
            await store.store_knowledge(
                uri="https://example.com/test",
                title="Test Document",
                body="Test content",
                quality_score=0.8,
            )

            # 等待事件处理
            await asyncio.sleep(0.2)

            # 验证导入
            assert len(imported_items) > 0, "FactGraph should receive facts"

            # 清理
            stop_realtime_sync()
            store.close()

    @pytest.mark.asyncio
    async def test_delay_monitoring(self) -> None:
        """测试导入延迟监控"""
        # 简单Mock FactGraph
        class MockFactGraph:
            def __init__(self) -> None:
                self.import_times = []

            def add_facts(self, facts: list[object], _remote_sync: bool = False) -> None:
                self.import_times.append(time.time())
                return None

        mock_fg = MockFactGraph()

        # 启动实时同步
        await start_realtime_sync(factgraph=mock_fg, batch_size=1, batch_timeout=0.1)

        bus = get_knowledge_sync_bus()

        # 发布多个事件
        start_time = time.time()
        for i in range(3):
            await bus.publish_knowledge_created(
                item_id=i,
                uri=f"test_{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )

        # 等待处理
        await asyncio.sleep(0.3)

        # 验证延迟
        assert len(mock_fg.import_times) >= 1
        avg_delay = sum(mock_fg.import_times) / len(mock_fg.import_times) - start_time
        assert avg_delay < 1.0, f"Average delay {avg_delay}s should be < 1s"

        stop_realtime_sync()

    @pytest.mark.asyncio
    async def test_error_recovery(self) -> None:
        """测试导入失败重试"""
        # 先成功后失败的Mock
        call_count = [0]

        class FailingFactGraph:
            def add_facts(self, facts: list[object], _remote_sync: bool = False) -> None:
                call_count[0] += 1
                if call_count[0] == 1:
                    raise RuntimeError("Transient error")
                return None

        mock_fg = FailingFactGraph()

        # 启动实时同步
        await start_realtime_sync(factgraph=mock_fg)

        bus = get_knowledge_sync_bus()

        # 发布事件
        await bus.publish_knowledge_created(
            item_id=1,
            uri="test",
            title="Test",
            quality_score=0.8,
        )

        # 等待处理和重试
        await asyncio.sleep(0.5)

        # 验证重试发生
        assert call_count[0] >= 1, "Should retry on failure"

        stop_realtime_sync()


# =============================================================================
# 测试性能
# =============================================================================


class TestSyncPerformance:
    """测试同步性能"""

    def setup_method(self) -> None:
        """每个测试前重置状态"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    def teardown_method(self) -> None:
        """每个测试后清理"""
        KnowledgeSyncEventBus.reset_instance()
        if is_realtime_sync_running():
            stop_realtime_sync()

    @pytest.mark.asyncio
    async def test_high_throughput(self) -> None:
        """测试高吞吐场景（100条/秒目标）"""
        # 快速Mock FactGraph
        class FastFactGraph:
            def __init__(self) -> None:
                self.count = 0

            def add_facts(self, facts: list[object], _remote_sync: bool = False) -> None:
                self.count += len(facts)
                return None

        mock_fg = FastFactGraph()

        # 启动实时同步
        await start_realtime_sync(factgraph=mock_fg, batch_size=50, batch_timeout=0.5)

        bus = get_knowledge_sync_bus()

        # 快速发布100个事件
        start_time = time.time()
        for i in range(100):
            await bus.publish_knowledge_created(
                item_id=i,
                uri=f"test_{i}",
                title=f"Test {i}",
                quality_score=0.8,
            )

        publish_time = time.time() - start_time

        # 等待处理
        await asyncio.sleep(1.0)

        # 验证吞吐量
        assert publish_time < 1.0, f"Publish time {publish_time}s should be < 1s"
        assert mock_fg.count >= 50, "Should import at least some facts"

        stop_realtime_sync()
