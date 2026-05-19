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
# Test Symphony Protocol ≡ Test
# 内涵 ≝ {Test, Symphony, Protocol}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSymphonyProtocol)}
# 功能 ⊢ {Test_Symphony, Symphony_Protocol, Protocol_Init}
# =============================================================================

"""
Symphony Protocol 单元测试套件

测试覆盖:
- models.py: 数据模型定义
- state_machine.py: 形式化状态机
- trigger_engine.py: 触发器引擎
- stage_manager.py: 阶段管理器
- agent_matcher.py: Agent 匹配器
"""

import dataclasses
from datetime import datetime
from enum import Enum

import pytest

from organs.D_Execution.organs.symphony import models as symphony_models
from organs.D_Execution.organs.symphony import stage_manager as stage_manager_module
from organs.D_Execution.organs.symphony.agent_matcher import (
    AgentMatcher,
    create_agent_profile,
    create_task_requirement,
)

# 导入被测试模块
from organs.D_Execution.organs.symphony.models import (
    AgentCapability,
    AgentProfile,
    StageOutput,
    StageTransition,
    SymphonyStage,
    TaskRequirement,
    TransitionResult,
    Trigger,
    TriggerType,
)
from organs.D_Execution.organs.symphony.stage_manager import StageManager
from organs.D_Execution.organs.symphony.state_machine import SymphonyStateMachine
from organs.D_Execution.organs.symphony.trigger_engine import (
    TriggerEngine,
    create_default_triggers,
    setup_trigger_engine,
)

# ============================================================================
# models.py 单元测试
# ============================================================================


class TestSymphonyStage:
    """SymphonyStage 枚举测试"""

    def test_stage_enum_values(self):
        """测试阶段枚举值"""
        assert SymphonyStage.ANCHORING.value == 1
        assert SymphonyStage.SCAFFOLDING.value == 2
        assert SymphonyStage.IMPLEMENTATION.value == 3
        assert SymphonyStage.POLISHING.value == 4
        assert SymphonyStage.COMPLETE.value == 5

    def test_stage_enum_names(self):
        """测试阶段枚举名称"""
        assert SymphonyStage.ANCHORING.name == "ANCHORING"
        assert SymphonyStage.SCAFFOLDING.name == "SCAFFOLDING"
        assert SymphonyStage.IMPLEMENTATION.name == "IMPLEMENTATION"
        assert SymphonyStage.POLISHING.name == "POLISHING"
        assert SymphonyStage.COMPLETE.name == "COMPLETE"


class TestStageTransition:
    """StageTransition 枚举测试"""

    def test_transition_enum_values(self):
        """测试转换枚举值"""
        assert StageTransition.S1_TO_S2.value == "ANCHORING_TO_SCAFFOLDING"
        assert StageTransition.S2_TO_S3.value == "SCAFFOLDING_TO_IMPLEMENTATION"
        assert StageTransition.S3_TO_S4.value == "IMPLEMENTATION_TO_POLISHING"
        assert StageTransition.S4_TO_COMPLETE.value == "POLISHING_TO_COMPLETE"


class TestAgentCapability:
    """AgentCapability 枚举测试"""

    def test_capability_enum_values(self):
        """测试能力枚举值"""
        assert AgentCapability.CODE_GENERATION.value == "code_generation"
        assert AgentCapability.CODE_REVIEW.value == "code_review"
        assert AgentCapability.TEST_WRITING.value == "test_writing"
        assert AgentCapability.DOCUMENTATION.value == "documentation"
        assert AgentCapability.ARCHITECTURE_DESIGN.value == "architecture_design"
        assert AgentCapability.DEBUGGING.value == "debugging"
        assert AgentCapability.REFACTORING.value == "refactoring"
        assert AgentCapability.SECURITY_AUDIT.value == "security_audit"
        assert AgentCapability.PERFORMANCE_OPTIMIZATION.value == "performance_optimization"


