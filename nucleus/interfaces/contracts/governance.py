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

from __future__ import annotations

from nucleus.Z_Spore.interfaces.contracts.governance import (
    ADR_TRANSITION_MAP,
    ADR_VALID_STATUSES,
    GovernanceContract,
)

__all__ = ["ADR_TRANSITION_MAP", "ADR_VALID_STATUSES", "GovernanceContract"]
