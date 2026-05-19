from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Eternal Pulse ≡ Module
# 内涵 ≝ {Eternal, Pulse}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EternalPulse)}
# 功能 ⊢ {Eternal_Pulse, Init_Eternal, Validate_Pulse}
# =============================================================================



import importlib
import logging
from typing import Any

_log = logging.getLogger(__name__)


def _get_coordinator():
    """Lazy-load Coordinator from D-Execution (ARCH-02 compliant)."""
    try:
        mod = importlib.import_module("organs.D_Execution.organs.execution_coordinator")
        return mod.Coordinator
    except (ImportError, AttributeError):
        _log.debug("D-Execution Coordinator unavailable — pulse_spawn/pulse_remember disabled")
        return None


def _get_trace_analyzer():
    """Lazy-load trace_analyzer from D-Immunity."""
    try:
        mod = importlib.import_module("organs.D_Immunity.organs.trace_analyzer")
        return mod.analyzer
    except (ImportError, AttributeError):
        _log.debug("D-Immunity trace_analyzer unavailable — pulse_is_shielded disabled")
        return None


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
        coordinator_cls = _get_coordinator()
        if coordinator_cls is None:
            return {"status": "unavailable", "reason": "D-Execution not loaded"}
        params = {"intent": intent, "parent_id": getattr(self, "organ_id", "UNKNOWN")}
        params.update(kwargs)
        return await coordinator_cls.call("bos://execution/task/spawn", params)

    async def pulse_remember(self, key: str, value: str, **kwargs) -> dict[str, Any]:
        """[Consistency] 带冲突检测的记忆存储。"""
        coordinator_cls = _get_coordinator()
        if coordinator_cls is None:
            return {"status": "unavailable", "reason": "D-Execution not loaded"}
        params = {"key": key, "value": value}
        params.update(kwargs)
        return await coordinator_cls.call("bos://memory/write", params)

    def pulse_is_shielded(self) -> bool:
        """[Immunity] 检查当前 Trace 是否被熔断。"""
        trace_id = self.pulse_trace_id()
        if not trace_id:
            return False
        analyzer = _get_trace_analyzer()
        if analyzer is None:
            return False
        return analyzer.is_quarantined(trace_id)
