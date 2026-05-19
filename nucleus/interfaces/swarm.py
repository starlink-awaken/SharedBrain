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
# Swarm ≡ Module
# 内涵 ≝ {Swarm}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Swarm)}
# 功能 ⊢ {Init_Swarm, Execute_Swarm, Validate_Swarm}
# =============================================================================

# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.swarm import (  # noqa: F401
    CrystalProposal,
    ICrystallizationEngine,
    IMetabolicMonitor,
    INectarEngine,
    ISwarmLifecycle,
    MetabolicReport,
    TaskResult,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)

