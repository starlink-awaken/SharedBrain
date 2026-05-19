from __future__ import annotations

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
# Governance ≡ Module
# 内涵 ≝ {Governance}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Governance)}
# 功能 ⊢ {Init_Governance, Execute_Governance, Validate_Governance}
# =============================================================================

"""
---
Type: Interface
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-31
Authority: 2
Keywords: [governance, adr, cognitive-loop, contract, compatibility]
---
D-Governance compatibility surface — re-exports the canonical Z_Spore contract.
"""


from nucleus.Z_Spore.interfaces.contracts.governance import (
    ADR_TRANSITION_MAP,
    ADR_VALID_STATUSES,
    GovernanceContract,
)

__all__ = ["ADR_TRANSITION_MAP", "ADR_VALID_STATUSES", "GovernanceContract"]
