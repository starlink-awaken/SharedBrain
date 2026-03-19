# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---
from __future__ import annotations

"""
向量嵌入同步管理器

负责将 KnowledgeStore 中的知识同步到向量数据库，支持语义检索。

特性：
- 批量生成文本嵌入
- 增量同步（只处理未同步的条目）
- 支持多种嵌入提供商（OpenAI, local, mock）
- 同步状态跟踪
"""

import asyncio
import hashlib
import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any, Protocol

if TYPE_CHECKING:
    from ..storage.knowledge_store import KnowledgeStore

_log = logging.getLogger(__name__)


class EmbeddingProvider(Protocol):
    """嵌入生成器接口"""

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """
        将文本列表转换为嵌入向量

        Args:
            texts: 文本列表

        Returns:
            嵌入向量列表（每个向量是 float 列表）
        """
        ...


@dataclass
class VectorSyncResult:
    """向量同步结果"""
    success: bool
    synced_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    errors: list[str] = None
    duration_ms: float = 0.0

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class MockEmbeddingProvider:
    """
    模拟嵌入生成器（用于测试或降级模式）

    生成固定维度的随机向量，不依赖外部 API。
    """

    def __init__(self, dimension: int = 1536):
        self.dimension = dimension

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """生成确定性伪随机嵌入"""
        import random

        results = []
        for text in texts:
            # 使用文本哈希作为随机种子，保证相同文本产生相同向量
            seed = int(hashlib.md5(text.encode()).hexdigest(), 16) % (2**32)
            rng = random.Random(seed)

            # 生成单位向量
            vec = [rng.gauss(0, 1) for _ in range(self.dimension)]
            norm = sum(x**2 for x in vec) ** 0.5
            vec = [x / norm for x in vec]

            results.append(vec)

        return results


