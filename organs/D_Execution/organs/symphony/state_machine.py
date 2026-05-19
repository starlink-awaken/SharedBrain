from __future__ import annotations

import logging
from datetime import datetime
from typing import Any

from .models import (
    StageHistoryEntry,
    StageInvariant,
    StageOutput,
    SymphonyStage,
    TransitionCondition,
    TransitionResult,
)

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for state_machine.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Machine ≡ Module
# 内涵 ≝ {State, Machine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, StateMachine)}
# 功能 ⊢ {State_Machine, Init_State, Validate_Machine}
# =============================================================================


"""
Symphony Protocol 形式化状态机

实现状态转换矩阵、不变量验证和形式化验证。
"""

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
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

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


class SymphonyStateMachine(BaseMembrane):
    """
    Symphony Protocol 形式化状态机

    使用状态转换矩阵定义合法的状态转换
    使用形式化验证确保状态转换正确性
    """

    # 状态转换矩阵
    # key: (from_stage, to_stage)
    # value: 转换条件列表
    TRANSITION_MATRIX: dict[tuple, list[TransitionCondition]] = {
        (None, SymphonyStage.ANCHORING): [
            TransitionCondition(
                name="task_defined",
                predicate=lambda ctx: ctx.get("task") is not None,
                threshold=1.0,
                description="任务已定义",
            )
        ],
        (SymphonyStage.ANCHORING, SymphonyStage.SCAFFOLDING): [
            TransitionCondition(
                name="context_completeness",
                predicate=lambda ctx: ctx.get("context_completeness", 0) >= 0.95,
                threshold=0.95,
                description="上下文完整度 >= 95%",
            ),
            TransitionCondition(
                name="ambiguity_resolved",
                predicate=lambda ctx: len(ctx.get("ambiguities", [])) == 0,
                threshold=1.0,
                description="所有模糊性已消除",
            ),
            TransitionCondition(
                name="truth_locked",
                predicate=lambda ctx: ctx.get("truth_locked", False) is True,
                threshold=1.0,
                description="基准真理已锁定",
            ),
        ],
        (SymphonyStage.SCAFFOLDING, SymphonyStage.IMPLEMENTATION): [
            TransitionCondition(
                name="architecture_defined",
                predicate=lambda ctx: ctx.get("architecture") is not None,
                threshold=1.0,
                description="架构已定义",
            ),
            TransitionCondition(
                name="contract_signed",
                predicate=lambda ctx: ctx.get("contract_signed", False) is True,
                threshold=1.0,
                description="接口契约已签署",
            ),
            TransitionCondition(
                name="dependency_graph_built",
                predicate=lambda ctx: ctx.get("dependency_graph") is not None,
                threshold=1.0,
                description="依赖图已构建",
            ),
        ],
        (SymphonyStage.IMPLEMENTATION, SymphonyStage.POLISHING): [
            TransitionCondition(
                name="code_complete",
                predicate=lambda ctx: ctx.get("code_completion_rate", 0) >= 0.95,
                threshold=0.95,
                description="代码完成率 >= 95%",
            ),
            TransitionCondition(
                name="code_coverage",
                predicate=lambda ctx: ctx.get("code_coverage", 0) >= 0.80,
                threshold=0.80,
                description="测试覆盖率 >= 80%",
            ),
            TransitionCondition(
                name="no_critical_issues",
                predicate=lambda ctx: ctx.get("critical_issues", 0) == 0,
                threshold=1.0,
                description="无严重问题",
            ),
        ],
        (SymphonyStage.POLISHING, SymphonyStage.COMPLETE): [
            TransitionCondition(
                name="all_tests_passed",
                predicate=lambda ctx: ctx.get("tests_passed", False) is True,
                threshold=1.0,
                description="所有测试通过",
            ),
            TransitionCondition(
                name="performance_benchmark",
                predicate=lambda ctx: ctx.get("performance_score", 0) >= 0.90,
                threshold=0.90,
                description="性能基准达标",
            ),
            TransitionCondition(
                name="self_review_passed",
                predicate=lambda ctx: ctx.get("self_review_score", 0) >= 0.85,
                threshold=0.85,
                description="自审通过",
            ),
        ],
    }

    # 阶段不变量
    # 在阶段执行期间必须始终保持的条件
    STAGE_INVARIANTS: dict[SymphonyStage, list[StageInvariant]] = {
        SymphonyStage.ANCHORING: [
            StageInvariant(
                name="context_immutable",
                predicate=lambda ctx: ctx.get("context_frozen", False) is True,
                violation_action="ABORT",
            ),
            StageInvariant(
                name="truth_consistent",
                predicate=lambda ctx: not ctx.get("truth_contradiction", False),
                violation_action="ABORT",
            ),
        ],
        SymphonyStage.SCAFFOLDING: [
            StageInvariant(
                name="architecture_layered",
                predicate=lambda ctx: ctx.get("architecture_layers", 0) >= 3,
                violation_action="WARN",
            )
        ],
        SymphonyStage.IMPLEMENTATION: [
            StageInvariant(
                name="agent_isolation",
                predicate=lambda ctx: not ctx.get("agent_conflict", False),
                violation_action="ABORT",
            )
        ],
        SymphonyStage.POLISHING: [
            StageInvariant(
                name="test_coverage_maintained",
                predicate=lambda ctx: ctx.get("code_coverage", 0) >= 0.75,
                violation_action="WARN",
            )
        ],
    }

    def __init__(self, initial_context: dict[str, Any] | None = None) -> None:
        """
        初始化状态机

        Args:
            initial_context: 初始上下文
        """
        super().__init__(metadata_path="organs/D-Execution/organs/symphony/state_machine.py")
        self._current_stage: SymphonyStage | None = None
        self._history: list[TransitionResult] = []
        self._stage_history: list[StageHistoryEntry] = []
        self._context: dict[str, Any] = initial_context or {}
        self._current_stage_entry: StageHistoryEntry | None = None

    def can_transition(self, to_stage: SymphonyStage) -> bool:
        """
        检查是否可以转换到目标阶段

        Args:
            to_stage: 目标阶段

        Returns:
            是否可以转换
        """
        transition_key = (self._current_stage, to_stage)

        if transition_key not in self.TRANSITION_MATRIX:
            return False

        conditions = self.TRANSITION_MATRIX[transition_key]
        return all(condition.predicate(self._context) for condition in conditions)

    def transition(self, to_stage: SymphonyStage) -> TransitionResult:
        """
        执行阶段转换

        Args:
            to_stage: 目标阶段

        Returns:
            转换结果
        """
        transition_key = (self._current_stage, to_stage)

        if transition_key not in self.TRANSITION_MATRIX:
            return TransitionResult(
                success=False,
                from_stage=self._current_stage,
                to_stage=to_stage,
                message=f"非法的状态转换：{self._current_stage} -> {to_stage}",
            )

        conditions = self.TRANSITION_MATRIX[transition_key]
        conditions_met = []
        conditions_failed = []

        for condition in conditions:
            if condition.predicate(self._context):
                conditions_met.append(condition.name)
            else:
                conditions_failed.append(condition.name)

        if conditions_failed:
            return TransitionResult(
                success=False,
                from_stage=self._current_stage,
                to_stage=to_stage,
                conditions_met=conditions_met,
                conditions_failed=conditions_failed,
                message=f"转换条件未满足：{conditions_failed}",
            )

        # 执行转换
        from_stage = self._current_stage

        # 结束当前阶段记录
        if self._current_stage_entry:
            self._current_stage_entry.exited_at = datetime.now()
            self._stage_history.append(self._current_stage_entry)

        self._current_stage = to_stage

        # 创建新阶段记录
        self._current_stage_entry = StageHistoryEntry(stage=to_stage, entered_at=datetime.now())

        result = TransitionResult(
            success=True,
            from_stage=from_stage,
            to_stage=to_stage,
            conditions_met=conditions_met,
            message=f"成功转换到 {to_stage.name}",
        )

        self._history.append(result)
        logger.info(f"Symphony 状态转换：{from_stage} -> {to_stage}")

        return result

    def get_current_stage(self) -> SymphonyStage | None:
        """获取当前阶段"""
        return self._current_stage

    def get_history(self) -> list[TransitionResult]:
        """获取转换历史"""
        return self._history.copy()

    def get_stage_history(self) -> list[StageHistoryEntry]:
        """获取阶段历史"""
        return self._stage_history.copy()

    def validate_invariants(self) -> list[str]:
        """
        验证当前阶段的不变量

        Returns:
            违反的不变量列表
        """
        if self._current_stage is None:
            return []

        invariants = self.STAGE_INVARIANTS.get(self._current_stage, [])
        violated = []

        for invariant in invariants:
            if not invariant.predicate(self._context):
                violated.append(invariant.name)
                logger.warning(f"不变量违反：{invariant.name}")

        return violated

    def update_context(self, updates: dict[str, Any]) -> None:
        """
        更新上下文

        Args:
            updates: 上下文更新
        """
        self._context.update(updates)
        logger.debug(f"上下文已更新：{list(updates.keys())}")

    def get_context(self) -> dict[str, Any]:
        """获取当前上下文"""
        return self._context.copy()

    def set_stage_output(self, output: StageOutput) -> None:
        """
        设置阶段输出

        Args:
            output: 阶段输出
        """
        if self._current_stage_entry:
            self._current_stage_entry.output = output

    def get_valid_transitions(self) -> list[SymphonyStage]:
        """
        获取当前阶段的所有合法转换目标

        Returns:
            合法的目标阶段列表
        """
        if self._current_stage is None:
            # 初始状态只能转换到 ANCHORING
            return [SymphonyStage.ANCHORING]

        valid_targets = []
        for from_stage, to_stage in self.TRANSITION_MATRIX.keys():
            if from_stage == self._current_stage:
                valid_targets.append(to_stage)

        return valid_targets

    def is_complete(self) -> bool:
        """检查是否已完成"""
        return self._current_stage == SymphonyStage.COMPLETE

    def reset(self, initial_context: dict[str, Any] | None = None) -> None:
        """
        重置状态机

        Args:
            initial_context: 新的初始上下文
        """
        self._current_stage = None
        self._history = []
        self._stage_history = []
        self._context = initial_context or {}
        self._current_stage_entry = None
        logger.info("状态机已重置")
