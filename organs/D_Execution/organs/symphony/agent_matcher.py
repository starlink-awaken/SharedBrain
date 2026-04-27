from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any

from .models import (
    AgentCapability,
    AgentProfile,
    MatchResult,
    TaskRequirement,
)

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for agent_matcher.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Agent Matcher ≡ Agent
# 内涵 ≝ {Agent, Matcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, AgentMatcher)}
# 功能 ⊢ {Agent_Matcher, Init_Agent, Validate_Matcher}
# =============================================================================


"""
Symphony Protocol Agent 匹配器

实现 Agent 能力画像、任务需求匹配和负载均衡算法。
"""

logger = logging.getLogger(__name__)


if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
else:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except (ModuleNotFoundError, ImportError):

        class BaseMembrane:
            """Minimal stub used when the nucleus is not present."""

            def __init__(self, metadata_path: str = "unknown") -> None:
                self.metadata_path = metadata_path
                self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
                self.organ_id = "stub-id"
                self._status = "active"

            def initialize(self) -> None:
                self._status = "active"

            def shutdown(self) -> None:
                self._status = "inactive"

            def call(self, *a: object, **kw: object) -> dict[str, Any]:
                return {}

            @property
            def status(self) -> str:
                return getattr(self, "_status", "inactive")

            @status.setter
            def status(self, v: str) -> None:
                self._status = v


