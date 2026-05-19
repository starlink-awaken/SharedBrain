from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution Strategy ≡ Module
# 内涵 ≝ {Execution, Strategy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ExecutionStrategy)}
# 功能 ⊢ {Execution_Strategy, Init_Execution, Validate_Strategy}
# =============================================================================


"""Execution strategy library for B-OS workflows (canonical — nucleus/governance).

This is the Single Source of Truth (SSOT) for all execution strategy concepts.
conductor/execution_strategy.py is a thin re-export facade.

Two complementary strategy models are unified here:
  - ExecutionPlan / ExecutionStrategyLibrary: high-level named-strategy descriptions
    (ParallelWorkstream, Agile, Kanban, Waterfall, Swarm, Adaptive)
  - ExecutionStrategy (ABC) / StrategySelector: scoring-based concrete strategies
    (ParallelWorkstreamStrategy, WaterfallStrategy, …, HarnessEvaluationStrategy)
"""

import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any, TypeAlias

# ─────────────────────────────────────────────────────────────────
# Enums
# ─────────────────────────────────────────────────────────────────


class StrategyMode(StrEnum):
    """Concrete execution modes (conductor-style, 6 values)."""

    PARALLEL_WORKSTREAM = "parallel_workstream"  # N agents, each gets a WS spec
    WATERFALL = "waterfall"  # sequential phases with gates
    AGILE_SPRINT = "agile_sprint"  # 2-week sprint backlog+velocity
    SWARM = "swarm"  # unbounded parallel + synthesis
    DEBATE_COUNCIL = "debate_council"  # multi-perspective deliberation
    HARNESS_EVAL = "harness_eval"  # arena-based scoring


class StrategyType(StrEnum):
    """Named strategy types (nucleus-style, 6 values)."""

    PARALLEL_WORKSTREAM = "parallel_workstream"  # Default B-OS strategy
    AGILE_SPRINT = "agile_sprint"
    KANBAN = "kanban"
    WATERFALL = "waterfall"
    SWARM = "swarm"
    ADAPTIVE = "adaptive"


class OrgForm(StrEnum):
    """Organizational forms for team structure."""

    FLAT = "flat"  # All peers, no hierarchy (our default)
    HIERARCHICAL = "hierarchical"  # Clear chain of command
    MATRIX = "matrix"  # Dual reporting (feature + function)
    POD = "pod"  # Small cross-functional pods
    GUILD = "guild"  # Community of practice (shared expertise)
    TIGER_TEAM = "tiger_team"  # Temporary focused strike team


_STRATEGY_TYPE_TO_MODE: dict[StrategyType, StrategyMode] = {
    StrategyType.PARALLEL_WORKSTREAM: StrategyMode.PARALLEL_WORKSTREAM,
    StrategyType.AGILE_SPRINT: StrategyMode.AGILE_SPRINT,
    StrategyType.WATERFALL: StrategyMode.WATERFALL,
    StrategyType.SWARM: StrategyMode.SWARM,
}
STRATEGY_TYPE_TO_MODE = MappingProxyType(_STRATEGY_TYPE_TO_MODE)


def _resolve_selector_mode(candidate: object) -> StrategyMode | None:
    """Resolve the concrete selector mode from either a type or a plan-like object."""
    if isinstance(candidate, StrategyType):
        return STRATEGY_TYPE_TO_MODE.get(candidate)

    selector_mode = getattr(candidate, "selector_mode", None)
    if callable(selector_mode):
        resolved = selector_mode()
        if resolved is not None:
            return resolved

    strategy_type = getattr(candidate, "strategy_type", None)
    if isinstance(strategy_type, StrategyType):
        return STRATEGY_TYPE_TO_MODE.get(strategy_type)
    return None


# ─────────────────────────────────────────────────────────────────
# Conductor-style dataclasses
# ─────────────────────────────────────────────────────────────────


WorkstreamSpec: TypeAlias = dict[str, Any]
ConstraintMap: TypeAlias = dict[str, Any]


@dataclass
class StrategyContext:
    """Shared context passed into every concrete strategy execution."""

    phase_number: int
    title: str
    workstreams: list[WorkstreamSpec]
    committee_roles: list[str]
    baseline_tests: int = 0
    constraints: ConstraintMap = field(default_factory=dict)
    metadata: dict[str, object] = field(default_factory=dict)

    def __post_init__(self) -> None:
        # Auto-coerce list[str] → list[dict[str, str]]
        coerced = []
        for ws in self.workstreams:
            if isinstance(ws, str):
                coerced.append({"name": ws})
            elif isinstance(ws, dict):
                coerced.append(ws)
            else:
                coerced.append({"name": str(ws)})
        self.workstreams = coerced


