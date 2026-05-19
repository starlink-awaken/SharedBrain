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
# Evolution Loop Integrator ≡ Module
# 内涵 ≝ {Evolution, Loop, Integrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionLoopIntegrator)}
# 功能 ⊢ {Evolution_Loop, Loop_Integrator, Integrator_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
EvolutionLoop集成适配器

将PatternExtractor和BehaviorOptimizer接入D-Genesis的EvolutionLoop。
"""


import json
import logging
import time
from datetime import UTC, datetime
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

    def __init__(self, fact_graph: FactGraph, namespace: str = "knowledge_integration") -> None:
        """
        初始化集成器

        Args:
            fact_graph: FactGraph实例
            namespace: 命名空间
        """
        self.fact_graph = fact_graph
        self.namespace = namespace

        # 初始化组件
        self.pattern_extractor = PatternExtractor(fact_graph, min_confidence=0.7, min_frequency=3)
        self.behavior_optimizer = BehaviorOptimizer(fact_graph, min_pattern_confidence=0.6)
        self.feedback_recorder = FeedbackRecorder(fact_graph, namespace=namespace)

        logger.info("EvolutionLoopIntegrator initialized")

    async def extract_knowledge_patterns(self, domain: str | None = None) -> list[Any]:
        """
        提取知识模式

        Args:
            domain: 领域过滤

        Returns:
            模式列表
        """
        t0 = time.monotonic()
        logger.info(f"Extracting knowledge patterns for domain={domain}")

        try:
            patterns = await self.pattern_extractor.extract_patterns(domain=domain)
            elapsed_ms = (time.monotonic() - t0) * 1000

            # 结构化日志
            self._log_operation(
                operation="extract_patterns",
                status="success",
                duration_ms=elapsed_ms,
                pattern_count=len(patterns),
                domain=domain or "all",
            )

            logger.info(f"Extracted {len(patterns)} patterns in {elapsed_ms:.1f}ms")
            return patterns

        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            elapsed_ms = (time.monotonic() - t0) * 1000
            self._log_operation(
                operation="extract_patterns",
                status="failure",
                duration_ms=elapsed_ms,
                error_message=str(exc),
                domain=domain or "all",
            )
            logger.error(f"Pattern extraction failed: {exc}")
            raise

    async def generate_optimization_proposals(self, target_component: str) -> list[dict[str, Any]]:
        """
        生成优化提案

        Args:
            target_component: 目标组件

        Returns:
            提案列表
        """
        t0 = time.monotonic()
        logger.info(f"Generating optimization proposals for {target_component}")

        try:
            # 先提取模式
            patterns = await self.pattern_extractor.extract_patterns()

            # 生成提案
            proposals = await self.behavior_optimizer.generate_proposals(
                target_component=target_component, patterns=patterns
            )

            elapsed_ms = (time.monotonic() - t0) * 1000

            # 结构化日志
            self._log_operation(
                operation="generate_proposals",
                status="success",
                duration_ms=elapsed_ms,
                proposal_count=len(proposals),
                target_component=target_component,
            )

            logger.info(f"Generated {len(proposals)} proposals in {elapsed_ms:.1f}ms")
            return proposals

        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            elapsed_ms = (time.monotonic() - t0) * 1000
            self._log_operation(
                operation="generate_proposals",
                status="failure",
                duration_ms=elapsed_ms,
                error_message=str(exc),
                target_component=target_component,
            )
            logger.error(f"Proposal generation failed: {exc}")
            raise

    async def record_evolution_result(
        self,
        component: str,
        action: str,
        success: bool,
        details: str | None = None,
        quality_score: float | None = None,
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
        t0 = time.monotonic()

        result = {
            "component": component,
            "action": action,
            "success": success,
            "details": details,
            "quality_score": quality_score,
        }

        try:
            feedback_id = await self.feedback_recorder.record_evolution_result(result)
            elapsed_ms = (time.monotonic() - t0) * 1000

            # 结构化日志
            self._log_operation(
                operation="record_evolution",
                status="success",
                duration_ms=elapsed_ms,
                component=component,
                action=action,
                success=success,
                quality_score=quality_score,
            )

            return feedback_id

        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            elapsed_ms = (time.monotonic() - t0) * 1000
            self._log_operation(
                operation="record_evolution",
                status="failure",
                duration_ms=elapsed_ms,
                component=component,
                action=action,
                error_message=str(exc),
            )
            raise

    async def run_full_cycle(
        self, target_component: str, domain: str | None = None, dry_run: bool = True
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
        t0 = time.monotonic()
        logger.info(f"Starting full evolution cycle for {target_component}")

        result = {"component": target_component, "phase": "init", "success": False}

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
                quality_score=len(proposals) / 10.0 if proposals else 0.0,
            )
            result["feedback_id"] = feedback_id

            result["success"] = True
            total_elapsed_ms = (time.monotonic() - t0) * 1000

            # 结构化日志
            self._log_operation(
                operation="full_cycle",
                status="success",
                duration_ms=total_elapsed_ms,
                target_component=target_component,
                domain=domain or "all",
                patterns_count=len(patterns),
                proposals_count=len(proposals),
            )

            logger.info(
                f"Full cycle completed: {len(patterns)} patterns, {len(proposals)} proposals in {total_elapsed_ms:.1f}ms"
            )

        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            total_elapsed_ms = (time.monotonic() - t0) * 1000
            result["phase"] = "error"
            result["error"] = str(exc)
            logger.error(f"Full cycle failed: {exc}")

            # 记录失败
            await self.record_evolution_result(
                component=target_component, action="full_cycle", success=False, details=str(exc)
            )

            # 结构化日志记录失败
            self._log_operation(
                operation="full_cycle",
                status="failure",
                duration_ms=total_elapsed_ms,
                target_component=target_component,
                error_message=str(exc),
            )

        return result

    def _log_operation(
        self,
        operation: str,
        status: str,
        duration_ms: float,
        **kwargs: object,
    ) -> None:
        """记录结构化操作日志"""
        log_entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "operation": operation,
            "status": status,
            "duration_ms": round(duration_ms, 2),
            **kwargs,
        }
        logger.info(json.dumps(log_entry, ensure_ascii=False))

    def get_stats(self) -> dict[str, Any]:
        """获取所有组件的统计信息"""
        return {
            "pattern_extractor": self.pattern_extractor.get_stats(),
            "behavior_optimizer": self.behavior_optimizer.get_stats(),
            "feedback_recorder": self.feedback_recorder.get_stats(),
        }
