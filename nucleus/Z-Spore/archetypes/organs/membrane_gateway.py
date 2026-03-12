from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.1.0
Owner: '@Codex'
Authority: AGENTS.md
Layer: L3
Constraint: "[!!] OMNI_BUS_ENFORCER"
Summary: 'Thin archetype shim for the canonical Z-Spore membrane gateway'
---
"""

from nucleus.Z_Spore.engine.membrane_gateway import Gateway, MembraneGateway

__all__ = ["MembraneGateway", "Gateway"]
