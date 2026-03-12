
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for __init__.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================
from .arena_harness import Arena, BenchmarkResult, Scenario, ScenarioResult, make_standard_scenarios
from .tool_registry import ParameterSchema, ToolCall, ToolRegistry, ToolResult, ToolSchema

__all__ = [
    "Arena",
    "BenchmarkResult",
    "ParameterSchema",
    "Scenario",
    "ScenarioResult",
    "ToolCall",
    "ToolRegistry",
    "ToolResult",
    "ToolSchema",
    "make_standard_scenarios",
]
