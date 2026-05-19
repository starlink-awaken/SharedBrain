from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Symphony StateMachine transitions
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test State Machine ≡ Test
# 内涵 ≝ {Test, State, Machine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestStateMachine)}
# 功能 ⊢ {Test_State, State_Machine, Machine_Init}
# =============================================================================
import logging

from organs.D_Execution.organs.symphony.models import (
    SymphonyStage,
)
from organs.D_Execution.organs.symphony.state_machine import SymphonyStateMachine

_log = logging.getLogger(__name__)


class TestSymphonyStateMachineInitialization:
    """测试状态机初始化"""

    def test_initial_state(self) -> None:
        """测试初始状态"""
        machine = SymphonyStateMachine()
        assert machine.get_current_stage() is None

    def test_initial_state_with_context(self) -> None:
        """测试带初始上下文的状态机"""
        initial_context = {"task": "test_task", "value": 42}
        machine = SymphonyStateMachine(initial_context=initial_context)

        assert machine.get_current_stage() is None
        context = machine.get_context()
        assert context["task"] == "test_task"
        assert context["value"] == 42


class TestSymphonyStateMachineTransitions:
    """测试状态机转换"""

    def test_initial_to_anchoring(self) -> None:
        """测试初始状态到 ANCHORING"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        result = machine.transition(SymphonyStage.ANCHORING)

        assert result.success is True
        assert machine.get_current_stage() == SymphonyStage.ANCHORING

    def test_invalid_initial_to_scaffolding(self) -> None:
        """测试初始状态直接到 SCAFFOLDING（非法）"""
        machine = SymphonyStateMachine()

        result = machine.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is False
        assert "非法" in result.message or "invalid" in result.message.lower()

    def test_anchoring_to_scaffolding_success(self) -> None:
        """测试 ANCHORING 到 SCAFFOLDING（成功）"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})
        machine.transition(SymphonyStage.ANCHORING)

        # 满足转换条件
        machine.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )

        result = machine.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is True
        assert machine.get_current_stage() == SymphonyStage.SCAFFOLDING
        assert "context_completeness" in result.conditions_met

    def test_anchoring_to_scaffolding_failure(self) -> None:
        """测试 ANCHORING 到 SCAFFOLDING（失败）"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})
        machine.transition(SymphonyStage.ANCHORING)

        # 不满足转换条件
        machine.update_context(
            {
                "context_completeness": 0.5,
                "ambiguities": [{"desc": "unclear requirement"}],
                "truth_locked": False,
            }
        )

        result = machine.transition(SymphonyStage.SCAFFOLDING)

        assert result.success is False
        assert len(result.conditions_failed) > 0

    def test_full_lifecycle(self) -> None:
        """测试完整生命周期"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        # ANCHORING
        result = machine.transition(SymphonyStage.ANCHORING)
        assert result.success is True

        machine.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )

        # SCAFFOLDING
        result = machine.transition(SymphonyStage.SCAFFOLDING)
        assert result.success is True

        machine.update_context(
            {
                "architecture": {"layers": ["A", "B", "C"]},
                "contract_signed": True,
                "dependency_graph": {"nodes": []},
            }
        )

        # IMPLEMENTATION
        result = machine.transition(SymphonyStage.IMPLEMENTATION)
        assert result.success is True

        machine.update_context(
            {"code_completion_rate": 0.96, "code_coverage": 0.85, "critical_issues": 0}
        )

        # POLISHING
        result = machine.transition(SymphonyStage.POLISHING)
        assert result.success is True

        machine.update_context(
            {"tests_passed": True, "performance_score": 0.92, "self_review_score": 0.88}
        )

        # COMPLETE
        result = machine.transition(SymphonyStage.COMPLETE)
        assert result.success is True
        assert machine.get_current_stage() == SymphonyStage.COMPLETE


class TestSymphonyStateMachineCanTransition:
    """测试 can_transition 方法"""

    def test_can_transition_initial(self) -> None:
        """测试初始状态的合法转换"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        assert machine.can_transition(SymphonyStage.ANCHORING) is True
        assert machine.can_transition(SymphonyStage.SCAFFOLDING) is False

    def test_can_transition_anchoring(self) -> None:
        """测试 ANCHORING 状态的合法转换"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})
        machine.transition(SymphonyStage.ANCHORING)

        # 条件不满足时
        assert machine.can_transition(SymphonyStage.SCAFFOLDING) is False

        # 条件满足时
        machine.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )
        assert machine.can_transition(SymphonyStage.SCAFFOLDING) is True