class TestSymphonyModuleContracts:
    """Regression fences for Symphony control-plane module boundaries."""

    def test_models_module_exports_only_data_contract_types(self):
        """models.py stays a lightweight data-contract surface."""
        exported_names = set(symphony_models.__all__)

        assert "StageManager" not in exported_names
        assert "SymphonyStateMachine" not in exported_names

        for name in exported_names:
            exported = getattr(symphony_models, name)
            assert dataclasses.is_dataclass(exported) or (
                isinstance(exported, type) and issubclass(exported, Enum)
            )

    def test_stage_manager_fallback_boundary_is_explicit_and_minimal(self):
        """stage_manager.py keeps its BaseMembrane fallback contract explicit."""
        assert stage_manager_module.USING_BASE_MEMBRANE_FALLBACK is False
        assert stage_manager_module.FALLBACK_BASE_MEMBRANE_PUBLIC_API == (
            "__init__",
            "initialize",
            "shutdown",
            "call",
            "status",
        )

    def test_stage_manager_optional_thinking_bridge_loader_is_explicit(self):
        """Optional runtime integration stays behind one explicit loader seam."""
        bridge = stage_manager_module._load_optional_thinking_bridge()
        assert bridge is None or bridge.__name__ == "SymphonyThinkingBridge"


class TestTriggerType:
    """TriggerType 枚举测试"""

    def test_trigger_type_enum_values(self):
        """测试触发器类型枚举值"""
        assert TriggerType.CONDITION_MET.value == "condition_met"
        assert TriggerType.TIMEOUT.value == "timeout"
        assert TriggerType.MANUAL.value == "manual"
        assert TriggerType.EXTERNAL_EVENT.value == "external_event"


class TestAgentProfile:
    """AgentProfile 数据类测试"""

    def test_agent_profile_creation(self):
        """测试 Agent 画像创建"""
        profile = AgentProfile(agent_id="agent-001")

        assert profile.agent_id == "agent-001"
        assert profile.capabilities == {}
        assert profile.historical_performance == {}
        assert profile.current_load == 0.0
        assert profile.specialization is None

    def test_agent_profile_with_capabilities(self):
        """测试带能力的 Agent 画像"""
        capabilities = {
            AgentCapability.CODE_GENERATION: 0.9,
            AgentCapability.CODE_REVIEW: 0.7,
            AgentCapability.TEST_WRITING: 0.8,
        }
        profile = AgentProfile(
            agent_id="agent-002", capabilities=capabilities, specialization="backend"
        )

        assert len(profile.capabilities) == 3
        assert profile.capabilities[AgentCapability.CODE_GENERATION] == 0.9
        assert profile.specialization == "backend"

    def test_agent_profile_get_overall_score(self):
        """测试综合能力评分计算"""
        # 空能力返回 0
        profile = AgentProfile(agent_id="agent-003")
        assert profile.get_overall_score() == 0.0

        # 有能力的平均分
        capabilities = {
            AgentCapability.CODE_GENERATION: 0.9,
            AgentCapability.CODE_REVIEW: 0.7,
            AgentCapability.TEST_WRITING: 0.8,
        }
        profile = AgentProfile(agent_id="agent-004", capabilities=capabilities)
        expected_score = (0.9 + 0.7 + 0.8) / 3
        assert abs(profile.get_overall_score() - expected_score) < 0.001


class TestTaskRequirement:
    """TaskRequirement 数据类测试"""

    def test_task_requirement_creation(self):
        """测试任务需求创建"""
        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        assert task.task_id == "task-001"
        assert AgentCapability.CODE_GENERATION in task.required_capabilities
        assert task.complexity == 5  # 默认值
        assert task.priority == 5  # 默认值
        assert task.estimated_effort == 4.0  # 默认值

    def test_task_requirement_custom_values(self):
        """测试自定义任务需求"""
        task = TaskRequirement(
            task_id="task-002",
            required_capabilities={
                AgentCapability.CODE_GENERATION,
                AgentCapability.CODE_REVIEW,
            },
            complexity=8,
            priority=10,
            estimated_effort=16.0,
        )

        assert task.complexity == 8
        assert task.priority == 10
        assert task.estimated_effort == 16.0


class TestStageOutput:
    """StageOutput 数据类测试"""

    def test_stage_output_creation(self):
        """测试阶段输出创建"""
        output = StageOutput(stage=SymphonyStage.ANCHORING)

        assert output.stage == SymphonyStage.ANCHORING
        assert output.artifacts == []
        assert output.metadata == {}
        assert output.quality_metrics == {}

    def test_stage_output_with_data(self):
        """测试带数据的阶段输出"""
        output = StageOutput(
            stage=SymphonyStage.SCAFFOLDING,
            artifacts=[{"type": "architecture", "content": "layers"}],
            metadata={"author": "architect"},
            quality_metrics={"completeness": 0.95},
        )

        assert len(output.artifacts) == 1
        assert output.metadata["author"] == "architect"
        assert output.quality_metrics["completeness"] == 0.95


