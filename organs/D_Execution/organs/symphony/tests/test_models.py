from __future__ import annotations

from datetime import datetime

from organs.D_Execution.organs.symphony.models import (
    AgentCapability,
    AgentProfile,
    MatchResult,
    StageInvariant,
    StageOutput,
    StageTransition,
    SymphonyStage,
    TaskRequirement,
    TransitionCondition,
    TransitionResult,
    Trigger,
    TriggerType,
)

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_models.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Models ≡ Test
# 内涵 ≝ {Test, Models}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestModels)}
# 功能 ⊢ {Test_Models, Init_Test, Validate_Models}
# =============================================================================

"""
Symphony Protocol 模型测试
"""


class TestSymphonyStage:
    """测试 SymphonyStage 枚举"""

    def test_stage_enum_values(self) -> None:
        """测试阶段枚举值"""
        assert SymphonyStage.ANCHORING.value == 1
        assert SymphonyStage.SCAFFOLDING.value == 2
        assert SymphonyStage.IMPLEMENTATION.value == 3
        assert SymphonyStage.POLISHING.value == 4
        assert SymphonyStage.COMPLETE.value == 5

    def test_stage_order(self) -> None:
        """测试阶段顺序"""
        stages = list(SymphonyStage)
        assert stages == [
            SymphonyStage.ANCHORING,
            SymphonyStage.SCAFFOLDING,
            SymphonyStage.IMPLEMENTATION,
            SymphonyStage.POLISHING,
            SymphonyStage.COMPLETE,
        ]


class TestStageTransition:
    """测试 StageTransition 枚举"""

    def test_transition_enum_values(self) -> None:
        """测试转换枚举值"""
        assert StageTransition.S1_TO_S2.value == "ANCHORING_TO_SCAFFOLDING"
        assert StageTransition.S2_TO_S3.value == "SCAFFOLDING_TO_IMPLEMENTATION"
        assert StageTransition.S3_TO_S4.value == "IMPLEMENTATION_TO_POLISHING"
        assert StageTransition.S4_TO_COMPLETE.value == "POLISHING_TO_COMPLETE"


class TestTransitionCondition:
    """测试 TransitionCondition 数据类"""

    def test_condition_creation(self) -> None:
        """测试条件创建"""
        condition = TransitionCondition(
            name="test_condition",
            predicate=lambda ctx: ctx.get("value", 0) >= 0.5,
            threshold=0.5,
            description="测试条件",
        )

        assert condition.name == "test_condition"
        assert condition.threshold == 0.5
        assert condition.description == "测试条件"

    def test_condition_evaluation(self) -> None:
        """测试条件评估"""
        condition = TransitionCondition(
            name="test_condition",
            predicate=lambda ctx: ctx.get("value", 0) >= 0.5,
        )

        assert condition.predicate({"value": 0.6}) is True
        assert condition.predicate({"value": 0.4}) is False
        assert condition.predicate({}) is False


class TestStageInvariant:
    """测试 StageInvariant 数据类"""

    def test_invariant_creation(self) -> None:
        """测试不变量创建"""
        invariant = StageInvariant(
            name="test_invariant",
            predicate=lambda ctx: ctx.get("stable", False),
            violation_action="WARN",
        )

        assert invariant.name == "test_invariant"
        assert invariant.violation_action == "WARN"

    def test_invariant_evaluation(self) -> None:
        """测试不变量评估"""
        invariant = StageInvariant(
            name="test_invariant",
            predicate=lambda ctx: ctx.get("stable", False),
        )

        assert invariant.predicate({"stable": True}) is True
        assert invariant.predicate({"stable": False}) is False


class TestTransitionResult:
    """测试 TransitionResult 数据类"""

    def test_successful_transition(self) -> None:
        """测试成功转换"""
        result = TransitionResult(
            success=True,
            from_stage=SymphonyStage.ANCHORING,
            to_stage=SymphonyStage.SCAFFOLDING,
            conditions_met=["condition1", "condition2"],
            message="成功转换",
        )

        assert result.success is True
        assert result.from_stage == SymphonyStage.ANCHORING
        assert result.to_stage == SymphonyStage.SCAFFOLDING
        assert len(result.conditions_met) == 2
        assert isinstance(result.timestamp, datetime)

    def test_failed_transition(self) -> None:
        """测试失败转换"""
        result = TransitionResult(
            success=False,
            from_stage=SymphonyStage.ANCHORING,
            to_stage=SymphonyStage.SCAFFOLDING,
            conditions_failed=["condition1"],
            message="条件未满足",
        )

        assert result.success is False
        assert len(result.conditions_failed) == 1


