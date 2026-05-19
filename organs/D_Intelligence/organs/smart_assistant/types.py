from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Intelligence
Status: ACTIVE
Version: 1.0.0
Summary: Shared type definitions for Smart Assistant
Authority: D-Intelligence/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Types ≡ Module
# 内涵 ≝ {Types}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Types)}
# 功能 ⊢ {Init_Types, Execute_Types, Validate_Types}
# =============================================================================



from enum import Enum, auto


class CommandType(Enum):
    """Command types supported by the assistant."""
    QUERY = auto()      # Information retrieval
    ACTION = auto()     # Execute action
    CONFIG = auto()     # Configuration changes
    STATUS = auto()     # System status check
    HELP = auto()       # Help request
    GREETING = auto()   # Greeting
    UNKNOWN = auto()    # Unknown intent