class TestTransitionResult:
    """TransitionResult 数据类测试"""

    def test_transition_result_success(self):
        """测试成功的转换结果"""
        result = TransitionResult(
            success=True,
            from_stage=SymphonyStage.ANCHORING,
            to_stage=SymphonyStage.SCAFFOLDING,
            conditions_met=["context_completeness", "truth_locked"],
            message="成功转换到 SCAFFOLDING",
        )

        assert result.success is True
        assert result.from_stage == SymphonyStage.ANCHORING
        assert result.to_stage == SymphonyStage.SCAFFOLDING
        assert len(result.conditions_met) == 2
        assert isinstance(result.timestamp, datetime)

    def test_transition_result_failure(self):
        """测试失败的转换结果"""
        result = TransitionResult(
            success=False,
            from_stage=SymphonyStage.ANCHORING,
            to_stage=SymphonyStage.SCAFFOLDING,
            conditions_failed=["truth_locked"],
            message="转换条件未满足",
        )

        assert result.success is False
        assert len(result.conditions_failed) == 1


# ============================================================================
# state_machine.py 单元测试
# ============================================================================


class TestSymphonyStateMachine:
    """SymphonyStateMachine 状态机测试"""

    def test_state_machine_initialization(self):
        """测试状态机初始化"""
        initial_context = {"task": {"id": "test-001"}}
        sm = SymphonyStateMachine(initial_context=initial_context)

        assert sm.get_current_stage() is None
        assert sm.get_context()["task"]["id"] == "test-001"
        assert len(sm.get_history()) == 0
        assert sm.is_complete() is False

    def test_state_machine_reset(self):
        """测试状态机重置"""
        sm = SymphonyStateMachine()
        sm.update_context({"task": {"id": "test-001"}})
        sm.transition(SymphonyStage.ANCHORING)

        assert sm.get_current_stage() == SymphonyStage.ANCHORING

        sm.reset()

        assert sm.get_current_stage() is None
        assert len(sm.get_history()) == 0

    def test_transition_anchoring(self):
        """测试转换到 ANCHORING 阶段"""
        sm = SymphonyStateMachine()

        # 更新上下文以满足转换条件
        sm.update_context({"task": {"id": "test-001"}})

        result = sm.transition(SymphonyStage.ANCHORING)

        assert result.success is True
        assert sm.get_current_stage() == SymphonyStage.ANCHORING
        assert result.to_stage == SymphonyStage.ANCHORING

    def test_transition_anchoring_without_task(self):
        """测试未定义任务时无法转换到 ANCHORING"""
        sm = SymphonyStateMachine()

        result = sm.transition(SymphonyStage.ANCHORING)

        assert result.success is False
        assert "task_defined" in result.conditions_failed

    def test_transition_scaffolding(self):
        """测试转换到 SCAFFOLDING 阶段"""
        sm = SymphonyStateMachine()

        # 满足 ANCHORING -> SCAFFOLDING 的条件
        sm.update_context(
            {
                "task": {"id": "test-001"},
                "context_completeness": 0.96,
                "ambiguities": [],
                "truth_locked": True,
            }
        )

        # 先转换到 ANCHORING
        sm.transition(SymphonyStage.ANCHORING)

        # 再转换到 SCAFFOLDING
        result = sm.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is True
        assert sm.get_current_stage() == SymphonyStage.SCAFFOLDING

    def test_transition_scaffolding_conditions_not_met(self):
        """测试条件不满足时无法转换到 SCAFFOLDING"""
        sm = SymphonyStateMachine()

        sm.update_context(
            {
                "task": {"id": "test-001"},
                "context_completeness": 0.5,  # 低于 0.95 阈值
                "ambiguities": [{"desc": "模糊需求"}],  # 有未解决的模糊性
                "truth_locked": False,
            }
        )

        sm.transition(SymphonyStage.ANCHORING)
        result = sm.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is False
        assert "context_completeness" in result.conditions_failed
        assert "ambiguity_resolved" in result.conditions_failed
        assert "truth_locked" in result.conditions_failed

    def test_can_transition(self):
        """测试 can_transition 方法"""
        sm = SymphonyStateMachine()

        # 初始状态无法转换到 SCAFFOLDING
        assert sm.can_transition(SymphonyStage.SCAFFOLDING) is False

        # 满足条件后可以转换
        sm.update_context(
            {
                "task": {"id": "test-001"},
                "context_completeness": 0.96,
                "ambiguities": [],
                "truth_locked": True,
            }
        )

        assert sm.can_transition(SymphonyStage.ANCHORING) is True

    def test_get_valid_transitions(self):
        """测试获取合法转换列表"""
        sm = SymphonyStateMachine()

        # 初始状态只能转换到 ANCHORING
        valid = sm.get_valid_transitions()
        assert SymphonyStage.ANCHORING in valid

        # 转换到 ANCHORING 后
        sm.update_context({"task": {"id": "test-001"}})
        sm.transition(SymphonyStage.ANCHORING)

        valid = sm.get_valid_transitions()
        assert SymphonyStage.SCAFFOLDING in valid

    def test_validate_invariants(self):
        """测试不变量验证"""
        sm = SymphonyStateMachine()

        # 无当前阶段时返回空列表
        assert sm.validate_invariants() == []

        # 转换到 ANCHORING 后
        sm.update_context({"task": {"id": "test-001"}})
        sm.transition(SymphonyStage.ANCHORING)

        # 验证不变量（context_frozen 应该为 True）
        violations = sm.validate_invariants()
        assert "context_immutable" in violations  # 因为 context_frozen 为 False

    def test_update_context(self):
        """测试上下文更新"""
        sm = SymphonyStateMachine(initial_context={"initial": "value"})

        sm.update_context({"new_key": "new_value", "initial": "updated"})

        context = sm.get_context()
        assert context["new_key"] == "new_value"
        assert context["initial"] == "updated"

    def test_set_stage_output(self):
        """测试设置阶段输出"""
        sm = SymphonyStateMachine()
        sm.update_context({"task": {"id": "test-001"}})
        sm.transition(SymphonyStage.ANCHORING)

        output = StageOutput(stage=SymphonyStage.ANCHORING)
        sm.set_stage_output(output)

        # 验证输出已设置（通过阶段历史）
        sm.get_stage_history()
        # 注意：当前实现中需要转换阶段才会记录历史
        # 这里主要测试方法调用不会出错

    def test_transition_history(self):
        """测试转换历史记录"""
        sm = SymphonyStateMachine()

        assert len(sm.get_history()) == 0

        # 执行多次转换
        sm.update_context({"task": {"id": "test-001"}})
        sm.transition(SymphonyStage.ANCHORING)
        sm.update_context({"context_completeness": 0.96, "ambiguities": [], "truth_locked": True})
        sm.transition(SymphonyStage.SCAFFOLDING)

        history = sm.get_history()
        assert len(history) == 2
        assert history[0].to_stage == SymphonyStage.ANCHORING
        assert history[1].to_stage == SymphonyStage.SCAFFOLDING

    def test_illegal_transition(self):
        """测试非法转换"""
        sm = SymphonyStateMachine()

        # 尝试跳过 ANCHORING 直接到 SCAFFOLDING
        result = sm.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is False
        assert "非法的状态转换" in result.message


