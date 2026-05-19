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
# Vector Search Adapter ≡ Module
# 内涵 ≝ {Vector, Search, Adapter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, VectorSearchAdapter)}
# 功能 ⊢ {Vector_Search, Search_Adapter, Adapter_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: service
# status: active
# ---
"""
向量搜索适配器 - 整合多种 Embedding 提供商

桥接 D-Harvest embeddings 模块与 KnowledgeQueryService，
支持 OpenAI、Local、Mock、Fallback 等多种嵌入提供商。

特性:
- 统一的 EmbeddingProvider 接口
- 自动检测最佳可用提供商
- 嵌入缓存减少重复计算
- 降级保护机制
"""


import hashlib
import importlib
import logging
import time
from collections.abc import Sequence
from typing import Protocol, cast

import numpy as np
import numpy.typing as npt

_log = logging.getLogger(__name__)

Float32Array = npt.NDArray[np.float32]
StatsValue = object
StatsDict = dict[str, StatsValue]

# 默认配置
DEFAULT_DIMENSION = 1536
CACHE_TTL_SECONDS = 3600  # 1小时
MAX_CACHE_SIZE = 10000


class EmbeddingProvider(Protocol):
    dimension: int

    async def embed(self, texts: list[str]) -> Sequence[Sequence[float]]: ...


class EmbeddingProviderFactory(Protocol):
    def __call__(self, provider_type: str | None = None) -> EmbeddingProvider: ...


