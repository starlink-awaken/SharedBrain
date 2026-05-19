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
# Planner State ≡ Module
# 内涵 ≝ {Planner, State}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, PlannerState)}
# 功能 ⊢ {Planner_State, Init_Planner, Validate_State}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.planner_state`."""

from workflows.planner_state import (
    PipelineState,
    StepCheckpoint,
    checkpoint_step,
    clear_state,
    get_resume_state,
    save_pipeline_state,
)

__all__ = [
    "PipelineState",
    "StepCheckpoint",
    "checkpoint_step",
    "clear_state",
    "get_resume_state",
    "save_pipeline_state",
]
