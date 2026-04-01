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

