from dataclasses import dataclass

from _typeshed import Incomplete

BaseMembrane = object
DEFAULT_ALPHA: float
DEFAULT_GAMMA: float
DEFAULT_EPSILON: float
REPLAY_BUFFER_MAXLEN: int

@dataclass
class Transition:
    state: str
    action: str
    reward: float
    next_state: str
    done: bool = ...

class MEMRLEngine:
    alpha: Incomplete
    gamma: Incomplete
    epsilon: Incomplete
    def __init__(
        self,
        alpha: float = ...,
        gamma: float = ...,
        epsilon: float = ...,
        db_path: str | None = None,
    ) -> None: ...
    def observe(
        self, state: str, action: str, reward: float, next_state: str, done: bool = False
    ) -> None: ...
    def learn(self, batch_size: int = 32) -> float: ...
    def select_action(
        self, state: str, known_actions: list[str] | None = None, epsilon: float | None = None
    ) -> str: ...
    def reward_from_receipt(self, receipt: dict) -> float: ...
    def q_table_snapshot(self) -> dict[str, dict[str, float]]: ...
    def top_strategies(self, top_k: int = 5) -> list[dict]: ...
    def reset(self) -> None: ...
    def save_q_table(self) -> None: ...