class TestStageOutput:
    """测试 StageOutput 数据类"""

    def test_stage_output_creation(self) -> None:
        """测试阶段输出创建"""
        output = StageOutput(
            stage=SymphonyStage.ANCHORING,
            artifacts=[{"type": "document", "name": "context.md"}],
            metadata={"author": "test"},
            quality_metrics={"completeness": 0.95},
        )

        assert output.stage == SymphonyStage.ANCHORING
        assert len(output.artifacts) == 1
        assert output.metadata["author"] == "test"
        assert output.quality_metrics["completeness"] == 0.95


class TestAgentCapability:
    """测试 AgentCapability 枚举"""

    def test_capability_enum_values(self) -> None:
        """测试能力枚举值"""
        assert AgentCapability.CODE_GENERATION.value == "code_generation"
        assert AgentCapability.CODE_REVIEW.value == "code_review"
        assert AgentCapability.TEST_WRITING.value == "test_writing"
        assert AgentCapability.ARCHITECTURE_DESIGN.value == "architecture_design"


class TestAgentProfile:
    """测试 AgentProfile 数据类"""

    def test_agent_profile_creation(self) -> None:
        """测试 Agent 画像创建"""
        profile = AgentProfile(
            agent_id="agent_001",
            capabilities={AgentCapability.CODE_GENERATION: 0.9, AgentCapability.CODE_REVIEW: 0.7},
            current_load=0.3,
            specialization="backend",
        )

        assert profile.agent_id == "agent_001"
        assert len(profile.capabilities) == 2
        assert profile.current_load == 0.3
        assert profile.specialization == "backend"

    def test_agent_overall_score(self) -> None:
        """测试综合能力评分"""
        profile = AgentProfile(
            agent_id="agent_001",
            capabilities={AgentCapability.CODE_GENERATION: 0.9, AgentCapability.CODE_REVIEW: 0.7},
        )

        expected_score = (0.9 + 0.7) / 2
        assert profile.get_overall_score() == expected_score

    def test_agent_overall_score_empty(self) -> None:
        """测试空能力列表的评分"""
        profile = AgentProfile(agent_id="agent_001")
        assert profile.get_overall_score() == 0.0


class TestTaskRequirement:
    """测试 TaskRequirement 数据类"""

    def test_task_requirement_creation(self) -> None:
        """测试任务需求创建"""
        task = TaskRequirement(
            task_id="task_001",
            required_capabilities={AgentCapability.CODE_GENERATION, AgentCapability.TEST_WRITING},
            complexity=7,
            priority=8,
            estimated_effort=6.0,
        )

        assert task.task_id == "task_001"
        assert len(task.required_capabilities) == 2
        assert task.complexity == 7
        assert task.priority == 8


class TestTriggerType:
    """测试 TriggerType 枚举"""

    def test_trigger_type_enum_values(self) -> None:
        """测试触发器类型枚举值"""
        assert TriggerType.CONDITION_MET.value == "condition_met"
        assert TriggerType.TIMEOUT.value == "timeout"
        assert TriggerType.MANUAL.value == "manual"
        assert TriggerType.EXTERNAL_EVENT.value == "external_event"


class TestTrigger:
    """测试 Trigger 数据类"""

    def test_trigger_creation(self) -> None:
        """测试触发器创建"""
        trigger = Trigger(
            id="trigger_001",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("value", 0) >= 0.5,
            action=lambda: "action_result",
            priority=100,
            enabled=True,
        )

        assert trigger.id == "trigger_001"
        assert trigger.name == "Test Trigger"
        assert trigger.trigger_type == TriggerType.CONDITION_MET
        assert trigger.priority == 100
        assert trigger.enabled is True

    def test_trigger_evaluation(self) -> None:
        """测试触发器评估"""
        trigger = Trigger(
            id="trigger_001",
            name="Test Trigger",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("value", 0) >= 0.5,
            action=lambda: "result",
        )

        assert trigger.condition({"value": 0.6}) is True
        assert trigger.condition({"value": 0.4}) is False


class TestMatchResult:
    """测试 MatchResult 数据类"""

    def test_match_result_creation(self) -> None:
        """测试匹配结果创建"""
        result = MatchResult(
            task_id="task_001",
            agent_id="agent_001",
            score=0.85,
            score_breakdown={
                "capability": 0.9,
                "performance": 0.8,
                "load": 0.85,
                "specialization": 0.8,
            },
        )

        assert result.task_id == "task_001"
        assert result.agent_id == "agent_001"
        assert result.score == 0.85
        assert len(result.score_breakdown) == 4
