from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Symphony AgentMatcher capability scoring
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Agent Matcher ≡ Test
# 内涵 ≝ {Test, Agent, Matcher}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestAgentMatcher)}
# 功能 ⊢ {Test_Agent, Agent_Matcher, Matcher_Init}
# =============================================================================
import logging

import pytest

from organs.D_Execution.organs.symphony.agent_matcher import (
    AgentMatcher,
    create_agent_profile,
    create_task_requirement,
)
from organs.D_Execution.organs.symphony.models import (
    AgentCapability,
    AgentProfile,
    TaskRequirement,
)

_log = logging.getLogger(__name__)


class TestAgentMatcherInitialization:
    """测试 AgentMatcher 初始化"""

    def test_initial_state(self) -> None:
        """测试初始状态"""
        matcher = AgentMatcher()
        assert matcher._score_weights["capability"] == 0.42
        assert matcher._score_weights["performance"] == 0.18
        assert matcher._score_weights["load"] == 0.15
        assert matcher._score_weights["specialization"] == 0.10
        assert matcher._score_weights["reputation"] == 0.15


class TestAgentMatcherMatch:
    """测试 Agent 匹配"""

    def test_match_single_agent(self) -> None:
        """测试单个 Agent 匹配"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent_001",
            capabilities={AgentCapability.CODE_GENERATION: 0.9},
            current_load=0.3,
        )

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        matched_agent, result = matcher.match(task, [agent])

        assert matched_agent.agent_id == "agent_001"
        assert result.task_id == "task_001"
        assert result.agent_id == "agent_001"
        assert isinstance(result.score, float)

    def test_match_best_agent(self) -> None:
        """测试匹配最佳 Agent"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_low",
                capabilities={AgentCapability.CODE_GENERATION: 0.3},
                current_load=0.8,
            ),
            AgentProfile(
                agent_id="agent_high",
                capabilities={AgentCapability.CODE_GENERATION: 0.9},
                current_load=0.2,
            ),
        ]

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        matched_agent, result = matcher.match(task, agents)

        assert matched_agent.agent_id == "agent_high"
        assert result.score > 0.5

    def test_match_empty_agents(self) -> None:
        """测试空 Agent 池"""
        matcher = AgentMatcher()

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        with pytest.raises(ValueError, match="Agent 池为空"):
            matcher.match(task, [])

    def test_match_with_specialization(self) -> None:
        """测试专业领域匹配"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_general",
                capabilities={AgentCapability.CODE_GENERATION: 0.8},
                specialization=None,
            ),
            AgentProfile(
                agent_id="agent_specialist",
                capabilities={AgentCapability.CODE_GENERATION: 0.8},
                specialization="code",  # 与 task_id 前缀匹配
            ),
        ]

        task = TaskRequirement(
            task_id="code_task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        matched_agent, result = matcher.match(task, agents)

        # 专业匹配的 Agent 应该评分更高
        assert matched_agent.agent_id == "agent_specialist"


class TestAgentMatcherScoreCalculation:
    """测试评分计算"""

    def test_capability_score(self) -> None:
        """测试能力评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent_001",
            capabilities={AgentCapability.CODE_GENERATION: 0.9, AgentCapability.TEST_WRITING: 0.7},
        )

        task = TaskRequirement(
            task_id="task_001",
            required_capabilities={AgentCapability.CODE_GENERATION, AgentCapability.TEST_WRITING},
        )

        score, breakdown = matcher._calculate_match_score(task, agent)

        assert "capability" in breakdown
        assert "performance" in breakdown
        assert "load" in breakdown
        assert "specialization" in breakdown
        assert breakdown["capability"] == 0.8  # (0.9 + 0.7) / 2

    def test_capability_score_empty_requirements(self) -> None:
        """测试空需求的能力评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent_001", capabilities={AgentCapability.CODE_GENERATION: 0.9}
        )

        task = TaskRequirement(task_id="task_001", required_capabilities=set())

        score, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["capability"] == 0.5  # 默认中等评分

    def test_performance_score(self) -> None:
        """测试绩效评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent_001",
            capabilities={},
            historical_performance={"task_1": 0.8, "task_2": 0.9, "task_3": 0.85},
        )

        task = TaskRequirement(task_id="task_001", required_capabilities=set())

        score, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["performance"] > 0.8

    def test_performance_score_empty(self) -> None:
        """测试空绩效的评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent_001", capabilities={})

        task = TaskRequirement(task_id="task_001", required_capabilities=set())

        score, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["performance"] == 0.5  # 默认中等评分

    def test_load_score(self) -> None:
        """测试负载评分"""
        matcher = AgentMatcher()

        agent_low_load = AgentProfile(agent_id="agent_low", capabilities={}, current_load=0.1)

        agent_high_load = AgentProfile(agent_id="agent_high", capabilities={}, current_load=0.9)

        task = TaskRequirement(task_id="task_001", required_capabilities=set())

        _, low_breakdown = matcher._calculate_match_score(task, agent_low_load)
        _, high_breakdown = matcher._calculate_match_score(task, agent_high_load)

        # 低负载应该有更高的负载评分
        assert low_breakdown["load"] > high_breakdown["load"]
        assert low_breakdown["load"] == 0.9  # 1.0 - 0.1
        assert abs(high_breakdown["load"] - 0.1) < 1e-9  # 1.0 - 0.9

    def test_specialization_score_perfect_match(self) -> None:
        """测试专业完全匹配"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent_001", capabilities={}, specialization="code")

        task = TaskRequirement(task_id="code_task_001", required_capabilities=set())

        _, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["specialization"] == 1.0

    def test_specialization_score_partial_match(self) -> None:
        """测试专业部分匹配"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent_001", capabilities={}, specialization="code_generation"
        )

        task = TaskRequirement(task_id="code_task_001", required_capabilities=set())

        _, breakdown = matcher._calculate_match_score(task, agent)

        # 部分相关
        assert breakdown["specialization"] == 0.7

    def test_specialization_score_no_match(self) -> None:
        """测试专业不匹配"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent_001", capabilities={}, specialization="documentation")

        task = TaskRequirement(task_id="code_task_001", required_capabilities=set())

        _, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["specialization"] == 0.3

    def test_specialization_score_empty(self) -> None:
        """测试无专业领域的评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent_001", capabilities={}, specialization=None)

        task = TaskRequirement(task_id="task_001", required_capabilities=set())

        _, breakdown = matcher._calculate_match_score(task, agent)

        assert breakdown["specialization"] == 0.5  # 默认中等评分


class TestAgentMatcherMultipleTasks:
    """测试多任务匹配"""

    def test_match_multiple_tasks(self) -> None:
        """测试多个任务匹配"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_001",
                capabilities={AgentCapability.CODE_GENERATION: 0.9},
                current_load=0.0,
            ),
            AgentProfile(
                agent_id="agent_002",
                capabilities={AgentCapability.CODE_GENERATION: 0.8},
                current_load=0.0,
            ),
        ]

        tasks = [
            TaskRequirement(
                task_id="task_001",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=10,
            ),
            TaskRequirement(
                task_id="task_002",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=5,
            ),
            TaskRequirement(
                task_id="task_003",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=8,
            ),
        ]

        assignments = matcher.match_multiple(tasks, agents, max_assignments_per_agent=2)

        assert len(assignments) == 3
        assert "task_001" in assignments
        assert "task_002" in assignments
        assert "task_003" in assignments

    def test_match_multiple_with_limit(self) -> None:
        """测试带限制的匹配"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_001",
                capabilities={AgentCapability.CODE_GENERATION: 0.9},
            ),
        ]

        tasks = [
            TaskRequirement(
                task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
            ),
            TaskRequirement(
                task_id="task_002", required_capabilities={AgentCapability.CODE_GENERATION}
            ),
            TaskRequirement(
                task_id="task_003", required_capabilities={AgentCapability.CODE_GENERATION}
            ),
        ]

        # 限制每个 Agent 最多 1 个任务
        assignments = matcher.match_multiple(tasks, agents, max_assignments_per_agent=1)

        # 只能分配 1 个任务
        assert len(assignments) == 1


class TestAgentMatcherRanking:
    """测试 Agent 排名"""

    def test_get_agent_ranking(self) -> None:
        """测试获取 Agent 排名"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_low",
                capabilities={AgentCapability.CODE_GENERATION: 0.3},
            ),
            AgentProfile(
                agent_id="agent_mid",
                capabilities={AgentCapability.CODE_GENERATION: 0.6},
            ),
            AgentProfile(
                agent_id="agent_high",
                capabilities={AgentCapability.CODE_GENERATION: 0.9},
            ),
        ]

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        rankings = matcher.get_agent_ranking(task, agents)

        assert len(rankings) == 3
        # 按评分降序排列
        assert rankings[0][0].agent_id == "agent_high"
        assert rankings[1][0].agent_id == "agent_mid"
        assert rankings[2][0].agent_id == "agent_low"


