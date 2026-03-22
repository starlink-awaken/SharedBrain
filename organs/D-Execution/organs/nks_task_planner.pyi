from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.symphony.models import AgentProfile as AgentProfile

class ExecutionStrategy(Enum):
    PARALLEL = "parallel"
    SEQUENTIAL = "sequential"
    CAREFUL = "careful"

@dataclass
class TaskAnalysis:
    risk_score: float = ...
    affected_components: list[str] = field(default_factory=list)
    test_files: list[str] = field(default_factory=list)
    execution_strategy: str = ...
    suggested_agents: list = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    impact_report: Any = ...
    related_code: list[str] = field(default_factory=list)
    requires_approval: bool = ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class AgentContext:
    architecture_overview: str = ...
    affected_files: list[str] = field(default_factory=list)
    risk_assessment: dict[str, Any] = field(default_factory=dict)
    suggested_tools: list = field(default_factory=list)
    call_graphs: dict[str, Any] = field(default_factory=dict)
    related_entities: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...

class NKSTaskPlanner(BaseMembrane):
    organ_name: str
    organ_id: Incomplete
    impact_analyzer: Incomplete
    query_engine: Incomplete
    def __init__(
        self,
        impact_analyzer: Any = None,
        query_engine: Any = None,
        graph_store: Any = None,
        db_path: str | None = None,
    ) -> None: ...
    def analyze_task(
        self, task_description: str, modified_files: list[str], change_type: str = "modify"
    ) -> TaskAnalysis: ...
    def determine_execution_strategy(
        self, risk_score: float, affected_count: int
    ) -> ExecutionStrategy: ...
    def suggest_agents_for_task(
        self, affected_entities: list[Any], available_agents: list[Any]
    ) -> list[tuple[Any, float]]: ...
    def select_tests_for_task(self, modified_files: list[str], impact_report: Any) -> list[str]: ...
    def get_agent_context(self, agent_id: str, task_files: list[str]) -> AgentContext: ...
    @staticmethod
    def get_risk_level(score: float) -> str: ...
    def ping(self) -> bool: ...
    def get_stats(self) -> dict[str, Any]: ...

def get_global_planner(**kwargs: Any) -> NKSTaskPlanner: ...
def reset_global_planner() -> None: ...
