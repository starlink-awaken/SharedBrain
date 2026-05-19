from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'SubAgentRunner: Orchestrates the parallel execution of specialized sub-tasks.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sub Agent Runner ≡ Agent
# 内涵 ≝ {Sub, Agent, Runner}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SubAgentRunner)}
# 功能 ⊢ {Sub_Agent, Agent_Runner, Runner_Init}
# =============================================================================



import asyncio
import inspect
import logging
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher

_log = logging.getLogger(__name__)

class SubAgentRunner(BaseMembrane):
    """
    [TRK-030] 子智能体运行器 (SubAgentRunner)
    负责并行分发子任务，并管理其执行上下文。
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/sub_agent_runner.py")
        self.dispatcher = ToolDispatcher()

    async def run_task(
        self,
        task: dict[str, Any],
        context: dict[str, Any] | None = None,
        allowed_keys: list[str] | None = None,
    ) -> dict[str, Any]:
        """
        运行单个子任务，应用最小权限上下文。
        """
        tool_id = str(task.get("tool_id") or task.get("tool") or "").strip()
        action = task.get("action")
        params = task.get("params", {})

        if not tool_id:
            return {
                "id": task.get("id"),
                "status": "error",
                "message": "tool_id is required for sub-agent dispatch",
            }

        if not action:
            return {
                "id": task.get("id"),
                "status": "error",
                "message": "action is required for sub-agent dispatch",
            }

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
            result = self.dispatcher.call(
                tool_id,
                action,
                params,
                context=restricted_context or None,
            )
            if inspect.isawaitable(result):
                result = await result
            if restricted_context:
                if isinstance(result, dict):
                    result = {**result, "context": restricted_context}
                else:
                    result = {"result": result, "context": restricted_context}
            return {"id": task.get("id"), "status": "success", "result": result}
        except Exception as e:  # noqa: BLE001
            _log.error("❌ [SubAgentRunner] Task %s::%s failed: %s", tool_id, action, e)
            return {"id": task.get("id"), "status": "error", "message": str(e)}

    async def run_batch(
        self,
        tasks: list[dict[str, Any]],
        context: dict[str, Any] | None = None,
        allowed_keys: list[str] | None = None,
    ) -> list[dict[str, Any]]:
        """
        并行执行一批任务。
        """
        _log.info("⚡ [SubAgentRunner] Executing batch of %d tasks in parallel", len(tasks))

        coroutines = [
            self.run_task(task, context=context, allowed_keys=allowed_keys)
            for task in tasks
        ]
        results = await asyncio.gather(*coroutines, return_exceptions=True)

        return list(results)
