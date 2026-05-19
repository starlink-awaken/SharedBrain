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
# Inject Personal Conflicts ≡ Module
# 内涵 ≝ {Inject, Personal, Conflicts}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, InjectPersonalConflicts)}
# 功能 ⊢ {Inject_Personal, Personal_Conflicts, Conflicts_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.inject_personal_conflicts`."""

from workflows.scenario2.inject_personal_conflicts import inject_conflicts, main

__all__ = ["inject_conflicts", "main"]


if __name__ == "__main__":
    main()
