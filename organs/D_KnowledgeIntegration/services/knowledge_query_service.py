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

import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

from organs.D_KnowledgeIntegration.core.exceptions import QueryError
from organs.D_KnowledgeIntegration.core.interfaces import (
    IKnowledgeQueryService,
    KnowledgeTriple,
)

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)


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
        语义搜索 - 基于关键词匹配与相关性评分

        使用FactGraph底层SQL执行LIKE搜索，按词频与时效性排序。

        Args:
            query_text: 查询文本
            limit: 结果数量限制
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        _log.debug(f"Semantic search: {query_text}")

        keywords = [kw.lower() for kw in query_text.strip().split() if len(kw) >= 2]
        if not keywords:
            return []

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

            conn = self._fg._get_connection()
            cursor = conn.execute(sql, params)
            rows = [dict(row) for row in cursor.fetchall()]
        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.warning(f"Semantic SQL search failed, returning empty: {e}")
            return []

        if not rows:
            return []

        # Score each row by keyword match count + recency boost
        now = datetime.now(UTC)
        scored: list[tuple[float, dict]] = []
        for row in rows:
            text_blob = f"{row.get('sub', '')} {row.get('pred', '')} {row.get('obj', '')}".lower()
            match_count = sum(1 for kw in keywords if kw in text_blob)
            score = match_count / len(keywords)

            # Recency boost: newer facts score higher (0.0-0.3 bonus)
            ts_val = row.get("timestamp")
            if ts_val is not None:
                try:
                    age_hours = (now.timestamp() - float(ts_val)) / 3600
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
