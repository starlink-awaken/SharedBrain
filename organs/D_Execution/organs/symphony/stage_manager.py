from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Stage Manager ≡ Manager
# 内涵 ≝ {Stage, Manager}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, StageManager)}
# 功能 ⊢ {Stage_Manager, Init_Stage, Validate_Manager}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Kiro'
Authority: organs/D-Execution/AGENTS.md
Layer: L3-Execution
Created: 2026-03-01
Updated: 2026-03-07
Constraint: '[!!] SYMPHONY_PROTOCOL_COMPLIANCE'
Summary: Symphony Protocol 阶段管理器 — 四阶段状态管理、转换逻辑、历史追踪
Tags:
  - symphony
  - stage-manager
  - state-machine
  - orchestration
  - phase-management
---

Symphony Protocol 阶段管理器

实现四阶段状态管理、阶段转换逻辑和状态查询 API。
"""

import logging
from collections.abc import Callable
from datetime import datetime
from typing import TYPE_CHECKING, Any

from .models import (
    StageHistoryEntry,
    StageOutput,
    SymphonyStage,
    TransitionResult,
)
from .state_machine import SymphonyStateMachine

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

USING_BASE_MEMBRANE_FALLBACK = False
FALLBACK_BASE_MEMBRANE_PUBLIC_API = (
    "__init__",
    "initialize",
    "shutdown",
    "call",
    "status",
)


def _load_optional_thinking_bridge() -> type[Any] | None:
    """Resolve the optional thinking bridge without leaking import ownership."""
    try:
        from .thinking_bridge import SymphonyThinkingBridge  # noqa: PLC0415
    except ImportError:
        return None
    return SymphonyThinkingBridge


def _annotate_thinking_note(
    state_machine: SymphonyStateMachine,
    thinking_bridge: type[Any] | None,
    stage: SymphonyStage,
) -> None:
    """Best-effort stage note enrichment; never blocks transitions."""
    if thinking_bridge is None:
        return
    try:
        path = thinking_bridge.get_thinking_path(stage.name)
        if path is None or state_machine._current_stage_entry is None:  # noqa: SLF001
            return
        state_machine._current_stage_entry.notes = (  # noqa: SLF001
            f"thinking:{path.name}|mode:{path.mode.value if path.mode else 'none'}"
        )
    except (AttributeError, TypeError, ValueError):  # noqa: BLE001
        return


if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
else:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except (ModuleNotFoundError, ImportError):
        USING_BASE_MEMBRANE_FALLBACK = True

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


class StageManager(BaseMembrane):
    """
    Symphony Protocol 阶段管理器

    职责:
    1. 管理四阶段状态
    2. 执行阶段转换
    3. 提供状态查询 API
    4. 追踪历史记录
    """

    def __init__(self, initial_context: dict[str, Any] | None = None) -> None:
        """
        初始化阶段管理器

        Args:
            initial_context: 初始上下文
        """
        super().__init__(metadata_path="organs/D-Execution/organs/symphony/stage_manager.py")
        self._state_machine = SymphonyStateMachine(initial_context)
        self._callbacks: dict[str, list[Callable]] = {
            "on_enter": [],
            "on_exit": [],
            "on_transition": [],
            "on_complete": [],
        }
        # Non-invasive ThinkingBridge — lazy import, never raises
        self._thinking_bridge = _load_optional_thinking_bridge()

    def start(self, task: dict[str, Any]) -> TransitionResult:
        """
        启动 Symphony Protocol

        Args:
            task: 任务定义

        Returns:
            转换结果
        """
        # 设置初始上下文
        self._state_machine.update_context({"task": task, "started_at": datetime.now().isoformat()})

        # 转换到 ANCHORING 阶段
        result = self._state_machine.transition(SymphonyStage.ANCHORING)

        if result.success:
            self._notify_callbacks("on_enter", SymphonyStage.ANCHORING)
            logger.info(f"Symphony Protocol 已启动，任务：{task.get('id', 'unknown')}")

        return result

    def transition_to(self, stage: SymphonyStage) -> TransitionResult:
        """
        转换到指定阶段

        Args:
            stage: 目标阶段

        Returns:
            转换结果
        """
        current = self._state_machine.get_current_stage()

        # 检查是否可以转换
        if not self._state_machine.can_transition(stage):
            return TransitionResult(
                success=False,
                from_stage=current,
                to_stage=stage,
                message=f"无法转换到 {stage.name}，条件未满足",
            )

        # 执行转换
        result = self._state_machine.transition(stage)

        if result.success:
            self._notify_callbacks("on_exit", current)
            self._notify_callbacks("on_enter", stage)
            self._notify_callbacks("on_transition", current, stage)

            _annotate_thinking_note(self._state_machine, self._thinking_bridge, stage)

            # 检查是否完成
            if stage == SymphonyStage.COMPLETE:
                self._notify_callbacks("on_complete")

        return result

    def get_current_stage(self) -> SymphonyStage | None:
        """获取当前阶段"""
        return self._state_machine.get_current_stage()

    def get_stage_name(self) -> str:
        """获取当前阶段名称"""
        stage = self._state_machine.get_current_stage()
        if stage is None:
            return "NOT_STARTED"
        return stage.name

    def is_complete(self) -> bool:
        """检查是否已完成"""
        return self._state_machine.is_complete()

    def get_transition_history(self) -> list[TransitionResult]:
        """获取转换历史"""
        return self._state_machine.get_history()

    def get_stage_history(self) -> list[StageHistoryEntry]:
        """获取阶段历史"""
        return self._state_machine.get_stage_history()

    def update_context(self, updates: dict[str, Any]) -> None:
        """
        更新上下文

        Args:
            updates: 上下文更新
        """
        self._state_machine.update_context(updates)

    def get_context(self) -> dict[str, Any]:
        """获取当前上下文"""
        return self._state_machine.get_context()

    def set_stage_output(self, output: StageOutput) -> None:
        """
        设置阶段输出

        Args:
            output: 阶段输出
        """
        self._state_machine.set_stage_output(output)

    def validate_invariants(self) -> list[str]:
        """
        验证当前阶段的不变量

        Returns:
            违反的不变量列表
        """
        return self._state_machine.validate_invariants()

    def get_valid_transitions(self) -> list[SymphonyStage]:
        """获取所有合法的转换目标"""
        return self._state_machine.get_valid_transitions()

    def can_transition_to(self, stage: SymphonyStage) -> bool:
        """检查是否可以转换到指定阶段"""
        return self._state_machine.can_transition(stage)

    def register_callback(self, event: str, callback: Callable) -> None:
        """
        注册回调函数

        Args:
            event: 事件类型 (on_enter, on_exit, on_transition, on_complete)
            callback: 回调函数
        """
        if event in self._callbacks:
            self._callbacks[event].append(callback)
            logger.debug(f"回调已注册：{event}")

    def _notify_callbacks(self, event: str, *args: object) -> None:
        """通知所有注册的回调"""
        for callback in self._callbacks.get(event, []):
            try:
                callback(*args)
            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"回调执行失败 [{event}]: {e}")

    def get_status(self) -> dict[str, Any]:
        """
        获取当前状态摘要

        Returns:
            状态摘要字典
        """
        current_stage = self._state_machine.get_current_stage()
        context = self._state_machine.get_context()

        return {
            "current_stage": current_stage.name if current_stage else "NOT_STARTED",
            "is_complete": self.is_complete(),
            "valid_transitions": [s.name for s in self.get_valid_transitions()],
            "context_keys": list(context.keys()),
            "transition_count": len(self.get_transition_history()),
            "invariant_violations": self.validate_invariants(),
        }

    def reset(self, initial_context: dict[str, Any] | None = None) -> None:
        """重置状态机"""
        self._state_machine.reset(initial_context)
        logger.info("StageManager 已重置")


# 阶段助手类，提供各阶段的具体操作


class AnchoringStageHelper(BaseMembrane):
    """Anchoring 阶段助手"""

    def __init__(self, stage_manager: StageManager) -> None:
        super().__init__()
        self._stage_manager = stage_manager

    def inject_context(self, context_elements: dict[str, Any]) -> float:
        """注入上下文并返回完整度评分"""
        self._stage_manager.update_context(context_elements)
        return self._calculate_completeness()

    def lock_truth_baseline(self, facts: dict, constraints: dict) -> None:
        """锁定基准真理"""
        self._stage_manager.update_context(
            {
                "truth_baseline": {
                    "facts": facts,
                    "constraints": constraints,
                    "locked_at": datetime.now().isoformat(),
                },
                "truth_locked": True,
            }
        )

    def resolve_ambiguities(self, ambiguities: list[dict]) -> dict:
        """解决模糊性"""
        self._stage_manager.update_context(
            {"ambiguities": ambiguities, "ambiguities_resolved": len(ambiguities) == 0}
        )
        return {
            "total": len(ambiguities),
            "resolved": len([a for a in ambiguities if a.get("resolved")]),
        }

    def _calculate_completeness(self) -> float:
        """计算上下文完整度"""
        context = self._stage_manager.get_context()
        required = ["task", "success_criteria", "constraints", "available_resources", "timeline"]
        present = sum(1 for key in required if key in context)
        return present / len(required) if required else 0.0

    def check_exit_conditions(self) -> dict[str, bool]:
        """检查退出条件"""
        context = self._stage_manager.get_context()
        return {
            "context_completeness": context.get("context_completeness", 0) >= 0.95,
            "ambiguities_resolved": len(context.get("ambiguities", [])) == 0,
            "truth_locked": context.get("truth_locked", False),
        }


class ScaffoldingStageHelper(BaseMembrane):
    """Scaffolding 阶段助手"""

    def __init__(self, stage_manager: StageManager) -> None:
        super().__init__()
        self._stage_manager = stage_manager

    def derive_architecture(self, architecture: dict) -> None:
        """推导架构"""
        self._stage_manager.update_context(
            {
                "architecture": architecture,
                "architecture_layers": len(architecture.get("layers", [])),
            }
        )

    def generate_contracts(self, contracts: list[dict]) -> None:
        """生成接口契约"""
        self._stage_manager.update_context(
            {"contracts": contracts, "contract_count": len(contracts)}
        )

    def build_dependency_graph(self, graph: dict) -> None:
        """构建依赖图"""
        self._stage_manager.update_context({"dependency_graph": graph})

    def sign_contract(self) -> None:
        """签署契约"""
        self._stage_manager.update_context({"contract_signed": True})

    def check_exit_conditions(self) -> dict[str, bool]:
        """检查退出条件"""
        context = self._stage_manager.get_context()
        return {
            "architecture_defined": context.get("architecture") is not None,
            "contract_signed": context.get("contract_signed", False),
            "dependency_graph_built": context.get("dependency_graph") is not None,
        }


class ImplementationStageHelper(BaseMembrane):
    """Implementation 阶段助手"""

    def __init__(self, stage_manager: StageManager) -> None:
        super().__init__()
        self._stage_manager = stage_manager

    def update_code_completion(self, rate: float) -> None:
        """更新代码完成率"""
        self._stage_manager.update_context({"code_completion_rate": rate})

    def update_code_coverage(self, coverage: float) -> None:
        """更新代码覆盖率"""
        self._stage_manager.update_context({"code_coverage": coverage})

    def report_issues(self, critical: int, major: int, minor: int) -> None:
        """报告问题"""
        self._stage_manager.update_context(
            {"critical_issues": critical, "major_issues": major, "minor_issues": minor}
        )

    def check_exit_conditions(self) -> dict[str, bool]:
        """检查退出条件"""
        context = self._stage_manager.get_context()
        return {
            "code_complete": context.get("code_completion_rate", 0) >= 0.95,
            "code_coverage": context.get("code_coverage", 0) >= 0.80,
            "no_critical_issues": context.get("critical_issues", 0) == 0,
        }


class PolishingStageHelper(BaseMembrane):
    """Polishing 阶段助手"""

    def __init__(self, stage_manager: StageManager) -> None:
        super().__init__()
        self._stage_manager = stage_manager

    def report_test_results(self, passed: bool, total: int, failed: int) -> None:
        """报告测试结果"""
        self._stage_manager.update_context(
            {"tests_passed": passed, "total_tests": total, "failed_tests": failed}
        )

    def report_performance_score(self, score: float) -> None:
        """报告性能评分"""
        self._stage_manager.update_context({"performance_score": score})

    def report_self_review_score(self, score: float) -> None:
        """报告自审评分"""
        self._stage_manager.update_context({"self_review_score": score})

    def run_arena_self_review(self, scenarios: list[dict] | None = None) -> dict:
        """
        Run Arena benchmark as the Phase 4 self-review mechanism.

        Returns:
            dict with keys: arena_score (float), passed (bool),
            results (list), detail (str)
        """
        try:
            from organs.D_Execution.organs import Arena, Scenario  # noqa: PLC0415
        except ImportError:
            return {
                "arena_score": 0.0,
                "passed": False,
                "results": [],
                "detail": "Arena unavailable",
            }

        arena = Arena()

        if scenarios is None:
            # --- Default scenario 1: smoke_test ---
            arena.register_scenario(
                Scenario(
                    scenario_id="smoke_test",
                    name="Smoke Test",
                    run=lambda: True,
                    eu_budget=10,
                    validator=lambda r: r is True,
                )
            )

            # --- Default scenario 2: context_check ---
            def _context_check() -> dict[str, Any] | None:
                ctx = self._stage_manager.get_context()
                return ctx if (isinstance(ctx, dict) and len(ctx) > 0) else None

            arena.register_scenario(
                Scenario(
                    scenario_id="context_check",
                    name="Context Check",
                    run=_context_check,
                    eu_budget=10,
                    validator=lambda r: isinstance(r, dict) and len(r) > 0,
                )
            )

            # --- Default scenario 3: exit_readiness ---
            def _exit_readiness() -> dict[str, bool]:
                return self.check_exit_conditions()

            arena.register_scenario(
                Scenario(
                    scenario_id="exit_readiness",
                    name="Exit Readiness",
                    run=_exit_readiness,
                    eu_budget=10,
                    validator=lambda r: (
                        isinstance(r, dict) and sum(1 for v in r.values() if v) >= 2
                    ),
                )
            )
        else:
            for s in scenarios:
                arena.register_scenario(
                    Scenario(
                        scenario_id=s["scenario_id"],
                        name=s.get("name", s["scenario_id"]),
                        run=s["run"],
                        eu_budget=s.get("eu_budget", 100),
                        validator=s.get("validator"),
                    )
                )

        benchmark = arena.run_benchmark()
        arena_score = benchmark.overall_score()
        self.report_self_review_score(arena_score)

        sd = benchmark.summary_dict()
        detail = f"Arena: {sd['passed']}/{sd['total_scenarios']} passed, score={arena_score:.4f}"

        return {
            "arena_score": arena_score,
            "passed": arena_score >= 0.70,
            "results": benchmark.summary_dict(),
            "detail": detail,
        }

    def check_exit_conditions(self) -> dict[str, bool]:
        """检查退出条件"""
        context = self._stage_manager.get_context()
        return {
            "all_tests_passed": context.get("tests_passed", False),
            "performance_benchmark": context.get("performance_score", 0) >= 0.90,
            "self_review_passed": context.get("self_review_score", 0) >= 0.85,
            "arena_reviewed": context.get("self_review_score", 0) >= 0.70,
        }
