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
# Swarm Dispatcher ≡ Module
# 内涵 ≝ {Swarm, Dispatcher}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SwarmDispatcher)}
# 功能 ⊢ {Swarm_Dispatcher, Init_Swarm, Validate_Dispatcher}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import threading
import time
from dataclasses import dataclass, field
from enum import Enum


class SwarmTaskStatus(Enum):
    PENDING = "pending"
    CLAIMED = "claimed"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class SwarmTask:
    task_id: str
    command: str
    priority: int = 5
    estimated_eu: float = 1.0
    required_capabilities: list[str] = field(default_factory=list)
    status: SwarmTaskStatus = SwarmTaskStatus.PENDING
    claimed_by: str | None = None
    created_at: float = field(default_factory=time.time)
    completed_at: float | None = None
    result: dict | None = None


@dataclass
class SwarmNode:
    node_id: str
    capabilities: list[str] = field(default_factory=list)
    load: float = 0.0
    max_load: float = 10.0
    available: bool = True


class SwarmDispatcher:
    """Decentralized task dispatcher for swarm coordination."""

    def __init__(self, node_id: str) -> None:
        self._node_id = node_id
        self._tasks: dict[str, SwarmTask] = {}
        self._nodes: dict[str, SwarmNode] = {}
        self._lock = threading.Lock()
        # Register self
        self._nodes[node_id] = SwarmNode(node_id=node_id)

    @property
    def node_id(self) -> str:
        return self._node_id

    def register_node(self, node: SwarmNode) -> None:
        with self._lock:
            self._nodes[node.node_id] = node

    def unregister_node(self, node_id: str) -> bool:
        with self._lock:
            return self._nodes.pop(node_id, None) is not None

    def submit_task(self, task: SwarmTask) -> str:
        with self._lock:
            self._tasks[task.task_id] = task
            return task.task_id

    def claim_task(self, task_id: str, node_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None or task.status != SwarmTaskStatus.PENDING:
                return False
            node = self._nodes.get(node_id)
            if node is None or not node.available:
                return False
            if node.load >= node.max_load:
                return False
            # Check capability match
            if task.required_capabilities:
                if not set(task.required_capabilities).issubset(set(node.capabilities)):
                    return False
            task.status = SwarmTaskStatus.CLAIMED
            task.claimed_by = node_id
            node.load += task.estimated_eu
            return True

    def complete_task(self, task_id: str, result: dict | None = None) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None or task.status not in (
                SwarmTaskStatus.CLAIMED,
                SwarmTaskStatus.RUNNING,
            ):
                return False
            task.status = SwarmTaskStatus.COMPLETED
            task.completed_at = time.time()
            task.result = result
            # Reduce node load
            if task.claimed_by and task.claimed_by in self._nodes:
                self._nodes[task.claimed_by].load = max(
                    0, self._nodes[task.claimed_by].load - task.estimated_eu
                )
            return True

    def fail_task(self, task_id: str, error: str = "") -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return False
            task.status = SwarmTaskStatus.FAILED
            task.result = {"error": error}
            if task.claimed_by and task.claimed_by in self._nodes:
                self._nodes[task.claimed_by].load = max(
                    0, self._nodes[task.claimed_by].load - task.estimated_eu
                )
            return True

    def find_best_node(self, task: SwarmTask) -> str | None:
        with self._lock:
            candidates = []
            for node in self._nodes.values():
                if not node.available or node.load >= node.max_load:
                    continue
                if task.required_capabilities:
                    if not set(task.required_capabilities).issubset(set(node.capabilities)):
                        continue
                candidates.append(node)
            if not candidates:
                return None
            # Pick lowest load
            return min(candidates, key=lambda n: n.load).node_id

    def get_pending_tasks(self) -> list[SwarmTask]:
        with self._lock:
            return [t for t in self._tasks.values() if t.status == SwarmTaskStatus.PENDING]

    def get_node_tasks(self, node_id: str) -> list[SwarmTask]:
        with self._lock:
            return [t for t in self._tasks.values() if t.claimed_by == node_id]

    def auto_dispatch(self) -> int:
        """Auto-dispatch pending tasks to best available nodes. Returns count dispatched."""
        dispatched = 0
        pending = self.get_pending_tasks()
        for task in sorted(pending, key=lambda t: t.priority):
            best = self.find_best_node(task)
            if best and self.claim_task(task.task_id, best):
                dispatched += 1
        return dispatched

    def get_stats(self) -> dict:
        with self._lock:
            statuses = {}
            for t in self._tasks.values():
                s = t.status.value
                statuses[s] = statuses.get(s, 0) + 1
            return {
                "total_tasks": len(self._tasks),
                "total_nodes": len(self._nodes),
                "by_status": statuses,
            }