class EmbeddingCache:
    """内存嵌入缓存，使用 TTL + LRU 策略"""

    def __init__(self, ttl_seconds: int = CACHE_TTL_SECONDS, max_size: int = MAX_CACHE_SIZE) -> None:
        self.ttl_seconds = ttl_seconds
        self.max_size = max_size
        self._cache: dict[str, tuple[Float32Array, float]] = {}
        self._access_times: dict[str, float] = {}
        self._hits = 0
        self._misses = 0

    def _hash_key(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def get(self, text: str) -> Float32Array | None:
        key = self._hash_key(text)
        if key not in self._cache:
            self._misses += 1
            return None

        embedding, timestamp = self._cache[key]
        current_time = time.time()
        # 检查 TTL
        if current_time - timestamp >= self.ttl_seconds:
            del self._cache[key]
            self._access_times.pop(key, None)
            self._misses += 1
            return None

        # 更新访问时间（LRU）
        self._access_times[key] = current_time
        self._hits += 1
        return embedding

    def set(self, text: str, embedding: Float32Array) -> None:
        key = self._hash_key(text)

        # LRU 驱逐
        if len(self._cache) >= self.max_size and key not in self._cache:
            # 移除最久未使用的
            if self._access_times:
                lru_key = min(self._access_times, key=lambda k: self._access_times[k])
                del self._cache[lru_key]
                del self._access_times[lru_key]

        current_time = time.time()
        self._cache[key] = (embedding, current_time)
        self._access_times[key] = current_time

    def clear(self) -> None:
        self._cache.clear()
        self._access_times.clear()

    def get_stats(self) -> StatsDict:
        total = self._hits + self._misses
        hit_rate = (self._hits / total * 100) if total > 0 else 0.0
        return {
            "size": len(self._cache),
            "max_size": self.max_size,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate_percent": round(hit_rate, 2),
            "ttl_seconds": self.ttl_seconds,
        }


class VectorSearchAdapter:
    """
    向量搜索适配器

    整合 D-Harvest embeddings 提供商，为 KnowledgeQueryService
    提供统一的向量检索接口。

    降级策略:
    1. 优先使用配置的提供商
    2. 提供商不可用时使用缓存
    3. 缓存未命中时使用确定性 hash embedding（最后手段）
    """

    def __init__(
        self,
        provider: EmbeddingProvider | None = None,
        provider_type: str | None = None,
        enable_cache: bool = True,
        cache_ttl: int = CACHE_TTL_SECONDS,
    ) -> None:
        """
        初始化向量搜索适配器

        Args:
            provider: 自定义嵌入提供商
            provider_type: 提供商类型 ('openai', 'local', 'mock', 'fallback', 'auto')
            enable_cache: 是否启用嵌入缓存
            cache_ttl: 缓存TTL（秒）
        """
        self._provider = provider
        self._provider_type = provider_type
        self._cache = EmbeddingCache(ttl_seconds=cache_ttl) if enable_cache else None
        self._dimension = DEFAULT_DIMENSION
        self._initialized = False

        # 统计
        self._stats: dict[str, int] = {
            "total_embeddings": 0,
            "cache_hits": 0,
            "provider_errors": 0,
            "fallback_count": 0,
        }

        # 延迟初始化提供商
        if provider is not None:
            self._dimension = getattr(provider, "dimension", DEFAULT_DIMENSION)
            self._initialized = True

    @property
    def dimension(self) -> int:
        return self._dimension

    def _get_provider(self) -> EmbeddingProvider | None:
        """获取嵌入提供商"""
        if self._provider is not None:
            return self._provider

        if self._initialized:
            return None  # 已经尝试过初始化

        self._initialized = True

        try:
            # 尝试导入 D-Harvest embeddings
            embeddings_mod = importlib.import_module("organs.D_Harvest.embeddings")
            create_provider = cast(EmbeddingProviderFactory, embeddings_mod.create_provider)

            provider = create_provider(provider_type=self._provider_type)
            self._provider = provider
            self._dimension = getattr(provider, "dimension", DEFAULT_DIMENSION)

            _log.info(
                f"[VectorSearchAdapter] Using {type(provider).__name__} "
                f"(dim={self._dimension})"
            )
            return provider

        except ImportError as e:
            _log.warning(f"[VectorSearchAdapter] D-Harvest embeddings unavailable: {e}")
            self._stats["provider_errors"] += 1
            return None
        except (ValueError, RuntimeError) as e:
            _log.warning(f"[VectorSearchAdapter] Provider creation failed: {e}")
            self._stats["provider_errors"] += 1
            return None

    def _fallback_embedding(self, text: str) -> Float32Array:
        """
        降级 embedding：使用确定性 hash 生成向量

        这是最后的手段，确保即使没有真实提供商也能工作。
        虽然语义质量差，但至少能保证相同文本产生相同向量。
        """
        self._stats["fallback_count"] += 1

        # SHA-256 hash → unit vector
        digest = hashlib.sha256(text.encode("utf-8")).digest()

        # 扩展到目标维度
        vec_bytes = digest
        while len(vec_bytes) < self._dimension:
            vec_bytes += hashlib.sha256(vec_bytes).digest()

        # 转换为 float32
        raw = vec_bytes[: self._dimension]
        vec = np.frombuffer(raw, dtype=np.uint8).astype(np.float32)
        vec = (vec / 127.5) - 1.0  # map to [-1, 1]

        # L2 归一化
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm

        return vec

    async def get_embedding(self, text: str) -> Float32Array:
        """
        获取文本的嵌入向量

        优先级:
        1. 缓存
        2. 配置的提供商
        3. 降级 hash embedding

        Args:
            text: 输入文本

        Returns:
            嵌入向量 (numpy array)
        """
        self._stats["total_embeddings"] += 1

        # 1. 检查缓存
        if self._cache is not None:
            cached = self._cache.get(text)
            if cached is not None:
                self._stats["cache_hits"] += 1
                return cached

        # 2. 尝试使用提供商
        provider = self._get_provider()
        if provider is not None:
            try:
                embeddings = await provider.embed([text])
                if embeddings and len(embeddings) > 0:
                    vec = np.asarray(embeddings[0], dtype=np.float32)

                    # 缓存结果
                    if self._cache is not None:
                        self._cache.set(text, vec)

                    return vec

            except RuntimeError as e:
                _log.warning(f"[VectorSearchAdapter] Provider embedding failed: {e}")
                self._stats["provider_errors"] += 1

        # 3. 降级到 hash embedding
        _log.debug("[VectorSearchAdapter] Using fallback hash embedding")
        vec = self._fallback_embedding(text)

        # 仍然缓存降级结果
        if self._cache is not None:
            self._cache.set(text, vec)

        return vec

    async def get_embeddings(self, texts: list[str]) -> list[Float32Array]:
        """
        批量获取嵌入向量

        Args:
            texts: 输入文本列表

        Returns:
            嵌入向量列表
        """
        if not texts:
            return []

        # 检查是否需要使用提供商（批量处理）
        provider = self._get_provider()
        if provider is not None:
            try:
                # 批量调用提供商
                embeddings = await provider.embed(texts)
                if embeddings and len(embeddings) == len(texts):
                    results: list[Float32Array] = []
                    for text, vec in zip(texts, embeddings, strict=False):
                        arr = np.asarray(vec, dtype=np.float32)
                        if self._cache is not None:
                            self._cache.set(text, arr)
                        results.append(arr)
                    return results

            except RuntimeError as e:
                _log.warning(f"[VectorSearchAdapter] Batch embedding failed: {e}")
                self._stats["provider_errors"] += 1

        # 逐个处理（使用缓存 + 降级）
        fallback_results: list[Float32Array] = []
        for text in texts:
            embedding = await self.get_embedding(text)
            fallback_results.append(embedding)

        return fallback_results

    def cosine_similarity(
        self, vec1: Float32Array, vec2: Float32Array
    ) -> float:
        """
        计算余弦相似度

        Args:
            vec1: 向量1
            vec2: 向量2

        Returns:
            相似度分数 [0, 1]
        """
        try:
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            if norm1 == 0 or norm2 == 0:
                return 0.0
            return float(np.dot(vec1, vec2) / (norm1 * norm2))
        except (ValueError, TypeError, RuntimeError):
            return 0.0

    async def search_similar(
        self,
        query: str,
        candidates: list[str],
        top_k: int = 10,
        min_score: float = 0.0,
    ) -> list[tuple[str, float]]:
        """
        在候选文本中搜索与查询最相似的项

        Args:
            query: 查询文本
            candidates: 候选文本列表
            top_k: 返回结果数量
            min_score: 最低相似度分数

        Returns:
            [(文本, 相似度分数), ...] 按相似度降序排列
        """
        if not candidates:
            return []

        # 获取查询向量
        query_vec = await self.get_embedding(query)

        # 批量获取候选向量
        candidate_vecs = await self.get_embeddings(candidates)

        # 计算相似度
        scored: list[tuple[str, float]] = []
        for text, vec in zip(candidates, candidate_vecs, strict=False):
            score = self.cosine_similarity(query_vec, vec)
            if score >= min_score:
                scored.append((text, score))

        # 排序并返回 top_k
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def get_stats(self) -> StatsDict:
        """获取统计信息"""
        cache_stats = self._cache.get_stats() if self._cache else {}

        return {
            "dimension": self._dimension,
            "total_embeddings": self._stats["total_embeddings"],
            "cache_hits": self._stats["cache_hits"],
            "provider_errors": self._stats["provider_errors"],
            "fallback_count": self._stats["fallback_count"],
            "cache_stats": cache_stats,
            "provider_type": type(self._provider).__name__ if self._provider else "none",
        }

    def clear_cache(self) -> None:
        """清除缓存"""
        if self._cache is not None:
            self._cache.clear()


# 全局单例实例
_global_adapter: VectorSearchAdapter | None = None


def get_vector_search_adapter(
    provider_type: str | None = None,
    force_new: bool = False,
) -> VectorSearchAdapter:
    """
    获取全局向量搜索适配器实例

    Args:
        provider_type: 提供商类型
        force_new: 是否强制创建新实例

    Returns:
        VectorSearchAdapter 实例
    """
    global _global_adapter

    if force_new or _global_adapter is None:
        _global_adapter = VectorSearchAdapter(provider_type=provider_type)
        _log.info(
            f"[VectorSearchAdapter] Created new adapter with provider_type={provider_type}"
        )

    return _global_adapter


def create_hybrid_search_adapter(
    primary_provider: str | None = None,
    enable_semantic_cache: bool = True,
) -> VectorSearchAdapter:
    """
    创建混合搜索适配器

    Args:
        primary_provider: 主提供商类型 ('openai', 'local', 'fallback')
        enable_semantic_cache: 是否启用语义缓存

    Returns:
        配置好的 VectorSearchAdapter 实例
    """
    adapter = VectorSearchAdapter(
        provider_type=primary_provider or "auto",
        enable_cache=enable_semantic_cache,
        cache_ttl=3600,  # 1小时
    )

    _log.info(
        f"[HybridSearch] Created adapter with primary_provider={primary_provider or 'auto'}, "
        f"cache_enabled={enable_semantic_cache}"
    )

    return adapter
