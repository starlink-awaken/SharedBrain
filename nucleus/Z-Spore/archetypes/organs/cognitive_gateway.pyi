from dataclasses import dataclass
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

__all__ = ["LLMNode", "CognitiveGateway", "Gateway"]

@dataclass
class LLMNode:
    model_id: str
    synapse_id: str
    provider_id: str
    iq_level: float
    cost_per_1k: float
    is_free: bool
    specialties: list[str]
    quota_remains: float = ...
    latency_ms: int = ...

class CognitiveGateway(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str = None) -> None: ...
    def initialize(self) -> None: ...
    def call(
        self, prompt: str, iq_req: float = 5.0, spec: str = "general", **kwargs
    ) -> dict[str, Any]: ...
    def validate_internal_state(self) -> bool: ...

Gateway: Incomplete