class TestAgentMatcherGapAnalysis:
    """测试能力差距分析"""

    def test_get_capability_gap(self) -> None:
        """测试获取能力差距"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent_001",
                capabilities={AgentCapability.CODE_GENERATION: 0.7},
            ),
            AgentProfile(
                agent_id="agent_002",
                capabilities={AgentCapability.CODE_GENERATION: 0.5},
            ),
        ]

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        gaps = matcher.get_capability_gap(task, agents)

        assert AgentCapability.CODE_GENERATION in gaps
        # 差距 = 1 - 最高水平 = 1 - 0.7 = 0.3
        assert abs(gaps[AgentCapability.CODE_GENERATION] - 0.3) < 1e-9

    def test_get_capability_gap_empty_agents(self) -> None:
        """测试空 Agent 池的差距"""
        matcher = AgentMatcher()

        task = TaskRequirement(
            task_id="task_001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        gaps = matcher.get_capability_gap(task, [])

        assert gaps[AgentCapability.CODE_GENERATION] == 1.0  # 最大差距


class TestUtilityFunctions:
    """测试工具函数"""

    def test_create_agent_profile(self) -> None:
        """测试创建 Agent 画像"""
        profile = create_agent_profile(
            agent_id="agent_001",
            capabilities={"code_generation": 0.9, "code_review": 0.7},
            specialization="backend",
        )

        assert profile.agent_id == "agent_001"
        assert AgentCapability.CODE_GENERATION in profile.capabilities
        assert profile.capabilities[AgentCapability.CODE_GENERATION] == 0.9
        assert profile.specialization == "backend"

    def test_create_agent_profile_invalid_capability(self) -> None:
        """测试创建 Agent 画像（含无效能力）"""
        profile = create_agent_profile(
            agent_id="agent_001",
            capabilities={
                "code_generation": 0.9,
                "invalid_capability": 0.5,  # 无效能力
            },
        )

        assert profile.agent_id == "agent_001"
        assert AgentCapability.CODE_GENERATION in profile.capabilities
        assert "invalid_capability" not in profile.capabilities

    def test_create_task_requirement(self) -> None:
        """测试创建任务需求"""
        task = create_task_requirement(
            task_id="task_001",
            required_capabilities=["code_generation", "test_writing"],
            complexity=7,
            priority=8,
        )

        assert task.task_id == "task_001"
        assert AgentCapability.CODE_GENERATION in task.required_capabilities
        assert AgentCapability.TEST_WRITING in task.required_capabilities
        assert task.complexity == 7
        assert task.priority == 8

    def test_create_task_requirement_invalid_capability(self) -> None:
        """测试创建任务需求（含无效能力）"""
        task = create_task_requirement(
            task_id="task_001", required_capabilities=["code_generation", "invalid_capability"]
        )

        assert task.task_id == "task_001"
        assert AgentCapability.CODE_GENERATION in task.required_capabilities
        assert "invalid_capability" not in task.required_capabilities
