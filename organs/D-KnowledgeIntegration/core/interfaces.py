# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
核心接口定义模块 - 抽象基类

定义D_KnowledgeIntegration所有服务的抽象接口。
遵循SOLID原则 - 接口隔离原则。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

# ============================================================================
# 数据模型
# ============================================================================

@dataclass
class KnowledgeTriple:
    """知识三元组"""
    subject: str
    predicate: str
    obj: str
    metadata: dict[str, Any]

    def to_tuple(self) -> tuple[str, str, str, dict]:
        """转换为元组格式"""
        return (self.subject, self.predicate, self.obj, self.metadata)


@dataclass
class EvolutionPattern:
    """进化模式数据结构"""
    pattern_id: str
    pattern_type: str  # SUCCESS, FAILURE, TREND, CORRELATION
    facts: list[tuple[str, str, str]]
    confidence: float
    frequency: int
    source_context: dict[str, Any]
    extracted_at: float
    validated: bool = False


# ============================================================================
# 知识查询服务接口
# ============================================================================

class IKnowledgeQueryService(ABC):
    """知识查询服务接口"""

    @abstractmethod
    async def query_knowledge(
        self,
        query: str,
        query_type: str = "semantic",
        limit: int = 100,
        min_quality: float = 0.6,
        time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """
        查询知识

        Args:
            query: 查询文本或节点ID
            query_type: 查询类型 (semantic|triple|subject)
            limit: 结果数量限制
            min_quality: 最低质量分数
            time_window_hours: 时间窗口(小时)

        Returns:
            知识三元组列表
        """
        ...

    @abstractmethod
    async def semantic_search(
        self,
        query_text: str,
        limit: int = 100,
        time_window_hours: int | None = None
    ) -> list[KnowledgeTriple]:
        """语义搜索"""
        ...

    @abstractmethod
    def get_query_stats(self) -> dict[str, Any]:
        """获取查询统计信息"""
        ...


# ============================================================================
# 时效性管理接口
# ============================================================================

class IFreshnessManager(ABC):
    """知识时效性管理接口"""

    @abstractmethod
    def is_fresh(self, subject: str, category: str = "default") -> bool:
        """检查知识是否新鲜"""
        ...

    @abstractmethod
    def filter_by_time_window(
        self,
        triples: list[KnowledgeTriple],
        hours: int
    ) -> list[KnowledgeTriple]:
        """按时间窗口过滤三元组"""
        ...

    @abstractmethod
    def get_freshness_stats(self) -> dict[str, Any]:
        """获取时效性统计信息"""
        ...


# ============================================================================
# 模式提取器接口
# ============================================================================

class IPatternExtractor(ABC):
    """模式提取器接口"""

    @abstractmethod
    async def extract_patterns(
        self,
        domain: str | None = None,
        time_window: tuple[float, float] | None = None
    ) -> list[EvolutionPattern]:
        """
        提取进化模式

        Args:
            domain: 领域过滤
            time_window: 时间窗口 (start_ts, end_ts)

        Returns:
            提取的模式列表
        """
        ...

    @abstractmethod
    def validate_pattern(
        self,
        pattern: EvolutionPattern,
        test_data: list[tuple[str, str, str]]
    ) -> bool:
        """验证模式有效性"""
        ...


# ============================================================================
# 行为优化器接口
# ============================================================================

class IBehaviorOptimizer(ABC):
    """行为优化器接口"""

    @abstractmethod
    async def generate_proposals(
        self,
        target_component: str,
        patterns: list[EvolutionPattern] | None = None
    ) -> list[dict[str, Any]]:
        """
        生成优化提案

        Args:
            target_component: 目标组件
            patterns: 使用的模式（None则自动提取）

        Returns:
            优化提案列表
        """
        ...


# ============================================================================
# 上下文注入器接口
# ============================================================================

class IEnhancedContextInjector(ABC):
    """增强版上下文注入器接口"""

    @abstractmethod
    async def inject_harvest_context(
        self,
        persona: str,
        task_msg: dict,
        workspace_path: str,
        knowledge_query: str | None = None
    ) -> str:
        """
        生成包含Harvest知识的高保真提示

        Args:
            persona: Agent角色
            task_msg: 任务消息
            workspace_path: 工作空间路径
            knowledge_query: 知识查询关键词

        Returns:
            完整的提示字符串

        Concrete implementation: services/context_injector.py (EnhancedContextInjector)
        """
        ...


# ============================================================================
# 工厂函数
# ============================================================================

def get_knowledge_query_service(
    factgraph: FactGraph,
    freshness_manager: IFreshnessManager | None = None
) -> IKnowledgeQueryService:
    """
    获取知识查询服务实例

    Args:
        factgraph: FactGraph实例
        freshness_manager: 时效性管理器（可选）

    Returns:
        知识查询服务实例
    """
    from organs.D_KnowledgeIntegration.services.knowledge_query_service import KnowledgeQueryService
    return KnowledgeQueryService(factgraph)


def get_freshness_manager(factgraph: FactGraph) -> IFreshnessManager:
    """
    获取时效性管理器实例

    Args:
        factgraph: FactGraph实例

    Returns:
        时效性管理器实例
    """
    from organs.D_KnowledgeIntegration.services.freshness.freshness_manager import FreshnessManager
    return FreshnessManager(factgraph)


def get_pattern_extractor(factgraph: FactGraph) -> IPatternExtractor:
    """
    获取模式提取器实例

    Args:
        factgraph: FactGraph实例

    Returns:
        模式提取器实例
    """
    from organs.D_KnowledgeIntegration.services.pattern.pattern_extractor import PatternExtractor
    return PatternExtractor(factgraph)


def get_behavior_optimizer(factgraph: FactGraph) -> IBehaviorOptimizer:
    """
    获取行为优化器实例

    Args:
        factgraph: FactGraph实例

    Returns:
        行为优化器实例
    """
    from organs.D_KnowledgeIntegration.services.optimize.behavior_optimizer import BehaviorOptimizer
    return BehaviorOptimizer(factgraph)
