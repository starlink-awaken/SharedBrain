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
