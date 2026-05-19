from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Architecture Waivers ≡ Module
# 内涵 ≝ {Architecture, Waivers}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, ArchitectureWaivers)}
# 功能 ⊢ {Architecture_Waivers, Init_Architecture, Validate_Waivers}
# =============================================================================

# ---
# domain: shared-brain-bos
# layer: tests
# status: active
# ---

# Phase A architecture guardrails freeze the *currently reviewed* legacy debt so
# new violations fail fast while historical issues remain explicit and auditable.
# Only add entries here for pre-existing violations that have been reviewed and
# intentionally tracked; remove entries as debt is fixed.

KERNEL_TO_ORGAN_IMPORT_WAIVERS = frozenset()

CROSS_ORGAN_DEEP_IMPORT_WAIVERS = frozenset()

INTERFACE_LAYER_PENETRATION_WAIVERS = frozenset()
