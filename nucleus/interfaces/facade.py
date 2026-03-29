# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.facade import (  # noqa: F401
    ActionType,
    AgentCard,
    BosError,
    EntityNotFoundError,
    ErrorCatalog,
    ErrorDomain,
    ErrorSeverity,
    IBlobProvider,
    IMemory,
    IOrgan,
    IRelationalProvider,
    IRole,
    ISecurity,
    ISynapseWorker,
    IWorker,
    MessageEnvelope,
    Permission,
    Receipt,
    Role,
    SoulSchema,
    TransactionFailedError,
)

