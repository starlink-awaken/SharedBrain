from dataclasses import dataclass, field

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

@dataclass
class RLAction:
    name: str
    metadata: dict = field(default_factory=dict)

@dataclass
class RLState:
    features: tuple
    description: str = ...

class QLearningAgent(BaseMembrane):
    DEFAULT_ALPHA: float
    DEFAULT_GAMMA: float
    DEFAULT_EPSILON: float
    DEFAULT_EPSILON_MIN: float
    DEFAULT_EPSILON_DECAY: float
    actions: Incomplete
    alpha: Incomplete
    gamma: Incomplete
    epsilon: Incomplete
    epsilon_min: Incomplete
    epsilon_decay: Incomplete
    def __init__(
        self,
        actions: list[str],
        alpha: float = ...,
        gamma: float = ...,
        epsilon: float = ...,
        epsilon_min: float = ...,
        epsilon_decay: float = ...,
    ) -> None: ...
    def choose_action(self, state: tuple) -> str: ...
    def learn(self, state: tuple, action: str, reward: float, next_state: tuple) -> None: ...
    def get_q_values(self, state: tuple) -> dict[str, float]: ...
    def get_best_action(self, state: tuple) -> str: ...
    @classmethod
    def with_history_tracking(
        cls, db_path: str | None = None, **kwargs: object
    ) -> tuple[QLearningAgent, object]: ...
    def stats(self) -> dict: ...

class FederationRLRouter(BaseMembrane):
    REWARD_SUCCESS: float
    REWARD_FAILURE: float
    REWARD_TIMEOUT: float
    def __init__(self, node_ids: list[str]) -> None: ...
    def choose_node(self, request_id: str, task_type: str, failure_count: int = 0) -> str: ...
    def record_success(self, request_id: str) -> None: ...
    def record_failure(self, request_id: str) -> None: ...
    def record_timeout(self, request_id: str) -> None: ...
    def stats(self) -> dict: ...
    def get_q_values(self, task_type: str, failure_count: int = 0) -> dict[str, float]: ...

def get_rl_router(node_ids: list[str] | None = None) -> FederationRLRouter: ...