# ============================================================================
# trigger_engine.py 单元测试
# ============================================================================


class TestTriggerEngine:
    """TriggerEngine 触发器引擎测试"""

    def test_trigger_engine_initialization(self):
        """测试触发器引擎初始化"""
        engine = TriggerEngine()

        assert engine._triggers == {}
        assert engine._history == []
        assert engine._running is False

    def test_register_trigger(self):
        """测试触发器注册"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)

        assert "test-trigger" in engine._triggers
        assert engine.get_trigger("test-trigger") == trigger

    def test_unregister_trigger(self):
        """测试触发器注销"""
        engine = TriggerEngine()
        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)
        engine.unregister_trigger("test-trigger")

        assert "test-trigger" not in engine._triggers
        assert engine.get_trigger("test-trigger") is None

    def test_enable_disable_trigger(self):
        """测试触发器启用/禁用"""
        engine = TriggerEngine()
        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)

        # 默认启用
        assert engine.get_trigger("test-trigger").enabled is True

        # 禁用
        engine.disable_trigger("test-trigger")
        assert engine.get_trigger("test-trigger").enabled is False

        # 重新启用
        engine.enable_trigger("test-trigger")
        assert engine.get_trigger("test-trigger").enabled is True

    def test_evaluate_and_trigger_success(self):
        """测试评估和触发成功"""
        engine = TriggerEngine()
        triggered = []

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("activate", False),
            action=lambda: triggered.append("executed"),
        )

        engine.register_trigger(trigger)

        # 条件满足时触发
        results = engine.evaluate_and_trigger({"activate": True})

        assert len(results) == 1
        assert results[0].triggered is True
        assert len(triggered) == 1

    def test_evaluate_and_trigger_condition_not_met(self):
        """测试条件不满足时不触发"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: ctx.get("activate", False),
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)

        # 条件不满足时不触发
        results = engine.evaluate_and_trigger({"activate": False})

        assert len(results) == 1
        assert results[0].triggered is False

    def test_evaluate_and_trigger_disabled(self):
        """测试禁用的触发器不执行"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,  # 条件总是满足
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)
        engine.disable_trigger("test-trigger")

        results = engine.evaluate_and_trigger()

        # 禁用的触发器不会执行
        assert len(results) == 0

    def test_evaluate_and_trigger_priority_order(self):
        """测试按优先级顺序触发"""
        engine = TriggerEngine()
        execution_order = []

        for i in range(3):
            trigger = Trigger(
                id=f"trigger-{i}",
                name=f"触发器{i}",
                trigger_type=TriggerType.CONDITION_MET,
                condition=lambda ctx: True,
                action=lambda i=i: execution_order.append(i),
                priority=i,
            )
            engine.register_trigger(trigger)

        engine.evaluate_and_trigger()

        # 高优先级先执行
        assert execution_order == [2, 1, 0]

    def test_get_status(self):
        """测试获取状态"""
        engine = TriggerEngine()

        engine.register_trigger(
            Trigger(
                id="trigger-1",
                name="触发器 1",
                trigger_type=TriggerType.CONDITION_MET,
                condition=lambda ctx: True,
                action=lambda: None,
            )
        )
        engine.register_trigger(
            Trigger(
                id="trigger-2",
                name="触发器 2",
                trigger_type=TriggerType.CONDITION_MET,
                condition=lambda ctx: True,
                action=lambda: None,
                enabled=False,
            )
        )

        status = engine.get_status()

        assert status["total_triggers"] == 2
        assert status["enabled_triggers"] == 1
        assert status["disabled_triggers"] == 1
        assert status["is_running"] is False

    def test_get_history(self):
        """测试获取触发历史"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)
        engine.evaluate_and_trigger()

        history = engine.get_history()
        assert len(history) == 1

    def test_clear_history(self):
        """测试清除历史"""
        engine = TriggerEngine()

        trigger = Trigger(
            id="test-trigger",
            name="测试触发器",
            trigger_type=TriggerType.CONDITION_MET,
            condition=lambda ctx: True,
            action=lambda: "executed",
        )

        engine.register_trigger(trigger)
        engine.evaluate_and_trigger()
        engine.clear_history()

        assert len(engine.get_history()) == 0


