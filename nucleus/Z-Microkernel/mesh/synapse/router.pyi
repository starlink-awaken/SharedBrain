from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

__all__ = [
    "SynapseRouter",
    "RoutingStrategy",
    "CircuitBreaker",
    "RoutingRule",
    "get_synapse_router",
]

class RoutingStrategy(Enum):
    COST_OPTIMIZED = "cost_optimized"
    PERFORMANCE = "performance"
    ROUND_ROBIN = "round_robin"
    CAPABILITY_MATCH = "capability"
    EU_BUDGET = "eu_budget"

class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

@dataclass
class CircuitBreaker:
    failure_threshold: int = ...
    recovery_timeout: float = ...
    half_open_max_calls: int = ...
    state: CircuitState = field(default=CircuitState.CLOSED)
    failure_count: int = field(default=0)
    success_count: int = field(default=0)
    last_failure_time: float = field(default=0.0)
    half_open_calls: int = field(default=0)
    def can_execute(self) -> bool: ...
    def record_success(self) -> None: ...
    def record_failure(self) -> None: ...

@dataclass
class RoutingRule:
    task_type: str
    required_capabilities: list[str]
    min_eu_budget: float
    preferred_strategy: RoutingStrategy
    fallback_synapses: list[str] = field(default_factory=list)
    timeout_seconds: float = ...
    max_retries: int = ...

class SynapseRouter:
    registry: Incomplete
    def __init__(self, registry: SynapseRegistry = None) -> None: ...
    def register_rule(self, rule: RoutingRule) -> None: ...
    def get_rule(self, task_type: str) -> RoutingRule | None: ...
    def route(
        self, envelope: MessageEnvelope, task_type: str = None, strategy: RoutingStrategy = None
    ) -> tuple[bool, dict[str, Any]]: ...
    def broadcast(
        self, envelope: MessageEnvelope, required_capabilities: list[str] = None
    ) -> dict[str, dict[str, Any]]: ...
    def get_routing_stats(self) -> dict[str, Any]: ...

def get_synapse_router(registry: SynapseRegistry = None) -> SynapseRouter: ...