class TestSymphonyStateMachineInvariants:
    """测试不变量验证"""

    def test_validate_invariants_no_violations(self) -> None:
        """测试不变量验证（无违反）"""
        machine = SymphonyStateMachine()
        machine.update_context(
            {"task": "test_task", "context_frozen": True, "truth_contradiction": False}
        )
        machine.transition(SymphonyStage.ANCHORING)

        violations = machine.validate_invariants()
        assert len(violations) == 0

    def test_validate_invariants_with_violations(self) -> None:
        """测试不变量验证（有违反）"""
        machine = SymphonyStateMachine()
        machine.update_context(
            {
                "task": "test_task",
                "context_frozen": False,  # 违反 context_immutable
                "truth_contradiction": True,  # 违反 truth_consistent
            }
        )
        machine.transition(SymphonyStage.ANCHORING)

        violations = machine.validate_invariants()
        assert len(violations) == 2
        assert "context_immutable" in violations
        assert "truth_consistent" in violations


class TestSymphonyStateMachineHistory:
    """测试历史记录"""

    def test_transition_history(self) -> None:
        """测试转换历史"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        machine.transition(SymphonyStage.ANCHORING)
        machine.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )
        machine.transition(SymphonyStage.SCAFFOLDING)

        history = machine.get_history()

        assert len(history) == 2
        assert history[0].to_stage == SymphonyStage.ANCHORING
        assert history[1].to_stage == SymphonyStage.SCAFFOLDING

    def test_stage_history(self) -> None:
        """测试阶段历史"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        machine.transition(SymphonyStage.ANCHORING)
        machine.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )
        machine.transition(SymphonyStage.SCAFFOLDING)

        stage_history = machine.get_stage_history()

        assert len(stage_history) == 1
        assert stage_history[0].stage == SymphonyStage.ANCHORING
        assert stage_history[0].exited_at is not None


class TestSymphonyStateMachineValidTransitions:
    """测试合法转换查询"""

    def test_get_valid_transitions_initial(self) -> None:
        """测试初始状态的合法转换"""
        machine = SymphonyStateMachine()

        valid = machine.get_valid_transitions()

        assert len(valid) == 1
        assert SymphonyStage.ANCHORING in valid

    def test_get_valid_transitions_anchoring(self) -> None:
        """测试 ANCHORING 状态的合法转换"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})
        machine.transition(SymphonyStage.ANCHORING)

        valid = machine.get_valid_transitions()

        assert len(valid) == 1
        assert SymphonyStage.SCAFFOLDING in valid


class TestSymphonyStateMachineReset:
    """测试重置功能"""

    def test_reset(self) -> None:
        """测试重置"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})
        machine.transition(SymphonyStage.ANCHORING)

        machine.reset()

        assert machine.get_current_stage() is None
        assert len(machine.get_history()) == 0
        assert len(machine.get_context()) == 0

    def test_reset_with_new_context(self) -> None:
        """测试带新上下文的重置"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "old_task"})
        machine.transition(SymphonyStage.ANCHORING)

        machine.reset({"task": "new_task", "value": 100})

        assert machine.get_current_stage() is None
        context = machine.get_context()
        assert context["task"] == "new_task"
        assert context["value"] == 100


class TestSymphonyStateMachineContext:
    """测试上下文操作"""

    def test_update_context(self) -> None:
        """测试上下文更新"""
        machine = SymphonyStateMachine()

        machine.update_context({"key1": "value1"})
        machine.update_context({"key2": "value2"})

        context = machine.get_context()
        assert context["key1"] == "value1"
        assert context["key2"] == "value2"

    def test_update_context_overwrite(self) -> None:
        """测试上下文覆盖"""
        machine = SymphonyStateMachine()

        machine.update_context({"key": "old_value"})
        machine.update_context({"key": "new_value"})

        context = machine.get_context()
        assert context["key"] == "new_value"


class TestSymphonyStateMachineComplete:
    """测试完成状态"""

    def test_is_complete_false(self) -> None:
        """测试未完成状态"""
        machine = SymphonyStateMachine()
        assert machine.is_complete() is False

    def test_is_complete_true(self) -> None:
        """测试完成状态"""
        machine = SymphonyStateMachine()
        machine.update_context({"task": "test_task"})

        # 快速推进到 COMPLETE
        machine.transition(SymphonyStage.ANCHORING)
        machine.update_context(
            {
                "context_completeness": 0.96,
                "ambiguities": [],
                "truth_locked": True,
                "architecture": {},
                "contract_signed": True,
                "dependency_graph": {},
                "code_completion_rate": 0.96,
                "code_coverage": 0.85,
                "critical_issues": 0,
                "tests_passed": True,
                "performance_score": 0.92,
                "self_review_score": 0.88,
            }
        )
        machine.transition(SymphonyStage.SCAFFOLDING)
        machine.transition(SymphonyStage.IMPLEMENTATION)
        machine.transition(SymphonyStage.POLISHING)
        machine.transition(SymphonyStage.COMPLETE)

        assert machine.is_complete() is True
        assert machine.get_current_stage() == SymphonyStage.COMPLETE
