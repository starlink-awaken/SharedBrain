from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Predictive Load Balancer ≡ Module
# 内涵 ≝ {Predictive, Load, Balancer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PredictiveLoadBalancer)}
# 功能 ⊢ {Predictive_Load, Load_Balancer, Balancer_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

from collections import defaultdict
from dataclasses import dataclass

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")


@dataclass
class WorkerLoad:
    """Snapshot of a worker's current load state."""
    worker_id: str
    current_tasks: int
    capacity: int
    avg_latency_ms: float
    health: str = "healthy"


class LoadBalancer(BaseMembrane):
    """Predictive load balancer that assigns tasks to the least-loaded healthy worker.

    Tracks worker metrics, detects hotspots (>80% utilization), suggests
    rebalancing moves, and predicts future capacity based on historical trends.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/predictive_load_balancer.py")
        self._workers: dict[str, WorkerLoad] = {}
        self._assignments: dict[str, str] = {}  # task_id -> worker_id
        self._history: dict[str, list[float]] = defaultdict(list)  # worker_id -> latency samples

    def register_worker(self, worker: WorkerLoad) -> None:
        """Register a worker with the balancer."""
        self._workers[worker.worker_id] = worker

    def unregister_worker(self, worker_id: str) -> None:
        """Remove a worker from the balancer."""
        self._workers.pop(worker_id, None)
        tasks_to_remove = [t for t, w in self._assignments.items() if w == worker_id]
        for t in tasks_to_remove:
            del self._assignments[t]

    def assign_task(self, task_id: str) -> str:
        """Assign a task to the worker with best available capacity.

        Selection criteria: healthy → lowest utilization → lowest avg latency.
        Raises RuntimeError if no healthy workers with spare capacity.
        """
        candidates = [
            w for w in self._workers.values()
            if w.health == "healthy" and w.current_tasks < w.capacity
        ]
        if not candidates:
            raise RuntimeError("No healthy workers with available capacity")

        best = min(
            candidates,
            key=lambda w: (w.current_tasks / max(w.capacity, 1), w.avg_latency_ms),
        )
        best.current_tasks += 1
        self._assignments[task_id] = best.worker_id
        return best.worker_id

    def report_completion(self, worker_id: str, task_id: str, latency_ms: float) -> None:
        """Report that a worker completed a task; update its metrics."""
        if worker_id in self._workers:
            worker = self._workers[worker_id]
            worker.current_tasks = max(0, worker.current_tasks - 1)
            self._history[worker_id].append(latency_ms)
            n = len(self._history[worker_id])
            worker.avg_latency_ms = sum(self._history[worker_id]) / n
        self._assignments.pop(task_id, None)

    def get_hotspots(self) -> list[str]:
        """Return worker IDs that are above 80% capacity utilization."""
        return [
            w.worker_id for w in self._workers.values()
            if w.capacity > 0 and (w.current_tasks / w.capacity) > 0.8
        ]

    def rebalance(self) -> list[tuple[str, str, str]]:
        """Suggest rebalancing moves: (task_id, from_worker, to_worker).

        Moves tasks from overloaded workers to underloaded ones.
        """
        moves: list[tuple[str, str, str]] = []
        hotspots = set(self.get_hotspots())
        if not hotspots:
            return moves

        underloaded = [
            w for w in self._workers.values()
            if w.health == "healthy"
            and w.worker_id not in hotspots
            and w.current_tasks < w.capacity * 0.5
        ]
        if not underloaded:
            return moves

        for task_id, worker_id in list(self._assignments.items()):
            if worker_id not in hotspots:
                continue
            if not underloaded:
                break
            target = min(underloaded, key=lambda w: w.current_tasks / max(w.capacity, 1))
            moves.append((task_id, worker_id, target.worker_id))
            # Simulate the move
            if worker_id in self._workers:
                self._workers[worker_id].current_tasks = max(0, self._workers[worker_id].current_tasks - 1)
            target.current_tasks += 1
            self._assignments[task_id] = target.worker_id
            if target.current_tasks >= target.capacity * 0.5:
                underloaded.remove(target)

        return moves

    def predict_capacity(self, worker_id: str, horizon_tasks: int = 10) -> float:
        """Predict the utilization ratio after adding horizon_tasks more tasks.

        Returns a float in [0.0, ...] where 1.0 = fully loaded.
        """
        worker = self._workers.get(worker_id)
        if worker is None:
            raise KeyError(f"Worker '{worker_id}' not found")
        projected = worker.current_tasks + horizon_tasks
        return projected / max(worker.capacity, 1)
