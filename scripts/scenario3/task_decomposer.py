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
# Task Decomposer ≡ Module
# 内涵 ≝ {Task, Decomposer}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TaskDecomposer)}
# 功能 ⊢ {Task_Decomposer, Init_Task, Validate_Decomposer}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.task_decomposer`."""

from workflows.scenario3.task_decomposer import (
    DecomposedTask,
    DecompositionResult,
    DependencyGraph,
    TimelineEstimator,
    decompose,
    enhance_decomposition,
    format_decomposition,
    main,
)

__all__ = [
    "DecomposedTask",
    "DecompositionResult",
    "DependencyGraph",
    "TimelineEstimator",
    "decompose",
    "enhance_decomposition",
    "format_decomposition",
    "main",
]


if __name__ == "__main__":
    main()
