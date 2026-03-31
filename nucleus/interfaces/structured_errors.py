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

