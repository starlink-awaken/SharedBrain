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
# Detect Conflicts ≡ Module
# 内涵 ≝ {Detect, Conflicts}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, DetectConflicts)}
# 功能 ⊢ {Detect_Conflicts, Init_Detect, Validate_Conflicts}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.detect_conflicts`."""

from workflows.scenario2.detect_conflicts import (
    generate_report,
    get_all_conflicts,
    get_conflict_via_definitions,
    main,
)

__all__ = ["generate_report", "get_all_conflicts", "get_conflict_via_definitions", "main"]


if __name__ == "__main__":
    main()