class TestCreateDefaultTriggers:
    """create_default_triggers 函数测试"""

    def test_create_default_triggers_count(self):
        """测试创建默认触发器数量"""
        stage_manager = StageManager()
        triggers = create_default_triggers(stage_manager)

        assert len(triggers) == 4  # 4 个阶段转换触发器

    def test_default_trigger_ids(self):
        """测试默认触发器 ID"""
        stage_manager = StageManager()
        triggers = create_default_triggers(stage_manager)

        trigger_ids = [t.id for t in triggers]
        assert "anchoring_to_scaffolding" in trigger_ids
        assert "scaffolding_to_implementation" in trigger_ids
        assert "implementation_to_polishing" in trigger_ids
        assert "polishing_to_complete" in trigger_ids

    def test_default_trigger_conditions(self):
        """测试默认触发器条件"""
        stage_manager = StageManager()
        triggers = create_default_triggers(stage_manager)

        # 测试 anchoring_to_scaffolding 条件
        ctx_complete = {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        ctx_incomplete = {
            "context_completeness": 0.5,
            "ambiguities": ["ambiguity"],
            "truth_locked": False,
        }

        anchoring_trigger = triggers[0]
        assert anchoring_trigger.condition(ctx_complete) is True
        assert anchoring_trigger.condition(ctx_incomplete) is False


class TestSetupTriggerEngine:
    """setup_trigger_engine 函数测试"""

    def test_setup_trigger_engine(self):
        """测试设置触发器引擎"""
        stage_manager = StageManager()
        engine = setup_trigger_engine(stage_manager)

        assert isinstance(engine, TriggerEngine)
        assert engine._stage_manager == stage_manager
        assert len(engine.get_all_triggers()) == 4


# ============================================================================
# stage_manager.py 单元测试
# ============================================================================


class TestStageManager:
    """StageManager 阶段管理器测试"""

    def test_stage_manager_initialization(self):
        """测试阶段管理器初始化"""
        sm = StageManager()

        assert sm.get_current_stage() is None
        assert sm.is_complete() is False

    def test_start_symphony(self):
        """测试启动 Symphony Protocol"""
        sm = StageManager()

        task = {"id": "symphony-001", "name": "测试任务"}
        result = sm.start(task)

        assert result.success is True
        assert sm.get_current_stage() == SymphonyStage.ANCHORING

        context = sm.get_context()
        assert context["task"]["id"] == "symphony-001"
        assert "started_at" in context

    def test_transition_to_scaffolding(self):
        """测试转换到 SCAFFOLDING"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        # 满足转换条件
        sm.update_context({"context_completeness": 0.96, "ambiguities": [], "truth_locked": True})

        result = sm.transition_to(SymphonyStage.SCAFFOLDING)

        assert result.success is True
        assert sm.get_current_stage() == SymphonyStage.SCAFFOLDING
        assert sm.get_stage_name() == "SCAFFOLDING"

    def test_cannot_transition_without_conditions(self):
        """测试条件不满足时无法转换"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        result = sm.transition_to(SymphonyStage.SCAFFOLDING)

        assert result.success is False

    def test_can_transition_to(self):
        """测试检查是否可以转换"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        assert sm.can_transition_to(SymphonyStage.SCAFFOLDING) is False

        sm.update_context({"context_completeness": 0.96, "ambiguities": [], "truth_locked": True})

        assert sm.can_transition_to(SymphonyStage.SCAFFOLDING) is True

    def test_get_transition_history(self):
        """测试获取转换历史"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        history = sm.get_transition_history()
        assert len(history) == 1  # start() 会转换到 ANCHORING

    def test_validate_invariants(self):
        """测试验证不变量"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        violations = sm.validate_invariants()
        # context_frozen 应该为 True 但实际为 False
        assert "context_immutable" in violations

    def test_get_valid_transitions(self):
        """测试获取合法转换"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        valid = sm.get_valid_transitions()
        assert SymphonyStage.SCAFFOLDING in valid

    def test_register_callback(self):
        """测试注册回调"""
        sm = StageManager()
        callback_called = []

        def on_enter(stage):
            callback_called.append(("enter", stage))

        sm.register_callback("on_enter", on_enter)
        sm.start({"id": "test-001"})

        assert len(callback_called) == 1
        assert callback_called[0][0] == "enter"
        assert callback_called[0][1] == SymphonyStage.ANCHORING

    def test_get_status(self):
        """测试获取状态"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        status = sm.get_status()

        assert status["current_stage"] == "ANCHORING"
        assert status["is_complete"] is False
        assert "SCAFFOLDING" in status["valid_transitions"]

    def test_reset(self):
        """测试重置"""
        sm = StageManager()
        sm.start({"id": "test-001"})

        assert sm.get_current_stage() == SymphonyStage.ANCHORING

        sm.reset()

        assert sm.get_current_stage() is None


# ============================================================================
# agent_matcher.py 单元测试
# ============================================================================


class TestAgentMatcher:
    """AgentMatcher 匹配器测试"""

    def test_agent_matcher_initialization(self):
        """测试 Agent 匹配器初始化"""
        matcher = AgentMatcher()

        assert len(matcher._capability_weights) > 0
        assert matcher._score_weights["capability"] == 0.42

    def test_match_single_task(self):
        """测试单个任务匹配"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(
                agent_id="agent-001",
                capabilities={AgentCapability.CODE_GENERATION: 0.9},
            ),
            AgentProfile(
                agent_id="agent-002",
                capabilities={AgentCapability.CODE_GENERATION: 0.5},
            ),
        ]

        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        agent, result = matcher.match(task, agents)

        assert agent.agent_id == "agent-001"
        assert result.score > 0.5  # agent-001 应该获得高分

    def test_match_empty_agents_raises(self):
        """测试空 Agent 列表抛出异常"""
        matcher = AgentMatcher()

        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        with pytest.raises(ValueError, match="Agent 池为空"):
            matcher.match(task, [])

    def test_match_multiple_tasks(self):
        """测试多个任务匹配（考虑负载均衡）"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(agent_id="agent-001", capabilities={AgentCapability.CODE_GENERATION: 0.9}),
            AgentProfile(agent_id="agent-002", capabilities={AgentCapability.CODE_GENERATION: 0.8}),
        ]

        tasks = [
            TaskRequirement(
                task_id="task-001",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=10,
            ),
            TaskRequirement(
                task_id="task-002",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=5,
            ),
            TaskRequirement(
                task_id="task-003",
                required_capabilities={AgentCapability.CODE_GENERATION},
                priority=1,
            ),
        ]

        assignments = matcher.match_multiple(tasks, agents, max_assignments_per_agent=2)

        # 应该有 3 个任务被分配
        assert len(assignments) == 3

    def test_calculate_capability_score(self):
        """测试能力评分计算"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent-001",
            capabilities={
                AgentCapability.CODE_GENERATION: 0.9,
                AgentCapability.TEST_WRITING: 0.7,
            },
        )

        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        score = matcher._calculate_capability_score(task, agent)

        assert score == 0.9

    def test_calculate_capability_score_multiple(self):
        """测试多能力评分计算"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent-001",
            capabilities={
                AgentCapability.CODE_GENERATION: 0.9,
                AgentCapability.TEST_WRITING: 0.7,
            },
        )

        task = TaskRequirement(
            task_id="task-001",
            required_capabilities={AgentCapability.CODE_GENERATION, AgentCapability.TEST_WRITING},
        )

        score = matcher._calculate_capability_score(task, agent)

        expected = (0.9 + 0.7) / 2
        assert abs(score - expected) < 0.001

    def test_calculate_performance_score_no_data(self):
        """测试无历史数据时的绩效评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent-001")

        score = matcher._calculate_performance_score(agent)

        assert score == 0.5  # 无数据返回中等评分

    def test_calculate_performance_score_with_data(self):
        """测试有历史数据时的绩效评分"""
        matcher = AgentMatcher()

        agent = AgentProfile(
            agent_id="agent-001",
            historical_performance={"task-1": 0.9, "task-2": 0.8, "task-3": 0.95},
        )

        score = matcher._calculate_performance_score(agent)

        assert score > 0.5

    def test_calculate_specialization_score_match(self):
        """测试专业匹配评分（匹配）"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent-001", specialization="backend")

        task = TaskRequirement(task_id="backend_task-001", required_capabilities=set())

        score = matcher._calculate_specialization_score(task, agent)

        assert score == 1.0  # 专业完全匹配

    def test_calculate_specialization_score_no_match(self):
        """测试专业匹配评分（不匹配）"""
        matcher = AgentMatcher()

        agent = AgentProfile(agent_id="agent-001", specialization="backend")

        task = TaskRequirement(task_id="frontend_task-001", required_capabilities=set())

        score = matcher._calculate_specialization_score(task, agent)

        assert score < 0.5  # 专业不匹配

    def test_get_agent_ranking(self):
        """测试获取 Agent 排名"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(agent_id="agent-001", capabilities={AgentCapability.CODE_GENERATION: 0.9}),
            AgentProfile(agent_id="agent-002", capabilities={AgentCapability.CODE_GENERATION: 0.7}),
            AgentProfile(agent_id="agent-003", capabilities={AgentCapability.CODE_GENERATION: 0.5}),
        ]

        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        ranking = matcher.get_agent_ranking(task, agents)

        assert len(ranking) == 3
        assert ranking[0][0].agent_id == "agent-001"  # 第一名
        assert ranking[2][0].agent_id == "agent-003"  # 最后一名

    def test_get_capability_gap(self):
        """测试获取能力差距"""
        matcher = AgentMatcher()

        agents = [
            AgentProfile(agent_id="agent-001", capabilities={AgentCapability.CODE_GENERATION: 0.8}),
        ]

        task = TaskRequirement(
            task_id="task-001", required_capabilities={AgentCapability.CODE_GENERATION}
        )

        gaps = matcher.get_capability_gap(task, agents)

        assert AgentCapability.CODE_GENERATION in gaps
        assert abs(gaps[AgentCapability.CODE_GENERATION] - 0.2) < 0.001  # 1.0 - 0.8