class AgentMatcher(BaseMembrane):
    """
    Agent 能力匹配算法

    匹配策略:
    1. 能力匹配 - 基于能力标签的相似度 (50%)
    2. 绩效加权 - 考虑历史绩效 (25%)
    3. 负载均衡 - 避免 Agent 过载 (15%)
    4. 专业优先 - 专业领域优先匹配 (10%)

    算法：多目标优化
    - 最大化能力匹配度
    - 最大化历史绩效
    - 最小化当前负载

    [RFC-017] 干预权重集成:
    - 当 EgoEngine 计算高干预权重时 (>0.7)，自动降级 COMPLEX 任务
    - 低 EU 场景下，优先匹配低成本 Agent
    """

    def __init__(self, intervention_weight: float = 0.0) -> None:
        """初始化 Agent 匹配器

        Args:
            intervention_weight: 干预权重 [0.0, 1.0]，从 EgoEngine 获取
        """
        super().__init__(metadata_path="organs/D-Execution/organs/symphony/agent_matcher.py")
        self._capability_weights = {
            AgentCapability.CODE_GENERATION: 0.30,
            AgentCapability.CODE_REVIEW: 0.15,
            AgentCapability.TEST_WRITING: 0.20,
            AgentCapability.ARCHITECTURE_DESIGN: 0.15,
            AgentCapability.DEBUGGING: 0.10,
            AgentCapability.DOCUMENTATION: 0.10,
        }

        # 匹配评分权重 [TRK-013] 更新: 添加声誉权重 15%
        # 总权重为 100%: 42% + 18% + 15% + 10% + 15% = 100%
        self._score_weights = {
            "capability": 0.42,  # 能力匹配度 42% (从 50% 降低)
            "performance": 0.18,  # 历史绩效 18% (从 25% 降低)
            "load": 0.15,  # 负载均衡 15%
            "specialization": 0.10,  # 专业匹配 10%
            "reputation": 0.15,  # 节点声誉 15% [TRK-013]
        }

        # [TRK-013] 声誉账本引用 - 延迟注入
        self._reputation_ledger: Any = None
        # [TRK-013] 声誉缓存 - 批量预加载优化
        self._reputation_cache: dict[str, float] = {}
        self._reputation_cache_time: float = 0.0
        self._reputation_cache_ttl: float = 5.0  # 5秒缓存

        # [RFC-017] 干预权重 - 从 EgoEngine 获取
        self._intervention_weight = max(0.0, min(1.0, intervention_weight))

    def set_intervention_weight(self, weight: float) -> None:
        """
        [RFC-017] 设置干预权重

        Args:
            weight: 干预权重 [0.0, 1.0]
        """
        self._intervention_weight = max(0.0, min(1.0, weight))
        logger.info(f"[RFC-017] 干预权重已更新：{self._intervention_weight:.2f}")

    def set_reputation_source(self, reputation_ledger: object) -> None:
        """
        [TRK-013] 设置声誉账本数据源

        Args:
            reputation_ledger: ReputationLedger 实例，提供 get_reputation(node_id) 方法
        """
        self._reputation_ledger = reputation_ledger
        self._reputation_cache.clear()  # 清除缓存
        logger.info("[TRK-013] 声誉账本已注入到 AgentMatcher")

    def _preload_reputations(self, agent_ids: list[str]) -> None:
        """
        [TRK-013] 批量预加载节点声誉，优化查询性能

        Args:
            agent_ids: 需要查询声誉的节点ID列表
        """
        if self._reputation_ledger is None or not agent_ids:
            return

        now = time.time()
        # 检查缓存是否仍然有效
        if (
            self._reputation_cache
            and (now - self._reputation_cache_time) < self._reputation_cache_ttl
        ):
            return

        try:
            # 批量查询所有节点声誉
            all_nodes = self._reputation_ledger.list_all_nodes(sort_by="node_id")
            self._reputation_cache = {node["node_id"]: node["reputation"] for node in all_nodes}
            self._reputation_cache_time = now
            logger.debug(f"[TRK-013] 批量预加载 {len(self._reputation_cache)} 个节点声誉")
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[TRK-013] 批量预加载失败: {e}")
            self._reputation_cache = {}

    def apply_task_degradation(self, task: TaskRequirement) -> TaskRequirement:
        """
        [RFC-017] 应用任务降级 - 低 EU 时自动降低 COMPLEX 任务优先级

        降级规则:
        - intervention_weight > 0.7: COMPLEX 任务 (complexity >= 7) 降级为 DEFERRED
        - intervention_weight > 0.5: 高复杂度任务优先级 -2
        - intervention_weight > 0.3: 中等复杂度任务优先级 -1

        Args:
            task: 原始任务需求

        Returns:
            降级后的任务需求
        """
        if self._intervention_weight < 0.3:
            return task  # 干预权重低，不降级

        complexity = task.complexity
        original_priority = task.priority

        if self._intervention_weight > 0.7 and complexity >= 7:
            # 极度缺钱/系统危险：高复杂任务直接延期
            logger.warning(
                f"[RFC-017] 任务降级：{task.task_id} COMPLEX->DEFERRED "
                f"(intervention={self._intervention_weight:.2f}, complexity={complexity})"
            )
            # 返回新任务，优先级设为最低
            return TaskRequirement(
                task_id=task.task_id,
                required_capabilities=task.required_capabilities,
                complexity=task.complexity,
                priority=1,  # 最低优先级
            )
        elif self._intervention_weight > 0.5 and complexity >= 5:
            # 中等危险：高复杂任务优先级 -2
            new_priority = max(1, original_priority - 2)
            logger.info(
                f"[RFC-017] 任务降级：{task.task_id} priority {original_priority}->{new_priority} "
                f"(intervention={self._intervention_weight:.2f})"
            )
            return TaskRequirement(
                task_id=task.task_id,
                required_capabilities=task.required_capabilities,
                complexity=task.complexity,
                priority=new_priority,
            )
        elif complexity >= 3:
            # 轻度干预：中等复杂任务优先级 -1
            new_priority = max(1, original_priority - 1)
            logger.debug(
                f"[RFC-017] 任务降级：{task.task_id} priority {original_priority}->{new_priority}"
            )
            return TaskRequirement(
                task_id=task.task_id,
                required_capabilities=task.required_capabilities,
                complexity=task.complexity,
                priority=new_priority,
            )

        return task  # 低复杂度任务不降级

    def match(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> tuple[AgentProfile, MatchResult]:
        """
        为任务匹配最佳 Agent

        Args:
            task: 任务需求
            agents: 可用 Agent 列表

        Returns:
            (最佳匹配的 Agent, 匹配结果)

        Raises:
            ValueError: 当 Agent 池为空时
        """
        if not agents:
            raise ValueError("Agent 池为空")

        # [RFC-017] 应用任务降级
        adjusted_task = self.apply_task_degradation(task)

        # [TRK-013] 预加载所有候选节点的声誉数据 (性能优化)
        agent_ids = [agent.agent_id for agent in agents]
        self._preload_reputations(agent_ids)

        # [TRK-014] 熔断器过滤：排除熔断器已打开的节点
        filtered_agents = []
        excluded_nodes = []

        if self._reputation_ledger is not None:
            for agent in agents:
                if self._reputation_ledger.is_node_circuit_open(agent.agent_id):
                    excluded_nodes.append(agent.agent_id)
                else:
                    filtered_agents.append(agent)

            if excluded_nodes:
                logger.warning(
                    f"[TRK-014] 熔断器排除：{len(excluded_nodes)} 个节点已隔离: {excluded_nodes}"
                )
        else:
            filtered_agents = agents

        if not filtered_agents:
            logger.error(f"[TRK-014] 所有节点均被熔断器隔离，任务 {task.task_id} 无法分配")
            raise ValueError("所有 Agent 均被熔断器隔离")

        scores = []

        for agent in filtered_agents:
            score, breakdown = self._calculate_match_score(adjusted_task, agent)
            scores.append((agent, score, breakdown))

        # 按评分排序
        scores.sort(key=lambda x: x[1], reverse=True)

        # 返回最佳匹配
        best_agent, best_score, best_breakdown = scores[0]

        result = MatchResult(
            task_id=adjusted_task.task_id,
            agent_id=best_agent.agent_id,
            score=best_score,
            score_breakdown=best_breakdown,
        )

        logger.info(
            f"Agent 匹配：{adjusted_task.task_id} -> {best_agent.agent_id} "
            f"(score: {best_score:.3f}, intervention: {self._intervention_weight:.2f})"
        )

        return best_agent, result

    def match_multiple(
        self,
        tasks: list[TaskRequirement],
        agents: list[AgentProfile],
        max_assignments_per_agent: int = 3,
    ) -> dict[str, list[tuple[str, float]]]:
        """
        为多个任务匹配 Agent（考虑负载均衡）

        Args:
            tasks: 任务列表
            agents: 可用 Agent 列表
            max_assignments_per_agent: 每个 Agent 最大分配数

        Returns:
            任务 ID 到 (Agent ID, 评分) 列表的映射
        """
        assignments = {}
        agent_assignment_count: dict[str, int] = {a.agent_id: 0 for a in agents}

        # 按任务优先级排序（优先级高的先分配）
        sorted_tasks = sorted(tasks, key=lambda t: t.priority, reverse=True)

        for task in sorted_tasks:
            # 过滤掉已达到最大分配数的 Agent
            available_agents = [
                a for a in agents if agent_assignment_count[a.agent_id] < max_assignments_per_agent
            ]

            if not available_agents:
                logger.warning(f"任务 {task.task_id} 无可用 Agent")
                continue

            # 考虑当前负载进行匹配
            adjusted_agents = self._adjust_for_load(available_agents, agent_assignment_count)
            agent, result = self.match(task, adjusted_agents)

            assignments[task.task_id] = (agent.agent_id, result.score)
            agent_assignment_count[agent.agent_id] += 1

            # 更新 Agent 负载
            agent.current_load = agent_assignment_count[agent.agent_id] / max_assignments_per_agent

        return assignments

    def _adjust_for_load(
        self, agents: list[AgentProfile], assignment_count: dict[str, int]
    ) -> list[AgentProfile]:
        """
        根据分配计数调整 Agent 负载

        Args:
            agents: Agent 列表
            assignment_count: 当前分配计数

        Returns:
            调整后的 Agent 列表（副本）
        """
        adjusted = []
        for agent in agents:
            # 创建副本以避免修改原始数据
            adjusted_agent = AgentProfile(
                agent_id=agent.agent_id,
                capabilities=agent.capabilities.copy(),
                historical_performance=agent.historical_performance.copy(),
                current_load=assignment_count.get(agent.agent_id, 0) / max(1, len(agents)),
                specialization=agent.specialization,
            )
            adjusted.append(adjusted_agent)
        return adjusted

    def _calculate_match_score(
        self, task: TaskRequirement, agent: AgentProfile
    ) -> tuple[float, dict[str, float]]:
        """
        计算匹配评分

        评分组成:
        - 能力匹配度 (45%)
        - 历史绩效 (20%)
        - 负载均衡 (15%)
        - 专业匹配 (10%)
        - 节点声誉 (15%) [TRK-013]

        Args:
            task: 任务需求
            agent: Agent 画像

        Returns:
            (总分，评分明细)
        """
        # 1. 能力匹配度 (45%)
        capability_score = self._calculate_capability_score(task, agent)

        # 2. 历史绩效 (20%)
        performance_score = self._calculate_performance_score(agent)

        # 3. 负载均衡 (15%)
        load_score = 1.0 - agent.current_load  # 负载越低评分越高

        # 4. 专业匹配 (10%)
        specialization_score = self._calculate_specialization_score(task, agent)

        # 5. 节点声誉 (15%) [TRK-013]
        reputation_score = self._calculate_reputation_score(agent)

        # 加权总分
        total_score = (
            capability_score * self._score_weights["capability"]
            + performance_score * self._score_weights["performance"]
            + load_score * self._score_weights["load"]
            + specialization_score * self._score_weights["specialization"]
            + reputation_score * self._score_weights["reputation"]
        )

        breakdown = {
            "capability": capability_score,
            "performance": performance_score,
            "load": load_score,
            "specialization": specialization_score,
            "reputation": reputation_score,  # [TRK-013]
        }

        return total_score, breakdown

    def _calculate_capability_score(self, task: TaskRequirement, agent: AgentProfile) -> float:
        """
        计算能力匹配度

        Args:
            task: 任务需求
            agent: Agent 画像

        Returns:
            0.0-1.0 的能力匹配评分
        """
        if not task.required_capabilities:
            return 0.5  # 无特定要求时返回中等评分

        matching_scores = []

        for capability in task.required_capabilities:
            agent_capability = agent.capabilities.get(capability, 0.0)
            matching_scores.append(agent_capability)

        return sum(matching_scores) / len(matching_scores)

    def _calculate_performance_score(self, agent: AgentProfile) -> float:
        """
        计算历史绩效评分

        Args:
            agent: Agent 画像

        Returns:
            0.0-1.0 的绩效评分
        """
        performance_data = agent.historical_performance

        if not performance_data:
            return 0.5  # 无历史数据时返回中等评分

        # 计算平均绩效
        avg_performance = sum(performance_data.values()) / len(performance_data)

        # 计算绩效趋势 (最近的任务权重更高)
        recent_tasks = list(performance_data.values())[-10:]
        if recent_tasks:
            recent_performance = sum(recent_tasks) / len(recent_tasks)
            # 趋势向好则加分
            trend_bonus = max(0, recent_performance - avg_performance) * 0.2
        else:
            trend_bonus = 0

        return min(1.0, avg_performance + trend_bonus)

    def _calculate_specialization_score(self, task: TaskRequirement, agent: AgentProfile) -> float:
        """
        计算专业匹配评分

        Args:
            task: 任务需求
            agent: Agent 画像

        Returns:
            0.0-1.0 的专业匹配评分
        """
        if not agent.specialization:
            return 0.5  # 无专业领域时返回中等评分

        # 检查任务是否需要该专业领域
        task_domain = str(task.task_id).split("_")[0].lower()
        agent_domain = agent.specialization.lower()

        if task_domain == agent_domain:
            return 1.0  # 专业完全匹配
        elif task_domain in agent_domain or agent_domain in task_domain:
            return 0.7  # 专业部分相关
        else:
            return 0.3  # 专业不相关

    def _calculate_reputation_score(self, agent: AgentProfile) -> float:
        """
        [TRK-013] 计算节点声誉评分 (使用缓存优化)

        从缓存中获取节点声誉值，避免重复数据库查询。
        如果账本未注入，返回默认值 0.5。

        Args:
            agent: Agent 画像

        Returns:
            0.0-1.0 的声誉评分
        """
        if self._reputation_ledger is None:
            # 账本未注入，返回默认值
            return 0.5

        try:
            # 优先从缓存读取
            if agent.agent_id in self._reputation_cache:
                return self._reputation_cache[agent.agent_id]
            # 缓存未命中，查数据库
            return self._reputation_ledger.get_reputation(agent.agent_id)
        except Exception as e:  # noqa: BLE001
            logger.debug(f"[TRK-013] 声誉查询失败 ({agent.agent_id}): {e}")
            return 0.5  # 失败时返回默认值

    def get_agent_ranking(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> list[tuple[AgentProfile, float, dict[str, float]]]:
        """
        获取 Agent 排名

        Args:
            task: 任务需求
            agents: Agent 列表

        Returns:
            (Agent, 评分，明细) 列表，按评分降序排列
        """
        rankings = []
        for agent in agents:
            score, breakdown = self._calculate_match_score(task, agent)
            rankings.append((agent, score, breakdown))

        rankings.sort(key=lambda x: x[1], reverse=True)
        return rankings

    def get_capability_gap(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> dict[AgentCapability, float]:
        """
        分析能力差距

        Args:
            task: 任务需求
            agents: Agent 列表

        Returns:
            能力差距字典
        """
        if not agents:
            return dict.fromkeys(task.required_capabilities, 1.0)

        gaps = {}
        for capability in task.required_capabilities:
            # 找到该能力的最高水平
            max_capability = max(agent.capabilities.get(capability, 0.0) for agent in agents)
            # 差距 = 1 - 最高水平
            gaps[capability] = 1.0 - max_capability

        return gaps


# 工具函数


def create_agent_profile(
    agent_id: str, capabilities: dict[str, float], specialization: str | None = None
) -> AgentProfile:
    """
    创建 Agent 画像的工具函数

    Args:
        agent_id: Agent ID
        capabilities: 能力字典 {能力名：熟练度}
        specialization: 专业领域

    Returns:
        AgentProfile 实例
    """
    # 转换字符串能力到枚举
    converted_caps = {}
    for cap_str, proficiency in capabilities.items():
        try:
            cap = AgentCapability(cap_str)
            converted_caps[cap] = min(1.0, max(0.0, proficiency))
        except ValueError:
            logger.warning(f"未知的能力类型：{cap_str}")

    return AgentProfile(
        agent_id=agent_id, capabilities=converted_caps, specialization=specialization
    )


def create_task_requirement(
    task_id: str, required_capabilities: list[str], complexity: int = 5, priority: int = 5
) -> TaskRequirement:
    """
    创建任务需求的工具函数

    Args:
        task_id: 任务 ID
        required_capabilities: 需要的能力列表
        complexity: 复杂度
        priority: 优先级

    Returns:
        TaskRequirement 实例
    """
    converted_caps = set()
    for cap_str in required_capabilities:
        try:
            cap = AgentCapability(cap_str)
            converted_caps.add(cap)
        except ValueError:
            logger.warning(f"未知的能力类型：{cap_str}")

    return TaskRequirement(
        task_id=task_id,
        required_capabilities=converted_caps,
        complexity=complexity,
        priority=priority,
    )
