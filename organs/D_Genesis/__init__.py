from __future__ import annotations

"""
---
Type: Package
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Layer: L3
Constraint: '[!!] REALIZED_SUBSTANCE'
Summary: 'D-Genesis domain package — 创世引导域 (Genesis Bootstrap Domain).'
Tags:
- genesis
- domain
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
from organs.D_Genesis.organs.organ_incubator import OrganDescriptor, OrganIncubator, OrganState

__all__ = ["OrganIncubator", "OrganDescriptor", "OrganState"]
