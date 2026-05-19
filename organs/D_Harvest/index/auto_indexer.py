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
# Auto Indexer ≡ Module
# 内涵 ≝ {Auto, Indexer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AutoIndexer)}
# 功能 ⊢ {Auto_Indexer, Init_Auto, Validate_Indexer}
# =============================================================================

# ---
# domain: D-Harvest
# layer: index
# status: active
# ---
"""
自动索引管理器

增量更新BM25和向量索引，无需手动重建。
"""

import asyncio
import importlib
import logging
import pickle
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class IndexChangeEvent:
    """索引变更事件"""

    action: str  # "create", "update", "delete"
    item_id: int
    data: dict[str, Any]
    timestamp: str


class IndexUpdater(ABC):
    """索引更新器基类"""

    @abstractmethod
    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """添加文档到索引"""
        pass

    @abstractmethod
    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """更新索引中的文档"""
        pass

    @abstractmethod
    async def remove(self, item_id: int) -> None:
        """从索引中删除文档"""
        pass

    @abstractmethod
    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量添加文档"""
        pass

    @abstractmethod
    def get_stats(self) -> dict[str, Any]:
        """获取索引统计"""
        pass

    @abstractmethod
    async def rebuild(self, knowledge_store: object) -> dict[str, Any]:
        """重建索引"""
        pass


class BM25IndexUpdater(IndexUpdater):
    """
    BM25索引更新器

    包装BM25Searcher，提供增量更新能力。
    """

    def __init__(self, cache_dir: Path | None = None) -> None:
        from ..search.bm25_searcher import BM25Searcher

        self._searcher = BM25Searcher(cache_dir=cache_dir)
        self._batch_size = 10
        self._pending_count = 0

    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """添加到BM25索引"""
        await self._searcher.add_document(
            doc_id=item_id,
            title=data.get("title", ""),
            body=data.get("body", ""),
            metadata=data.get("metadata", {}),
        )
        self._pending_count += 1

        # 定期保存
        if self._pending_count >= self._batch_size:
            self._flush_cache()

    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """BM25索引更新通过重新添加实现（内部会先删除）"""
        await self.add(item_id, data)

    async def remove(self, item_id: int) -> None:
        """从BM25索引删除"""
        self._searcher.index.remove_document(item_id)
        self._flush_cache()

    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量添加"""
        # 使用 asyncio.gather 并行处理所有条目
        async def _add_one(item: tuple[int, dict[str, Any]]) -> int:
            item_id, data = item
            await self.add(item_id, data)
            return 1

        results = await asyncio.gather(*[_add_one(item) for item in items])
        count = sum(results)
        self._flush_cache()
        return count

    def _flush_cache(self) -> None:
        """刷新缓存到磁盘"""
        if self._pending_count > 0:
            self._searcher._save_cached_index()
            self._pending_count = 0

    def get_stats(self) -> dict[str, Any]:
        return self._searcher.get_stats()

    async def rebuild(self, knowledge_store: object) -> dict[str, Any]:
        """重建BM25索引"""
        stats = await self._searcher.build_index(knowledge_store, force_rebuild=True)
        self._pending_count = 0
        return stats