class TestCreateAgentProfile:
    """create_agent_profile 工具函数测试"""

    def test_create_agent_profile_success(self):
        """测试成功创建 Agent 画像"""
        profile = create_agent_profile(
            agent_id="agent-001",
            capabilities={
                "code_generation": 0.9,
                "code_review": 0.7,
            },
            specialization="backend",
        )

        assert profile.agent_id == "agent-001"
        assert AgentCapability.CODE_GENERATION in profile.capabilities
        assert profile.capabilities[AgentCapability.CODE_GENERATION] == 0.9
        assert profile.specialization == "backend"

    def test_create_agent_profile_invalid_capability(self):
        """测试创建 Agent 画像时忽略无效能力"""
        profile = create_agent_profile(
            agent_id="agent-001",
            capabilities={
                "code_generation": 0.9,
                "invalid_capability": 0.5,  # 无效的能力
            },
        )

        # 只包含有效的能力
        assert len(profile.capabilities) == 1
        assert AgentCapability.CODE_GENERATION in profile.capabilities


class TestCreateTaskRequirement:
    """create_task_requirement 工具函数测试"""

    def test_create_task_requirement_success(self):
        """测试成功创建任务需求"""
        task = create_task_requirement(
            task_id="task-001",
            required_capabilities=["code_generation", "code_review"],
            complexity=8,
            priority=10,
        )

        assert task.task_id == "task-001"
        assert AgentCapability.CODE_GENERATION in task.required_capabilities
        assert AgentCapability.CODE_REVIEW in task.required_capabilities
        assert task.complexity == 8
        assert task.priority == 10

    def test_create_task_requirement_invalid_capability(self):
        """测试创建任务需求时忽略无效能力"""
        task = create_task_requirement(
            task_id="task-001",
            required_capabilities=["code_generation", "invalid_capability"],
        )

        # 只包含有效的能力
        assert len(task.required_capabilities) == 1
        assert AgentCapability.CODE_GENERATION in task.required_capabilities


