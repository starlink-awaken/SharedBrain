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
# Knowledge Query Service ≡ Service
# 内涵 ≝ {Knowledge, Query, Service}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeQueryService)}
# 功能 ⊢ {Knowledge_Query, Query_Service, Service_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
知识查询服务实现

实现IKnowledgeQueryService接口，提供统一的知识查询能力。
直接与FactGraph交互，支持语义搜索、三元组查询、主体查询。
"""


import importlib
import logging
from collections.abc import Mapping, Sequence
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Protocol, cast

import numpy as np
import numpy.typing as npt

from organs.D_KnowledgeIntegration.core.exceptions import QueryError
from organs.D_KnowledgeIntegration.core.interfaces import (
    IKnowledgeQueryService,
    KnowledgeTriple,
)

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)

SIMILARITY_THRESHOLD = 0.3
NumericArray = npt.NDArray[np.float32] | npt.NDArray[np.float64]
RowDict = dict[str, object]
RowMapping = Mapping[str, object]
MetadataDict = dict[str, object]
QueryStats = dict[str, object]


class VectorAdapter(Protocol):
    dimension: int

    async def get_embedding(self, text: str) -> NumericArray: ...
    async def get_embeddings(self, texts: list[str]) -> list[NumericArray]: ...
    def cosine_similarity(self, vec1: NumericArray, vec2: NumericArray) -> float: ...


class VectorAdapterFactory(Protocol):
    def __call__(self, provider_type: str | None = None) -> VectorAdapter: ...


class LegacyEmbeddingEngine(Protocol):
    def get_embedding(self, text: str) -> NumericArray | None: ...


class EmbeddingEngineFactory(Protocol):
    def __call__(self) -> LegacyEmbeddingEngine: ...


class _CursorProtocol(Protocol):
    def fetchall(self) -> Sequence[RowMapping]: ...


class _ConnectionProtocol(Protocol):
    def execute(self, sql: str, params: Sequence[str]) -> _CursorProtocol: ...


class _FactGraphConnectionAccessor(Protocol):
    def _get_connection(self) -> _ConnectionProtocol: ...

# 尝试导入 D-Harvest embeddings (优先使用)
try:
    _harvest_embeddings = importlib.import_module("organs.D_Harvest.embeddings")
    HAS_HARVEST_EMBEDDINGS = True
except (ImportError, AttributeError):
    _harvest_embeddings = None
    HAS_HARVEST_EMBEDDINGS = False

# 尝试导入 VectorSearchAdapter (新的统一适配器)
try:
    from .vector_search_adapter import VectorSearchAdapter as _VectorSearchAdapter

    VectorSearchAdapter: VectorAdapterFactory | None = cast(
        VectorAdapterFactory,
        _VectorSearchAdapter,
    )
    HAS_VECTOR_ADAPTER = True
except (ImportError, AttributeError):
    VectorSearchAdapter = None
    HAS_VECTOR_ADAPTER = False

# 回退到旧的 EmbeddingEngine
try:
    _embedding_module = importlib.import_module("organs.D_Memory.organs.embedding_engine")
    EmbeddingEngine: EmbeddingEngineFactory | None = cast(
        EmbeddingEngineFactory,
        _embedding_module.EmbeddingEngine,
    )
    HAS_EMBEDDING = True
except (ImportError, AttributeError):
    EmbeddingEngine = None
    HAS_EMBEDDING = False


class KnowledgeQueryService(IKnowledgeQueryService):
    """
    知识查询服务实现

    提供三种查询模式：
    - semantic: 语义搜索（基于向量相似度）
    - triple: 精确三元组查询
    - subject: 主体查询（递归查询）
    """

    def __init__(self, factgraph: FactGraph) -> None:
        """
        初始化知识查询服务

        Args:
            factgraph: FactGraph实例
        """
        self._fg = factgraph
        self._stats: dict[str, int] = {
            "total_queries": 0,
            "semantic_queries": 0,
            "triple_queries": 0,
            "subject_queries": 0,
            "errors": 0,
        }
        self._vector_adapter: VectorAdapter | None = None
        self._use_vector_adapter = False
        self._embedding_engine = self._create_embedding_engine()

    async def query_knowledge(
        self,
        query: str,
        query_type: str = "semantic",
        limit: int = 100,
        min_quality: float = 0.6,
        time_window_hours: int | None = None,
    ) -> list[KnowledgeTriple]:
        """
        查询知识 - 统一入口

        Args:
            query: 查询文本或节点ID
            query_type: 查询类型 (semantic|triple|subject)
            limit: 结果数量限制
            min_quality: 最低质量分数（预留）
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        self._stats["total_queries"] += 1

        try:
            if query_type == "semantic":
                self._stats["semantic_queries"] += 1
                return await self.semantic_search(query, limit, time_window_hours)
            elif query_type == "triple":
                self._stats["triple_queries"] += 1
                return await self._triple_query(query, limit, time_window_hours)
            elif query_type == "subject":
                self._stats["subject_queries"] += 1
                return await self._subject_query(query, limit, time_window_hours)
            else:
                raise QueryError(f"Unknown query_type: {query_type}", query=query)
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._stats["errors"] += 1
            _log.error(f"Query failed: {e}", exc_info=True)
            raise QueryError(f"Query failed: {e}", query=query) from e

    async def semantic_search(
        self, query_text: str, limit: int = 100, time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """
        语义搜索 - 优先向量检索，失败时回退到关键词匹配

        优先使用EmbeddingEngine计算查询与候选三元组的余弦相似度。
        当EmbeddingEngine不可用或向量检索显式失败时，回退到FactGraph底层SQL执行LIKE搜索。

        Args:
            query_text: 查询文本
            limit: 结果数量限制
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        _log.debug(f"Semantic search: {query_text}")

        # _semantic_vector_search 现在是 async 的
        vector_results = await self._semantic_vector_search(query_text, limit, time_window_hours)
        if vector_results is not None:
            return vector_results

        return self._semantic_keyword_search(query_text, limit, time_window_hours)

    def _create_embedding_engine(self) -> VectorAdapter | LegacyEmbeddingEngine | None:
        """
        初始化 Embedding 引擎

        优先级:
        1. VectorSearchAdapter (支持多种提供商)
        2. EmbeddingEngine (旧版 sentence-transformers)
        3. None (使用关键词回退)
        """
        # 优先使用 VectorSearchAdapter
        if HAS_VECTOR_ADAPTER and VectorSearchAdapter is not None:
            try:
                provider_type = None  # auto-detect
                adapter = VectorSearchAdapter(provider_type=provider_type)
                _log.info(
                    "KnowledgeQueryService: Using VectorSearchAdapter "
                    f"(provider_type=auto, dim={adapter.dimension})"
                )
                self._vector_adapter = adapter
                self._use_vector_adapter = True
                return adapter
            except (OSError, ValueError, RuntimeError) as e:
                _log.warning(f"VectorSearchAdapter initialization failed: {e}")

        # 回退到旧的 EmbeddingEngine
        if HAS_EMBEDDING and EmbeddingEngine is not None:
            try:
                engine = EmbeddingEngine()
                _log.info("KnowledgeQueryService: Using legacy EmbeddingEngine")
                self._vector_adapter = None
                self._use_vector_adapter = False
                return engine
            except (OSError, ValueError, RuntimeError) as e:
                _log.warning(f"EmbeddingEngine initialization failed: {e}")

        # 都不可用
        _log.info("KnowledgeQueryService: No embedding engine available, using keyword fallback")
        self._vector_adapter = None
        self._use_vector_adapter = False
        return None

    async def _semantic_vector_search(
        self, query_text: str, limit: int, time_window_hours: int | None
    ) -> list[KnowledgeTriple] | None:
        """
        执行向量语义检索，返回None表示需要显式回退到关键词检索。

        支持两种后端:
        - VectorSearchAdapter (异步，支持多种提供商)
        - EmbeddingEngine (同步，sentence-transformers)
        """
        if self._embedding_engine is None:
            return None

        try:
            # 使用 VectorSearchAdapter (异步)
            if getattr(self, "_use_vector_adapter", False) and self._vector_adapter is not None:
                return await self._vector_search_with_adapter(
                    query_text, limit, time_window_hours
                )

            # 使用旧的 EmbeddingEngine (同步)
            return await self._vector_search_with_legacy(
                query_text, limit, time_window_hours
            )

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.warning(f"Embedding semantic search failed; falling back to keyword search: {e}")
            return None

    async def _vector_search_with_adapter(
        self, query_text: str, limit: int, time_window_hours: int | None
    ) -> list[KnowledgeTriple]:
        """使用 VectorSearchAdapter 进行向量检索"""
        adapter = self._vector_adapter
        if adapter is None:
            return []

        # 获取查询向量
        query_vector = await adapter.get_embedding(query_text)

        # 获取候选三元组
        candidates = self._fg.query()
        if not candidates:
            return []

        # 批量获取候选文本和嵌入
        candidate_texts = []
        candidate_rows = []
        for row in candidates:
            text = self._build_triple_text(row)
            if text:
                candidate_texts.append(text)
                candidate_rows.append((row, text))

        # 批量获取嵌入
        candidate_vectors = await adapter.get_embeddings(candidate_texts)

        # 计算相似度并排序
        scored_triples: list[tuple[float, KnowledgeTriple]] = []
        for (row, _text), vec in zip(candidate_rows, candidate_vectors, strict=False):
            similarity = adapter.cosine_similarity(query_vector, vec)
            if similarity >= SIMILARITY_THRESHOLD:
                triple = self._build_knowledge_triple(
                    row,
                    extra_metadata={"similarity": similarity, "search_method": "vector_adapter"},
                )
                if triple is not None:
                    scored_triples.append((similarity, triple))

        scored_triples.sort(key=lambda item: item[0], reverse=True)
        triples = [triple for _, triple in scored_triples[:limit]]

        if time_window_hours:
            return self._filter_by_time_window(triples, time_window_hours)
        return triples

    async def _vector_search_with_legacy(
        self, query_text: str, limit: int, time_window_hours: int | None
    ) -> list[KnowledgeTriple]:
        """使用旧的 EmbeddingEngine 进行向量检索"""
        if self._embedding_engine is None:
            return []

        legacy_engine = cast(LegacyEmbeddingEngine, self._embedding_engine)
        query_vector = legacy_engine.get_embedding(query_text)
        if query_vector is None:
            _log.warning(
                "EmbeddingEngine returned no query embedding; falling back to keyword search"
            )
            return []

        candidates = self._fg.query()
        scored_triples: list[tuple[float, KnowledgeTriple]] = []
        for row in candidates or []:
            triple_text = self._build_triple_text(row)
            triple_vector = legacy_engine.get_embedding(triple_text)
            if triple_vector is None:
                continue

            similarity = self._cosine_similarity(query_vector, triple_vector)
            if similarity < SIMILARITY_THRESHOLD:
                continue

            triple = self._build_knowledge_triple(
                row,
                extra_metadata={"similarity": similarity, "search_method": "legacy_engine"},
            )
            if triple is not None:
                scored_triples.append((similarity, triple))

        scored_triples.sort(key=lambda item: item[0], reverse=True)
        triples = [triple for _, triple in scored_triples[:limit]]

        if time_window_hours:
            return self._filter_by_time_window(triples, time_window_hours)
        return triples

    def _semantic_keyword_search(
        self, query_text: str, limit: int, time_window_hours: int | None
    ) -> list[KnowledgeTriple]:
        """
        [PERF] 执行基于关键词与时效性的SQL语义回退检索

        优先使用 FTS5 全文搜索，回退到 LIKE 查询
        """
        keywords = [kw for kw in query_text.strip().split() if len(kw) >= 2]
        if not keywords:
            return []

        # 尝试使用 FTS5 全文搜索（如果 FactGraph 支持）
        try:
            if hasattr(self._fg, "fts_search"):
                # FTS5 搜索语法: 使用双引号精确匹配或 NEAR 查询
                fts_query = " OR ".join(keywords)
                rows = self._fg.fts_search(fts_query, limit=limit * 2)
                if rows:
                    # 将 FTS 结果转换为 KnowledgeTriple
                    triples = []
                    for row in rows[:limit]:
                        triple = self._build_knowledge_triple(
                            row,
                            extra_metadata={
                                "search_rank": row.get("search_rank"),
                                "search_method": "fts5"
                            }
                        )
                        if triple:
                            triples.append(triple)

                    if time_window_hours:
                        triples = self._filter_by_time_window(triples, time_window_hours)
                    return triples
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.debug(f"FTS5 search unavailable, falling back to LIKE: {e}")

        # 回退到 LIKE 查询
        return self._keyword_search_like(keywords, limit, time_window_hours)

    def _keyword_search_like(
        self, keywords: list[str], limit: int, time_window_hours: int | None
    ) -> list[KnowledgeTriple]:
        """
        [PERF] 回退方案: 使用 LIKE 进行关键词搜索
        """
        try:
            # Build LIKE conditions: match any keyword against sub, pred, or obj
            like_clauses: list[str] = []
            params: list[str] = []
            for kw in keywords:
                pattern = f"%{kw}%"
                like_clauses.append(
                    "(LOWER(sub) LIKE ? OR LOWER(pred) LIKE ? OR LOWER(obj) LIKE ?)"
                )
                params.extend([pattern, pattern, pattern])

            where = " OR ".join(like_clauses)
            sql = (
                "SELECT id, sub, pred, obj, metadata, timestamp, importance, "
                "source_node_id FROM fact_triples WHERE " + where
            )

            conn = cast(_FactGraphConnectionAccessor, self._fg)._get_connection()
            cursor = conn.execute(sql, params)
            rows = [dict(row) for row in cursor.fetchall()]
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.warning(f"Semantic SQL search failed, returning empty: {e}")
            return []

        if not rows:
            return []

        # Score each row by keyword match count + recency boost
        now = datetime.now(UTC)
        scored: list[tuple[float, RowDict]] = []
        for row in rows:
            text_blob = (
                f"{self._get_row_text(row, 'sub', 'subject')} "
                f"{self._get_row_text(row, 'pred', 'predicate')} "
                f"{self._get_row_text(row, 'obj', 'object')}"
            ).lower()
            match_count = sum(1 for kw in keywords if kw.lower() in text_blob)
            score = match_count / len(keywords)

            # Recency boost: newer facts score higher (0.0-0.3 bonus)
            ts_val = row.get("timestamp")
            timestamp_value = self._coerce_float(ts_val)
            if timestamp_value is not None:
                try:
                    age_hours = (now.timestamp() - timestamp_value) / 3600
                    recency_bonus = max(0.0, 0.3 * (1.0 - age_hours / 8760))
                except (ValueError, TypeError):
                    recency_bonus = 0.0
            else:
                recency_bonus = 0.0

            score += recency_bonus
            scored.append((score, row))

        # Sort by score descending, then apply time window filter
        scored.sort(key=lambda x: x[0], reverse=True)

        triples = self._parse_query_results(
            [row for _, row in scored[:limit]],
            time_window_hours,
        )
        return triples

    async def _triple_query(
        self, query: str, limit: int = 100, time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """
        精确三元组查询

        query格式: "subject predicate" 或完整三元组

        Args:
            query: 查询字符串
            limit: 结果数量限制
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        parts = query.strip().split()
        if len(parts) < 2:
            raise QueryError("Triple query requires at least subject and predicate", query=query)

        sub = parts[0]
        pred = parts[1]
        obj = parts[2] if len(parts) > 2 else None

        try:
            results = self._fg.query(sub, pred, obj)
            return self._parse_query_results(results, time_window_hours)
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.error(f"Triple query failed: {e}")
            return []

    async def _subject_query(
        self, subject: str, limit: int = 100, time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """
        主体查询 - 递归查询获取所有关联三元组

        Args:
            subject: 主体节点
            limit: 结果数量限制
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        try:
            results = self._fg.recursive_query(subject, max_depth=2)
            triples = self._parse_query_results(results, time_window_hours)
            return triples[:limit]
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.error(f"Subject query failed: {e}")
            return []

    def _parse_query_results(
        self, results: Sequence[RowMapping] | None, time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """解析FactGraph查询结果"""
        if not results:
            return []

        triples: list[KnowledgeTriple] = []

        for row in results:
            triple = self._build_knowledge_triple(row)
            if triple is not None:
                triples.append(triple)

        if time_window_hours:
            return self._filter_by_time_window(triples, time_window_hours)

        return triples

    def _parse_federated_results(self, results: Sequence[RowMapping] | None) -> list[KnowledgeTriple]:
        """解析federated_query结果"""
        if not results:
            return []

        triples: list[KnowledgeTriple] = []
        for row in results:
            try:
                # FactGraph 返回字段: sub, pred, obj
                triples.append(
                    KnowledgeTriple(
                        subject=self._get_row_text(row, "sub", "subject"),
                        predicate=self._get_row_text(row, "pred", "predicate"),
                        obj=self._get_row_text(row, "obj", "object"),
                        metadata={"source": row.get("source_node_id", "federated")},
                    )
                )
            except (ValueError, KeyError, TypeError):
                continue

        return triples

    def _build_knowledge_triple(
        self, row: RowMapping, extra_metadata: MetadataDict | None = None
    ) -> KnowledgeTriple | None:
        """将FactGraph结果行转换为KnowledgeTriple。"""
        try:
            sub = self._get_row_text(row, "sub", "subject")
            pred = self._get_row_text(row, "pred", "predicate")
            obj = self._get_row_text(row, "obj", "object")

            if not sub or not pred:
                return None

            metadata: MetadataDict = {
                "source": row.get("source_node_id", row.get("source", "unknown")),
                "timestamp": row.get("timestamp", ""),
            }
            if extra_metadata:
                metadata.update(extra_metadata)

            return KnowledgeTriple(subject=sub, predicate=pred, obj=obj, metadata=metadata)
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.debug(f"Failed to build knowledge triple: {e}")
            return None

    def _build_triple_text(self, row: RowMapping) -> str:
        """将三元组拼接为向量化文本。"""
        sub = self._get_row_text(row, "sub", "subject")
        pred = self._get_row_text(row, "pred", "predicate")
        obj = self._get_row_text(row, "obj", "object")
        return f"{sub} {pred} {obj}"

    def _get_row_text(self, row: RowMapping, primary_key: str, fallback_key: str) -> str:
        """Read a textual field from heterogeneous FactGraph row mappings."""
        value = row.get(primary_key) or row.get(fallback_key, "")
        if value is None:
            return ""
        if isinstance(value, str):
            return value
        return str(value)

    def _coerce_float(self, value: object) -> float | None:
        """Best-effort numeric coercion for timestamp-ish values."""
        if value is None:
            return None
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            try:
                return float(value)
            except ValueError:
                return None
        return None

    def _cosine_similarity(self, vec1: NumericArray, vec2: NumericArray) -> float:
        """计算两个向量的余弦相似度。"""
        try:
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            if norm1 == 0 or norm2 == 0:
                return 0.0
            return float(np.dot(vec1, vec2) / (norm1 * norm2))
        except (ValueError, TypeError, RuntimeError):
            return 0.0

    def _filter_by_time_window(
        self, triples: list[KnowledgeTriple], hours: int
    ) -> list[KnowledgeTriple]:
        """按时间窗口过滤三元组。"""
        now = datetime.now(UTC)
        filtered: list[KnowledgeTriple] = []

        for triple in triples:
            ts_value = triple.metadata.get("timestamp")
            if isinstance(ts_value, str) and ts_value:
                try:
                    ts = datetime.fromisoformat(ts_value.replace("Z", "+00:00"))
                    age_hours = (now - ts).total_seconds() / 3600
                    if age_hours <= hours:
                        filtered.append(triple)
                except (ValueError, TypeError):
                    filtered.append(triple)
            else:
                filtered.append(triple)

        return filtered

    def get_query_stats(self) -> QueryStats:
        """获取查询统计信息"""
        return {
            "total_queries": self._stats["total_queries"],
            "by_type": {
                "semantic": self._stats["semantic_queries"],
                "triple": self._stats["triple_queries"],
                "subject": self._stats["subject_queries"],
            },
            "errors": self._stats["errors"],
            "success_rate": (
                (self._stats["total_queries"] - self._stats["errors"])
                / max(self._stats["total_queries"], 1)
            ),
        }
