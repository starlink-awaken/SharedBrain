# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
EvolutionLoop集成适配器

将PatternExtractor和BehaviorOptimizer接入D-Genesis的EvolutionLoop。
"""
from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from organs.D_KnowledgeIntegration.services.feedback.feedback_recorder import FeedbackRecorder
from organs.D_KnowledgeIntegration.services.optimize.behavior_optimizer import BehaviorOptimizer
from organs.D_KnowledgeIntegration.services.pattern.pattern_extractor import PatternExtractor

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

logger = logging.getLogger(__name__)


class EvolutionLoopIntegrator:
    """EvolutionLoop集成器

    将知识收割组件接入EvolutionLoop:
    1. PatternExtractor → 提供模式识别能力
    2. BehaviorOptimizer → 生成优化提案
    3. FeedbackRecorder → 记录进化反馈
    """

    def __init__(
        self,
        fact_graph: FactGraph,
        namespace: str = "knowledge_integration"
    ):
        """
        初始化集成器

        Args:
            fact_graph: FactGraph实例
            namespace: 命名空间
        """
        self.fact_graph = fact_graph
        self.namespace = namespace

        # 初始化组件
        self.pattern_extractor = PatternExtractor(
            fact_graph,
            min_confidence=0.7,
            min_frequency=3
        )
        self.behavior_optimizer = BehaviorOptimizer(
            fact_graph,
            min_pattern_confidence=0.6
        )
        self.feedback_recorder = FeedbackRecorder(
            fact_graph,
            namespace=namespace
        )

        logger.info("EvolutionLoopIntegrator initialized")

    async def extract_knowledge_patterns(
        self,
        domain: str | None = None
    ) -> list[Any]:
        """
        提取知识模式

        Args:
            domain: 领域过滤

        Returns:
            模式列表
        """
        logger.info(f"Extracting knowledge patterns for domain={domain}")
        patterns = await self.pattern_extractor.extract_patterns(domain=domain)
        logger.info(f"Extracted {len(patterns)} patterns")
        return patterns

    async def generate_optimization_proposals(
        self,
        target_component: str
    ) -> list[dict[str, Any]]:
        """
        生成优化提案

        Args:
            target_component: 目标组件

        Returns:
            提案列表
        """
        logger.info(f"Generating optimization proposals for {target_component}")

        # 先提取模式
        patterns = await self.pattern_extractor.extract_patterns()

        # 生成提案
        proposals = await self.behavior_optimizer.generate_proposals(
            target_component=target_component,
            patterns=patterns
        )

        logger.info(f"Generated {len(proposals)} proposals")
        return proposals

    async def record_evolution_result(
        self,
        component: str,
        action: str,
        success: bool,
        details: str | None = None,
        quality_score: float | None = None
    ) -> str | None:
        """
        记录进化结果

        Args:
            component: 组件名
            action: 动作
            success: 是否成功
            details: 详情
            quality_score: 质量分数

        Returns:
            反馈ID
        """
        result = {
            "component": component,
            "action": action,
            "success": success,
            "details": details,
            "quality_score": quality_score
        }

        return await self.feedback_recorder.record_evolution_result(result)

    async def run_full_cycle(
        self,
        target_component: str,
        domain: str | None = None,
        dry_run: bool = True
    ) -> dict[str, Any]:
        """
        运行完整的知识驱动进化周期

        Args:
            target_component: 目标组件
            domain: 知识领域
            dry_run: 是否只生成提案不实施

        Returns:
            周期结果
        """
        logger.info(f"Starting full evolution cycle for {target_component}")

        result = {
            "component": target_component,
            "phase": "init",
            "success": False
        }

        try:
            # Phase 1: 提取知识模式
            result["phase"] = "pattern_extraction"
            patterns = await self.extract_knowledge_patterns(domain)
            result["patterns_count"] = len(patterns)
            result["patterns"] = patterns

            # Phase 2: 生成优化提案
            result["phase"] = "proposal_generation"
            proposals = await self.generate_optimization_proposals(target_component)
            result["proposals_count"] = len(proposals)
            result["proposals"] = proposals

            # Phase 3: 记录结果
            result["phase"] = "feedback_recording"
            feedback_id = await self.record_evolution_result(
                component=target_component,
                action="full_cycle",
                success=True,
                details=f"Extracted {len(patterns)} patterns, generated {len(proposals)} proposals",
                quality_score=len(proposals) / 10.0 if proposals else 0.0
            )
            result["feedback_id"] = feedback_id

            result["success"] = True
            logger.info(f"Full cycle completed: {len(patterns)} patterns, {len(proposals)} proposals")

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            result["phase"] = "error"
            result["error"] = str(e)
            logger.error(f"Full cycle failed: {e}")

            # 记录失败
            await self.record_evolution_result(
                component=target_component,
                action="full_cycle",
                success=False,
                details=str(e)
            )

        return result

    def get_stats(self) -> dict[str, Any]:
        """获取所有组件的统计信息"""
        return {
            "pattern_extractor": self.pattern_extractor.get_stats(),
            "behavior_optimizer": self.behavior_optimizer.get_stats(),
            "feedback_recorder": self.feedback_recorder.get_stats()
        }
