from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.1.0
Authority: conductor/AGENTS.md
Layer: L3
Summary: Backward-compatible import shim for the arena harness now owned by D-Execution
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Arena ≡ Module
# 内涵 ≝ {Arena}
# 外延 ≝ {e | e ∈ Conductor ∧ implements(e, Arena)}
# 功能 ⊢ {Init_Arena, Execute_Arena, Validate_Arena}
# =============================================================================


try:
    from organs.D_Execution.organs.arena_harness import (
        Arena,
        BenchmarkResult,
        Scenario,
        ScenarioResult,
        make_standard_scenarios,
    )
except ImportError:
    # Fallback: real implementation lives under D-Harness
    from organs.D_Harness.organs.arena.arena_harness import (
        Arena,
        BenchmarkResult,
        Scenario,
        ScenarioResult,
        make_standard_scenarios,
    )

__all__ = [
    "Arena",
    "BenchmarkResult",
    "Scenario",
    "ScenarioResult",
    "make_standard_scenarios",
]
