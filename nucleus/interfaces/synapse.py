# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.synapse import (  # noqa: F401
    ISynapseWorker,
    AgentCard,
    MessageEnvelope,
    Receipt,
    VALID_TYPES,
)

