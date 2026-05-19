from __future__ import annotations

"""
---
Type: Package
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Layer: L3
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: 'D-Genesis organs package — exports core lifecycle components.'
Tags:
- genesis
- lifecycle
Authority: organs/D-Genesis/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
from organs.D_Genesis.organs.evolution_scheduler import EvolutionScheduler, EvolutionTrigger
from organs.D_Genesis.organs.organ_incubator import OrganDescriptor, OrganIncubator, OrganState
from organs.D_Genesis.organs.queen_system import QueenSpawnResult, QueenSystem

__all__ = [
    "OrganIncubator",
    "OrganDescriptor",
    "OrganState",
    "EvolutionScheduler",
    "EvolutionTrigger",
    "QueenSystem",
    "QueenSpawnResult",
]