@dataclass
class StrategyResult:
    mode: StrategyMode
    phase_number: int
    workstreams_dispatched: int
    workstreams_completed: int
    elapsed_s: float
    notes: list[str] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)


# ─────────────────────────────────────────────────────────────────
# Nucleus-style config / plan dataclasses
# ─────────────────────────────────────────────────────────────────


@dataclass
class ExecutionConfig:
    """Configuration for a named execution strategy."""

    strategy_type: StrategyType
    org_form: OrgForm = OrgForm.FLAT
    max_parallel: int = 4
    sprint_duration_days: int = 14
    wip_limit: int = 3
    gate_review_required: bool = True
    retrospective_required: bool = True
    min_tests_delta: int = 10
    max_ruff_errors: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionPlan:
    """Encodes a named execution strategy with its phases, rules, and org form.

    (Previously called ``ExecutionStrategy`` in nucleus — renamed to avoid
    collision with the ABC of the same name imported from conductor.)
    """

    strategy_type: StrategyType
    name: str
    description: str
    config: ExecutionConfig
    phases: list[str] = field(default_factory=list)
    decision_rules: list[str] = field(default_factory=list)
    best_for: list[str] = field(default_factory=list)
    avoid_when: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def is_parallel(self) -> bool:
        return self.config.max_parallel > 1

    def summary(self) -> str:
        return (
            f"{self.name} ({self.strategy_type.value})\n"
            f"  Org: {self.config.org_form.value}, "
            f"Max parallel: {self.config.max_parallel}\n"
            f"  Best for: {', '.join(self.best_for[:3])}"
        )

    def selector_mode(self) -> StrategyMode | None:
        """Return the concrete selector mode when this plan has a direct mapping."""
        return _resolve_selector_mode(self.strategy_type)


# ─────────────────────────────────────────────────────────────────
# Conductor-style ABC + concrete strategy classes
# ─────────────────────────────────────────────────────────────────


class ExecutionStrategy(ABC):
    """Abstract base for all scoring-based execution strategies."""

    mode: StrategyMode

    @abstractmethod
    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        """Return ordered list of execution units."""

    @abstractmethod
    def describe(self) -> str:
        """Human-readable description of this strategy."""

    def recommend_for(self, ctx: StrategyContext) -> float:
        """Return 0–1 confidence this strategy fits the context."""
        return 0.5

    def execute_dry_run(self, ctx: StrategyContext) -> StrategyResult:
        t0 = time.monotonic()
        units = self.plan(ctx)
        return StrategyResult(
            mode=self.mode,
            phase_number=ctx.phase_number,
            workstreams_dispatched=len(units),
            workstreams_completed=0,
            elapsed_s=time.monotonic() - t0,
            notes=[f"Dry-run: {len(units)} units planned"],
        )