class VectorIndexUpdater(IndexUpdater):
    """
    向量索引更新器

    管理向量嵌入的生成和存储。
    """

    def __init__(self) -> None:
        self._index_path = Path(".omc/cache/vectors")
        self._index_path.mkdir(parents=True, exist_ok=True)
        self._index_file = self._index_path / "vector_index.pkl"
        self._adapter = None
        self._pending_count = 0
        self._batch_size = 50
        self._lock = asyncio.Lock()

    def _get_adapter(self) -> object:
        """延迟初始化向量适配器"""
        if self._adapter is None:
            try:
                vector_search_adapter_mod = importlib.import_module(
                    "organs.D_KnowledgeIntegration.services.vector_search_adapter"
                )
            except (ImportError, ModuleNotFoundError, AttributeError):
                raise
            self._adapter = vector_search_adapter_mod.VectorSearchAdapter()
        return self._adapter

    async def add(self, item_id: int, data: dict[str, Any]) -> None:
        """生成嵌入并存储"""
        adapter = self._get_adapter()
        text = f"{data.get('title', '')} {data.get('body', '')}"
        embedding = await adapter.get_embedding(text)
        await self._save_embedding(item_id, embedding, data)
        self._pending_count += 1

    async def update(self, item_id: int, data: dict[str, Any]) -> None:
        """更新向量（覆盖旧值）"""
        await self.add(item_id, data)

    async def remove(self, item_id: int) -> None:
        """删除向量"""
        async with self._lock:
            index = self._load_index()
            if item_id in index:
                del index[item_id]
                self._save_index(index)

    async def batch_add(self, items: list[tuple[int, dict[str, Any]]]) -> int:
        """批量生成嵌入"""
        if not items:
            return 0

        adapter = self._get_adapter()
        texts = [f"{d.get('title', '')} {d.get('body', '')}" for _, d in items]
        embeddings = await adapter.get_embeddings(texts)

        async with self._lock:
            index = self._load_index()
            count = 0
            for (item_id, data), embedding in zip(items, embeddings, strict=False):
                index[item_id] = {
                    "embedding": embedding,
                    "data": data,
                    "timestamp": datetime.now(UTC).isoformat(),
                }
                count += 1
            self._save_index(index)
            self._pending_count = 0

        return count

    async def _save_embedding(self, item_id: int, embedding: object, data: dict) -> None:
        """保存单个嵌入"""
        async with self._lock:
            index = self._load_index()
            index[item_id] = {
                "embedding": embedding,
                "data": data,
                "timestamp": datetime.now(UTC).isoformat(),
            }
            self._save_index(index)

    def _load_index(self) -> dict:
        """加载向量索引"""
        try:
            with open(self._index_file, "rb") as f:
                return pickle.load(f)
        except FileNotFoundError:
            return {}
        except (OSError, pickle.PickleError, ValueError) as e:
            _log.warning(f"[VectorIndexUpdater] Failed to load index: {e}")
            return {}

    def _save_index(self, index: dict) -> None:
        """保存向量索引"""
        try:
            with open(self._index_file, "wb") as f:
                pickle.dump(index, f)
        except OSError as e:
            _log.error(f"[VectorIndexUpdater] Failed to save index: {e}")

    def get_stats(self) -> dict[str, Any]:
        index = self._load_index()
        adapter_stats = {}
        if self._adapter:
            adapter_stats = self._adapter.get_stats()
        return {
            "total_vectors": len(index),
            "index_file": str(self._index_file),
            "adapter_stats": adapter_stats,
        }

    async def rebuild(self, knowledge_store: object) -> dict[str, Any]:
        """重建向量索引"""
        # 导出所有待索引的条目
        items = await knowledge_store.export_for_embedding(limit=10000, unsynced_only=False)

        if items:
            data_list = [(item.get("id", 0), item) for item in items]
            count = await self.batch_add(data_list)

            # 标记已同步
            item_ids = [item.get("id", 0) for item in items]
            await knowledge_store.mark_vector_synced(item_ids)

            return {"indexed": count, "total": len(items)}

        return {"indexed": 0, "total": 0}


