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
# Tasks Tool ≡ Tool
# 内涵 ≝ {Tasks, Tool}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TasksTool)}
# 功能 ⊢ {Tasks_Tool, Init_Tasks, Validate_Tool}
# =============================================================================

# ---
# domain: D-Gateway
# layer: interfaces/tools
# status: active
# version: 1.0.0
# owner: '@Prime'
# authority: P5 digital twin core loop
# ---
"""Compatibility façade for the TasksTool public interface."""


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
