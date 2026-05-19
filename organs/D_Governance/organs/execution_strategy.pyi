import abc
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from _typeshed import Incomplete

__all__ = [
    "OrgForm",
    "StrategyMode",
    "StrategyType",
    "ExecutionConfig",
    "ExecutionPlan",
    "StrategyContext",
    "StrategyResult",
    "AgileSprintStrategy",
    "DebateCouncilStrategy",
    "ExecutionStrategy",
    "HarnessEvaluationStrategy",
    "ParallelWorkstreamStrategy",
    "StrategySelector",
    "SwarmStrategy",
    "WaterfallStrategy",
    "ExecutionStrategyLibrary",
]

class StrategyMode(StrEnum):
    PARALLEL_WORKSTREAM = "parallel_workstream"
    WATERFALL = "waterfall"
    AGILE_SPRINT = "agile_sprint"
    SWARM = "swarm"
    DEBATE_COUNCIL = "debate_council"
    HARNESS_EVAL = "harness_eval"

class StrategyType(StrEnum):
    PARALLEL_WORKSTREAM = "parallel_workstream"
    AGILE_SPRINT = "agile_sprint"
    KANBAN = "kanban"
    WATERFALL = "waterfall"
    SWARM = "swarm"
    ADAPTIVE = "adaptive"

class OrgForm(StrEnum):
    FLAT = "flat"
    HIERARCHICAL = "hierarchical"
    MATRIX = "matrix"
    POD = "pod"
    GUILD = "guild"
    TIGER_TEAM = "tiger_team"

@dataclass
class StrategyContext:
    phase_number: int
    title: str
    workstreams: list[dict[str, Any]]
    committee_roles: list[str]
    baseline_tests: int = ...
    constraints: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    def __post_init__(self) -> None: ...

@dataclass
class StrategyResult:
    mode: StrategyMode
    phase_number: int
    workstreams_dispatched: int
    workstreams_completed: int
    elapsed_s: float
    notes: list[str] = field(default_factory=list)
    artifacts: list[str] = field(default_factory=list)

@dataclass
class ExecutionConfig:
    strategy_type: StrategyType
    org_form: OrgForm = ...
    max_parallel: int = ...
    sprint_duration_days: int = ...
    wip_limit: int = ...
    gate_review_required: bool = ...
    retrospective_required: bool = ...
    min_tests_delta: int = ...
    max_ruff_errors: int = ...
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass
class ExecutionPlan:
    strategy_type: StrategyType
    name: str
    description: str
    config: ExecutionConfig
    phases: list[str] = field(default_factory=list)
    decision_rules: list[str] = field(default_factory=list)
    best_for: list[str] = field(default_factory=list)
    avoid_when: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    def is_parallel(self) -> bool: ...
    def summary(self) -> str: ...
    def selector_mode(self) -> StrategyMode | None: ...

class ExecutionStrategy(ABC, metaclass=abc.ABCMeta):
    mode: StrategyMode
    @abstractmethod
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    @abstractmethod
    def describe(self) -> str: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def execute_dry_run(self, ctx: StrategyContext) -> StrategyResult: ...

class ParallelWorkstreamStrategy(ExecutionStrategy):
    mode: Incomplete
    max_parallel: Incomplete
    def __init__(self, max_parallel: int = 8) -> None: ...
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class WaterfallStrategy(ExecutionStrategy):
    mode: Incomplete
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class AgileSprintStrategy(ExecutionStrategy):
    mode: Incomplete
    sprint_capacity: Incomplete
    def __init__(self, sprint_capacity: int = 3) -> None: ...
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class SwarmStrategy(ExecutionStrategy):
    mode: Incomplete
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class DebateCouncilStrategy(ExecutionStrategy):
    mode: Incomplete
    rounds: Incomplete
    def __init__(self, rounds: int = 3) -> None: ...
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class HarnessEvaluationStrategy(ExecutionStrategy):
    mode: Incomplete
    def plan(self, ctx: StrategyContext) -> list[dict[str, Any]]: ...
    def recommend_for(self, ctx: StrategyContext) -> float: ...
    def describe(self) -> str: ...

class StrategySelector:
    ALL_STRATEGIES: list[ExecutionStrategy]
    @classmethod
    def recommend(cls, ctx: StrategyContext) -> ExecutionStrategy: ...
    @classmethod
    def get(cls, mode: StrategyMode) -> ExecutionStrategy: ...
    @classmethod
    def get_for_type(cls, strategy_type: StrategyType) -> ExecutionStrategy: ...
    @classmethod
    def get_for_plan(cls, plan: ExecutionPlan) -> ExecutionStrategy: ...
    @classmethod
    def all_modes(cls) -> list[StrategyMode]: ...

class ExecutionStrategyLibrary:
    @staticmethod
    def parallel_workstream() -> ExecutionPlan: ...
    @staticmethod
    def agile_sprint(sprint_days: int = 7) -> ExecutionPlan: ...
    @staticmethod
    def kanban() -> ExecutionPlan: ...
    @staticmethod
    def waterfall() -> ExecutionPlan: ...
    @staticmethod
    def swarm(target: str = "") -> ExecutionPlan: ...
    @staticmethod
    def adaptive() -> ExecutionPlan: ...
    @classmethod
    def all_strategies(cls) -> list[ExecutionPlan]: ...
    @classmethod
    def recommend(cls, constraints: dict[str, Any]) -> ExecutionPlan: ...
    @classmethod
    def from_name(cls, name: str) -> ExecutionPlan | None: ...
