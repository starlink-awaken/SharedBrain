from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class CrystallizationEngine(BaseMembrane):
    omega_threshold: Incomplete
    roles_path: str
    def __init__(self, omega_threshold: float = 0.85, roles_path: str | None = None) -> None: ...
    def score_agent(self, performance_data: dict[str, Any]) -> float: ...
    def should_crystallize(self, omega_score: float) -> bool: ...
    def crystallize(
        self, agent_id: str, performance_data: dict[str, Any], persona: str
    ) -> dict[str, Any]: ...
    def propagate_archetype(
        self, role_file: str, target_spore_dna: dict[str, Any]
    ) -> dict[str, Any]: ...
    def analyze_and_crystallize(
        self, agents: list[dict[str, Any]] | None = None
    ) -> list[dict[str, Any]]: ...
