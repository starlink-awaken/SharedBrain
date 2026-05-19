from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
import logging

from .models import (
    Action,
    ConstraintType,
    Rule,
    RuleLayer,
    RuleViolation,
    ValidationResult,
    ViolationSeverity,
)

_log = logging.getLogger(__name__)

__all__ = [
    "Rule",
    "RuleLayer",
    "ConstraintType",
    "ViolationSeverity",
    "RuleViolation",
    "ValidationResult",
    "Action",
    "RuleEngine",
    "ViolationLogger",
    "SignatureValidator",
]