class ParallelWorkstreamStrategy(ExecutionStrategy):
    """Dispatch all workstreams simultaneously — max parallelism."""

    mode = StrategyMode.PARALLEL_WORKSTREAM

    def __init__(self, max_parallel: int = 8) -> None:
        self.max_parallel = max_parallel

    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        return [{"batch": i // self.max_parallel, **ws} for i, ws in enumerate(ctx.workstreams)]

    def recommend_for(self, ctx: StrategyContext) -> float:
        ws = ctx.workstreams
        deps = sum(len(w.get("depends_on", [])) for w in ws)
        return 0.9 if deps == 0 else max(0.3, 0.9 - deps * 0.1)

    def describe(self) -> str:
        return (
            "Parallel Workstream: all workstreams dispatched simultaneously. "
            f"Max {self.max_parallel} agents at once. "
            "Best for independent work with no sequential dependencies."
        )


class WaterfallStrategy(ExecutionStrategy):
    """Sequential phases with hard gate between each stage."""

    mode = StrategyMode.WATERFALL

    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        stages: list[list[WorkstreamSpec]] = []
        remaining = list(ctx.workstreams)
        done_ids: set[str] = set()
        while remaining:
            batch = [ws for ws in remaining if all(d in done_ids for d in ws.get("depends_on", []))]
            if not batch:
                batch = remaining[:1]
            stages.append(batch)
            done_ids.update(ws.get("id", "") for ws in batch)
            remaining = [ws for ws in remaining if ws not in batch]
        result = []
        for i, stage in enumerate(stages):
            for ws in stage:
                result.append({"stage": i, "gate_before_next": True, **ws})
        return result

    def recommend_for(self, ctx: StrategyContext) -> float:
        deps = sum(len(w.get("depends_on", [])) for w in ctx.workstreams)
        return min(0.9, 0.3 + deps * 0.15)

    def describe(self) -> str:
        return (
            "Waterfall: sequential stages with hard gate review between each. "
            "Stage N+1 only starts after Stage N passes gate. "
            "Best for work with strict ordering or compliance requirements."
        )


class AgileSprintStrategy(ExecutionStrategy):
    """Time-boxed sprint with backlog prioritization and velocity tracking."""

    mode = StrategyMode.AGILE_SPRINT

    def __init__(self, sprint_capacity: int = 3) -> None:
        self.sprint_capacity = sprint_capacity

    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]:
        backlog = sorted(ctx.workstreams, key=lambda w: w.get("priority", 5))
        sprints: list[dict[str, Any]] = []
        for i in range(0, len(backlog), self.sprint_capacity):
            sprint_items = backlog[i : i + self.sprint_capacity]
            sprints.extend({"sprint": i // self.sprint_capacity + 1, **ws} for ws in sprint_items)
        return sprints

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.7 if len(ctx.workstreams) > 6 else 0.4

    def describe(self) -> str:
        return (
            f"Agile Sprint: {self.sprint_capacity} workstreams per sprint. "
            "Backlog prioritized by priority field. "
            "Sprint retrospective between each. Best for large backlogs."
        )


class SwarmStrategy(ExecutionStrategy):
    """Unbounded parallel exploration — all agents fire, coordinator synthesizes."""

    mode = StrategyMode.SWARM

    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        return [
            {"swarm_index": i, "coordinator": i == 0, **ws} for i, ws in enumerate(ctx.workstreams)
        ]

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.8 if ctx.constraints.get("exploratory", False) else 0.2

    def describe(self) -> str:
        return (
            "Swarm: all agents dispatched simultaneously with no capacity limit. "
            "First agent becomes coordinator and synthesizes results. "
            "Best for exploration, research, open-ended design phases."
        )


class DebateCouncilStrategy(ExecutionStrategy):
    """Multi-perspective deliberation round before any implementation."""

    mode = StrategyMode.DEBATE_COUNCIL

    def __init__(self, rounds: int = 3) -> None:
        self.rounds = rounds

    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        result = []
        for round_n in range(1, self.rounds + 1):
            for i, role in enumerate(ctx.committee_roles):
                result.append({"type": "debate", "round": round_n, "role": role, "ws_index": i})
        return result

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.85 if ctx.constraints.get("high_stakes", False) else 0.15

    def describe(self) -> str:
        return (
            f"Debate Council: {self.rounds} rounds of multi-perspective deliberation. "
            "Each role advocates, challenges, then synthesizes. "
            "Best for high-stakes architecture decisions."
        )


class HarnessEvaluationStrategy(ExecutionStrategy):
    """Arena-based strategy — evaluate multiple candidate implementations."""

    mode = StrategyMode.HARNESS_EVAL

    def plan(self, ctx: StrategyContext) -> list[WorkstreamSpec]:
        return [{"harness": True, "eval_index": i, **ws} for i, ws in enumerate(ctx.workstreams)]

    def recommend_for(self, ctx: StrategyContext) -> float:
        return 0.75 if ctx.constraints.get("eval_mode", False) else 0.1

    def describe(self) -> str:
        return (
            "Harness Evaluation: each workstream treated as a candidate. "
            "Results scored by Arena before selection. "
            "Best for choosing between competing implementations."
        )


class StrategySelector:
    """Recommends the best concrete strategy for a given StrategyContext."""

    ALL_STRATEGIES: list[ExecutionStrategy] = [
        ParallelWorkstreamStrategy(),
        WaterfallStrategy(),
        AgileSprintStrategy(),
        SwarmStrategy(),
        DebateCouncilStrategy(),
        HarnessEvaluationStrategy(),
    ]

    @classmethod
    def recommend(cls, ctx: StrategyContext) -> ExecutionStrategy:
        scored = [(s.recommend_for(ctx), s) for s in cls.ALL_STRATEGIES]
        return max(scored, key=lambda x: x[0])[1]

    @classmethod
    def get(cls, mode: StrategyMode) -> ExecutionStrategy:
        for s in cls.ALL_STRATEGIES:
            if s.mode == mode:
                return s
        raise ValueError(f"Strategy {mode!r} not found")

    @classmethod
    def get_for_type(cls, strategy_type: StrategyType) -> ExecutionStrategy:
        mode = _resolve_selector_mode(strategy_type)
        if mode is None:
            raise ValueError(
                f"StrategyType {strategy_type.value!r} does not map to a concrete StrategyMode"
            )
        return cls.get(mode)

    @classmethod
    def get_for_plan(cls, plan: ExecutionPlan) -> ExecutionStrategy:
        mode = _resolve_selector_mode(plan)
        if mode is None:
            raise ValueError(
                f"StrategyType {plan.strategy_type.value!r} does not map to a concrete StrategyMode"
            )
        return cls.get(mode)

    @classmethod
    def all_modes(cls) -> list[StrategyMode]:
        return [s.mode for s in cls.ALL_STRATEGIES]


# ─────────────────────────────────────────────────────────────────
# Nucleus-style named-strategy library (returns ExecutionPlan objects)
# ─────────────────────────────────────────────────────────────────


class ExecutionStrategyLibrary:
    """Registry of named execution strategies (returns ExecutionPlan objects)."""

    @classmethod
    def _factory_map(cls) -> dict[str, Callable[[], ExecutionPlan]]:
        return {
            "parallel_workstream": cls.parallel_workstream,
            "agile_sprint": cls.agile_sprint,
            "kanban": cls.kanban,
            "waterfall": cls.waterfall,
            "swarm": cls.swarm,
            "adaptive": cls.adaptive,
        }

    @staticmethod
    def parallel_workstream() -> ExecutionPlan:
        """The default B-OS strategy — proven across Phases 1-6."""
        return ExecutionPlan(
            strategy_type=StrategyType.PARALLEL_WORKSTREAM,
            name="Parallel Workstream",
            description="4路并行工作流，每路独立Agent负责，Gate Review汇总",
            config=ExecutionConfig(
                strategy_type=StrategyType.PARALLEL_WORKSTREAM,
                org_form=OrgForm.FLAT,
                max_parallel=4,
                gate_review_required=True,
                retrospective_required=True,
            ),
            phases=["observe", "think", "plan", "execute(x4 parallel)", "verify", "learn"],
            decision_rules=[
                "任务分解为4个独立Workstream",
                "每个WS由专属Agent执行",
                "所有WS完成后进行Gate Review",
                "Gate Review失败则回滚整个Phase",
            ],
            best_for=["功能并行开发", "里程碑交付", "有明确验收标准的项目"],
            avoid_when=["任务高度耦合", "需要实时协调", "团队规模<2"],
        )

    @staticmethod
    def agile_sprint(sprint_days: int = 7) -> ExecutionPlan:
        return ExecutionPlan(
            strategy_type=StrategyType.AGILE_SPRINT,
            name=f"Agile Sprint ({sprint_days}d)",
            description="时间盒迭代，每Sprint交付可用增量",
            config=ExecutionConfig(
                strategy_type=StrategyType.AGILE_SPRINT,
                org_form=OrgForm.POD,
                max_parallel=2,
                sprint_duration_days=sprint_days,
                gate_review_required=True,
            ),
            phases=["sprint_planning", "daily_execute", "sprint_review", "retrospective"],
            decision_rules=[
                f"每Sprint固定{sprint_days}天",
                "Sprint结束必须有可演示产出",
                "下一Sprint根据Retro调整",
                "中途需求变更进Backlog不插队",
            ],
            best_for=["需求不确定", "需要频繁反馈", "用户参与度高"],
            avoid_when=["超长任务无法在Sprint内完成", "纯技术债务清理"],
        )

    @staticmethod
    def kanban() -> ExecutionPlan:
        return ExecutionPlan(
            strategy_type=StrategyType.KANBAN,
            name="Kanban Flow",
            description="持续流动，WIP限制，拉动式执行",
            config=ExecutionConfig(
                strategy_type=StrategyType.KANBAN,
                org_form=OrgForm.FLAT,
                max_parallel=3,
                wip_limit=3,
                gate_review_required=False,
                min_tests_delta=0,
            ),
            phases=["backlog", "in_progress", "review", "done"],
            decision_rules=[
                "WIP上限为3个并发任务",
                "完成一个才能拉入下一个",
                "阻塞任务立即升级",
                "持续交付，无固定Sprint",
            ],
            best_for=["维护模式", "Bug修复", "技术债务清理", "支持请求处理"],
            avoid_when=["新功能开发", "需要严格里程碑"],
        )

    @staticmethod
    def waterfall() -> ExecutionPlan:
        return ExecutionPlan(
            strategy_type=StrategyType.WATERFALL,
            name="Waterfall Sequential",
            description="严格顺序执行，每阶段完成后才进入下一阶段",
            config=ExecutionConfig(
                strategy_type=StrategyType.WATERFALL,
                org_form=OrgForm.HIERARCHICAL,
                max_parallel=1,
                gate_review_required=True,
                retrospective_required=False,
            ),
            phases=["requirements", "design", "implementation", "testing", "deployment"],
            decision_rules=[
                "每阶段必须有正式文档",
                "阶段门控：前一阶段审批后才开始下一阶段",
                "需求冻结后不允许变更",
                "全程可追溯",
            ],
            best_for=["合规性项目", "政府/医疗/金融", "需求极其明确", "外包合同"],
            avoid_when=["创新项目", "需求模糊", "快速迭代场景"],
        )

    @staticmethod
    def swarm(target: str = "") -> ExecutionPlan:
        return ExecutionPlan(
            strategy_type=StrategyType.SWARM,
            name="Swarm Attack",
            description="所有资源聚焦单一目标，快速突破关键阻塞",
            config=ExecutionConfig(
                strategy_type=StrategyType.SWARM,
                org_form=OrgForm.TIGER_TEAM,
                max_parallel=8,
                gate_review_required=False,
                min_tests_delta=0,
            ),
            phases=["mobilize", "focus_attack", "validate", "consolidate"],
            decision_rules=[
                "所有Agent聚焦同一问题",
                "实时共享进展，避免重复",
                "第一个找到解决方案立即广播",
                "问题解决后立即解散，回归常规",
            ],
            best_for=["P0故障恢复", "关键路径阻塞", "竞争窗口期", "黑客松"],
            avoid_when=["常规功能开发", "资源充足时", "任务可并行化"],
            metadata={"target": target},
        )

    @staticmethod
    def adaptive() -> ExecutionPlan:
        return ExecutionPlan(
            strategy_type=StrategyType.ADAPTIVE,
            name="Adaptive Strategy",
            description="根据项目进展动态切换执行策略",
            config=ExecutionConfig(
                strategy_type=StrategyType.ADAPTIVE,
                org_form=OrgForm.MATRIX,
                max_parallel=4,
                gate_review_required=True,
            ),
            phases=["assess", "select_strategy", "execute", "reassess", "pivot_or_continue"],
            decision_rules=[
                "每Phase开始时评估当前状态选择最优策略",
                "进度落后>20% → 切换Swarm模式",
                "需求变化频繁 → 切换Agile Sprint",
                "进入维护期 → 切换Kanban",
            ],
            best_for=["长期项目", "不确定环境", "多阶段产品演进"],
            avoid_when=["短期项目", "团队不熟悉多种策略"],
        )

    @classmethod
    def all_strategies(cls) -> list[ExecutionPlan]:
        return [factory() for factory in cls._factory_map().values()]

    @classmethod
    def recommend(cls, constraints: dict[str, Any]) -> ExecutionPlan:
        """Recommend a strategy based on project constraints."""
        parallel = constraints.get("parallel_ok", True)
        uncertain = constraints.get("uncertain_requirements", False)
        maintenance = constraints.get("maintenance_mode", False)
        blocker = constraints.get("critical_blocker", False)
        compliance = constraints.get("compliance_required", False)
        long_project = constraints.get("long_project", False)

        if blocker:
            return cls.swarm()
        if compliance:
            return cls.waterfall()
        if maintenance:
            return cls.kanban()
        if uncertain:
            return cls.agile_sprint()
        if long_project:
            return cls.adaptive()
        if parallel:
            return cls.parallel_workstream()
        return cls.agile_sprint()

    @classmethod
    def from_name(cls, name: str) -> ExecutionPlan | None:
        factory = cls._factory_map().get(name)
        return factory() if factory else None


__all__ = [
    # Enums
    "OrgForm",
    "StrategyMode",
    "StrategyType",
    "STRATEGY_TYPE_TO_MODE",
    # Dataclasses — context / result
    "ExecutionConfig",
    "ExecutionPlan",
    "StrategyContext",
    "StrategyResult",
    # ABC + concrete strategy classes
    "AgileSprintStrategy",
    "DebateCouncilStrategy",
    "ExecutionStrategy",
    "HarnessEvaluationStrategy",
    "ParallelWorkstreamStrategy",
    "StrategySelector",
    "SwarmStrategy",
    "WaterfallStrategy",
    # Library
    "ExecutionStrategyLibrary",
]
