from __future__ import annotations

"""
---
Type: Gene
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
import logging

"""
Membrane 模块初始化
"""

from .audit_logger import AuditEvent, AuditEventType, AuditLogger
from .exceptions import (
    AccessDeniedError,
    ConstraintViolationError,
    InvalidSpecError,
    MembraneException,
    MembraneViolationError,
    ResourceLimitExceededError,
    TriggerExecutionError,
)
from .membrane_validator import MembraneValidator
from .models import (
    Constraint,
    ConstraintType,
    MembraneSpec,
    Operation,
    Trigger,
    TriggerType,
    ValidationResult,
)
from .trigger_engine import HookPhase, TriggerEngine

_log = logging.getLogger(__name__)

__all__ = [
    # Models
    "Constraint",
    "ConstraintType",
    "Trigger",
    "TriggerType",
    "MembraneSpec",
    "ValidationResult",
    "Operation",
    # Exceptions
    "MembraneException",
    "MembraneViolationError",
    "ConstraintViolationError",
    "TriggerExecutionError",
    "InvalidSpecError",
    "AccessDeniedError",
    "ResourceLimitExceededError",
    # Core
    "MembraneValidator",
    "TriggerEngine",
    "HookPhase",
    "AuditLogger",
    "AuditEvent",
    "AuditEventType",
]
