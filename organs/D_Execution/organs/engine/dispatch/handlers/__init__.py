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
Domain handlers for execution dispatch.
"""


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
