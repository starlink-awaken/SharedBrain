from __future__ import annotations

"""
---
Type: Package
Status: ACTIVE
Version: 1.0.0
Owner: '@Team-Alpha'
Layer: L3
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: 'Instance reproduction organs — meta-reproduction capability for B-OS.'
Tags:
- reproduction
- instances
- meta-genesis
Authority: MASTER-BLUEPRINT.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



from organs.D_Genesis.organs.instances.config_loader import ConfigLoader
from organs.D_Genesis.organs.instances.config_loader import TemplateNotFoundError
from organs.D_Genesis.organs.instances.instance_incubator import (
    InstanceIncubator,
    SpawnResult,
)

__all__ = [
    "InstanceIncubator",
    "SpawnResult",
    "TemplateNotFoundError",
    "ConfigLoader",
]
