"""
---
Type: Module
Status: ACTIVE
Layer: L4
Summary: 'Semantic search engine with deterministic hash-based embeddings and cosine similarity.'
---
"""
from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass, field

import numpy as np

_log = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single semantic search result."""
    entity_id: str
    score: float
    content: str = ""
    metadata: dict = field(default_factory=dict)


class EmbeddingCache:
    """In-memory embedding cache."""

    def __init__(self, max_size: int = 1000) -> None:
        self._cache: dict[str, list[float]] = {}
        self.max_size = max_size

    def get(self, key: str) -> list[float] | None:
        return self._cache.get(key)

    def set(self, key: str, embedding: list[float]) -> None:
        if len(self._cache) < self.max_size:
            self._cache[key] = embedding

    def clear(self) -> None:
        self._cache.clear()


class EmbeddingManager:
    """Manages text embeddings using deterministic hash-based vectors."""

    EMBEDDING_DIM = 384

    def __init__(self, cache: EmbeddingCache | None = None) -> None:
        self.cache = cache or EmbeddingCache()

    def embed(self, text: str) -> list[float]:
        """返回确定性哈希嵌入向量（SHA-256 种子 + L2 归一化，无需 ML 模型）。

        相同的文本始终产生相同的向量，不同文本产生不同的随机方向，
        可用于余弦相似度比较。
        """
        # 先查缓存
        cached = self.cache.get(text)
        if cached is not None:
            return cached

        # 用 SHA-256 生成确定性种子
        seed = int(hashlib.sha256(text.encode("utf-8")).hexdigest(), 16) % (2**32)
        rng = np.random.default_rng(seed)
        vec = rng.standard_normal(self.EMBEDDING_DIM)

        # L2 归一化
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm

        result = vec.tolist()
        self.cache.set(text, result)
        return result

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(t) for t in texts]


class SemanticSearchEngine:
    """Semantic search engine with cosine-similarity ranking."""

    def __init__(
        self,
        embedding_manager: EmbeddingManager | None = None,
        *,
        top_k: int = 10,
    ) -> None:
        self.embedding_manager = embedding_manager or EmbeddingManager()
        self.top_k = top_k
        # 每条记录: (entity_id, embedding, content)
        self._index: list[tuple[str, list[float], str]] = []

    # ------------------------------------------------------------------
    # Index management
    # ------------------------------------------------------------------

    def add(self, entity_id: str, content: str, metadata: dict | None = None) -> None:
        embedding = self.embedding_manager.embed(content)
        self._index.append((entity_id, embedding, content))

    def clear(self) -> None:
        self._index.clear()

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    @staticmethod
    def _cosine_similarity(v1: list[float], v2: list[float]) -> float:
        """计算两个向量的余弦相似度。"""
        a = np.array(v1, dtype=np.float64)
        b = np.array(v2, dtype=np.float64)
        denom = np.linalg.norm(a) * np.linalg.norm(b)
        return float(np.dot(a, b) / denom) if denom > 0 else 0.0

    def search(self, query: str, top_k: int | None = None) -> list[SearchResult]:
        """对索引中的所有文档计算余弦相似度，返回 top-k 结果。"""
        if not self._index:
            return []

        k = top_k if top_k is not None else self.top_k
        query_vec = self.embedding_manager.embed(query)

        scored: list[tuple[float, str, str]] = []
        for entity_id, doc_vec, content in self._index:
            score = self._cosine_similarity(query_vec, doc_vec)
            scored.append((score, entity_id, content))

        # 降序排列，取 top-k
        scored.sort(key=lambda x: x[0], reverse=True)
        return [
            SearchResult(entity_id=eid, score=s, content=c)
            for s, eid, c in scored[:k]
        ]


def create_semantic_search_engine(
    *,
    top_k: int = 10,
    cache_size: int = 1000,
) -> SemanticSearchEngine:
    """Factory for SemanticSearchEngine."""
    cache = EmbeddingCache(max_size=cache_size)
    manager = EmbeddingManager(cache=cache)
    return SemanticSearchEngine(embedding_manager=manager, top_k=top_k)


def quick_search(
    query: str,
    documents: list[str],
    top_k: int = 5,
) -> list[SearchResult]:
    """对一组文档进行一次性语义搜索，返回 top-k 最相似结果。"""
    engine = create_semantic_search_engine(top_k=top_k)
    for i, doc in enumerate(documents):
        engine.add(entity_id=str(i), content=doc)
    return engine.search(query, top_k=top_k)
