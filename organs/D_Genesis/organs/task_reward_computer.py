from __future__ import annotations

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: Computes real RL rewards from task execution outcomes.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Task Reward Computer ≡ Module
# 内涵 ≝ {Task, Reward, Computer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TaskRewardComputer)}
# 功能 ⊢ {Task_Reward, Reward_Computer, Computer_Init}
# =============================================================================



import logging
import threading
import time
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)


@dataclass
class TaskOutcome:
    """Observed metrics from a single task execution."""

    task_id: str
    success: bool
    duration_ms: float
    error_count: int
    output_quality: float  # 0.0–1.0
    resource_usage: float  # 0.0–1.0, fraction of budget used
    timestamp: float = field(default_factory=time.time)


@dataclass
class RewardConfig:
    """Weights and baselines for the reward formula."""

    success_weight: float = 0.4
    speed_weight: float = 0.2
    quality_weight: float = 0.2
    efficiency_weight: float = 0.2
    speed_baseline_ms: float = 5000.0
    penalty_per_error: float = 0.1
    time_discount: float = 0.95


class TaskRewardComputer:
    """Thread-safe reward computer using real task execution metrics.

    Every reward is deterministically derived from :class:`TaskOutcome` fields
    — no random values are ever used.
    """

    def __init__(self, config: RewardConfig | None = None) -> None:
        self.config = config or RewardConfig()
        self._history: list[tuple[TaskOutcome, float]] = []
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Core reward computation
    # ------------------------------------------------------------------

    def compute_reward(self, outcome: TaskOutcome) -> float:
        """Compute a scalar reward in ``[-1, 1]`` from *outcome* metrics."""
        cfg = self.config

        success_score = 1.0 if outcome.success else -0.5
        speed_score = max(0.0, 1.0 - (outcome.duration_ms / cfg.speed_baseline_ms))
        quality_score = outcome.output_quality
        efficiency_score = max(0.0, 1.0 - outcome.resource_usage)
        error_penalty = outcome.error_count * cfg.penalty_per_error

        reward = (
            cfg.success_weight * success_score
            + cfg.speed_weight * speed_score
            + cfg.quality_weight * quality_score
            + cfg.efficiency_weight * efficiency_score
            - error_penalty
        )

        reward = max(-1.0, min(1.0, reward))

        with self._lock:
            self._history.append((outcome, reward))

        return reward

    def compute_batch(self, outcomes: list[TaskOutcome]) -> list[float]:
        """Compute rewards for a batch of outcomes."""
        return [self.compute_reward(o) for o in outcomes]

    # ------------------------------------------------------------------
    # Statistics & trend analysis
    # ------------------------------------------------------------------

    def get_running_average(self, window: int = 50) -> float:
        """Return the mean reward over the last *window* outcomes."""
        with self._lock:
            recent = self._history[-window:]
        if not recent:
            return 0.0
        return sum(r for _, r in recent) / len(recent)

    def get_reward_trend(self, window: int = 20) -> float:
        """Compute the OLS slope of reward over the last *window* outcomes.

        Positive slope → improving; negative → declining.
        Returns ``0.0`` when fewer than 2 data points are available.
        """
        with self._lock:
            recent = self._history[-window:]
        n = len(recent)
        if n < 2:
            return 0.0

        sum_x = 0.0
        sum_y = 0.0
        sum_xy = 0.0
        sum_x2 = 0.0
        for i, (_, reward) in enumerate(recent):
            x = float(i)
            sum_x += x
            sum_y += reward
            sum_xy += x * reward
            sum_x2 += x * x

        denom = n * sum_x2 - sum_x * sum_x
        if denom == 0.0:
            return 0.0
        return (n * sum_xy - sum_x * sum_y) / denom

    def get_statistics(self) -> dict:
        """Return summary statistics over all recorded outcomes."""
        with self._lock:
            history = list(self._history)

        if not history:
            return {
                "total_outcomes": 0,
                "avg_reward": 0.0,
                "min_reward": 0.0,
                "max_reward": 0.0,
                "success_rate": 0.0,
                "trend": 0.0,
            }

        rewards = [r for _, r in history]
        successes = sum(1 for o, _ in history if o.success)

        return {
            "total_outcomes": len(history),
            "avg_reward": sum(rewards) / len(rewards),
            "min_reward": min(rewards),
            "max_reward": max(rewards),
            "success_rate": successes / len(history),
            "trend": self.get_reward_trend(),
        }

    # ------------------------------------------------------------------
    # RL bridge
    # ------------------------------------------------------------------

    def to_rl_experience(
        self,
        outcome: TaskOutcome,
        state: dict,
        action: str,
        next_state: dict,
        done: bool,
    ) -> dict:
        """Convert a :class:`TaskOutcome` into an RL experience dict.

        The returned dict is compatible with
        ``ReinforcementLearningEngine.add_experience()``.
        """
        reward = self.compute_reward(outcome)
        return {
            "state": state,
            "action": action,
            "reward": reward,
            "next_state": next_state,
            "done": done,
            "task_id": outcome.task_id,
            "timestamp": outcome.timestamp,
        }

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def reset(self) -> None:
        """Clear all recorded history."""
        with self._lock:
            self._history.clear()
