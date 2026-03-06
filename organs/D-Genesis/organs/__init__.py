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
---
"""

from organs.D_Genesis.organs.organ_incubator import OrganDescriptor, OrganIncubator, OrganState

__all__ = ["OrganIncubator", "OrganDescriptor", "OrganState"]
