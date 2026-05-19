from __future__ import annotations

"""
---
Type: Engine Component
Status: Active
Layer: L3
Summary: WorkerAffinityScheduler — affinity-aware task scheduling with data-locality,
  performance history, and automatic rebalancing for the B-OS worker mesh.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Worker Affinity Scheduler ≡ Worker
# 内涵 ≝ {Worker, Affinity, Scheduler}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerAffinityScheduler)}
# 功能 ⊢ {Worker_Affinity, Affinity_Scheduler, Scheduler_Init}
# =============================================================================



import logging
import threading
from dataclasses import dataclass, field
from enum import Enum

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BaseMembrane — lazy import with fallback stub
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub when nucleus is absent."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")


# ───────────────────────────────────────────────────────────────────────────
# Data types
# ───────────────────────────────────────────────────────────────────────────


class AffinityType(Enum):
    """Strength of an affinity rule."""

    HARD = "hard"
    SOFT = "soft"
    PREFERRED = "preferred"


@dataclass
class AffinityRule:
    """Declares a worker's affinity constraint for scheduling decisions."""

    worker_id: str
    labels: dict[str, str] = field(default_factory=dict)
    affinity_type: AffinityType = AffinityType.SOFT
    weight: float = 0.5

    def __post_init__(self) -> None:
        self.weight = max(0.0, min(1.0, self.weight))


@dataclass
class WorkerProfile:
    """Runtime profile for a registered worker."""

    worker_id: str
    labels: dict[str, str] = field(default_factory=dict)
    capacity: float = 1.0
    current_load: float = 0.0
    performance_history: list[float] = field(default_factory=list)
    data_locality: set[str] = field(default_factory=set)


# ───────────────────────────────────────────────────────────────────────────
# Scheduler
# ───────────────────────────────────────────────────────────────────────────

# Scoring weights (module-level constants for testability).
_W_LOCALITY = 0.3
_W_PERFORMANCE = 0.2
_W_HEADROOM = 0.2


