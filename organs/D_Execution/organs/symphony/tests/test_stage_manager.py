from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for Symphony StageManager helpers
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Stage Manager ≡ Test
# 内涵 ≝ {Test, Stage, Manager}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestStageManager)}
# 功能 ⊢ {Test_Stage, Stage_Manager, Manager_Init}
# =============================================================================
import logging

from organs.D_Execution.organs.symphony.models import (
    StageOutput,
    SymphonyStage,
)
from organs.D_Execution.organs.symphony.stage_manager import (
    AnchoringStageHelper,
    ImplementationStageHelper,
    PolishingStageHelper,
    ScaffoldingStageHelper,
    StageManager,
)

_log = logging.getLogger(__name__)


class TestStageManagerInitialization:
    """测试 StageManager 初始化"""

    def test_initial_state(self) -> None:
        """测试初始状态"""
        manager = StageManager()
        assert manager.get_current_stage() is None
        assert manager.get_stage_name() == "NOT_STARTED"
        assert manager.is_complete() is False

    def test_initial_with_context(self) -> None:
        """测试带初始上下文"""
        manager = StageManager(initial_context={"key": "value"})
        assert manager.get_context()["key"] == "value"


class TestStageManagerStart:
    """测试启动功能"""

    def test_start_success(self) -> None:
        """测试成功启动"""
        manager = StageManager()
        task = {"id": "task_001", "name": "Test Task"}

        result = manager.start(task=task)

        assert result.success is True
        assert manager.get_current_stage() == SymphonyStage.ANCHORING
        assert manager.get_context()["task"]["id"] == "task_001"

    def test_start_callback_invoked(self) -> None:
        """测试启动回调"""
        manager = StageManager()
        callback_called = []

        def on_enter_callback(stage: SymphonyStage) -> None:
            callback_called.append(stage)

        manager.register_callback("on_enter", on_enter_callback)
        manager.start(task={"id": "task_001"})

        assert SymphonyStage.ANCHORING in callback_called


class TestStageManagerTransitions:
    """测试阶段转换"""

    def test_transition_to_scaffolding(self) -> None:
        """测试转换到 SCAFFOLDING"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        # 满足条件
        manager.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )

        result = manager.transition_to(SymphonyStage.SCAFFOLDING)

        assert result.success is True
        assert manager.get_current_stage() == SymphonyStage.SCAFFOLDING

    def test_transition_to_scaffolding_failure(self) -> None:
        """测试转换到 SCAFFOLDING（失败）"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        # 条件不满足
        result = manager.transition_to(SymphonyStage.SCAFFOLDING)

        assert result.success is False
        assert manager.get_current_stage() == SymphonyStage.ANCHORING

    def test_transition_callbacks(self) -> None:
        """测试转换回调"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        events = []

        def on_exit(stage: SymphonyStage) -> None:
            events.append(("exit", stage))

        def on_enter(stage: SymphonyStage) -> None:
            events.append(("enter", stage))

        def on_transition(from_stage: SymphonyStage, to_stage: SymphonyStage) -> None:
            events.append(("transition", from_stage, to_stage))

        manager.register_callback("on_exit", on_exit)
        manager.register_callback("on_enter", on_enter)
        manager.register_callback("on_transition", on_transition)

        manager.update_context(
            {"context_completeness": 0.96, "ambiguities": [], "truth_locked": True}
        )
        manager.transition_to(SymphonyStage.SCAFFOLDING)

        assert len(events) == 3
        assert ("exit", SymphonyStage.ANCHORING) in events
        assert ("enter", SymphonyStage.SCAFFOLDING) in events

    def test_complete_callback(self) -> None:
        """测试完成回调"""
        manager = StageManager()
        complete_called = []

        def on_complete() -> None:
            complete_called.append(True)

        manager.register_callback("on_complete", on_complete)

        # 推进到 COMPLETE
        manager.start(task={"id": "task_001"})
        manager.update_context(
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
        manager.transition_to(SymphonyStage.SCAFFOLDING)
        manager.transition_to(SymphonyStage.IMPLEMENTATION)
        manager.transition_to(SymphonyStage.POLISHING)
        manager.transition_to(SymphonyStage.COMPLETE)

        assert len(complete_called) == 1
        assert manager.is_complete() is True


class TestStageManagerStatus:
    """测试状态查询"""

    def test_get_status(self) -> None:
        """测试获取状态"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        status = manager.get_status()

        assert status["current_stage"] == "ANCHORING"
        assert status["is_complete"] is False
        assert "transition_count" in status
        assert "context_keys" in status

    def test_get_valid_transitions(self) -> None:
        """测试获取合法转换"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        valid = manager.get_valid_transitions()

        assert len(valid) == 1
        assert SymphonyStage.SCAFFOLDING in valid


class TestStageManagerContext:
    """测试上下文管理"""

    def test_update_context(self) -> None:
        """测试上下文更新"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        manager.update_context({"key": "value"})
        context = manager.get_context()

        assert context["key"] == "value"
        assert context["task"]["id"] == "task_001"

    def test_set_stage_output(self) -> None:
        """测试设置阶段输出"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        output = StageOutput(
            stage=SymphonyStage.ANCHORING,
            artifacts=[{"type": "doc"}],
            quality_metrics={"score": 0.9},
        )
        manager.set_stage_output(output)

        # 验证没有报错即可


class TestStageManagerInvariants:
    """测试不变量验证"""

    def test_validate_invariants(self) -> None:
        """测试不变量验证"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        # 无违反
        violations = manager.validate_invariants()
        assert isinstance(violations, list)

    def test_validate_invariants_with_violations(self) -> None:
        """测试不变量验证（有违反）"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        # 设置违反条件
        manager.update_context({"context_frozen": False, "truth_contradiction": True})

        violations = manager.validate_invariants()
        assert len(violations) > 0


class TestStageManagerReset:
    """测试重置功能"""

    def test_reset(self) -> None:
        """测试重置"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        manager.reset()

        assert manager.get_current_stage() is None
        assert manager.get_stage_name() == "NOT_STARTED"

    def test_reset_with_context(self) -> None:
        """测试带新上下文的重置"""
        manager = StageManager()
        manager.start(task={"id": "task_001"})

        manager.reset(initial_context={"new_task": "task_002"})

        context = manager.get_context()
        assert context["new_task"] == "task_002"


