from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from .models import AgentCapability as AgentCapability
from .models import AgentProfile as AgentProfile
from .models import MatchResult as MatchResult
from .models import TaskRequirement as TaskRequirement

logger: Any

class AgentMatcher(BaseMembrane):
    def __init__(self, intervention_weight: float = 0.0) -> None: ...
    def set_intervention_weight(self, weight: float) -> None: ...
    def set_reputation_source(self, reputation_ledger: object) -> None: ...
    def apply_task_degradation(self, task: TaskRequirement) -> TaskRequirement: ...
    def match(
        self, task: TaskRequirement, agents: list[AgentProfile]
    ) -> tuple[AgentProfile, MatchResult]: ...
    def match_multiple(
        self,
        tasks: list[TaskRequirement],
        agents: list[AgentProfile],
        max_assignments_per_agent: int = 3,
    ) -> dict[str, tuple[str, float]]: ...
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
