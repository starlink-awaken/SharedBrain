# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---
"""
反馈记录器 - FeedbackRecorder实现

将EvolutionLoop的结果写回FactGraph形成增强循环。
"""
from __future__ import annotations

import logging
import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

logger = logging.getLogger(__name__)


class FeedbackRecorder:
    """反馈记录器实现

    将进化结果写回FactGraph，形成增强循环:
    Evolution结果 → FeedbackRecorder → FactGraph → PatternExtractor → ...
    """

    def __init__(
        self,
        fact_graph: FactGraph,
        namespace: str = "evolution"
    ):
        """
        初始化反馈记录器

        Args:
            fact_graph: FactGraph实例
            namespace: 命名空间前缀
        """
        self.fact_graph = fact_graph
        self.namespace = namespace
        self._stats = {
            "total_feedback": 0,
            "successful_writes": 0,
            "failed_writes": 0
        }

    async def record_evolution_result(
        self,
        result: dict[str, Any]
    ) -> str | None:
        """
        记录进化结果到FactGraph

        Args:
            result: 进化结果字典

        Returns:
            记录ID，失败返回None
        """
        feedback_id = str(uuid.uuid4())

        try:
            # 提取关键信息
            component = result.get("component", "unknown")
            action = result.get("action", "unknown")
            success = result.get("success", False)
            timestamp = result.get("timestamp", datetime.now().isoformat())

            # 构建三元组
            subject = f"{self.namespace}:{feedback_id}"

            # 记录主实体
            self.fact_graph.add_fact(
                subject,
                "rdf:type",
                "evolution:Feedback",
                {"namespace": self.namespace}
            )

            # 记录组件
            self.fact_graph.add_fact(
                subject,
                "evolution:component",
                component,
                {"timestamp": timestamp}
            )

            # 记录动作
            self.fact_graph.add_fact(
                subject,
                "evolution:action",
                action,
                {"timestamp": timestamp}
            )

            # 记录成功状态
            self.fact_graph.add_fact(
                subject,
                "evolution:success",
                str(success),
                {"timestamp": timestamp}
            )

            # 记录时间戳
            self.fact_graph.add_fact(
                subject,
                "dc:created",
                timestamp,
                {}
            )

            # 记录详情（如果有）
            if "details" in result:
                details = str(result["details"])[:500]  # 限制长度
                self.fact_graph.add_fact(
                    subject,
                    "evolution:details",
                    details,
                    {}
                )

            # 记录质量分数（如果有）
            if "quality_score" in result:
                score = float(result["quality_score"])
                self.fact_graph.add_fact(
                    subject,
                    "evolution:qualityScore",
                    str(score),
                    {}
                )

            self._stats["total_feedback"] += 1
            self._stats["successful_writes"] += 1

            logger.info(f"Recorded evolution feedback: {feedback_id}")
            return feedback_id

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._stats["failed_writes"] += 1
            logger.error(f"Failed to record feedback: {e}")
            return None

    async def record_pattern_feedback(
        self,
        pattern_id: str,
        validated: bool,
        quality_score: float | None = None,
        notes: str | None = None
    ) -> str | None:
        """
        记录模式验证反馈

        Args:
            pattern_id: 模式ID
            validated: 是否验证通过
            quality_score: 质量分数
            notes: 备注

        Returns:
            记录ID
        """
        feedback_id = str(uuid.uuid4())

        try:
            subject = f"{self.namespace}:pattern:{pattern_id}"

            # 记录验证状态
            self.fact_graph.add_fact(
                subject,
                "evolution:validated",
                str(validated),
                {"feedback_id": feedback_id}
            )

            # 记录质量分数
            if quality_score is not None:
                self.fact_graph.add_fact(
                    subject,
                    "evolution:qualityScore",
                    str(quality_score),
                    {"feedback_id": feedback_id}
                )

            # 记录备注
            if notes:
                self.fact_graph.add_fact(
                    subject,
                    "evolution:notes",
                    notes[:500],
                    {"feedback_id": feedback_id}
                )

            # 记录反馈时间
            self.fact_graph.add_fact(
                subject,
                "dc:created",
                datetime.now().isoformat(),
                {}
            )

            self._stats["total_feedback"] += 1
            self._stats["successful_writes"] += 1

            logger.info(f"Recorded pattern feedback: {pattern_id} validated={validated}")
            return feedback_id

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._stats["failed_writes"] += 1
            logger.error(f"Failed to record pattern feedback: {e}")
            return None

    async def record_optimization_impact(
        self,
        proposal_id: str,
        implemented: bool,
        impact_score: float | None = None,
        results: dict[str, Any] | None = None
    ) -> str | None:
        """
        记录优化实施的影响

        Args:
            proposal_id: 提案ID
            implemented: 是否已实施
            impact_score: 影响分数
            results: 实施结果

        Returns:
            记录ID
        """
        feedback_id = str(uuid.uuid4())

        try:
            subject = f"{self.namespace}:optimization:{proposal_id}"

            # 记录实施状态
            self.fact_graph.add_fact(
                subject,
                "evolution:implemented",
                str(implemented),
                {"feedback_id": feedback_id}
            )

            # 记录影响分数
            if impact_score is not None:
                self.fact_graph.add_fact(
                    subject,
                    "evolution:impactScore",
                    str(impact_score),
                    {}
                )

            # 记录结果详情
            if results:
                result_str = str(results)[:500]
                self.fact_graph.add_fact(
                    subject,
                    "evolution:results",
                    result_str,
                    {}
                )

            # 记录时间
            self.fact_graph.add_fact(
                subject,
                "dc:created",
                datetime.now().isoformat(),
                {}
            )

            self._stats["total_feedback"] += 1
            self._stats["successful_writes"] += 1

            logger.info(f"Recorded optimization impact: {proposal_id}")
            return feedback_id

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._stats["failed_writes"] += 1
            logger.error(f"Failed to record optimization impact: {e}")
            return None

    async def get_recent_feedback(
        self,
        limit: int = 10,
        namespace: str | None = None
    ) -> list[dict[str, Any]]:
        """
        获取最近的反馈记录

        Args:
            limit: 返回数量限制
            namespace: 命名空间过滤

        Returns:
            反馈记录列表
        """
        ns = namespace or self.namespace

        try:
            # 查询所有反馈实体
            results = self.fact_graph.query(
                pred="rdf:type",
                obj="evolution:Feedback"
            )

            feedbacks = []
            for r in results[:limit]:
                subject = r.get("sub", "")
                if not subject.startswith(f"{ns}:"):
                    continue

                # 获取关联事实
                details = self.fact_graph.query(sub=subject)

                feedback = {
                    "id": subject.replace(f"{ns}:", ""),
                    "subject": subject
                }

                for d in details:
                    pred = d.get("pred", "")
                    obj = d.get("obj", "")

                    if pred == "evolution:component":
                        feedback["component"] = obj
                    elif pred == "evolution:action":
                        feedback["action"] = obj
                    elif pred == "evolution:success":
                        feedback["success"] = obj == "True"
                    elif pred == "dc:created":
                        feedback["timestamp"] = obj
                    elif pred == "evolution:details":
                        feedback["details"] = obj

                feedbacks.append(feedback)

            return feedbacks

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            logger.error(f"Failed to get recent feedback: {e}")
            return []

    def get_stats(self) -> dict[str, Any]:
        """获取统计信息"""
        return self._stats.copy()

    def clear_stats(self) -> None:
        """清除统计信息"""
        self._stats = {
            "total_feedback": 0,
            "successful_writes": 0,
            "failed_writes": 0
        }
