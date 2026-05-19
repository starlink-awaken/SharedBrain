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
# Run Perception ≡ Module
# 内涵 ≝ {Run, Perception}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunPerception)}
# 功能 ⊢ {Run_Perception, Init_Run, Validate_Perception}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.perception.run_perception`."""

from workflows.perception.run_perception import run_perceive

__all__ = ["run_perceive"]
