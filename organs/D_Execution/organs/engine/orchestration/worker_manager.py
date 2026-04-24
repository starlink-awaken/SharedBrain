"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: Worker Management for ArterialOrchestrator
---
"""

from __future__ import annotations
import logging
import uuid
from typing import Any

_log = logging.getLogger(__name__)

class WorkerManager:
    """Handles worker recruitment, task dispatching, and swarm coordination."""

    def __init__(self, dispatcher: Any):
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
        soul_context: dict[str, Any] | None = None,
    ) -> Any:
        return self._dispatcher.dispatch_to_swarm(
            task_prompt,
            capability,
            eu_budget,
            soul_context=soul_context,
        )

    def get_results(self, worker_id: str) -> Any:
        return self._dispatcher.get_swarm_results(worker_id)

    def wait_for_swarm(self, worker_id: str, timeout_s: float = 30.0) -> Any:
        return self._dispatcher.wait_for_swarm(worker_id, timeout_s)

    def aggregate_results(self, worker_ids: list[str], task_id: str = "") -> Any:
        return self._dispatcher.aggregate_results(worker_ids, task_id)
