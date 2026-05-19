from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: Worker Management for ArterialOrchestrator
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Worker Manager ≡ Worker
# 内涵 ≝ {Worker, Manager}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerManager)}
# 功能 ⊢ {Worker_Manager, Init_Worker, Validate_Manager}
# =============================================================================



import logging
from typing import Protocol

_log = logging.getLogger(__name__)


class _DispatcherLike(Protocol):
    def recruit_symphony_master(self, vision_id: str) -> str | None: ...
    def resolve_target(self, task_id: str, capability: str) -> str | None: ...
    async def send_single_task(self, tid: str, summary: str, cap: str) -> bool: ...
    async def dispatch_tasks(self, vision_id: str) -> None: ...
    def dispatch_to_swarm(
        self,
        task_prompt: str,
        capability: str = "*",
        eu_budget: float = 1.0,
        soul_context: dict[str, object] | None = None,
    ) -> object: ...
    def get_swarm_results(self, worker_id: str) -> object: ...
    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> object: ...
    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> object: ...


class WorkerManager:
    """Handles worker recruitment, task dispatching, and swarm coordination."""

    def __init__(self, dispatcher: _DispatcherLike) -> None:
        self._dispatcher = dispatcher

    def recruit_master(self, vision_id: str) -> str | None:
        return self._dispatcher.recruit_symphony_master(vision_id)

    def resolve_target(self, task_id: str, capability: str) -> str | None:
        return self._dispatcher.resolve_target(task_id, capability)

    async def send_task(self, tid: str, summary: str, cap: str) -> bool:
        return await self._dispatcher.send_single_task(tid, summary, cap)

    async def dispatch_tasks(self, vision_id: str) -> None:
        await self._dispatcher.dispatch_tasks(vision_id)

    def dispatch_to_swarm(
        self,
        task_prompt: str,
        capability: str = "*",
        eu_budget: float = 1.0,
        soul_context: dict[str, object] | None = None,
    ) -> object:
        return self._dispatcher.dispatch_to_swarm(
            task_prompt,
            capability,
            eu_budget,
            soul_context=soul_context,
        )

    def get_results(self, worker_id: str) -> object:
        return self._dispatcher.get_swarm_results(worker_id)

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> object:
        return self._dispatcher.wait_for_swarm(worker_id, timeout_s)

    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> object:
        return self._dispatcher.aggregate_results(worker_ids, task_id)
