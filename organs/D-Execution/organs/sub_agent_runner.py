"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'SubAgentRunner: Orchestrates the parallel execution of specialized sub-tasks.'
---
"""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher

_log = logging.getLogger(__name__)

class SubAgentRunner(BaseMembrane):
    """
    [TRK-030] 子智能体运行器 (SubAgentRunner)
    负责并行分发子任务，并管理其执行上下文。
    """

    def __init__(self):
        super().__init__(metadata_path="organs/D-Execution/organs/sub_agent_runner.py")
        self.dispatcher = ToolDispatcher()

    async def run_task(self, task: dict[str, Any], context: dict[str, Any] = None, allowed_keys: list[str] = None) -> dict[str, Any]:
        """
        运行单个子任务，应用最小权限上下文。
        """
        action = task.get("action")
        params = task.get("params", {})

        # 1. 上下文过滤 (Least Privilege)
        restricted_context = {}
        if context:
            if allowed_keys is not None:
                restricted_context = {k: v for k, v in context.items() if k in allowed_keys}
            else:
                restricted_context = dict(context)

        _log.info("🚀 [SubAgentRunner] Dispatching task: %s", action)

        try:
            # 转发至 ToolDispatcher
            result = await self.dispatcher.call(action, params, context=restricted_context)
            return {"id": task.get("id"), "status": "success", "result": result}
        except Exception as e:  # noqa: BLE001
            _log.error("❌ [SubAgentRunner] Task %s failed: %s", action, e)
            return {"id": task.get("id"), "status": "error", "message": str(e)}

    async def run_batch(self, tasks: list[dict[str, Any]], context: dict[str, Any] = None) -> list[dict[str, Any]]:
        """
        并行执行一批任务。
        """
        _log.info("⚡ [SubAgentRunner] Executing batch of %d tasks in parallel", len(tasks))

        coroutines = [self.run_task(task, context=context) for task in tasks]
        results = await asyncio.gather(*coroutines)

        return list(results)
