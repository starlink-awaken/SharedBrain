# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P5 digital twin core loop
# ---
"""Compatibility façade for the TasksTool public interface."""

from __future__ import annotations

from ..tool_interface_contract import ToolConfig, ToolRequest, ToolResult, ToolStatus
from ._tasks_tool import Task, TaskPriority, TaskStatusEnum, TasksTool, tool_tasks_handler

__all__ = [
    "TasksTool",
    "Task",
    "TaskPriority",
    "TaskStatusEnum",
    "tool_tasks_handler",
    "ToolRequest",
    "ToolConfig",
    "ToolResult",
    "ToolStatus",
]
