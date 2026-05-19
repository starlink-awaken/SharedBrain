"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Structured Errors ≡ Module
# 内涵 ≝ {Structured, Errors}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StructuredErrors)}
# 功能 ⊢ {Structured_Errors, Init_Structured, Validate_Errors}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.structured_errors import (  # noqa: F401
    BOSError,
    ErrorCode,
    FederationError,
    NotFoundError,
    PluginError,
    QuotaExceededBOSError,
    RoleAssignmentError,
    StructuredError,
    WorkerError,
    WorkerExecutionError,
    WorkerNotFoundError,
    WorkerTimeoutError,
)

