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
# Run Pipeline ≡ Pipeline
# 内涵 ≝ {Run, Pipeline}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunPipeline)}
# 功能 ⊢ {Run_Pipeline, Init_Run, Validate_Pipeline}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.run_pipeline`."""

from workflows.scenario2.run_pipeline import (
    main,
    phase1_inject,
    phase2_detect,
    phase3_deliberate,
    phase4_merge,
    phase5_verify,
)

__all__ = [
    "main",
    "phase1_inject",
    "phase2_detect",
    "phase3_deliberate",
    "phase4_merge",
    "phase5_verify",
]


if __name__ == "__main__":
    main()
