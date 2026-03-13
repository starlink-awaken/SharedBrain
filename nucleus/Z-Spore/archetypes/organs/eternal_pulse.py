"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
--- 
"""
from __future__ import annotations

import logging
from typing import Any

_log = logging.getLogger(__name__)

class PulseMixin:
    """
    [Archetype] Eternal Pulse Mixin (RFC-001/002/003/004).
    为 Organ 提供全链路追踪、弹性编排、认知一致性和免疫屏蔽能力。
    """

    def pulse_trace_id(self) -> str | None:
        """获取当前活跃的追踪 ID。"""
        from nucleus.Z_Spore.init.base_membrane import _TRACE_CONTEXT
        ctx = _TRACE_CONTEXT.get()
        return ctx.get("trace_id") if ctx else None

    async def pulse_spawn(self, intent: str, **kwargs) -> dict[str, Any]:
        """[Resilience] 启动一个嵌套子任务。"""
        from organs.D_Execution.organs.execution_coordinator import Coordinator
        params = {"intent": intent, "parent_id": getattr(self, "organ_id", "UNKNOWN")}
        params.update(kwargs)
        return await Coordinator.call("bos://execution/task/spawn", params)

    async def pulse_remember(self, key: str, value: str, **kwargs) -> dict[str, Any]:
        """[Consistency] 带冲突检测的记忆存储。"""
        from organs.D_Execution.organs.execution_coordinator import Coordinator
        params = {"key": key, "value": value}
        params.update(kwargs)
        return await Coordinator.call("bos://memory/write", params)

    def pulse_is_shielded(self) -> bool:
        """[Immunity] 检查当前 Trace 是否被熔断。"""
        trace_id = self.pulse_trace_id()
        if not trace_id:
            return False
        try:
            from organs.D_Immunity.organs.trace_analyzer import analyzer
            return analyzer.is_quarantined(trace_id)
        except ImportError:
            return False
