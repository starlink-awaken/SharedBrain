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
---
"""

from organs.D_Genesis.organs.organ_incubator import OrganDescriptor, OrganIncubator, OrganState

__all__ = ["OrganIncubator", "OrganDescriptor", "OrganState"]