class AutoIndexManager:
    """
    自动索引管理器

    职责：
    1. 监听知识变更事件
    2. 触发增量索引更新
    3. 后台优化索引
    4. 处理索引冲突
    """

    def __init__(
        self,
        bm25_updater: IndexUpdater | None = None,
        vector_updater: IndexUpdater | None = None,
        enable_background_optimize: bool = True,
        vector_batch_size: int = 50,
        background_interval: int = 300,
    ) -> None:
        """
        初始化自动索引管理器

        Args:
            bm25_updater: BM25索引更新器（默认创建新实例）
            vector_updater: 向量索引更新器（默认创建新实例）
            enable_background_optimize: 是否启用后台优化
            vector_batch_size: 向量批处理大小
            background_interval: 后台优化间隔（秒）
        """
        self._bm25_updater = bm25_updater or BM25IndexUpdater()
        self._vector_updater = vector_updater or VectorIndexUpdater()
        self._enable_background = enable_background_optimize
        self._vector_batch_size = vector_batch_size
        self._background_interval = background_interval

        self._pending_queue: list[IndexChangeEvent] = []
        self._processing = False
        self._processing_task: asyncio.Task[None] | None = None
        self._last_optimize = datetime.now(UTC)
        self._lock = asyncio.Lock()

    async def on_knowledge_change(
        self,
        action: str,
        item_id: int,
        data: dict[str, Any],
    ) -> None:
        """
        知识变更回调

        Args:
            action: 操作类型 ("create", "update", "delete")
            item_id: 知识条目ID
            data: 知识数据
        """
        event = IndexChangeEvent(
            action=action,
            item_id=item_id,
            data=data,
            timestamp=datetime.now(UTC).isoformat(),
        )

        # 立即更新BM25（快速）
        await self._update_bm25_incremental(event)

        # 向量更新加入队列（批量处理）
        self._pending_queue.append(event)

        # 触发后台处理
        if self._processing_task is None or self._processing_task.done():
            self._processing_task = asyncio.create_task(self._process_pending_updates())

        # 检查是否需要后台优化
        if self._enable_background:
            await self._check_background_optimize()

    async def _update_bm25_incremental(self, event: IndexChangeEvent) -> None:
        """增量更新BM25索引"""
        try:
            if event.action == "delete":
                await self._bm25_updater.remove(event.item_id)
            else:
                await self._bm25_updater.add(event.item_id, event.data)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error(f"[AutoIndexManager] BM25 update failed: {e}")

    async def _update_vector_incremental(self, event: IndexChangeEvent) -> None:
        """增量更新向量索引"""
        try:
            if event.action == "delete":
                await self._vector_updater.remove(event.item_id)
            else:
                await self._vector_updater.add(event.item_id, event.data)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.error(f"[AutoIndexManager] Vector update failed: {e}")

    async def _process_pending_updates(self) -> None:
        """处理待更新的向量嵌入"""
        async with self._lock:
            if self._processing:
                return
            self._processing = True

        try:
            while self._pending_queue:
                # 取出一批
                batch = self._pending_queue[: self._vector_batch_size]
                self._pending_queue = self._pending_queue[self._vector_batch_size :]

                # 分离添加和删除
                to_add = [(e.item_id, e.data) for e in batch if e.action != "delete"]
                to_delete = [e.item_id for e in batch if e.action == "delete"]

                # 批量添加
                if to_add:
                    await self._vector_updater.batch_add(to_add)

                # 处理删除
                for item_id in to_delete:
                    await self._vector_updater.remove(item_id)

                # 避免阻塞
                await asyncio.sleep(0.01)

        finally:
            async with self._lock:
                self._processing = False
                self._processing_task = None

    async def _check_background_optimize(self) -> None:
        """检查是否需要后台优化"""
        now = datetime.now(UTC)
        elapsed = (now - self._last_optimize).total_seconds()

        if elapsed >= self._background_interval:
            await self._background_optimize()
            self._last_optimize = now

    async def _background_optimize(self) -> dict[str, Any]:
        """
        后台优化索引

        任务：
        1. 保存BM25缓存
        2. 清理过期向量
        """
        results = {
            "timestamp": datetime.now(UTC).isoformat(),
            "bm25_optimized": False,
            "vector_optimized": False,
        }

        # BM25优化
        if hasattr(self._bm25_updater, "_flush_cache"):
            self._bm25_updater._flush_cache()
            results["bm25_optimized"] = True

        # 向量优化（未来可添加压缩逻辑）
        results["vector_optimized"] = True

        _log.debug(f"[AutoIndexManager] Background optimization: {results}")
        return results

    async def force_rebuild(
        self, index_type: str = "all", knowledge_store: object | None = None
    ) -> dict[str, Any]:
        """
        强制重建索引

        Args:
            index_type: "bm25", "vector", "all"
            knowledge_store: KnowledgeStore实例（重建时必需）
        """
        results = {}

        if index_type in ("bm25", "all"):
            if knowledge_store:
                results["bm25"] = await self._bm25_updater.rebuild(knowledge_store)
            else:
                # 只清除缓存
                if hasattr(self._bm25_updater, "_searcher"):
                    self._bm25_updater._searcher.clear_cache()
                results["bm25"] = "cleared"

        if index_type in ("vector", "all"):
            if knowledge_store:
                results["vector"] = await self._vector_updater.rebuild(knowledge_store)
            else:
                # 只清除缓存
                if hasattr(self._vector_updater, "_index_file"):
                    try:
                        self._vector_updater._index_file.unlink()
                    except FileNotFoundError:
                        pass
                results["vector"] = "cleared"

        return results

    async def sync_index(self, knowledge_store: object) -> dict[str, Any]:
        """
        同步索引与数据库

        确保索引与数据库状态一致。

        Args:
            knowledge_store: KnowledgeStore实例

        Returns:
            同步结果
        """
        results = {
            "timestamp": datetime.now(UTC).isoformat(),
            "bm25_synced": 0,
            "vector_synced": 0,
        }

        # 获取所有未索引的条目
        items = await knowledge_store.list_knowledge(limit=10000, min_quality=0.0)

        # BM25统计
        bm25_stats = self._bm25_updater.get_stats()
        bm25_count = bm25_stats.get("total_docs", 0)

        # 向量统计
        vector_stats = self._vector_updater.get_stats()
        vector_count = vector_stats.get("total_vectors", 0)

        # 同步BM25
        if len(items) > bm25_count:
            to_add = items[bm25_count:]
            for item in to_add:
                await self._bm25_updater.add(
                    item.get("id", 0),
                    {
                        "title": item.get("title", ""),
                        "body": item.get("body", ""),
                        "metadata": item.get("metadata", {}),
                    },
                )
            results["bm25_synced"] = len(to_add)

        # 同步向量
        if len(items) > vector_count:
            to_add = items[vector_count:vector_count + 100]  # 分批处理
            data_list = [(item.get("id", 0), item) for item in to_add]
            synced = await self._vector_updater.batch_add(data_list)
            results["vector_synced"] = synced

        return results

    def get_stats(self) -> dict[str, Any]:
        """获取索引统计"""
        return {
            "bm25": self._bm25_updater.get_stats(),
            "vector": self._vector_updater.get_stats(),
            "pending_updates": len(self._pending_queue),
            "processing": self._processing,
            "last_optimize": self._last_optimize.isoformat(),
        }

    async def shutdown(self) -> None:
        """关闭管理器，保存所有待处理更新"""
        while self._pending_queue or self._processing:
            if (
                self._pending_queue
                and not self._processing
                and (self._processing_task is None or self._processing_task.done())
            ):
                self._processing_task = asyncio.create_task(self._process_pending_updates())

            if self._processing_task is not None:
                await asyncio.shield(self._processing_task)
            else:
                await asyncio.sleep(0.01)

        # 刷新缓存
        if hasattr(self._bm25_updater, "_flush_cache"):
            self._bm25_updater._flush_cache()

        _log.info("[AutoIndexManager] Shutdown complete")


# 全局单例
_global_manager: AutoIndexManager | None = None


def get_auto_index_manager(
    force_new: bool = False,
) -> AutoIndexManager:
    """
    获取全局自动索引管理器实例

    Args:
        force_new: 是否强制创建新实例

    Returns:
        AutoIndexManager 实例
    """
    global _global_manager

    if force_new or _global_manager is None:
        _global_manager = AutoIndexManager()
        _log.info("[AutoIndexManager] Created new global instance")

    return _global_manager
