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
# Bridge ≡ Module
# 内涵 ≝ {Bridge}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, Bridge)}
# 功能 ⊢ {Init_Bridge, Execute_Bridge, Validate_Bridge}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.reflection.bridge`."""

from workflows.reflection.bridge import (
    detect_patterns,
    extract_lessons,
    record_retrospective,
    run_reflect,
)

__all__ = ["detect_patterns", "extract_lessons", "record_retrospective", "run_reflect"]
