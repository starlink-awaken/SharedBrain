from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Arena Engine ≡ Engine
# 内涵 ≝ {Arena, Engine}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ArenaEngine)}
# 功能 ⊢ {Arena_Engine, Init_Arena, Validate_Engine}
# =============================================================================

"""
arena_engine — lightweight multi-agent task arena.

Provides ArenaEngine used by organs.D_Execution.organs.agent_orchestrator.
Manages concurrent task slots for the Orchestrator-Master agent with
basic lifecycle tracking. Full implementation is in D-Execution internals;
this module provides the public interface expected by the orchestrator.
"""


import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass, field
from typing import Any, Protocol


class _FactGraphLike(Protocol):
    """Minimal protocol for FactGraph instances used by ArenaEngine."""

    def query(self, *, sub: str, pred: str) -> list[dict[str, Any]] | None: ...


@dataclass
class ArenaTask:
    task_id: str
    agent_id: str
    payload: dict[str, Any] = field(default_factory=dict)
    status: str = "pending"  # pending | running | done | failed
    created_at: float = field(default_factory=time.time)
    completed_at: float | None = None
    result: object | None = None


class ArenaEngine:
    """
    Multi-agent task arena — manages concurrent task slots.

    Used by agent_orchestrator to schedule and track sub-tasks across
    worker agents in a lightweight in-process arena.
    """

    def __init__(self, agent_id: str = "arena", max_slots: int = 32) -> None:
        self.agent_id = agent_id
        self.max_slots = max_slots
        self._tasks: dict[str, ArenaTask] = {}
        self._lock = threading.RLock()

    # ------------------------------------------------------------------
    # Task lifecycle
    # ------------------------------------------------------------------

    def submit(self, payload: dict[str, Any], agent_id: str | None = None) -> str:
        """Submit a task to the arena. Returns task_id."""
        task_id = str(uuid.uuid4())
        task = ArenaTask(
            task_id=task_id,
            agent_id=agent_id or self.agent_id,
            payload=payload,
            status="running",
        )
        with self._lock:
            self._tasks[task_id] = task
        return task_id

    def complete(self, task_id: str, result: object | None = None) -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return False
            task.status = "done"
            task.result = result
            task.completed_at = time.time()
            return True

    def fail(self, task_id: str, error: str = "") -> bool:
        with self._lock:
            task = self._tasks.get(task_id)
            if task is None:
                return False
            task.status = "failed"
            task.result = {"error": error}
            task.completed_at = time.time()
            return True

    def get(self, task_id: str) -> ArenaTask | None:
        with self._lock:
            return self._tasks.get(task_id)

    def list_active(self) -> list[ArenaTask]:
        with self._lock:
            return [t for t in self._tasks.values() if t.status == "running"]

    def stats(self) -> dict[str, int | str]:
        with self._lock:
            statuses: dict[str, int] = {}
            for t in self._tasks.values():
                statuses[t.status] = statuses.get(t.status, 0) + 1
            return {
                "agent_id": self.agent_id,
                "total": len(self._tasks),
                "max_slots": self.max_slots,
                **statuses,
            }

    def clear_completed(self) -> int:
        with self._lock:
            done_ids = [tid for tid, t in self._tasks.items() if t.status in ("done", "failed")]
            for tid in done_ids:
                del self._tasks[tid]
            return len(done_ids)

    # ------------------------------------------------------------------
    # Final review — holographic quality assessment
    # ------------------------------------------------------------------

    def _get_fact_graph(self) -> _FactGraphLike | None:
        """Hook for injecting a FactGraph in tests. Override or monkey-patch."""
        try:
            from organs.D_Memory.organs.fact_graph import FactGraph

            return FactGraph()
        except ImportError:
            try:
                from fact_graph import FactGraph  # fallback when on sys.path

                return FactGraph()
            except ImportError:
                return None

    def perform_final_review(self, vision_id: str) -> dict:
        """
        Perform final holographic review for a completed vision.

        Queries the FactGraph for artifacts and experiences linked to
        vision_id, computes a holographic score, and returns a report dict.

        Returns:
            {
                "vision_id": str,
                "metrics": {
                    "artifact_count": int,
                    "experience_count": int,
                    "holographic_score": float,
                }
            }
        """
        artifact_count = 0
        experience_count = 0

        try:
            fg = self._get_fact_graph()
            if fg is not None:
                # Count artifacts produced by this vision
                artifacts = fg.query(sub=vision_id, pred="produces")
                artifact_count = len(artifacts) if artifacts else 0

                # Count experiences learned from tasks linked to this vision
                tasks = fg.query(sub=vision_id, pred="has_task")
                for task_row in tasks or []:
                    task_id = task_row.get("obj") if isinstance(task_row, dict) else None
                    if task_id:
                        exps = fg.query(sub=task_id, pred="learned")
                        experience_count += len(exps) if exps else 0
        except (sqlite3.Error, OSError, ValueError):
            pass

        # Holographic score: weighted sum (artifacts weighted higher)
        holographic_score = float(artifact_count * 2.0 + experience_count * 1.5)

        return {
            "vision_id": vision_id,
            "metrics": {
                "artifact_count": artifact_count,
                "experience_count": experience_count,
                "holographic_score": holographic_score,
            },
        }
