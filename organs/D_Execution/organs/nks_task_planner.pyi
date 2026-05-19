from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Protocol, TypedDict

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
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

class ImpactReportLike(Protocol):
    risk_score: float
    suggested_tests: list[str]

class ImpactAnalyzerLike(Protocol):
    graph_store: object
    def analyze_file_change(self, file_path: str, change_type: str) -> ImpactReportLike: ...

class QueryEngineLike(Protocol):
    def query_related_code(self, file_path: str, depth: int = 2) -> list[str]: ...
    def query_entities_by_file(self, file_path: str) -> list[object]: ...
    def query_call_graph(self, entity_id: str, depth: int = 2) -> object: ...

class AnalyzeTaskParams(TypedDict, total=False):
    task_description: str
    modified_files: list[str]
    change_type: str

class NKSTaskPlanner(BaseMembrane):
    organ_name: str
    organ_id: Incomplete
    impact_analyzer: Incomplete
    query_engine: Incomplete
    def __init__(
        self,
        impact_analyzer: ImpactAnalyzerLike | None = None,
        query_engine: QueryEngineLike | None = None,
        graph_store: object | None = None,
        db_path: str | None = None,
    ) -> None: ...
    def analyze_task(
        self, task_description: str, modified_files: list[str], change_type: str = "modify"
    ) -> TaskAnalysis: ...
    def determine_execution_strategy(
        self, risk_score: float, affected_count: int
    ) -> ExecutionStrategy: ...
    def suggest_agents_for_task(
        self, affected_entities: list[object], available_agents: list[object]
    ) -> list[tuple[object, float]]: ...
    def select_tests_for_task(self, modified_files: list[str], impact_report: object) -> list[str]: ...
    def get_agent_context(self, agent_id: str, task_files: list[str]) -> AgentContext: ...
    @staticmethod
    def get_risk_level(score: float) -> str: ...
    def ping(self) -> bool: ...
    def get_stats(self) -> dict[str, object]: ...

def get_global_planner(**kwargs: object) -> NKSTaskPlanner: ...
def reset_global_planner() -> None: ...
