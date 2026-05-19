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
# Ego Task Bridge ≡ Module
# 内涵 ≝ {Ego, Task, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EgoTaskBridge)}
# 功能 ⊢ {Ego_Task, Task_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import threading
import time
import uuid
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class AutonomousTask:
    task_id: str
    source: str = "ego_engine"
    interest: str = ""
    priority: int = 5
    description: str = ""
    estimated_cost: float = 1.0
    created_at: float = field(default_factory=time.time)
    status: str = "pending"


class EgoTaskBridge:
    def __init__(self, max_queue_size: int = 100, budget_limit: float = 100.0) -> None:
        self._task_queue: list[AutonomousTask] = []
        self._submitted: dict[str, AutonomousTask] = {}
        self._budget_used: float = 0.0
        self._budget_limit: float = budget_limit
        self._max_queue_size: int = max_queue_size
        self._lock = threading.Lock()
        self._interest_index: int = 0

    def _reserved_budget(self) -> float:
        """Total cost of pending (not yet submitted) tasks."""
        return sum(t.estimated_cost for t in self._task_queue)

    def propose_task(
        self,
        interest: str,
        description: str,
        priority: int = 5,
        estimated_cost: float = 1.0,
    ) -> AutonomousTask:
        task = AutonomousTask(
            task_id=uuid.uuid4().hex[:12],
            interest=interest,
            priority=priority,
            description=description,
            estimated_cost=estimated_cost,
        )
        with self._lock:
            total_committed = self._budget_used + self._reserved_budget() + estimated_cost
            if total_committed > self._budget_limit:
                msg = f"Budget exceeded: used={self._budget_used}, cost={estimated_cost}, limit={self._budget_limit}"
                raise ValueError(msg)
            if len(self._task_queue) >= self._max_queue_size:
                msg = f"Queue full: {len(self._task_queue)}/{self._max_queue_size}"
                raise ValueError(msg)
            self._task_queue.append(task)
            self._task_queue.sort(key=lambda t: t.priority, reverse=True)
        return task

    def get_next_task(self) -> AutonomousTask | None:
        with self._lock:
            if not self._task_queue:
                return None
            return self._task_queue.pop(0)

    def submit_task(self, task_id: str) -> bool:
        with self._lock:
            task = None
            for i, t in enumerate(self._task_queue):
                if t.task_id == task_id:
                    task = self._task_queue.pop(i)
                    break
            if task is None:
                return False
            task.status = "submitted"
            self._budget_used += task.estimated_cost
            self._submitted[task_id] = task
        return True

    def complete_task(self, task_id: str, success: bool) -> bool:
        with self._lock:
            task = self._submitted.get(task_id)
            if task is None:
                return False
            if success:
                task.status = "completed"
            else:
                task.status = "failed"
                refund = task.estimated_cost * 0.5
                self._budget_used -= refund
        return True

    def get_pending_tasks(self) -> list[AutonomousTask]:
        with self._lock:
            return list(self._task_queue)

    def get_submitted_tasks(self) -> list[AutonomousTask]:
        with self._lock:
            return list(self._submitted.values())

    def get_budget_remaining(self) -> float:
        with self._lock:
            return self._budget_limit - self._budget_used

    def reset_budget(self, new_limit: float | None = None) -> None:
        with self._lock:
            self._budget_used = 0.0
            if new_limit is not None:
                self._budget_limit = new_limit

    def should_explore(self, idle_seconds: float, boredom_threshold: float = 3600.0) -> bool:
        return idle_seconds > boredom_threshold

    def generate_exploration_task(self, interests: list[str]) -> AutonomousTask:
        if not interests:
            msg = "No interests provided"
            raise ValueError(msg)
        with self._lock:
            idx = self._interest_index % len(interests)
            self._interest_index += 1
        chosen = interests[idx]
        return self.propose_task(
            interest=chosen,
            description=f"Autonomous exploration: {chosen}",
            priority=3,
            estimated_cost=1.0,
        )

    def get_stats(self) -> dict:
        with self._lock:
            completed = sum(1 for t in self._submitted.values() if t.status == "completed")
            failed = sum(1 for t in self._submitted.values() if t.status == "failed")
            return {
                "pending": len(self._task_queue),
                "submitted": len(self._submitted),
                "completed": completed,
                "failed": failed,
                "budget_used": self._budget_used,
                "budget_remaining": self._budget_limit - self._budget_used,
            }
