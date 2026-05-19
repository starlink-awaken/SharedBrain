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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
Execution dispatch module: Command pattern, DomainRouter, and domain handlers.

Exports:
    Command, CommandRegistry, get_registry  - Command pattern
    DomainHandler, DomainRouter              - Routing abstractions
    AgentCallHandler, ToolCallHandler, ExecutionCallHandler,
    EconomyCallHandler, GenesisCallHandler, MemoryCallHandler  - Domain handlers
"""


from .command import Command, CommandRegistry, get_registry
from .domain_router import DomainHandler, DomainRouter
from .handlers import (
    AgentCallHandler,
    EconomyCallHandler,
    ExecutionCallHandler,
    GenesisCallHandler,
    MemoryCallHandler,
    ToolCallHandler,
)

__all__ = [
    # Command pattern
    "Command",
    "CommandRegistry",
    "get_registry",
    # Routing
    "DomainHandler",
    "DomainRouter",
    # Domain handlers
    "AgentCallHandler",
    "ToolCallHandler",
    "ExecutionCallHandler",
    "EconomyCallHandler",
    "GenesisCallHandler",
    "MemoryCallHandler",
]
