import time
from collections.abc import Callable
from dataclasses import dataclass, field

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

__all__ = ["RewardRecord", "RewardBridge"]

class BaseMembrane:
    def __init__(self, metadata_path: str = "") -> None: ...
    def validate_internal_state(self) -> bool: ...

@dataclass
class RewardRecord:
    agent_id: str
    amount: float
    reason: str
    domain: str
    timestamp: float = field(default_factory=time.time)

class RewardBridge(BaseMembrane):
    def __init__(self) -> None: ...
    def register_reward_source(
        self, domain: str, callback: Callable[..., None] | None = None
    ) -> None: ...
    def distribute_reward(
        self, agent_id: str, amount: float, reason: str, *, domain: str = "default"
    ) -> RewardRecord: ...
    def get_reward_history(self, agent_id: str) -> list[RewardRecord]: ...
    def total_rewarded(self, agent_id: str) -> float: ...
    def registered_sources(self) -> list[str]: ...
    def validate_internal_state(self) -> bool: ...
