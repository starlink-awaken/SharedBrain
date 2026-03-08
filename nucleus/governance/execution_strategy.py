"""Execution strategy library for B-OS workflows.

Different scenarios need different execution strategies:
- ParallelWorkstream: our default (4 agents in parallel) — best for independent features
- Agile/Sprint: time-boxed iterations — best for uncertain requirements
- Kanban: continuous flow — best for maintenance/bug-fix work
- Waterfall: strict sequential — best for regulated/compliance work
- Swarm: all hands on one problem — best for critical blockers
- Adaptive: switches strategy based on progress — best for long projects
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class StrategyType(str, Enum):
    PARALLEL_WORKSTREAM = "parallel_workstream"  # Default B-OS strategy
    AGILE_SPRINT = "agile_sprint"
    KANBAN = "kanban"
    WATERFALL = "waterfall"
    SWARM = "swarm"
    ADAPTIVE = "adaptive"


class OrgForm(str, Enum):
    """Organizational forms for team structure."""

    FLAT = "flat"  # All peers, no hierarchy (our default)
    HIERARCHICAL = "hierarchical"  # Clear chain of command
    MATRIX = "matrix"  # Dual reporting (feature + function)
    POD = "pod"  # Small cross-functional pods
    GUILD = "guild"  # Community of practice (shared expertise)
    TIGER_TEAM = "tiger_team"  # Temporary focused strike team


@dataclass
class ExecutionConfig:
    """Configuration for an execution strategy."""

    strategy_type: StrategyType
    org_form: OrgForm = OrgForm.FLAT
    max_parallel: int = 4  # max concurrent workstreams/agents
    sprint_duration_days: int = 14  # for Agile
    wip_limit: int = 3  # for Kanban
    gate_review_required: bool = True
    retrospective_required: bool = True
    min_tests_delta: int = 10  # min new tests per phase
    max_ruff_errors: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class ExecutionStrategy:
    """Encodes an execution strategy with its phases, rules, and org form."""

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


class ExecutionStrategyLibrary:
    """Registry of available execution strategies."""

    @staticmethod
    def parallel_workstream() -> ExecutionStrategy:
        """The default B-OS strategy — proven across Phases 1-6."""
        return ExecutionStrategy(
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
    def agile_sprint(sprint_days: int = 7) -> ExecutionStrategy:
        return ExecutionStrategy(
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
    def kanban() -> ExecutionStrategy:
        return ExecutionStrategy(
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
    def waterfall() -> ExecutionStrategy:
        return ExecutionStrategy(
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
    def swarm(target: str = "") -> ExecutionStrategy:
        return ExecutionStrategy(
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
    def adaptive() -> ExecutionStrategy:
        return ExecutionStrategy(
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
    def all_strategies(cls) -> list[ExecutionStrategy]:
        return [
            cls.parallel_workstream(),
            cls.agile_sprint(),
            cls.kanban(),
            cls.waterfall(),
            cls.swarm(),
            cls.adaptive(),
        ]

    @classmethod
    def recommend(cls, constraints: dict[str, Any]) -> ExecutionStrategy:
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
    def from_name(cls, name: str) -> ExecutionStrategy | None:
        mapping = {
            "parallel_workstream": cls.parallel_workstream,
            "agile_sprint": cls.agile_sprint,
            "kanban": cls.kanban,
            "waterfall": cls.waterfall,
            "swarm": cls.swarm,
            "adaptive": cls.adaptive,
        }
        factory = mapping.get(name)
        return factory() if factory else None