class WorkerAffinityScheduler(BaseMembrane):
    """Affinity-aware task scheduler.

    Scoring formula per worker::

        score = affinity_match × rule_weight
              + data_locality_overlap × 0.3
              + avg_performance       × 0.2
              + (1 − load_ratio)      × 0.2

    ``HARD`` affinity filters non-matching workers entirely.
    ``SOFT`` affinity prefers matching but allows all.
    ``PREFERRED`` affinity adds a small bonus for matching.

    Usage::

        sched = WorkerAffinityScheduler()
        sched.register_worker(WorkerProfile("w1", {"gpu": "true"}, 10, 2))
        best = sched.schedule({"gpu": "true"}, {"shard-7"})
    """

    def __init__(self) -> None:
        super().__init__(
            metadata_path="D-Execution/organs/engine/worker_affinity_scheduler.py",
        )
        self._lock = threading.Lock()
        self._workers: dict[str, WorkerProfile] = {}
        self._rules: dict[str, AffinityRule] = {}
        self._assignments: dict[str, str] = {}  # task_id → worker_id

    # ── Worker registry ───────────────────────────────────────────────────

    def register_worker(self, profile: WorkerProfile) -> None:
        """Register (or re-register) a worker profile.

        Raises:
            ValueError: If *profile.worker_id* is empty.
        """
        with self._lock:
            if not profile.worker_id:
                msg = "worker_id must not be empty"
                raise ValueError(msg)
            self._workers[profile.worker_id] = profile
            _log.debug("Registered worker %s", profile.worker_id)

    def unregister_worker(self, worker_id: str) -> None:
        """Remove a worker. Also removes its affinity rule if present.

        Raises:
            KeyError: If *worker_id* is not registered.
        """
        with self._lock:
            if worker_id not in self._workers:
                msg = f"Worker '{worker_id}' not registered"
                raise KeyError(msg)
            del self._workers[worker_id]
            self._rules.pop(worker_id, None)

    # ── Affinity rules ────────────────────────────────────────────────────

    def add_affinity_rule(self, rule: AffinityRule) -> None:
        """Add or replace an affinity rule for a worker."""
        with self._lock:
            self._rules[rule.worker_id] = rule

    def remove_affinity_rule(self, worker_id: str) -> None:
        """Remove the affinity rule for *worker_id*.

        Raises:
            KeyError: If no rule exists for *worker_id*.
        """
        with self._lock:
            if worker_id not in self._rules:
                msg = f"No affinity rule for '{worker_id}'"
                raise KeyError(msg)
            del self._rules[worker_id]

    # ── Scheduling ────────────────────────────────────────────────────────

    def schedule(
        self,
        task_labels: dict[str, str] | None = None,
        data_keys: set[str] | None = None,
    ) -> str | None:
        """Select the best worker for a task.

        Returns:
            The *worker_id* with the highest composite score, or ``None``
            when no workers are available.
        """
        task_labels = task_labels or {}
        data_keys = data_keys or set()

        with self._lock:
            if not self._workers:
                return None

            candidates = list(self._workers.values())

            # --- HARD affinity filter ---
            hard_rules = {
                wid: r for wid, r in self._rules.items() if r.affinity_type is AffinityType.HARD
            }
            if hard_rules:
                # Worker must have all labels the task requires.
                hard_matches = {
                    w.worker_id
                    for w in candidates
                    if w.worker_id in hard_rules and self._labels_match(task_labels, w.labels)
                }
                candidates = [
                    w
                    for w in candidates
                    if w.worker_id in hard_matches or w.worker_id not in hard_rules
                ]
                if not candidates:
                    return None

            best_id: str | None = None
            best_score = -1.0

            for w in candidates:
                score = self._score_worker(w, task_labels, data_keys)
                if score > best_score:
                    best_score = score
                    best_id = w.worker_id

            return best_id

    # ── Load / performance ────────────────────────────────────────────────

    def get_worker_load(self) -> dict[str, float]:
        """Return ``{worker_id: load_ratio}`` for all workers."""
        with self._lock:
            return {
                wid: (w.current_load / w.capacity if w.capacity > 0 else 0.0)
                for wid, w in self._workers.items()
            }

    def record_performance(self, worker_id: str, score: float) -> None:
        """Append a performance score to a worker's history.

        Raises:
            KeyError: If *worker_id* is not registered.
        """
        with self._lock:
            if worker_id not in self._workers:
                msg = f"Worker '{worker_id}' not registered"
                raise KeyError(msg)
            self._workers[worker_id].performance_history.append(score)

    # ── Rebalance ─────────────────────────────────────────────────────────

    def rebalance(self) -> list[tuple[str, str, str]]:
        """Propose moves ``(task_id, from_worker, to_worker)`` to even out load.

        Current heuristic: move tasks from the most-loaded worker to the
        least-loaded worker while an imbalance > 0.2 exists.
        """
        with self._lock:
            if len(self._workers) < 2:
                return []

            moves: list[tuple[str, str, str]] = []
            loads = self._sorted_loads()
            if not loads:
                return moves

            max_iterations = len(self._assignments)
            iteration = 0
            while iteration < max_iterations:
                iteration += 1
                loads = self._sorted_loads()
                lightest_id, lightest_ratio = loads[0]
                heaviest_id, heaviest_ratio = loads[-1]
                if heaviest_ratio - lightest_ratio <= 0.2:
                    break

                task_id = self._pick_task_on(heaviest_id)
                if task_id is None:
                    break

                self._assignments[task_id] = lightest_id
                hw = self._workers[heaviest_id]
                lw = self._workers[lightest_id]
                hw.current_load = max(0.0, hw.current_load - 1)
                lw.current_load += 1
                moves.append((task_id, heaviest_id, lightest_id))

            return moves

    # ── Best-N query ──────────────────────────────────────────────────────

    def get_best_workers(
        self,
        n: int,
        task_labels: dict[str, str] | None = None,
    ) -> list[str]:
        """Return up to *n* worker IDs ranked by score for given task labels."""
        task_labels = task_labels or {}
        with self._lock:
            scored = [
                (self._score_worker(w, task_labels, set()), w.worker_id)
                for w in self._workers.values()
            ]
            scored.sort(reverse=True)
            return [wid for _, wid in scored[:n]]

    # ── Internal helpers (lock already held) ──────────────────────────────

    @staticmethod
    def _labels_match(rule_labels: dict[str, str], task_labels: dict[str, str]) -> bool:
        """True if every key-value in *rule_labels* exists in *task_labels*."""
        return all(task_labels.get(k) == v for k, v in rule_labels.items())

    def _score_worker(
        self,
        worker: WorkerProfile,
        task_labels: dict[str, str],
        data_keys: set[str],
    ) -> float:
        """Composite score — caller must hold ``self._lock``."""
        rule = self._rules.get(worker.worker_id)

        # --- Affinity component ---
        affinity_score = 0.0
        weight = 0.5
        if rule is not None:
            weight = rule.weight
            match = self._labels_match(rule.labels, task_labels)
            if rule.affinity_type is AffinityType.HARD:
                affinity_score = 1.0 if match else 0.0
            elif rule.affinity_type is AffinityType.SOFT:
                affinity_score = 1.0 if match else 0.3
            elif rule.affinity_type is AffinityType.PREFERRED:
                affinity_score = 1.0 if match else 0.6
        else:
            # No rule — neutral label match based on overlap.
            if task_labels and worker.labels:
                common = sum(1 for k, v in task_labels.items() if worker.labels.get(k) == v)
                affinity_score = common / len(task_labels)
            else:
                affinity_score = 0.5

        # --- Data locality ---
        if data_keys:
            locality = len(worker.data_locality & data_keys) / len(data_keys)
        else:
            locality = 0.0

        # --- Performance ---
        if worker.performance_history:
            perf = sum(worker.performance_history) / len(worker.performance_history)
        else:
            perf = 0.5  # neutral default

        # --- Headroom ---
        load_ratio = worker.current_load / worker.capacity if worker.capacity > 0 else 1.0
        headroom = 1.0 - min(load_ratio, 1.0)

        return (
            affinity_score * weight
            + locality * _W_LOCALITY
            + perf * _W_PERFORMANCE
            + headroom * _W_HEADROOM
        )

    def _sorted_loads(self) -> list[tuple[str, float]]:
        """Return ``[(worker_id, load_ratio)]`` sorted by ratio ascending."""
        loads = []
        for wid, w in self._workers.items():
            ratio = w.current_load / w.capacity if w.capacity > 0 else 0.0
            loads.append((wid, ratio))
        loads.sort(key=lambda x: x[1])
        return loads

    def _pick_task_on(self, worker_id: str) -> str | None:
        """Return one task_id currently assigned to *worker_id*, or ``None``."""
        for tid, wid in self._assignments.items():
            if wid == worker_id:
                return tid
        return None
