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
# Run Council Deliberation ≡ Module
# 内涵 ≝ {Run, Council, Deliberation}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunCouncilDeliberation)}
# 功能 ⊢ {Run_Council, Council_Deliberation, Deliberation_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.run_council_deliberation`."""

import asyncio

from workflows.scenario2.run_council_deliberation import (
    deliberate_conflicts,
    generate_report,
    main,
    run_deterministic_council,
    run_llm_council,
)

__all__ = [
    "deliberate_conflicts",
    "generate_report",
    "main",
    "run_deterministic_council",
    "run_llm_council",
]


if __name__ == "__main__":
    asyncio.run(main())
