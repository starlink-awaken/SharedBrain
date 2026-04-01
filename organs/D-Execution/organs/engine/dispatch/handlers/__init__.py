"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Domain handlers for execution dispatch.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .agent import AgentCallHandler
    from .tool import ToolCallHandler
    from .execution import ExecutionCallHandler
    from .economy import EconomyCallHandler
    from .genesis import GenesisCallHandler
    from .memory import MemoryCallHandler

__all__ = [
    "AgentCallHandler",
    "ToolCallHandler",
    "ExecutionCallHandler",
    "EconomyCallHandler",
    "GenesisCallHandler",
    "MemoryCallHandler",
]
