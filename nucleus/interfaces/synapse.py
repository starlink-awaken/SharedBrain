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
# Synapse ≡ Module
# 内涵 ≝ {Synapse}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Synapse)}
# 功能 ⊢ {Init_Synapse, Execute_Synapse, Validate_Synapse}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.synapse import (  # noqa: F401
    VALID_TYPES,
    AgentCard,
    ISynapseWorker,
    MessageEnvelope,
    Receipt,
)

