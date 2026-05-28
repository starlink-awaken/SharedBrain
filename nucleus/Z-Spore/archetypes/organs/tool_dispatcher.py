"""

---

Type: Interface

Status: ACTIVE

Version: 1.0.0

Owner: '@Gemini-CLI'

Authority: AGENTS.md

Layer: L3

Constraint: "[!!] DISPATCHER_INTERFACE_ONLY"

Summary: 'IToolDispatcher ABC and proxy for Synapse tool invocation with EU audit logging'

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# ⚙️ 工具分发器接口 (Tool Dispatcher Interface)
# 职责: 负责物理突触工具（Synapses）的精准调用与 EU 计费审计。
import importlib
import logging
import uuid
from abc import ABC, abstractmethod
from typing import Any

_log = logging.getLogger(__name__)

__all__ = ["IToolDispatcher", "ToolDispatcherProxy"]


class IToolDispatcher(ABC):
    """Abstract base class for Synapse tool invocation and EU audit."""

    @abstractmethod
    def invoke_tool(self, tool_id: str, action: str, params: dict[str, Any]) -> dict[str, Any]:
        """物理唤起指定突触并返回执行结果"""
        ...

    @abstractmethod
    def audit_invocation(self, call_id: str) -> dict[str, Any]:
        """追溯特定工具调用的能量消耗与审计日志"""
        ...


class ToolDispatcherProxy(IToolDispatcher):
    """
    IToolDispatcher 的轻量代理实现。

    将 `invoke_tool` 委托给 D-Execution ToolDispatcher.call()；
    将审计记录维护在内存中（生产环境可替换为 SQLite 后端）。
    """

    def __init__(self, dispatcher=None):
        """
        Args:
            dispatcher: D-Execution ToolDispatcher 实例（可选，默认懒加载）。
        """
        self._dispatcher = dispatcher
        self._audit_log: dict[str, dict[str, Any]] = {}

    def _get_dispatcher(self):
        if self._dispatcher is None:
            try:
                dispatcher_module = importlib.import_module(
                    "organs.D_Execution.organs.tool_dispatcher"
                )
                self._dispatcher = dispatcher_module.ToolDispatcher()
            except ImportError as exc:
                _log.warning("ToolDispatcher unavailable, using stub: %s", exc)
                self._dispatcher = _StubDispatcher()
        return self._dispatcher

    def invoke_tool(self, tool_id: str, action: str, params: dict[str, Any]) -> dict[str, Any]:
        call_id = str(uuid.uuid4())
        _log.debug("invoke_tool call_id=%s tool=%s action=%s", call_id, tool_id, action)
        try:
            result = self._get_dispatcher().call(tool_id, action, params or {})
            self._audit_log[call_id] = {
                "call_id": call_id,
                "tool_id": tool_id,
                "action": action,
                "status": "success",
                "result": result,
            }
            return {"call_id": call_id, "status": "success", "result": result}
        except Exception as exc:  # noqa: BLE001 — calls user-registered tool handler via dispatcher; exception types cannot be narrowed
            _log.error("invoke_tool failed: %s", exc)
            self._audit_log[call_id] = {
                "call_id": call_id,
                "tool_id": tool_id,
                "action": action,
                "status": "error",
                "error": str(exc),
            }
            return {"call_id": call_id, "status": "error", "error": str(exc)}

    def audit_invocation(self, call_id: str) -> dict[str, Any]:
        entry = self._audit_log.get(call_id)
        if entry is None:
            return {"call_id": call_id, "status": "not_found"}
        return entry


class _StubDispatcher:
    """Fallback stub when D-Execution ToolDispatcher cannot be loaded."""

    def call(self, tool_id: str, action: str, params: dict) -> dict:
        return {"stub": True, "tool_id": tool_id, "action": action}
