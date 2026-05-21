from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ego Engine ≡ Engine
# 内涵 ≝ {Ego, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EgoEngine)}
# 功能 ⊢ {Ego_Engine, Init_Ego, Validate_Engine}
# =============================================================================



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
    ENABLE_FUTURE_LOOKBACK: bool = True
    ENTROPY_MEMORY_THRESHOLD_MB: float = 512.0

    def __init__(self, config: dict | None = None) -> None:
        cfg = config or {}
        self.BOREDOM_THRESHOLD = float(cfg.get("boredom_threshold", EgoEngine.BOREDOM_THRESHOLD))
        self.CURIOSITY_THRESHOLD = float(
            cfg.get("curiosity_threshold", EgoEngine.CURIOSITY_THRESHOLD)
        )
        self.DOPAMINE_COOLDOWN = float(cfg.get("dopamine_cooldown", EgoEngine.DOPAMINE_COOLDOWN))
        self.MAX_CONCURRENT_TASKS = int(
            cfg.get("max_concurrent_tasks", EgoEngine.MAX_CONCURRENT_TASKS)
        )
        self.ENABLE_FUTURE_LOOKBACK = bool(
            cfg.get("enable_future_lookback", EgoEngine.ENABLE_FUTURE_LOOKBACK)
        )
        self.ENTROPY_MEMORY_THRESHOLD_MB = float(
            cfg.get(
                "entropy_memory_threshold_mb",
                EgoEngine.ENTROPY_MEMORY_THRESHOLD_MB,
            )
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
                1 for t in self._tasks.values() if t.status in ("pending", "in_progress")
            )
            if active_count >= self.MAX_CONCURRENT_TASKS:
                return new_tasks

            slots = self.MAX_CONCURRENT_TASKS - active_count

            if self._is_bored_unlocked():
                # [RFC-029] 如果极度无聊且无任务，触发深度认知提炼 (Cognitive Sleep)
                if slots == self.MAX_CONCURRENT_TASKS:
                    # [RFC-032] 熵增检测 (Entropy Detection)
                    import psutil

                    mem_usage_mb = psutil.Process().memory_info().rss / 1024 / 1024

                    if mem_usage_mb > self.ENTROPY_MEMORY_THRESHOLD_MB:
                        _log.warning(
                            f"🔥 [EgoEngine] High Entropy Detected ({mem_usage_mb:.1f}MB). Triggering Auto-Pruning."
                        )
                        prune_task = AutonomousTask(
                            task_id=f"ego-prune-{uuid.uuid4().hex[:8]}",
                            task_type="optimize",
                            description="Emergency Entropy Pruning (Archiving)",
                            priority=5.0,  # 最高优先级
                            source="entropy_guard",
                            created_at=time.time(),
                            metadata={"action": "governance.prune"},
                        )
                        self._tasks[prune_task.task_id] = prune_task
                        new_tasks.append(prune_task)
                        slots -= 1
                    else:
                        _log.info(
                            "💤 [EgoEngine] System is deeply bored. Triggering Cognitive Consolidation."
                        )
                        task = AutonomousTask(
                            task_id=f"ego-gc-{uuid.uuid4().hex[:8]}",
                            task_type="optimize",
                            description="Deep Cognitive Consolidation (Spore-GC)",
                            priority=4.0,
                            source="boredom",
                            created_at=time.time(),
                            metadata={"action": "excretion.gc"},
                        )
                        self._tasks[task.task_id] = task
                        new_tasks.append(task)
                        slots -= 1

                if slots > 0:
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
                    ip for ip in self._interests.values() if ip.score >= self.CURIOSITY_THRESHOLD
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

    def register_interest(self, topic: str, initial_score: float = 0.5) -> InterestProfile:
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
            _log.debug("[EgoEngine] Registered interest: %s (%.2f)", topic, profile.score)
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
        ranked = sorted(self._interests.values(), key=lambda p: p.score, reverse=True)
        return ranked[:n]

    # ------------------------------------------------------------------
    # Task generation
    # ------------------------------------------------------------------

    def generate_exploration_task(self, topic: str) -> AutonomousTask:
        """Generate an exploration task for a topic."""
        with self._lock:
            return self._generate_exploration_task_unlocked(topic)

    def _generate_exploration_task_unlocked(self, topic: str) -> AutonomousTask:
        priority = self._calculate_priority("explore", topic)

        task = AutonomousTask(
            task_id=f"ego-{uuid.uuid4().hex[:8]}",
            task_type="explore",
            description=f"Explore and learn about {topic}",
            priority=priority,
            source="curiosity",
            created_at=time.time(),
            metadata={"topic": topic},
        )
        self._tasks[task.task_id] = task
        if topic in self._interests:
            ip = self._interests[topic]
            ip.exploration_count += 1
            ip.last_explored = time.time()

        # Log future lookback evaluation if enabled
        if self.ENABLE_FUTURE_LOOKBACK:
            _log.debug(
                "[EgoEngine] Generated exploration task with future lookback: %s (priority=%.2f)",
                task.task_id,
                priority,
            )
        else:
            _log.debug("[EgoEngine] Generated exploration task: %s", task.task_id)

        return task

    def generate_healing_task(self, error_context: dict) -> AutonomousTask:
        """Generate a healing task from anomaly / error context."""
        with self._lock:
            task = AutonomousTask(
                task_id=f"ego-{uuid.uuid4().hex[:8]}",
                task_type="heal",
                description=(f"Investigate and heal: {error_context.get('error', 'unknown')}"),
                priority=min(10.0, 7.0 + error_context.get("severity", 0)),
                source="anomaly",
                created_at=time.time(),
                metadata={"error_context": error_context},
            )
            self._tasks[task.task_id] = task
            _log.debug("[EgoEngine] Generated healing task: %s", task.task_id)
            return task

    def generate_optimization_task(self, metric: str, current_value: float) -> AutonomousTask:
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
        base = {"explore": 3.0, "learn": 4.0, "optimize": 5.0, "heal": 7.0}.get(task_type, 3.0)
        if topic in self._interests:
            base += self._interests[topic].score * 2.0
        dopamine_boost = (self._dopamine_level - 50.0) / 50.0
        priority = min(10.0, max(0.0, base + dopamine_boost))

        # Apply future lookback evaluation if enabled
        if self.ENABLE_FUTURE_LOOKBACK and task_type == "explore":
            priority = self._adjust_priority_by_future_lookback(topic, priority)

        return priority

    def _adjust_priority_by_future_lookback(self, topic: str, current_priority: float) -> float:
        """Adjust task priority based on op1 future lookback evaluation.

        Args:
            topic: Exploration topic
            current_priority: Current calculated priority

        Returns:
            Adjusted priority (0-10)
        """
        try:
            import importlib

            # Try to invoke op1 via BOS-URI router
            router_module = importlib.import_module("nucleus.Z_Microkernel.organs.uri_router")
            router = getattr(router_module, "get_router", None)

            if router is None:
                _log.debug("[EgoEngine] BOS-URI router not available for future lookback")
                return current_priority

            router_instance = router()
            decision = f"Explore and learn about {topic}"
            timepoint = "3 years later"
            context = {
                "current_state": "autonomous_exploration",
                "goals": ["knowledge_acquisition", "long_term_value"],
                "strategic_alignment": 0.7,
                "sustainability": 0.6,
                "adaptability": 0.7,
            }

            # Invoke op1 via BOS-URI
            result = router_instance.route(
                "bos://meta/op1",
                params={"decision": decision, "timepoint": timepoint, "context": context},
            )

            if result and result.get("status") == "ok":
                output_data = result.get("result", {}).get("output_data", {})
                long_term_value = output_data.get("long_term_value", {})
                overall_score = long_term_value.get("overall_score", 0.5)

                # Adjust priority based on long-term value score
                # High long-term value (>=0.7) → boost priority by +1.5
                # Medium value (0.4-0.7) → boost by +0.5
                # Low value (<0.4) → reduce by -0.5
                if overall_score >= 0.7:
                    adjustment = 1.5
                elif overall_score >= 0.4:
                    adjustment = 0.5
                else:
                    adjustment = -0.5

                new_priority = min(10.0, max(0.0, current_priority + adjustment))

                if adjustment != 0:
                    _log.info(
                        "[EgoEngine] Future lookback adjusted priority for '%s': "
                        "%.2f → %.2f (long_term_value=%.2f, adjustment=%+.1f)",
                        topic,
                        current_priority,
                        new_priority,
                        overall_score,
                        adjustment,
                    )

                return new_priority

        except (ImportError, AttributeError, RuntimeError, TypeError, ValueError) as exc:
            _log.debug("[EgoEngine] Future lookback evaluation failed: %s", exc)

        return current_priority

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
                "pending_tasks": sum(1 for t in self._tasks.values() if t.status == "pending"),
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

    # ------------------------------------------------------------------
    # Sensory integration & intervention
    # ------------------------------------------------------------------

    async def _sense_state(self) -> dict[str, Any]:
        """Gather current state from economy and memory subsystems.

        Returns a dict with eu_balance, failed_tasks_count, load_factor, etc.
        """
        import importlib

        state: dict[str, Any] = {
            "eu_balance": 100.0,
            "failed_tasks_count": 0,
            "load_factor": 0.0,
        }

        try:
            ledger_mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
            ledger = ledger_mod.get_ledger()
            state["eu_balance"] = ledger.get_balance()
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ):
            _log.debug("[EgoEngine] Could not read EU balance")

        try:
            graph_mod = importlib.import_module("organs.D_Memory.organs.fact_graph")
            graph = graph_mod.get_graph()
            errors = graph.query(pred="failed_with")
            state["failed_tasks_count"] = len(errors)
        except (
            ImportError,
            ModuleNotFoundError,
            AttributeError,
            OSError,
            RuntimeError,
            TypeError,
            ValueError,
        ):
            _log.debug("[EgoEngine] Could not read error count from FactGraph")

        with self._lock:
            active = sum(1 for t in self._tasks.values() if t.status == "pending")
            state["load_factor"] = min(active / max(self.MAX_CONCURRENT_TASKS, 1), 1.0)

        return state

    def _evaluate_motivation(self, state: dict[str, Any]) -> str:
        """Determine motivation mode from sensed state.

        Returns one of: SURVIVE, HEAL, OPTIMIZE, EXPLORE.
        """
        eu = state.get("eu_balance", 100.0)
        failures = state.get("failed_tasks_count", 0)

        if eu < 20.0:
            return "SURVIVE"
        if failures >= 5:
            return "HEAL"
        if eu > 200.0:
            return "EXPLORE"
        return "OPTIMIZE"

    def compute_intervention_weight(self, state: dict | None) -> float:
        """Compute how urgently the system should intervene (0.0–1.0).

        Higher weight → more aggressive autonomous task generation.
        Factors: EU scarcity, failure count, load pressure.
        """
        if state is None:
            return 0.0

        eu = max(state.get("eu_balance", 100.0), 0.0)
        failures = max(state.get("failed_tasks_count", 0), 0)
        load = max(min(state.get("load_factor", 0.0), 1.0), 0.0)

        # EU scarcity component: low EU → high urgency (cubic decay)
        eu_clamped = min(eu, 500.0)
        eu_ratio = eu_clamped / 500.0
        eu_weight = max((1.0 - eu_ratio) ** 3, 0.0)

        # Failure component: more failures → higher urgency
        fail_weight = min(failures / 10.0, 1.0)

        # Load component: high load → higher urgency
        load_weight = load

        # Weighted combination
        weight = 0.6 * eu_weight + 0.3 * fail_weight + 0.1 * load_weight
        return max(0.0, min(weight, 1.0))

    def spark(self, force: bool = False) -> list[AutonomousTask]:
        """Entry point for URI-based invocation (bos://genesis/ego/spark).

        Triggers a heartbeat cycle and returns any newly generated tasks.
        """
        _log.info("[EgoEngine] spark() invoked")
        return self.heartbeat()


# Module-level singleton for backward-compatible import
ego_engine = EgoEngine()
