from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Organ Protocol ≡ Module
# 内涵 ≝ {Organ, Protocol}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, OrganProtocol)}
# 功能 ⊢ {Organ_Protocol, Init_Organ, Validate_Protocol}
# =============================================================================

# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---
"""Thin shim — sanctioned Z-Spore facade for the IOrgan lifecycle contract."""


from ..interfaces.facade import IOrgan as IOrgan  # Migrated to relative import (Phase 4)

__all__ = ["IOrgan"]
