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
# Tool Interface Contract ≡ Tool
# 内涵 ≝ {Tool, Interface, Contract}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ToolInterfaceContract)}
# 功能 ⊢ {Tool_Interface, Interface_Contract, Contract_Init}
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
Tool Interface Contract — shared types for all BOS tools.

Provides Pydantic models used by BaseTool subclasses (mail, calendar, tasks)
and consumed by the MCP server in organs/D-Gateway/organs/mcp_tools.py.

BOS-URI scheme: bos://tool/{name}/{action}
"""


import uuid
from enum import StrEnum

from pydantic import BaseModel, Field


class ToolStatus(StrEnum):
    """Enumeration of possible tool execution states."""

    IDLE = "idle"
    RUNNING = "running"
    SUCCESS = "success"
    FAILURE = "failure"
    UNKNOWN = "unknown"


class ToolConfig(BaseModel):
    """Configuration for a single BOS tool instance."""

    name: str = Field(..., description="Unique tool identifier, e.g. 'mail', 'calendar'")
    enabled: bool = Field(default=True, description="Whether the tool is active")
    timeout_seconds: float = Field(default=30.0, ge=0, description="Per-call timeout in seconds")
    retry_policy: dict[str, int | float] = Field(
        default_factory=lambda: {"max_attempts": 1, "backoff_base": 1.0},
        description="Retry configuration with max_attempts and backoff_base",
    )
    mcp_namespace: str = Field(
        default="dt",
        description="MCP tool namespace this tool registers under",
    )


class ToolRequest(BaseModel):
    """Incoming request passed to BaseTool.execute()."""

    tool_name: str = Field(..., description="Name of the tool to invoke")
    action: str = Field(default="default", description="Semantic action within the tool")
    params: dict = Field(default_factory=dict, description="Action-specific parameters")
    context: dict = Field(default_factory=dict, description="Execution context (auth, trace, etc.)")
    trace_id: str = Field(default_factory=lambda: uuid.uuid4().hex, description="Full链路 trace ID")

    def get_bos_uri(self, base_resource: str | None = None) -> str:
        """Return the canonical BOS-URI for this request."""
        resource = base_resource or self.tool_name
        return f"bos://tool/{resource}/{self.action}"


class ToolResult(BaseModel):
    """Standard result returned by BaseTool.execute()."""

    success: bool = Field(..., description="Whether the tool call succeeded")
    data: dict | list | str | None = Field(default=None, description="Payload on success")
    error: str | None = Field(default=None, description="Error message on failure")
    metadata: dict = Field(
        default_factory=dict,
        description="Auxiliary metadata (duration_ms, record_count, etc.)",
    )
    trace_id: str = Field(default_factory=lambda: uuid.uuid4().hex, description="Correlated trace ID")
    status: ToolStatus = Field(default=ToolStatus.UNKNOWN, description="Tool execution status")

    def with_duration(self, ms: float) -> ToolResult:
        """Return a copy with duration_ms added to metadata."""
        meta = dict(self.metadata)
        meta["duration_ms"] = round(ms, 3)
        return ToolResult(
            success=self.success,
            data=self.data,
            error=self.error,
            metadata=meta,
            trace_id=self.trace_id,
            status=self.status,
        )


__all__ = [
    "ToolStatus",
    "ToolConfig",
    "ToolRequest",
    "ToolResult",
]
