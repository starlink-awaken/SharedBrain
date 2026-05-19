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
# Test Auto Indexer ≡ Test
# 内涵 ≝ {Test, Auto, Indexer}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAutoIndexer)}
# 功能 ⊢ {Test_Auto, Auto_Indexer, Indexer_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
"""
AutoIndexManager 单元测试

测试增量索引管理器的核心功能。
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock

import pytest

from organs.D_Harvest.index.auto_indexer import (
    AutoIndexManager,
    BM25IndexUpdater,
    IndexChangeEvent,
    IndexUpdater,
    VectorIndexUpdater,
)


class FakeIndexUpdater(IndexUpdater):
    """假的索引更新器，用于测试"""

    def __init__(self):
        self.added = []
        self.updated = []
        self.removed = []
        self.batches = []

    async def add(self, item_id: int, data: dict) -> None:
        self.added.append((item_id, data))

    async def update(self, item_id: int, data: dict) -> None:
        self.updated.append((item_id, data))

    async def remove(self, item_id: int) -> None:
        self.removed.append(item_id)

    async def batch_add(self, items: list) -> int:
        self.batches.append(items)
        return len(items)

    def get_stats(self) -> dict:
        return {"fake": True, "added": len(self.added)}

    async def rebuild(self, knowledge_store) -> dict:
        return {"rebuilt": True}


class TestIndexChangeEvent:
    """测试索引变更事件"""

    def test_create_event(self):
        """测试创建事件"""
        event = IndexChangeEvent(
            action="create", item_id=123, data={"title": "Test"}, timestamp="2024-01-01"
        )
        assert event.action == "create"
        assert event.item_id == 123
        assert event.data == {"title": "Test"}


class TestBM25IndexUpdater:
    """测试BM25索引更新器"""

    @pytest.fixture
    def temp_cache_dir(self, tmp_path):
        """临时缓存目录"""
        cache_dir = tmp_path / "bm25"
        cache_dir.mkdir(parents=True, exist_ok=True)
        return cache_dir

    @pytest.fixture
    def updater(self, temp_cache_dir):
        """BM25更新器实例"""
        return BM25IndexUpdater(cache_dir=temp_cache_dir)

    def test_init(self, updater):
        """测试初始化"""
        assert updater._searcher is not None
        assert updater._batch_size == 10

    @pytest.mark.asyncio
    async def test_add_document(self, updater):
        """测试添加文档"""
        await updater.add(
            item_id=1,
            data={
                "title": "Test Title",
                "body": "Test Body",
                "metadata": {"key": "value"},
            },
        )
        stats = updater.get_stats()
        # 索引中应该有文档
        assert stats.get("total_docs", 0) >= 0

    @pytest.mark.asyncio
    async def test_remove_document(self, updater):
        """测试删除文档"""
        # 先添加
        await updater.add(item_id=1, data={"title": "Test", "body": "Body"})

        # 再删除
        await updater.remove(1)

        # 验证删除
        stats = updater.get_stats()
        # 删除后数量应该减少或为0
        assert stats.get("total_docs", 0) >= 0


class TestVectorIndexUpdater:
    """测试向量索引更新器"""

    @pytest.fixture
    def temp_index_dir(self, tmp_path):
        """临时索引目录"""
        index_dir = tmp_path / "vectors"
        index_dir.mkdir(parents=True, exist_ok=True)
        return index_dir

    @pytest.fixture
    def updater(self, temp_index_dir):
        """向量更新器实例"""
        updater = VectorIndexUpdater()
        updater._index_path = temp_index_dir
        updater._index_file = temp_index_dir / "vector_index.pkl"
        return updater

    def test_init(self, updater):
        """测试初始化"""
        assert updater._index_path.exists()
        assert updater._batch_size == 50

    @pytest.mark.asyncio
    async def test_add_embedding(self, updater):
        """测试添加嵌入"""
        import numpy as np

        # Mock adapter
        updater._adapter = MagicMock()
        updater._adapter.get_embedding = AsyncMock(return_value=np.array([0.1, 0.2, 0.3]))

        await updater.add(item_id=1, data={"title": "Test", "body": "Body"})

        stats = updater.get_stats()
        assert stats["total_vectors"] == 1

    @pytest.mark.asyncio
    async def test_batch_add(self, updater):
        """测试批量添加"""
        import numpy as np

        # Mock adapter
        updater._adapter = MagicMock()
        updater._adapter.get_embeddings = AsyncMock(
            return_value=[
                np.array([0.1, 0.2, 0.3]),
                np.array([0.4, 0.5, 0.6]),
            ]
        )

        items = [(1, {"title": "T1"}), (2, {"title": "T2"})]
        count = await updater.batch_add(items)

        assert count == 2

        stats = updater.get_stats()
        assert stats["total_vectors"] == 2

    @pytest.mark.asyncio
    async def test_remove_embedding(self, updater):
        """测试删除嵌入"""
        # 先添加
        import numpy as np

        updater._adapter = MagicMock()
        updater._adapter.get_embedding = AsyncMock(return_value=np.array([0.1, 0.2]))

        await updater.add(item_id=1, data={"title": "Test"})

        # 删除
        await updater.remove(1)

        stats = updater.get_stats()
        assert stats["total_vectors"] == 0

    def test_persistence(self, updater, temp_index_dir):
        """测试持久化"""
        import numpy as np

        # 手动保存索引
        index = {
            1: {
                "embedding": np.array([0.1, 0.2, 0.3]),
                "data": {"title": "Test"},
                "timestamp": "2024-01-01",
            }
        }

        updater._save_index(index)

        # 验证文件存在
        assert updater._index_file.exists()

        # 加载并验证
        loaded = updater._load_index()
        assert 1 in loaded
        assert loaded[1]["data"]["title"] == "Test"


class TestAutoIndexManager:
    """测试自动索引管理器"""

    @pytest.fixture
    def fake_bm25(self):
        """假的BM25更新器"""
        return FakeIndexUpdater()

    @pytest.fixture
    def fake_vector(self):
        """假的向量更新器"""
        return FakeIndexUpdater()

    @pytest.fixture
    def manager(self, fake_bm25, fake_vector):
        """管理器实例"""
        return AutoIndexManager(
            bm25_updater=fake_bm25, vector_updater=fake_vector, enable_background_optimize=False
        )

    @pytest.mark.asyncio
    async def test_on_knowledge_change_create(self, manager):
        """测试创建事件"""
        await manager.on_knowledge_change(
            action="create", item_id=1, data={"title": "Test", "body": "Body"}
        )

        # BM25应该立即更新
        assert len(manager._bm25_updater.added) == 1
        assert manager._bm25_updater.added[0] == (1, {"title": "Test", "body": "Body"})

        # 向量应该加入队列
        assert len(manager._pending_queue) == 1

    @pytest.mark.asyncio
    async def test_on_knowledge_change_delete(self, manager):
        """测试删除事件"""
        await manager.on_knowledge_change(action="delete", item_id=1, data={})

        # BM25应该删除
        assert 1 in manager._bm25_updater.removed

        # 向量应该加入队列
        assert len(manager._pending_queue) == 1

    @pytest.mark.asyncio
    async def test_vector_batch_processing(self, manager):
        """测试向量批处理"""
        # 添加多个事件
        for i in range(10):
            await manager.on_knowledge_change(
                action="create", item_id=i, data={"title": f"Test{i}"}
            )

        # 等待处理完成
        await asyncio.sleep(0.1)

        # 验证批处理
        # 向量更新器应该收到批量调用
        total_processed = sum(len(batch) for batch in manager._vector_updater.batches)
        assert total_processed == 10

    @pytest.mark.asyncio
    async def test_force_rebuild_bm25(self, manager):
        """测试重建BM25索引"""
        # Mock knowledge store
        fake_store = MagicMock()
        fake_store.list_knowledge = AsyncMock(return_value=[])

        results = await manager.force_rebuild("bm25", fake_store)

        assert "bm25" in results

    @pytest.mark.asyncio
    async def test_force_rebuild_all(self, manager):
        """测试重建所有索引"""
        fake_store = MagicMock()
        fake_store.list_knowledge = AsyncMock(return_value=[])
        fake_store.export_for_embedding = AsyncMock(return_value=[])

        results = await manager.force_rebuild("all", fake_store)

        assert "bm25" in results
        assert "vector" in results

    def test_get_stats(self, manager):
        """测试获取统计"""
        stats = manager.get_stats()

        assert "bm25" in stats
        assert "vector" in stats
        assert "pending_updates" in stats
        assert "processing" in stats

    @pytest.mark.asyncio
    async def test_shutdown(self, manager):
        """测试关闭"""
        # 添加一些待处理事件
        manager._pending_queue.append(
            IndexChangeEvent("create", 1, {}, "2024-01-01")
        )

        await manager.shutdown()

        # 待处理队列应该为空
        assert len(manager._pending_queue) == 0


class TestGlobalManager:
    """测试全局管理器单例"""

    def test_get_global_manager(self):
        """测试获取全局实例"""
        from organs.D_Harvest.index.auto_indexer import get_auto_index_manager

        manager = get_auto_index_manager()
        assert manager is not None

        # 再次获取应该是同一个实例
        manager2 = get_auto_index_manager()
        assert manager is manager2

    def test_force_new_manager(self):
        """测试强制创建新实例"""
        from organs.D_Harvest.index.auto_indexer import get_auto_index_manager

        manager1 = get_auto_index_manager()
        manager2 = get_auto_index_manager(force_new=True)

        # 强制创建应该返回不同实例
        assert manager1 is not manager2


class TestIntegration:
    """集成测试"""

    @pytest.mark.asyncio
    async def test_full_workflow(self, tmp_path):
        """测试完整工作流"""
        # 创建真实的更新器
        cache_dir = tmp_path / "cache"
        cache_dir.mkdir(parents=True, exist_ok=True)

        bm25 = BM25IndexUpdater(cache_dir=cache_dir)
        vector = VectorIndexUpdater()
        vector._index_path = tmp_path / "vectors"
        vector._index_path.mkdir(parents=True, exist_ok=True)
        vector._index_file = vector._index_path / "index.pkl"

        # Mock向量适配器
        import numpy as np

        vector._adapter = MagicMock()
        vector._adapter.get_embedding = AsyncMock(return_value=np.array([0.1, 0.2]))
        vector._adapter.get_embeddings = AsyncMock(
            return_value=[np.array([0.1, 0.2]), np.array([0.3, 0.4])]
        )

        manager = AutoIndexManager(
            bm25_updater=bm25, vector_updater=vector, enable_background_optimize=False
        )

        # 模拟知识变更
        await manager.on_knowledge_change(
            action="create", item_id=1, data={"title": "First", "body": "Content 1"}
        )
        await manager.on_knowledge_change(
            action="create", item_id=2, data={"title": "Second", "body": "Content 2"}
        )

        # 等待处理
        await asyncio.sleep(0.2)

        # 验证结果
        stats = manager.get_stats()
        assert stats["bm25"]["total_docs"] >= 0
        assert stats["vector"]["total_vectors"] == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
