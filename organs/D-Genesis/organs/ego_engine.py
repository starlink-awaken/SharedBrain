"""
---
Type: organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'EgoEngine — Self-directed behavior engine for autonomous mode.'
---
"""
from __future__ import annotations

import logging
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class InterestProfile:
    """A scored topic the system is interested in exploring."""

    topic: str
    score: float  # 0-1 interest level
    last_explored: float
    exploration_count: int
    decay_rate: float = 0.01


@dataclass
class AutonomousTask:
    """A self-generated task for proactive behavior."""

    task_id: str
    task_type: str  # "explore", "learn", "optimize", "heal", "harvest"
    description: str
    priority: float  # 0-10
    source: str  # "boredom", "curiosity", "dopamine", "anomaly"
    created_at: float
    status: str = "pending"
    metadata: dict[str, Any] = field(default_factory=dict)


class EgoEngine:
    """Self-directed behavior engine for autonomous mode.

    Drives proactive behavior through:
    1. Boredom detection (idle time monitoring)
    2. Interest profiling (topic scoring with decay)
    3. Autonomous task generation (curiosity-driven exploration)
    4. Dopamine feedback (reinforcement from successful actions)
    5. Anomaly-triggered investigation
    """

    BOREDOM_THRESHOLD: float = 300.0
    CURIOSITY_THRESHOLD: float = 0.7
    DOPAMINE_COOLDOWN: float = 60.0
    MAX_CONCURRENT_TASKS: int = 3

    def __init__(self, config: dict | None = None) -> None:
        cfg = config or {}
        self.BOREDOM_THRESHOLD = float(
            cfg.get("boredom_threshold", EgoEngine.BOREDOM_THRESHOLD)
        )
        self.CURIOSITY_THRESHOLD = float(
            cfg.get("curiosity_threshold", EgoEngine.CURIOSITY_THRESHOLD)
        )
        self.DOPAMINE_COOLDOWN = float(
            cfg.get("dopamine_cooldown", EgoEngine.DOPAMINE_COOLDOWN)
        )
        self.MAX_CONCURRENT_TASKS = int(
            cfg.get("max_concurrent_tasks", EgoEngine.MAX_CONCURRENT_TASKS)
        )

        self._lock = threading.Lock()
        self._interests: dict[str, InterestProfile] = {}
        self._tasks: dict[str, AutonomousTask] = {}
        self._last_activity: float = time.time()
        self._dopamine_level: float = 50.0
        self._last_reward_time: float = 0.0
        self._activity_log: list[dict[str, Any]] = []

        _log.debug("[EgoEngine] Initialized with config=%s", cfg)

    # ------------------------------------------------------------------
    # Core lifecycle
    # ------------------------------------------------------------------

    def heartbeat(self) -> list[AutonomousTask]:
        """Called periodically. Returns new tasks if any should be generated."""
        with self._lock:
            new_tasks: list[AutonomousTask] = []

            self._decay_interests_unlocked()

            active_count = sum(
                1
                for t in self._tasks.values()
                if t.status in ("pending", "in_progress")
            )
            if active_count >= self.MAX_CONCURRENT_TASKS:
                return new_tasks

            slots = self.MAX_CONCURRENT_TASKS - active_count

            if self._is_bored_unlocked():
                top = self._get_top_interests_unlocked(n=slots)
                for ip in top:
                    task = self._generate_exploration_task_unlocked(ip.topic)
                    task.source = "boredom"
                    new_tasks.append(task)
                    slots -= 1
                    if slots <= 0:
                        break

            if slots > 0:
                curious = [
                    ip
                    for ip in self._interests.values()
                    if ip.score >= self.CURIOSITY_THRESHOLD
                ]
                curious.sort(key=lambda p: p.score, reverse=True)
                for ip in curious:
                    if any(t.description.endswith(ip.topic) for t in new_tasks):
                        continue
                    task = self._generate_exploration_task_unlocked(ip.topic)
                    task.source = "curiosity"
                    new_tasks.append(task)
                    slots -= 1
                    if slots <= 0:
                        break

            return new_tasks

    def record_activity(self, activity_type: str, details: dict | None = None) -> None:
        """Record that something happened (resets boredom timer)."""
        with self._lock:
            self._last_activity = time.time()
            entry = {
                "type": activity_type,
                "time": self._last_activity,
                "details": details or {},
            }
            self._activity_log.append(entry)
            _log.debug("[EgoEngine] Activity recorded: %s", activity_type)

    # ------------------------------------------------------------------
    # Interest management
    # ------------------------------------------------------------------

    def register_interest(
        self, topic: str, initial_score: float = 0.5
    ) -> InterestProfile:
        """Register a new interest topic or return existing one."""
        with self._lock:
            if topic in self._interests:
                return self._interests[topic]
            profile = InterestProfile(
                topic=topic,
                score=max(0.0, min(1.0, initial_score)),
                last_explored=time.time(),
                exploration_count=0,
            )
            self._interests[topic] = profile
            _log.debug(
                "[EgoEngine] Registered interest: %s (%.2f)", topic, profile.score
            )
            return profile

    def boost_interest(self, topic: str, amount: float = 0.1) -> float:
        """Boost a topic's interest score. Returns new score."""
        with self._lock:
            if topic not in self._interests:
                self._interests[topic] = InterestProfile(
                    topic=topic,
                    score=0.5,
                    last_explored=time.time(),
                    exploration_count=0,
                )
            ip = self._interests[topic]
            ip.score = min(1.0, ip.score + amount)
            return ip.score

    def decay_interests(self) -> int:
        """Apply time-based decay to all interests. Returns count of decayed."""
        with self._lock:
            return self._decay_interests_unlocked()

    def _decay_interests_unlocked(self) -> int:
        now = time.time()
        decayed = 0
        for ip in self._interests.values():
            elapsed = now - ip.last_explored
            decay_amount = ip.decay_rate * (elapsed / 60.0)
            if decay_amount > 0 and ip.score > 0:
                ip.score = max(0.0, ip.score - decay_amount)
                decayed += 1
        return decayed

    def get_top_interests(self, n: int = 5) -> list[InterestProfile]:
        """Return the top-N interests sorted by score descending."""
        with self._lock:
            return self._get_top_interests_unlocked(n)

    def _get_top_interests_unlocked(self, n: int = 5) -> list[InterestProfile]:
        ranked = sorted(
            self._interests.values(), key=lambda p: p.score, reverse=True
        )
        return ranked[:n]

    # ------------------------------------------------------------------
    # Task generation
    # ------------------------------------------------------------------

    def generate_exploration_task(self, topic: str) -> AutonomousTask:
        """Generate an exploration task for a topic."""
        with self._lock:
            return self._generate_exploration_task_unlocked(topic)

    def _generate_exploration_task_unlocked(self, topic: str) -> AutonomousTask:
        task = AutonomousTask(
            task_id=f"ego-{uuid.uuid4().hex[:8]}",
            task_type="explore",
            description=f"Explore and learn about {topic}",
            priority=self._calculate_priority("explore", topic),
            source="curiosity",
            created_at=time.time(),
            metadata={"topic": topic},
        )
        self._tasks[task.task_id] = task
        if topic in self._interests:
            ip = self._interests[topic]
            ip.exploration_count += 1
            ip.last_explored = time.time()
        _log.debug("[EgoEngine] Generated exploration task: %s", task.task_id)
        return task

    def generate_healing_task(self, error_context: dict) -> AutonomousTask:
        """Generate a healing task from anomaly / error context."""
        with self._lock:
            task = AutonomousTask(
                task_id=f"ego-{uuid.uuid4().hex[:8]}",
                task_type="heal",
                description=(
                    f"Investigate and heal: {error_context.get('error', 'unknown')}"
                ),
                priority=min(10.0, 7.0 + error_context.get("severity", 0)),
                source="anomaly",
                created_at=time.time(),
                metadata={"error_context": error_context},
            )
            self._tasks[task.task_id] = task
            _log.debug("[EgoEngine] Generated healing task: %s", task.task_id)
            return task

    def generate_optimization_task(
        self, metric: str, current_value: float
    ) -> AutonomousTask:
        """Generate an optimization task for a given metric."""
        with self._lock:
            task = AutonomousTask(
                task_id=f"ego-{uuid.uuid4().hex[:8]}",
                task_type="optimize",
                description=f"Optimize {metric} (current: {current_value:.2f})",
                priority=self._calculate_optimization_priority(current_value),
                source="dopamine",
                created_at=time.time(),
                metadata={"metric": metric, "current_value": current_value},
            )
            self._tasks[task.task_id] = task
            _log.debug("[EgoEngine] Generated optimization task: %s", task.task_id)
            return task

    def _calculate_priority(self, task_type: str, topic: str) -> float:
        base = {"explore": 3.0, "learn": 4.0, "optimize": 5.0, "heal": 7.0}.get(
            task_type, 3.0
        )
        if topic in self._interests:
            base += self._interests[topic].score * 2.0
        dopamine_boost = (self._dopamine_level - 50.0) / 50.0
        return min(10.0, max(0.0, base + dopamine_boost))

    def _calculate_optimization_priority(self, current_value: float) -> float:
        if current_value < 0.3:
            return 8.0
        elif current_value < 0.6:
            return 5.0
        return 3.0

    # ------------------------------------------------------------------
    # Dopamine feedback
    # ------------------------------------------------------------------

    def reward(self, task_id: str, success: bool, magnitude: float = 1.0) -> None:
        """Apply dopamine reward/penalty. Adjusts interest scores for related topics."""
        with self._lock:
            now = time.time()

            if now - self._last_reward_time < self.DOPAMINE_COOLDOWN:
                _log.debug("[EgoEngine] Reward skipped — cooldown active")
                return

            self._last_reward_time = now
            delta = magnitude * 10.0 if success else -(magnitude * 5.0)
            self._dopamine_level = max(0.0, min(100.0, self._dopamine_level + delta))

            task = self._tasks.get(task_id)
            if task and "topic" in task.metadata:
                topic = task.metadata["topic"]
                if topic in self._interests:
                    adj = 0.15 * magnitude if success else -(0.1 * magnitude)
                    ip = self._interests[topic]
                    ip.score = max(0.0, min(1.0, ip.score + adj))

            _log.debug(
                "[EgoEngine] Reward applied: task=%s success=%s dopamine=%.1f",
                task_id,
                success,
                self._dopamine_level,
            )

    def get_dopamine_level(self) -> float:
        """Current dopamine level (0-100). Affects task generation aggressiveness."""
        with self._lock:
            return self._dopamine_level

    # ------------------------------------------------------------------
    # State & queries
    # ------------------------------------------------------------------

    def get_state(self) -> dict:
        """Return a snapshot of the engine's internal state."""
        with self._lock:
            return {
                "dopamine_level": self._dopamine_level,
                "is_bored": self._is_bored_unlocked(),
                "interest_count": len(self._interests),
                "task_count": len(self._tasks),
                "pending_tasks": sum(
                    1 for t in self._tasks.values() if t.status == "pending"
                ),
                "last_activity": self._last_activity,
                "top_interests": [
                    {"topic": ip.topic, "score": ip.score}
                    for ip in self._get_top_interests_unlocked(3)
                ],
            }

    def is_bored(self) -> bool:
        """Check if the system is idle beyond the boredom threshold."""
        with self._lock:
            return self._is_bored_unlocked()

    def _is_bored_unlocked(self) -> bool:
        return (time.time() - self._last_activity) >= self.BOREDOM_THRESHOLD

    def get_pending_tasks(self) -> list[AutonomousTask]:
        """Return all tasks with status 'pending'."""
        with self._lock:
            return [t for t in self._tasks.values() if t.status == "pending"]

    def complete_task(self, task_id: str, success: bool) -> AutonomousTask | None:
        """Mark a task as completed or failed. Returns the task or None."""
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return None
            task.status = "completed" if success else "failed"
            self._last_activity = time.time()
            _log.debug("[EgoEngine] Task %s → %s", task_id, task.status)
            return task


# Module-level singleton for backward-compatible import
ego_engine = EgoEngine()
