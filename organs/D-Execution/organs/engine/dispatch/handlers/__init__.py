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

from .agent import AgentCallHandler
from .economy import EconomyCallHandler
from .execution import ExecutionCallHandler
from .genesis import GenesisCallHandler
from .memory import MemoryCallHandler
from .tool import ToolCallHandler

__all__ = [
    "AgentCallHandler",
    "ToolCallHandler",
    "ExecutionCallHandler",
    "EconomyCallHandler",
    "GenesisCallHandler",
    "MemoryCallHandler",
]
