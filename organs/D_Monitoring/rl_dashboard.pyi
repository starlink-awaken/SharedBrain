from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

@dataclass
class TrainingStep:
    step: int
    state: str
    action: str
    reward: float
    q_value: float
    epsilon: float
    timestamp: str

class RLTrainingHistory(BaseMembrane):
    def __init__(self, db_path: str | None = None) -> None: ...
    def record_step(
        self, step: int, state: str, action: str, reward: float, q_value: float, epsilon: float
    ) -> TrainingStep: ...
    def get_history(self, limit: int = 100) -> list[TrainingStep]: ...
    def get_stats(self) -> dict: ...
    def clear(self) -> None: ...

class QLearningAgent(BaseMembrane):
    alpha: Incomplete
    gamma: Incomplete
    epsilon: Incomplete
    epsilon_decay: Incomplete
    epsilon_min: Incomplete
    def __init__(
        self,
        alpha: float = 0.1,
        gamma: float = 0.9,
        epsilon: float = 0.9,
        epsilon_decay: float = 0.995,
        epsilon_min: float = 0.01,
    ) -> None: ...
    @classmethod
    def with_history_tracking(
        cls, history: RLTrainingHistory, **kwargs: float
    ) -> QLearningAgent: ...
    def update(
        self, state: str, action: str, reward: float, next_state: str, alpha: float | None = None
    ) -> float: ...
    def best_action(self, state: str) -> str | None: ...
    def q_table_size(self) -> int: ...

class RLDashboard(BaseMembrane):
    def __init__(self, agent: QLearningAgent, history: RLTrainingHistory | None = None) -> None: ...
    def q_table_summary(self, max_states: int = 10) -> list[dict]: ...
    def training_stats(self) -> dict: ...
    def reward_trend(self, window: int = 10) -> list[float]: ...
    def top_actions(self, n: int = 5) -> list[dict]: ...
    def render_text(self) -> str: ...
    def format_report(self) -> str: ...
