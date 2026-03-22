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
from __future__ import annotations

import importlib
import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import numpy as np

from organs.D_KnowledgeIntegration.core.exceptions import QueryError
from organs.D_KnowledgeIntegration.core.interfaces import (
    IKnowledgeQueryService,
    KnowledgeTriple,
)

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)

try:
    _mod = importlib.import_module("organs.D_Memory.organs.embedding_engine")
    EmbeddingEngine = _mod.EmbeddingEngine
    HAS_EMBEDDING = True
except (ImportError, AttributeError):
    HAS_EMBEDDING = False
    _log.warning("EmbeddingEngine not available - semantic search will be disabled")


class KnowledgeQueryService(IKnowledgeQueryService):
    """
    知识查询服务实现

    提供三种查询模式：
    - semantic: 语义搜索（基于向量相似度）
    - triple: 精确三元组查询
    - subject: 主体查询（递归查询）
    """

    def __init__(self, factgraph: FactGraph):
        """
        初始化知识查询服务

        Args:
            factgraph: FactGraph实例
        """
        self._fg = factgraph
        self._stats = {
            "total_queries": 0,
            "semantic_queries": 0,
            "triple_queries": 0,
            "subject_queries": 0,
            "errors": 0,
        }
        self._embedding_engine = EmbeddingEngine() if HAS_EMBEDDING else None

    async def query_knowledge(
        self,
        query: str,
        query_type: str = "semantic",
        limit: int = 100,
        min_quality: float = 0.6,
        time_window_hours: int | None = None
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
        self,
        query_text: str,
        limit: int = 100,
        time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """
        语义搜索 - 基于向量相似度

        使用EmbeddingEngine对查询文本和三元组进行向量化，
        通过余弦相似度找出最相关的知识三元组。

        Args:
            query_text: 查询文本
            limit: 结果数量限制
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表，按相似度降序排序
        """
        _log.debug(f"Semantic search: {query_text}")

        # 检查EmbeddingEngine是否可用
        if not HAS_EMBEDDING or self._embedding_engine is None:
            _log.warning("EmbeddingEngine not available, semantic search disabled")
            return []

        try:
            # 1. 将query_text向量化
            query_vector = self._embedding_engine.get_embedding(query_text)
            if query_vector is None:
                _log.warning("Failed to generate query embedding")
                return []

            # 2. 从FactGraph获取所有候选三元组
            candidates = self._fg.query()  # 获取所有三元组

            # 3. 计算每个三元组的相似度
            scored_triples = []
            for row in candidates:
                triple_text = self._build_triple_text(row)
                triple_vector = self._embedding_engine.get_embedding(triple_text)

                if triple_vector is not None:
                    similarity = self._cosine_similarity(query_vector, triple_vector)

                    # 只保留相似度高于阈值的结果
                    if similarity >= 0.3:
                        triple = KnowledgeTriple(
                            subject=row.get("sub") or row.get("subject", ""),
                            predicate=row.get("pred") or row.get("predicate", ""),
                            obj=row.get("obj") or row.get("object", ""),
                            metadata={
                                "source": row.get("source_node_id", "factgraph"),
                                "timestamp": row.get("timestamp", ""),
                                "similarity": similarity,
                            }
                        )
                        scored_triples.append((similarity, triple))

            # 4. 按相似度降序排序
            scored_triples.sort(key=lambda x: x[0], reverse=True)

            # 5. 应用limit和time_window过滤
            results = [triple for _, triple in scored_triples[:limit]]

            if time_window_hours:
                results = self._filter_by_time_window(results, time_window_hours)

            return results

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.error(f"Semantic search failed: {e}", exc_info=True)
            return []

    async def _triple_query(
        self,
        query: str,
        limit: int = 100,
        time_window_hours: int | None = None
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
            raise QueryError(
                "Triple query requires at least subject and predicate",
                query=query
            )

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
        self,
        subject: str,
        limit: int = 100,
        time_window_hours: int | None = None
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
        self,
        results: list[dict] | None,
        time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """解析FactGraph查询结果"""
        if not results:
            return []

        triples = []
        now = datetime.now(UTC)

        for row in results:
            try:
                # FactGraph 返回字段: sub, pred, obj
                sub = row.get("sub") or row.get("subject", "")
                pred = row.get("pred") or row.get("predicate", "")
                obj = row.get("obj") or row.get("object", "")

                # 提取元数据
                metadata = {
                    "source": row.get("source_node_id", row.get("source", "unknown")),
                    "timestamp": row.get("timestamp", ""),
                }

                # 时间窗口过滤
                if time_window_hours:
                    ts_str = row.get("timestamp", "")
                    if ts_str:
                        try:
                            ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                            age_hours = (now - ts).total_seconds() / 3600
                            if age_hours > time_window_hours:
                                continue
                        except (ValueError, TypeError):
                            pass

                if sub and pred:
                    triples.append(KnowledgeTriple(
                        subject=sub,
                        predicate=pred,
                        obj=obj,
                        metadata=metadata
                    ))
            except (OSError, ValueError, KeyError, RuntimeError) as e:
                _log.debug(f"Failed to parse row: {e}")
                continue

        return triples

    def _parse_federated_results(
        self,
        results: list[dict] | None
    ) -> list[KnowledgeTriple]:
        """解析federated_query结果"""
        if not results:
            return []

        triples = []
        for row in results:
            try:
                # FactGraph 返回字段: sub, pred, obj
                triples.append(KnowledgeTriple(
                    subject=row.get("sub") or row.get("subject", ""),
                    predicate=row.get("pred") or row.get("predicate", ""),
                    obj=row.get("obj") or row.get("object", ""),
                    metadata={"source": row.get("source_node_id", "federated")}
                ))
            except (ValueError, KeyError, TypeError):
                continue

        return triples

    def _build_triple_text(self, row: dict[str, Any]) -> str:
        """
        将三元组构建为文本用于向量化

        Args:
            row: FactGraph返回的三元组字典

        Returns:
            拼接后的文本字符串
        """
        sub = row.get("sub") or row.get("subject", "")
        pred = row.get("pred") or row.get("predicate", "")
        obj = row.get("obj") or row.get("object", "")
        return f"{sub} {pred} {obj}"

    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        计算两个向量的余弦相似度

        Args:
            vec1: 第一个向量
            vec2: 第二个向量

        Returns:
            余弦相似度值 (0-1之间)
        """
        try:
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)

            if norm1 == 0 or norm2 == 0:
                return 0.0

            return float(np.dot(vec1, vec2) / (norm1 * norm2))
        except (ValueError, TypeError, RuntimeError):
            return 0.0

    def _filter_by_time_window(
        self,
        triples: list[KnowledgeTriple],
        hours: int
    ) -> list[KnowledgeTriple]:
        """
        按时间窗口过滤三元组

        Args:
            triples: 三元组列表
            hours: 时间窗口(小时)

        Returns:
            过滤后的三元组列表
        """
        now = datetime.now(UTC)
        filtered = []

        for triple in triples:
            ts_str = triple.metadata.get("timestamp", "")
            if ts_str:
                try:
                    ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                    age_hours = (now - ts).total_seconds() / 3600
                    if age_hours <= hours:
                        filtered.append(triple)
                except (ValueError, TypeError):
                    # 时间戳解析失败，保留该条目
                    filtered.append(triple)
            else:
                # 无时间戳，保留该条目
                filtered.append(triple)

        return filtered

    def get_query_stats(self) -> dict[str, Any]:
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
