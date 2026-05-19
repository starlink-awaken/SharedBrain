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
# Apply Weighted Merge ≡ Module
# 内涵 ≝ {Apply, Weighted, Merge}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, ApplyWeightedMerge)}
# 功能 ⊢ {Apply_Weighted, Weighted_Merge, Merge_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.apply_weighted_merge`."""

from workflows.scenario2.apply_weighted_merge import (
    apply_weights,
    generate_report,
    load_and_weight,
    main,
)

__all__ = ["apply_weights", "generate_report", "load_and_weight", "main"]


if __name__ == "__main__":
    main()