class VectorSyncManager:
    """
    向量同步管理器

    管理知识条目到向量数据库的同步流程。
    """

    DEFAULT_BATCH_SIZE = 50
    DEFAULT_DIMENSION = 1536

    def __init__(
        self,
        knowledge_store: KnowledgeStore | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        vector_db: Any | None = None,
        batch_size: int = DEFAULT_BATCH_SIZE,
    ):
        """
        初始化向量同步管理器

        Args:
            knowledge_store: KnowledgeStore 实例
            embedding_provider: 嵌入生成器（默认使用 MockEmbeddingProvider）
            vector_db: 向量数据库客户端（可选）
            batch_size: 批处理大小
        """
        if knowledge_store is None:
            from ..storage.knowledge_store import KnowledgeStore

            knowledge_store = KnowledgeStore()
        self.store = knowledge_store

        self.embedding_provider = embedding_provider or MockEmbeddingProvider(
            self.DEFAULT_DIMENSION
        )
        self.vector_db = vector_db
        self.batch_size = batch_size

        self._sync_stats = {
            "total_synced": 0,
            "total_failed": 0,
            "last_sync_at": None,
        }

    async def sync_pending_items(
        self,
        limit: int | None = None,
        min_quality: float = 0.6,
    ) -> VectorSyncResult:
        """
        同步待处理的知识条目

        Args:
            limit: 最大同步数量（None 表示无限制）
            min_quality: 最低质量分数

        Returns:
            同步结果
        """
        start_time = datetime.now(UTC)
        result = VectorSyncResult(success=True)

        try:
            # 获取待同步条目
            items = await self.store.export_for_embedding(
                limit=limit or 1000,
                unsynced_only=True,
            )

            # 质量过滤
            items = [i for i in items if i.get("quality_score", 0) >= min_quality]

            if not items:
                _log.info("[VectorSync] No pending items to sync")
                return result

            _log.info(f"[VectorSync] Found {len(items)} items to sync")

            # 批量处理
            for i in range(0, len(items), self.batch_size):
                batch = items[i : i + self.batch_size]
                batch_result = await self._sync_batch(batch)

                result.synced_count += batch_result.synced_count
                result.failed_count += batch_result.failed_count
                result.skipped_count += batch_result.skipped_count
                result.errors.extend(batch_result.errors)

                _log.info(
                    f"[VectorSync] Batch {i//self.batch_size + 1}: "
                    f"synced={batch_result.synced_count}, "
                    f"failed={batch_result.failed_count}"
                )

                # 小延迟避免过载
                if i + self.batch_size < len(items):
                    await asyncio.sleep(0.1)

        except Exception as e:  # noqa: BLE001
            result.success = False
            result.errors.append(str(e))
            _log.error(f"[VectorSync] Sync failed: {e}")

        # 计算耗时
        duration = (datetime.now(UTC) - start_time).total_seconds() * 1000
        result.duration_ms = duration

        # 更新统计
        self._sync_stats["total_synced"] += result.synced_count
        self._sync_stats["total_failed"] += result.failed_count
        self._sync_stats["last_sync_at"] = datetime.now(UTC).isoformat()

        _log.info(
            f"[VectorSync] Completed: {result.synced_count} synced, "
            f"{result.failed_count} failed, {duration:.0f}ms"
        )

        return result

    async def _sync_batch(self, items: list[dict[str, Any]]) -> VectorSyncResult:
        """同步一个批次"""
        result = VectorSyncResult(success=True)

        # 准备文本
        texts = []
        for item in items:
            # 组合标题和正文作为嵌入文本
            title = item.get("title", "")
            body = item.get("body", "")[:2000]  # 限制长度
            text = f"{title}\n\n{body}".strip()
            texts.append(text)

        try:
            # 生成嵌入
            embeddings = await self.embedding_provider.embed(texts)

            # 存储到向量数据库
            if self.vector_db:
                await self._store_in_vector_db(items, embeddings)

            # 标记为已同步
            item_ids = [item["id"] for item in items]
            await self.store.mark_vector_synced(item_ids)

            result.synced_count = len(items)

        except Exception as e:  # noqa: BLE001
            result.success = False
            result.failed_count = len(items)
            result.errors.append(f"Batch sync failed: {e}")
            _log.error(f"[VectorSync] Batch sync failed: {e}")

        return result

    async def _store_in_vector_db(
        self,
        items: list[dict[str, Any]],
        embeddings: list[list[float]],
    ) -> None:
        """
        存储到向量数据库

        如果配置了 vector_db，则使用它存储嵌入。
        这是一个可扩展点，可以接入实际的向量数据库（如 Pinecone, Weaviate, Milvus 等）
        """
        if not self.vector_db:
            return

        # 这里是一个示例接口，实际实现取决于具体的向量数据库
        try:
            vectors = []
            for item, embedding in zip(items, embeddings, strict=False):
                vectors.append(
                    {
                        "id": f"knowledge_{item['id']}",
                        "values": embedding,
                        "metadata": {
                            "title": item.get("title", "")[:100],
                            "uri": item.get("uri", ""),
                            "quality_score": item.get("quality_score", 0),
                            "harvested_at": item.get("harvested_at", ""),
                        },
                    }
                )

            # 假设 vector_db 有 upsert 方法
            if hasattr(self.vector_db, "upsert"):
                await self.vector_db.upsert(vectors)
            else:
                _log.debug("[VectorSync] VectorDB upsert skipped (no upsert method)")

        except Exception as e:  # noqa: BLE001
            _log.warning(f"[VectorSync] VectorDB storage failed: {e}")
            # 不抛出异常，因为 SQLite 标记已同步是主要目标

    async def search_similar(
        self,
        query: str,
        top_k: int = 10,
        min_score: float = 0.7,
    ) -> list[dict[str, Any]]:
        """
        语义相似度搜索

        Args:
            query: 查询文本
            top_k: 返回结果数
            min_score: 最小相似度分数

        Returns:
            相似的知识条目列表
        """
        if not self.vector_db:
            _log.warning("[VectorSync] No vector_db configured, search not available")
            return []

        try:
            # 生成查询嵌入
            query_embedding = await self.embedding_provider.embed([query])

            # 查询向量数据库
            if hasattr(self.vector_db, "query"):
                results = await self.vector_db.query(
                    vector=query_embedding[0],
                    top_k=top_k,
                    filter={"score": {"$gte": min_score}},
                )
                return results
            else:
                _log.warning("[VectorSync] VectorDB has no query method")
                return []

        except Exception as e:  # noqa: BLE001
            _log.error(f"[VectorSync] Similarity search failed: {e}")
            return []

    def get_stats(self) -> dict[str, Any]:
        """获取同步统计信息"""
        return {
            **self._sync_stats,
            "batch_size": self.batch_size,
            "embedding_dimension": self.DEFAULT_DIMENSION,
        }

    async def reset_sync_status(self, item_ids: list[int] | None = None) -> int:
        """
        重置同步状态（用于重新同步）

        Args:
            item_ids: 要重置的条目ID列表（None 表示重置所有）

        Returns:
            重置的条目数量
        """
        conn = self.store._get_connection()
        cursor = conn.cursor()

        if item_ids:
            placeholders = ",".join("?" * len(item_ids))
            cursor.execute(f"""
                UPDATE knowledge_items
                SET vector_synced = 0
                WHERE id IN ({placeholders})
            """, item_ids)
        else:
            cursor.execute("UPDATE knowledge_items SET vector_synced = 0")

        conn.commit()
        count = cursor.rowcount

        _log.info(f"[VectorSync] Reset sync status for {count} items")
        return count
