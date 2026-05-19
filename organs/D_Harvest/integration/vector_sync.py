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
# Vector Sync ≡ Module
# 内涵 ≝ {Vector, Sync}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, VectorSync)}
# 功能 ⊢ {Vector_Sync, Init_Vector, Validate_Sync}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---

"""
向量嵌入同步管理器

负责将 KnowledgeStore 中的知识同步到向量数据库，支持语义检索。

特性：
- 批量生成文本嵌入
- 增量同步（只处理未同步的条目）
- 支持多种嵌入提供商（OpenAI, local, mock, fallback）
- 通过配置灵活切换提供商
- 同步状态跟踪
"""

import asyncio
import logging
import os
import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..embeddings import EmbeddingProvider
    from ..storage.knowledge_store import KnowledgeStore

_log = logging.getLogger(__name__)

_VECTOR_SYNC_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)
_VECTOR_SYNC_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "sqlite3",
    "organs.D_Harvest",
)


def _is_supported_vector_sync_error(exc: BaseException) -> bool:
    """Allow only known builtin/sqlite3/D_Harvest failures to degrade gracefully."""

    exc_module = type(exc).__module__
    return any(
        exc_module == prefix or exc_module.startswith(f"{prefix}.")
        for prefix in _VECTOR_SYNC_SUPPORTED_ERROR_MODULE_PREFIXES
    )


@dataclass
class VectorSyncResult:
    """向量同步结果"""

    success: bool
    synced_count: int = 0
    failed_count: int = 0
    skipped_count: int = 0
    errors: list[str] = None
    duration_ms: float = 0.0

    def __post_init__(self) -> None:
        if self.errors is None:
            self.errors = []


class VectorSyncManager:
    """
    向量同步管理器

    管理知识条目到向量数据库的同步流程。
    支持通过环境变量或构造函数配置嵌入提供商。
    """

    DEFAULT_BATCH_SIZE = 50
    DEFAULT_DIMENSION = 1536

    def __init__(
        self,
        knowledge_store: KnowledgeStore | None = None,
        embedding_provider: EmbeddingProvider | None = None,
        vector_db: object | None = None,
        batch_size: int = DEFAULT_BATCH_SIZE,
        provider_type: str | None = None,
        provider_config: dict[str, Any] | None = None,
    ) -> None:
        """
        初始化向量同步管理器

        Args:
            knowledge_store: KnowledgeStore 实例
            embedding_provider: 嵌入生成器（默认自动检测）
            vector_db: 向量数据库客户端（可选）
            batch_size: 批处理大小
            provider_type: 强制指定提供商类型 ('openai', 'local', 'mock', 'fallback')
            provider_config: 提供商配置字典
                - api_key: OpenAI API Key
                - model: 模型名称
                - dimension: 嵌入维度
                - device: 本地模型设备 (cpu/cuda/mps)
                - cache_dir: 模型缓存目录
        """
        if knowledge_store is None:
            from ..storage.knowledge_store import KnowledgeStore

            knowledge_store = KnowledgeStore()
        self.store = knowledge_store

        # 配置嵌入提供商
        self.provider_config = provider_config or {}
        self._provider_type = provider_type

        if embedding_provider is not None:
            # 使用传入的提供商
            self.embedding_provider = embedding_provider
            _log.info("[VectorSync] Using provided embedding provider")
        else:
            # 自动创建提供商
            self.embedding_provider = self._create_embedding_provider()

        self.vector_db = vector_db
        self.batch_size = batch_size

        self._sync_stats = {
            "total_synced": 0,
            "total_failed": 0,
            "last_sync_at": None,
        }

    def _create_embedding_provider(self) -> EmbeddingProvider:
        """
        根据配置创建嵌入提供商

        配置优先级:
        1. 构造函数传入的 provider_type
        2. EMBEDDING_PROVIDER_TYPE 环境变量
        3. 自动检测最佳可用提供商
        """
        from ..embeddings import (
            FallbackEmbeddingProvider,
            MockEmbeddingProvider,
            create_provider,
        )

        # 确定提供商类型
        provider_type = self._provider_type or os.getenv("EMBEDDING_PROVIDER_TYPE", "auto").lower()

        # 获取配置
        config = self.provider_config.copy()
        dimension = config.get("dimension") or int(
            os.getenv("EMBEDDING_DIMENSION", self.DEFAULT_DIMENSION)
        )

        try:
            if provider_type == "auto":
                # 自动检测最佳提供商
                provider = create_provider(
                    dimension=dimension,
                    api_key=config.get("api_key"),
                    model=config.get("model"),
                )
                _log.info("[VectorSync] Auto-selected embedding provider")
                return provider
            elif provider_type == "fallback":
                provider = FallbackEmbeddingProvider(dimension=dimension)
                _log.info("[VectorSync] Using fallback embedding provider")
                return provider
            else:
                # 指定类型创建
                provider = create_provider(
                    provider_type=provider_type,
                    dimension=dimension,
                    api_key=config.get("api_key"),
                    model=config.get("model"),
                )
                _log.info(f"[VectorSync] Using {provider_type} embedding provider")
                return provider
        except (ValueError, RuntimeError) as e:
            _log.error(
                f"[VectorSync] Failed to create {provider_type} provider: {e}. "
                f"Falling back to Mock."
            )
            return MockEmbeddingProvider(dimension=dimension)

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
                if (
                    not batch_result.success
                    or batch_result.failed_count > 0
                    or len(batch_result.errors) > 0
                ):
                    result.success = False

                _log.info(
                    f"[VectorSync] Batch {i // self.batch_size + 1}: "
                    f"synced={batch_result.synced_count}, "
                    f"failed={batch_result.failed_count}"
                )

                # 小延迟避免过载
                if i + self.batch_size < len(items):
                    await asyncio.sleep(0.1)

        except _VECTOR_SYNC_OPERATIONAL_ERRORS as e:
            if not _is_supported_vector_sync_error(e):
                raise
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

        except _VECTOR_SYNC_OPERATIONAL_ERRORS as e:
            if not _is_supported_vector_sync_error(e):
                raise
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

        except _VECTOR_SYNC_OPERATIONAL_ERRORS as e:
            if not _is_supported_vector_sync_error(e):
                raise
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

        except _VECTOR_SYNC_OPERATIONAL_ERRORS as e:
            if not _is_supported_vector_sync_error(e):
                raise
            _log.error(f"[VectorSync] Similarity search failed: {e}")
            return []

    def get_stats(self) -> dict[str, Any]:
        """获取同步统计信息"""
        return {
            **self._sync_stats,
            "batch_size": self.batch_size,
            "embedding_dimension": getattr(
                self.embedding_provider, "dimension", self.DEFAULT_DIMENSION
            ),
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
            cursor.execute(
                f"""
                UPDATE knowledge_items
                SET vector_synced = 0
                WHERE id IN ({placeholders})
            """,
                item_ids,
            )
        else:
            cursor.execute("UPDATE knowledge_items SET vector_synced = 0")

        conn.commit()
        count = cursor.rowcount

        _log.info(f"[VectorSync] Reset sync status for {count} items")
        return count


# 向后兼容：保留 MockEmbeddingProvider 别名
class MockEmbeddingProvider:
    """向后兼容的 MockEmbeddingProvider 别名，实际实现已移至 embeddings 模块"""

    def __init__(self, dimension: int = 1536) -> None:
        self.dimension = dimension
        self._provider = None

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """委托到 embeddings 模块的实现"""
        if self._provider is None:
            from ..embeddings import MockEmbeddingProvider as RealMockProvider

            self._provider = RealMockProvider(self.dimension)
        return await self._provider.embed(texts)
