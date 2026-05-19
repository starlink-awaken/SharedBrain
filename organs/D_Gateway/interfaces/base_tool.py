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
# Base Tool ≡ Tool
# 内涵 ≝ {Base, Tool}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, BaseTool)}
# 功能 ⊢ {Base_Tool, Init_Base, Validate_Tool}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P5 digital twin core loop
# ---
"""
BaseTool — abstract base class for all BOS tools.

All mail, calendar, and tasks adapters MUST inherit from BaseTool
and implement its abstract methods.  This ensures a consistent
execute/validate/get_status interface exposed via MCP.

Inherits the IBaseMembrane contract (initialize/shutdown/validate_access/get_metadata)
so tools integrate cleanly into the organ lifecycle.
"""


import logging
import time
from abc import abstractmethod
from typing import Any

from nucleus.Z_Spore.interfaces.bos_uri import BOSUri

from .tool_interface_contract import ToolConfig, ToolRequest, ToolResult, ToolStatus

_log = logging.getLogger(__name__)


class BaseTool:
    """
    Abstract base for all BOS tools.

    Subclasses must implement ``_do_execute()`` with their own logic.
    The ``execute()`` method handles timing, status tracking,
    and error wrapping automatically.
    """

    def __init__(self, config: ToolConfig | None = None) -> None:
        self._config = config or ToolConfig(name=self._tool_name())
        self._status = ToolStatus.IDLE
        self._last_duration_ms: float = 0.0

    # -------------------------------------------------------------------------
    # Identity helpers
    # -------------------------------------------------------------------------

    @classmethod
    def _tool_name(cls) -> str:
        """Subclass sets this via ``tool_name = "..."`` class attribute."""
        return cls.__name__.lower()

    def get_bos_uri(self, action: str = "default") -> BOSUri:
        """Return a BOSUri for this tool with the given action.

        Format: bos://tool/{tool_name}/{action}
        """
        return BOSUri(
            domain="tool",
            resource=self._config.name,
            action=action,
        )

    # -------------------------------------------------------------------------
    # IBaseMembrane contract
    # -------------------------------------------------------------------------

    def initialize(self) -> None:
        """Initialize the tool (e.g. open connections, load credentials)."""
        _log.info("[%s] Initializing tool", self._config.name)
        self._status = ToolStatus.IDLE

    def shutdown(self) -> None:
        """Shutdown the tool and release resources."""
        _log.info("[%s] Shutting down tool", self._config.name)
        self._status = ToolStatus.IDLE

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:  # noqa: ARG002, ARG001
        """Check whether the given operation is permitted.

        Override in subclasses for tool-specific access control.
        Default: allow if tool is enabled.
        """
        return self._config.enabled

    def get_metadata(self) -> dict[str, Any]:
        """Return tool metadata (name, version, status)."""
        return {
            "name": self._config.name,
            "enabled": self._config.enabled,
            "status": self._status.value,
            "tool_name": self._tool_name(),
            "bos_uri": self.get_bos_uri().to_canonical(),
        }

    def get_registry_info(self) -> dict[str, Any]:
        """Return registration info for the tool registry."""
        return {
            "tool_name": self._config.name,
            "namespace": self._config.mcp_namespace,
            "enabled": self._config.enabled,
            "bos_uri_base": f"bos://tool/{self._config.name}",
        }

    # -------------------------------------------------------------------------
    # Tool interface
    # -------------------------------------------------------------------------

    def validate(self, request: ToolRequest) -> tuple[bool, str | None]:
        """
        Pre-execution validation.

        Returns:
            (is_valid, error_message_or_none)

        Default implementation delegates to validate_access().
        Override for tool-specific validation logic.
        """
        if not self._config.enabled:
            return False, f"Tool '{self._config.name}' is disabled"
        if not self.validate_access(request.action, request.context):
            return False, f"Access denied for action '{request.action}'"
        return True, None

    def execute(self, request: ToolRequest) -> ToolResult:
        """
        Execute the requested tool action.

        Handles timing, status transitions, and error wrapping.
        Subclasses implement ``_do_execute()`` for actual logic.
        """
        self._status = ToolStatus.RUNNING
        start = time.perf_counter()

        valid, error_msg = self.validate(request)
        if not valid:
            self._status = ToolStatus.FAILURE
            return ToolResult(
                success=False,
                error=error_msg,
                metadata={"tool": self._config.name, "action": request.action},
                status=self._status,
            )

        try:
            result = self._do_execute(request)
            self._status = ToolStatus.SUCCESS if result.success else ToolStatus.FAILURE
            self._last_duration_ms = (time.perf_counter() - start) * 1000
            return result.with_duration(self._last_duration_ms)
        except Exception as exc:  # noqa: BLE001
            self._status = ToolStatus.FAILURE
            self._last_duration_ms = (time.perf_counter() - start) * 1000
            _log.exception("[%s] Unhandled error in execute", self._config.name)
            return ToolResult(
                success=False,
                error=str(exc),
                metadata={"tool": self._config.name, "action": request.action},
                trace_id=request.trace_id,
                status=self._status,
            )

    def get_status(self) -> ToolStatus:
        """Return the current tool status."""
        return self._status

    # -------------------------------------------------------------------------
    # Abstract
    # -------------------------------------------------------------------------

    @abstractmethod
    def _do_execute(self, request: ToolRequest) -> ToolResult:
        """
        Subclass implements the actual tool logic here.

        Must return a ToolResult.  Do NOT handle timing or status
        yourself — BaseTool.execute() wraps this.
        """
        ...


__all__ = ["BaseTool"]
