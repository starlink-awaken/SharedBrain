from dataclasses import dataclass
from typing import Any

import numpy as np

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class Transition:
    state: dict[str, Any]
    action: str
    reward: float
    next_state: dict[str, Any]
    done: bool
    timestamp: float

@dataclass
class RLTask:
    task_id: str
    state_space: list[str]
    action_space: list[str]
    learning_rate: float
    discount_factor: float
    epsilon: float
    created_at: float
    algorithm: str = ...

@dataclass
class Policy:
    task_id: str
    policy_params: dict[str, np.ndarray]
    baseline: float
    created_at: float

class ReinforcementLearningEngine(BaseMembrane):
    tasks: dict[str, RLTask]
    q_tables: dict[str, dict[str, dict[str, float]]]
    policies: dict[str, Policy]
    replay_buffer: list[Transition]
    buffer_size: int
    batch_size: int
    training_frequency: int
    step_count: int
    total_experiences: int
    total_training_steps: int
    def __init__(self, metadata_path: str) -> None: ...
    def register_task(
        self,
        task_id: str,
        state_space: list[str],
        action_space: list[str],
        learning_rate: float = 0.1,
        discount_factor: float = 0.95,
        epsilon: float = 0.1,
        algorithm: str = "q_learning",
    ) -> None: ...
    def add_experience(
        self,
        task_id: str,
        state: dict[str, Any],
        action: str,
        reward: float,
        next_state: dict[str, Any],
        done: bool,
    ) -> None: ...
    def train_from_buffer(self, task_id: str) -> dict[str, Any]: ...
    def select_action(self, task_id: str, state: dict[str, Any]) -> str: ...
    def get_policy(self, task_id: str) -> dict | None: ...
    def get_statistics(self) -> dict[str, Any]: ...
    def health_check(self) -> dict: ...
    def ping(self) -> bool: ...
    def validate_internal_state(self) -> None: ...
