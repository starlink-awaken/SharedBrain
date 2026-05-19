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
# Freshness Manager ≡ Manager
# 内涵 ≝ {Freshness, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FreshnessManager)}
# 功能 ⊢ {Freshness_Manager, Init_Freshness, Validate_Manager}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
时效性管理服务实现

实现IFreshnessManager接口，提供知识时效性检查和管理功能。
"""


import logging
from datetime import UTC, datetime, timedelta
from typing import TYPE_CHECKING, Any

from organs.D_KnowledgeIntegration.core.interfaces import (
    IFreshnessManager,
    KnowledgeTriple,
)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[assignment,misc]

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)


class FreshnessManager(BaseMembrane, IFreshnessManager):
    """
    知识时效性管理器

    默认时效性规则：
    - 新闻类: 24小时
    - 技术文档: 7天
    - 概念定义: 30天
    - 历史事实: 永不过期
    """

    # 默认时效性规则（小时）
    DEFAULT_TTL_HOURS = {
        "news": 24,
        "technical": 168,  # 7天
        "concept": 720,  # 30天
        "fact": None,  # 永不过期
        "default": 168,  # 7天
    }

    def __init__(
        self, factgraph: FactGraph, custom_ttl_rules: dict[str, int | None] | None = None
    ) -> None:
        """
        初始化时效性管理器

        Args:
            factgraph: FactGraph实例
            custom_ttl_rules: 自定义TTL规则
        """
        self._fg = factgraph
        self._ttl_rules = self.DEFAULT_TTL_HOURS.copy()
        if custom_ttl_rules:
            self._ttl_rules.update(custom_ttl_rules)

        self._stats = {
            "checks": 0,
            "fresh": 0,
            "stale": 0,
            "errors": 0,
        }

    def is_fresh(self, subject: str, category: str = "default") -> bool:
        """
        检查知识是否新鲜

        Args:
            subject: 知识主体
            category: 知识类别

        Returns:
            是否新鲜
        """
        self._stats["checks"] += 1

        try:
            ttl = self._ttl_rules.get(category, self._ttl_rules["default"])

            # 永不过期
            if ttl is None:
                self._stats["fresh"] += 1
                return True

            # 获取最新三元组的时间戳
            results = self._fg.recursive_query(subject, max_depth=1)
            if not results:
                self._stats["stale"] += 1
                return False

            latest_ts = None
            for row in results:
                ts_str = row.get("timestamp", "")
                if ts_str:
                    try:
                        ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                        if latest_ts is None or ts > latest_ts:
                            latest_ts = ts
                    except (ValueError, TypeError):
                        continue

            if latest_ts is None:
                # 没有时间戳，默认新鲜
                self._stats["fresh"] += 1
                return True

            # 检查是否过期
            now = datetime.now(UTC)
            age_hours = (now - latest_ts).total_seconds() / 3600

            is_fresh = age_hours < ttl
            if is_fresh:
                self._stats["fresh"] += 1
            else:
                self._stats["stale"] += 1

            return is_fresh

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._stats["errors"] += 1
            _log.error(f"Freshness check failed for {subject}: {e}")
            # 出错时默认返回True，避免阻塞
            return True

    def filter_by_time_window(
        self, triples: list[KnowledgeTriple], hours: int
    ) -> list[KnowledgeTriple]:
        """
        按时间窗口过滤三元组

        Args:
            triples: 三元组列表
            hours: 时间窗口（小时）

        Returns:
            过滤后的三元组列表
        """
        if not triples:
            return []

        now = datetime.now(UTC)
        cutoff = now - timedelta(hours=hours)

        filtered = []
        for triple in triples:
            ts_str = triple.metadata.get("timestamp", "")
            if not ts_str:
                # 没有时间戳，保留
                filtered.append(triple)
                continue

            try:
                ts = datetime.fromisoformat(ts_str.replace("Z", "+00:00"))
                if ts >= cutoff:
                    filtered.append(triple)
            except (ValueError, TypeError):
                # 解析失败，保留
                filtered.append(triple)

        return filtered

    def get_freshness_stats(self) -> dict[str, Any]:
        """获取时效性统计信息"""
        total = self._stats["checks"]
        return {
            "total_checks": total,
            "fresh": self._stats["fresh"],
            "stale": self._stats["stale"],
            "errors": self._stats["errors"],
            "freshness_rate": self._stats["fresh"] / max(total, 1),
            "ttl_rules": {
                k: v if v is not None else "infinite" for k, v in self._ttl_rules.items()
            },
        }

    def get_stale_knowledge(self, category: str | None = None, limit: int = 100) -> list[str]:
        """
        获取过期知识列表

        Args:
            category: 知识类别过滤（None表示所有）
            limit: 返回数量限制

        Returns:
            过期知识的主体列表
        """
        stale_subjects = []

        try:
            # 获取所有主题
            # 注意：这是一个简化实现，生产环境需要更高效的方式
            results = self._fg.query("*", "*", "*")
            if not results:
                return []

            # 按主体分组
            subjects = set()
            for row in results:
                subjects.add(row.get("subject", ""))

            # 检查每个主体
            for subject in subjects:
                is_fresh = self.is_fresh(subject, category or "default")
                if not is_fresh:
                    stale_subjects.append(subject)
                    if len(stale_subjects) >= limit:
                        break

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            _log.error(f"Failed to get stale knowledge: {e}")

        return stale_subjects