class TestAnchoringStageHelper:
    """测试 AnchoringStageHelper"""

    def test_inject_context(self) -> None:
        """测试注入上下文"""
        manager = StageManager()
        helper = AnchoringStageHelper(manager)

        manager.start(task={"id": "task_001"})
        completeness = helper.inject_context(
            {
                "success_criteria": ["criteria1"],
                "constraints": ["constraint1"],
                "available_resources": ["resource1"],
                "timeline": "1 week",
            }
        )

        assert isinstance(completeness, float)
        assert 0 <= completeness <= 1

    def test_lock_truth_baseline(self) -> None:
        """测试锁定基准真理"""
        manager = StageManager()
        helper = AnchoringStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.lock_truth_baseline(facts={"fact1": "value1"}, constraints={"constraint1": "value1"})

        context = manager.get_context()
        assert context["truth_locked"] is True
        assert "truth_baseline" in context

    def test_check_exit_conditions(self) -> None:
        """测试退出条件检查"""
        manager = StageManager()
        helper = AnchoringStageHelper(manager)
        manager.start(task={"id": "task_001"})

        conditions = helper.check_exit_conditions()

        assert isinstance(conditions, dict)
        assert "context_completeness" in conditions
        assert "ambiguities_resolved" in conditions
        assert "truth_locked" in conditions


class TestScaffoldingStageHelper:
    """测试 ScaffoldingStageHelper"""

    def test_derive_architecture(self) -> None:
        """测试推导架构"""
        manager = StageManager()
        helper = ScaffoldingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        architecture = {"layers": ["layer1", "layer2", "layer3"]}
        helper.derive_architecture(architecture)

        context = manager.get_context()
        assert context["architecture"] == architecture
        assert context["architecture_layers"] == 3

    def test_sign_contract(self) -> None:
        """测试签署契约"""
        manager = StageManager()
        helper = ScaffoldingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.sign_contract()

        context = manager.get_context()
        assert context["contract_signed"] is True

    def test_check_exit_conditions(self) -> None:
        """测试退出条件检查"""
        manager = StageManager()
        helper = ScaffoldingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        conditions = helper.check_exit_conditions()

        assert isinstance(conditions, dict)
        assert "architecture_defined" in conditions
        assert "contract_signed" in conditions
        assert "dependency_graph_built" in conditions


class TestImplementationStageHelper:
    """测试 ImplementationStageHelper"""

    def test_update_code_completion(self) -> None:
        """测试更新代码完成率"""
        manager = StageManager()
        helper = ImplementationStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.update_code_completion(0.95)

        context = manager.get_context()
        assert context["code_completion_rate"] == 0.95

    def test_update_code_coverage(self) -> None:
        """测试更新代码覆盖率"""
        manager = StageManager()
        helper = ImplementationStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.update_code_coverage(0.85)

        context = manager.get_context()
        assert context["code_coverage"] == 0.85

    def test_check_exit_conditions(self) -> None:
        """测试退出条件检查"""
        manager = StageManager()
        helper = ImplementationStageHelper(manager)
        manager.start(task={"id": "task_001"})

        conditions = helper.check_exit_conditions()

        assert isinstance(conditions, dict)
        assert "code_complete" in conditions
        assert "code_coverage" in conditions
        assert "no_critical_issues" in conditions


class TestPolishingStageHelper:
    """测试 PolishingStageHelper"""

    def test_report_test_results(self) -> None:
        """测试报告测试结果"""
        manager = StageManager()
        helper = PolishingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.report_test_results(passed=True, total=100, failed=0)

        context = manager.get_context()
        assert context["tests_passed"] is True
        assert context["total_tests"] == 100
        assert context["failed_tests"] == 0

    def test_report_performance_score(self) -> None:
        """测试报告性能评分"""
        manager = StageManager()
        helper = PolishingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        helper.report_performance_score(0.92)

        context = manager.get_context()
        assert context["performance_score"] == 0.92

    def test_check_exit_conditions(self) -> None:
        """测试退出条件检查"""
        manager = StageManager()
        helper = PolishingStageHelper(manager)
        manager.start(task={"id": "task_001"})

        conditions = helper.check_exit_conditions()

        assert isinstance(conditions, dict)
        assert "all_tests_passed" in conditions
        assert "performance_benchmark" in conditions
        assert "self_review_passed" in conditions