# ============================================================================
# 集成测试
# ============================================================================


class TestSymphonyProtocolIntegration:
    """Symphony Protocol 集成测试"""

    def test_full_symphony_lifecycle(self):
        """测试完整的 Symphony 生命周期"""
        # 1. 创建 StageManager
        sm = StageManager()

        # 2. 启动任务
        sm.start({"id": "integration-001", "name": "集成测试"})
        assert sm.get_current_stage() == SymphonyStage.ANCHORING

        # 3. Anchoring -> Scaffolding
        sm.update_context({"context_completeness": 0.96, "ambiguities": [], "truth_locked": True})
        result = sm.transition_to(SymphonyStage.SCAFFOLDING)
        assert result.success is True

        # 4. Scaffolding -> Implementation
        sm.update_context(
            {
                "architecture": {"layers": ["presentation", "business", "data"]},
                "contract_signed": True,
                "dependency_graph": {"nodes": ["A", "B"]},
            }
        )
        result = sm.transition_to(SymphonyStage.IMPLEMENTATION)
        assert result.success is True

        # 5. Implementation -> Polishing
        sm.update_context(
            {"code_completion_rate": 0.96, "code_coverage": 0.85, "critical_issues": 0}
        )
        result = sm.transition_to(SymphonyStage.POLISHING)
        assert result.success is True

        # 6. Polishing -> Complete
        sm.update_context(
            {"tests_passed": True, "performance_score": 0.92, "self_review_score": 0.88}
        )
        result = sm.transition_to(SymphonyStage.COMPLETE)
        assert result.success is True
        assert sm.is_complete() is True

        # 7. 验证历史记录
        history = sm.get_transition_history()
        assert len(history) == 5  # ANCHORING + 4 次转换


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
