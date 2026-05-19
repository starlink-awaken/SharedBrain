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

"""Emergency stop and human-in-the-loop mechanisms."""

from .auto_executor import (
    AutoExecution,
    AutoExecutor,
    AutoTrigger,
    ExecutionResult,
    ExecutionStatus,
    TriggerCondition,
    TriggerType,
)
from .emergency_stop import EmergencyStop, StopEvent, StopStatus
from .human_in_the_loop import ConfirmationRequest, HITLStatus, HumanInTheLoop

__all__ = [
    "EmergencyStop",
    "StopStatus",
    "StopEvent",
    "HumanInTheLoop",
    "HITLStatus",
    "ConfirmationRequest",
    "AutoExecutor",
    "AutoExecution",
    "AutoTrigger",
    "ExecutionResult",
    "ExecutionStatus",
    "TriggerCondition",
    "TriggerType",
]
