from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from .models import AgentCapability as AgentCapability
from .models import AgentProfile as AgentProfile
from .models import MatchResult as MatchResult
from .models import TaskRequirement as TaskRequirement

logger: Incomplete

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a: object, **kw: Any): ...
    @property
    def status(self): ...
    @status.setter
    def status(self, v) -> None: ...

class AgentMatcher(BaseMembrane):
    def __init__(self, intervention_weight: float = 0.0) -> None: ...
    def set_intervention_weight(self, weight: float) -> None: ...
    def apply_task_degradation(self, task: TaskRequirement) -> TaskRequirement: ...
    def match(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> tuple[AgentProfile, MatchResult]: ...
    def match_multiple(
        self,
        tasks: list[TaskRequirement],
        agents: list[AgentProfile],
        max_assignments_per_agent: int = 3,
    ) -> dict[str, list[tuple[str, float]]]: ...
    def get_agent_ranking(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> list[tuple[AgentProfile, float, dict[str, float]]]: ...
    def get_capability_gap(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> dict[AgentCapability, float]: ...

def create_agent_profile(
    agent_id: str, capabilities: dict[str, float], specialization: str | None = None
) -> AgentProfile: ...
def create_task_requirement(
    task_id: str, required_capabilities: list[str], complexity: int = 5, priority: int = 5
) -> TaskRequirement: ...
