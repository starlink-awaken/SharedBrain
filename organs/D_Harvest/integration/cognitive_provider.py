# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---
from __future__ import annotations

"""
CognitiveLoop 知识提供者

为 D-Governance/CognitiveLoop 在 THINK 阶段提供知识检索能力。
支持按新鲜度、质量分数、相关性排序的知识查询。

遵循原则：
- SRP: 只负责知识查询，不负责决策
- DIP: CognitiveLoop 依赖此接口，不直接依赖 KnowledgeStore
- KISS: 简单的查询封装，不过度设计
"""

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..storage.knowledge_store import KnowledgeStore

_log = logging.getLogger(__name__)


@dataclass
class KnowledgeQueryResult:
    """知识查询结果"""
    id: int
    title: str
    body: str
    uri: str
    quality_score: float
    freshness_score: float  # 基于时间的鲜度分数
    harvested_at: str
    metadata: dict = field(default_factory=dict)
    relevance_score: float = 0.0  # 与查询的相关性


@dataclass
class KnowledgeContext:
    """为 CognitiveLoop 提供的知识上下文"""
    query: str
    items: list[KnowledgeQueryResult]
    total_available: int
    context_summary: str = ""  # 自动生成的摘要


class CognitiveLoopKnowledgeProvider:
    """
    CognitiveLoop 知识提供者

    在 CognitiveLoop 的 THINK 阶段调用，提供相关背景知识。
    支持：
    - 按关键词搜索
    - 按新鲜度排序（优先最新知识）
    - 按质量分数过滤
    - 自动摘要生成
    """

    # 鲜度计算参数
    FRESHNESS_HALF_LIFE_DAYS = 30  # 半衰期30天
    DEFAULT_QUALITY_THRESHOLD = 0.6
    DEFAULT_MAX_RESULTS = 10

    def __init__(self, knowledge_store: KnowledgeStore | None = None):
        """
        初始化知识提供者

        Args:
            knowledge_store: KnowledgeStore 实例（可选，默认自动创建）
        """
        if knowledge_store is None:
            from ..storage.knowledge_store import KnowledgeStore

            knowledge_store = KnowledgeStore()
        self.store = knowledge_store
        self._cache: dict[str, tuple[datetime, list[KnowledgeQueryResult]]] = {}
        self._cache_ttl = 300  # 5分钟缓存

    async def query_for_thinking(
        self,
        context: dict[str, Any],
        max_results: int = DEFAULT_MAX_RESULTS,
        quality_threshold: float = DEFAULT_QUALITY_THRESHOLD,
        recency_bias: float = 0.5,  # 0-1, 越高越偏好新鲜内容
    ) -> KnowledgeContext:
        """
        为 CognitiveLoop 的 THINK 阶段查询知识

        Args:
            context: CognitiveLoop 当前上下文，包含主题、关键词等
            max_results: 最大返回结果数
            quality_threshold: 最低质量分数
            recency_bias: 新鲜度偏好（0-1）

        Returns:
            KnowledgeContext 包含相关知识和摘要
        """
        # 从上下文中提取查询主题
        query = self._extract_query_from_context(context)

        # 检查缓存
        cache_key = f"{query}:{max_results}:{quality_threshold}"
        cached = self._get_cached(cache_key)
        if cached:
            _log.debug(f"[CognitiveProvider] Cache hit for query: {query}")
            return KnowledgeContext(
                query=query,
                items=cached,
                total_available=len(cached),
                context_summary=self._generate_summary(cached, query),
            )

        # 查询 KnowledgeStore
        try:
            items = await self.store.search_knowledge(
                query=query,
                limit=max_results * 2,  # 获取更多用于排序
                min_quality=quality_threshold,
            )
        except Exception as e:  # noqa: BLE001
            _log.warning(f"[CognitiveProvider] Search failed: {e}")
            items = []

        # 转换为结果对象并计算分数
        results = []
        for item in items:
            freshness = self._calculate_freshness(item.get("harvested_at", ""))
            relevance = self._calculate_relevance(item, query)

            # 综合评分：质量 + 新鲜度 + 相关性
            combined_score = (
                item.get("quality_score", 0) * 0.3
                + freshness * 0.3 * recency_bias
                + relevance * 0.4
            )

            results.append(
                KnowledgeQueryResult(
                    id=item.get("id", 0),
                    title=item.get("title", ""),
                    body=item.get("body", "")[:1000],  # 限制长度
                    uri=item.get("uri", ""),
                    quality_score=item.get("quality_score", 0),
                    freshness_score=freshness,
                    harvested_at=item.get("harvested_at", ""),
                    metadata=item.get("metadata", {}),
                    relevance_score=combined_score,
                )
            )

        # 按综合分数排序
        results.sort(key=lambda x: x.relevance_score, reverse=True)
        results = results[:max_results]

        # 缓存结果
        self._set_cached(cache_key, results)

        _log.info(
            f"[CognitiveProvider] Query '{query}' returned {len(results)} results"
        )

        return KnowledgeContext(
            query=query,
            items=results,
            total_available=len(items),
            context_summary=self._generate_summary(results, query),
        )

    async def get_recent_insights(
        self,
        hours: int = 24,
        min_quality: float = 0.7,
        category: str | None = None,
    ) -> list[KnowledgeQueryResult]:
        """
        获取最近的知识洞察

        Args:
            hours: 时间窗口（小时）
            min_quality: 最低质量分数
            category: 可选的分类过滤

        Returns:
            知识列表，按新鲜度排序
        """
        since = (datetime.now(UTC) - timedelta(hours=hours)).isoformat()

        try:
            items = await self.store.list_knowledge(
                since=since,
                min_quality=min_quality,
                limit=50,
            )
        except Exception as e:  # noqa: BLE001
            _log.warning(f"[CognitiveProvider] Recent insights query failed: {e}")
            return []

        results = []
        for item in items:
            # 分类过滤
            if category:
                item_category = item.get("metadata", {}).get("category", "")
                if item_category != category:
                    continue

            freshness = self._calculate_freshness(item.get("harvested_at", ""))
            results.append(
                KnowledgeQueryResult(
                    id=item.get("id", 0),
                    title=item.get("title", ""),
                    body=item.get("body", "")[:500],
                    uri=item.get("uri", ""),
                    quality_score=item.get("quality_score", 0),
                    freshness_score=freshness,
                    harvested_at=item.get("harvested_at", ""),
                    metadata=item.get("metadata", {}),
                    relevance_score=freshness,  # 按新鲜度排序
                )
            )

        results.sort(key=lambda x: x.freshness_score, reverse=True)
        return results[:20]

    def _extract_query_from_context(self, context: dict[str, Any]) -> str:
        """从 CognitiveLoop 上下文中提取查询主题"""
        # 优先使用明确的主题
        if "topic" in context:
            return str(context["topic"])

        # 从输入中提取关键词
        inputs = context.get("inputs", {})
        if "query" in inputs:
            return str(inputs["query"])

        # 从描述中提取
        if "description" in context:
            return str(context["description"])[:100]

        # 默认返回当前阶段信息
        phase = context.get("current_phase", "unknown")
        return f"cognitive_loop_{phase}"

    def _calculate_freshness(self, harvested_at: str) -> float:
        """计算知识新鲜度分数（0-1）"""
        try:
            # 解析时间
            if not harvested_at:
                return 0.0

            # 处理 ISO 格式
            harvested = datetime.fromisoformat(harvested_at.replace("Z", "+00:00"))
            now = datetime.now(UTC)

            # 计算天数差
            age_days = (now - harvested).total_seconds() / 86400

            # 指数衰减： freshness = 2^(-age/half_life)
            import math

            freshness = math.pow(2, -age_days / self.FRESHNESS_HALF_LIFE_DAYS)
            return max(0.0, min(1.0, freshness))

        except (ValueError, TypeError):
            return 0.5  # 默认中等新鲜度

    def _calculate_relevance(self, item: dict, query: str) -> float:
        """计算与查询的相关性（简单实现）"""
        query_lower = query.lower()
        title = item.get("title", "").lower()
        body = item.get("body", "").lower()

        score = 0.0

        # 标题匹配权重高
        if query_lower in title:
            score += 0.5

        # 正文匹配
        if query_lower in body:
            score += 0.3

        # 关键词匹配
        query_words = set(query_lower.split())
        title_words = set(title.split())
        body_words = set(body.split()[:100])  # 只考虑前100词

        title_overlap = len(query_words & title_words)
        body_overlap = len(query_words & body_words)

        score += min(0.2, title_overlap * 0.1)
        score += min(0.3, body_overlap * 0.01)

        return min(1.0, score)

    def _generate_summary(
        self, items: list[KnowledgeQueryResult], query: str
    ) -> str:
        """生成知识摘要"""
        if not items:
            return f"No relevant knowledge found for '{query}'"

        high_quality = [i for i in items if i.quality_score >= 0.8]
        recent = [i for i in items if i.freshness_score >= 0.8]

        summary_parts = [
            f"Found {len(items)} relevant knowledge items for '{query}'.",
            f"High quality items: {len(high_quality)}",
            f"Recent items (freshness>=0.8): {len(recent)}",
        ]

        if items:
            top = items[0]
            summary_parts.append(
                f"Top result: '{top.title}' (quality={top.quality_score:.2f}, "
                f"freshness={top.freshness_score:.2f})"
            )

        return " | ".join(summary_parts)

    def _get_cached(self, key: str) -> list[KnowledgeQueryResult] | None:
        """获取缓存结果"""
        if key in self._cache:
            timestamp, results = self._cache[key]
            if datetime.now(UTC) - timestamp < timedelta(seconds=self._cache_ttl):
                return results
            del self._cache[key]
        return None

    def _set_cached(self, key: str, results: list[KnowledgeQueryResult]) -> None:
        """设置缓存"""
        self._cache[key] = (datetime.now(UTC), results)
        # 清理过期缓存
        self._cleanup_cache()

    def _cleanup_cache(self) -> None:
        """清理过期缓存"""
        now = datetime.now(UTC)
        expired = [
            k
            for k, (ts, _) in self._cache.items()
            if now - ts > timedelta(seconds=self._cache_ttl)
        ]
        for k in expired:
            del self._cache[k]
