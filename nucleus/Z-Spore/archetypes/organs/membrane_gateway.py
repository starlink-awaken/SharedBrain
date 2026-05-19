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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Membrane Gateway ≡ Module
# 内涵 ≝ {Membrane, Gateway}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MembraneGateway)}
# 功能 ⊢ {Membrane_Gateway, Init_Membrane, Validate_Gateway}
# =============================================================================


from nucleus.Z_Spore.engine.membrane_gateway import Gateway, MembraneGateway

__all__ = ["MembraneGateway", "Gateway"]
