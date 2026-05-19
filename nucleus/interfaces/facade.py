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
# Facade ≡ Module
# 内涵 ≝ {Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Facade)}
# 功能 ⊢ {Init_Facade, Execute_Facade, Validate_Facade}
# =============================================================================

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

