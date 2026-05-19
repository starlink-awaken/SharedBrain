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
# Recall Verification ≡ Module
# 内涵 ≝ {Recall, Verification}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RecallVerification)}
# 功能 ⊢ {Recall_Verification, Init_Recall, Validate_Verification}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.recall_verification`."""

from workflows.scenario2.recall_verification import (
    generate_report,
    main,
    query_knowledge,
    query_timeline,
    run_verification,
)

__all__ = ["generate_report", "main", "query_knowledge", "query_timeline", "run_verification"]


if __name__ == "__main__":
    main()
