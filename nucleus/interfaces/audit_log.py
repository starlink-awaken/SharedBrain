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
# Audit Log ≡ Module
# 内涵 ≝ {Audit, Log}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AuditLog)}
# 功能 ⊢ {Audit_Log, Init_Audit, Validate_Log}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.audit_log import (  # noqa: F401
    HAS_DI_CONTAINER,
    AuditEvent,
    AuditLog,
    get_audit_log,
)

