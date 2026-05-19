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
# Insight Generator ≡ Generator
# 内涵 ≝ {Insight, Generator}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, InsightGenerator)}
# 功能 ⊢ {Insight_Generator, Init_Insight, Validate_Generator}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.insight_generator`."""

from workflows.scenario3.insight_generator import (
    analyze_facts,
    generate_report,
    main,
    update_graph,
)

__all__ = ["analyze_facts", "generate_report", "main", "update_graph"]


if __name__ == "__main__":
    main()
