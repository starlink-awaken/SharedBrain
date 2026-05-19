from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L3-Governance
Version: 1.0.0
Owner: '@Codex'
Authority: organs/D_Governance/organs/__init__.py
Created: 2026-03-10
Updated: 2026-03-10
Summary: Arena harness migration tests — validate new governance import path and legacy conductor compatibility
Tags:
  - test
  - governance
  - arena
  - migration
  - compatibility
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Arena Harness Migration ≡ Test
# 内涵 ≝ {Test, Arena, Harness, Migration}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestArenaHarnessMigration)}
# 功能 ⊢ {Test_Arena, Arena_Harness, Harness_Init}
# =============================================================================


import pytest

pytest.skip("arena_harness not yet implemented (D-Extension Phase 3)", allow_module_level=True)

from conductor.arena.arena import (
    Arena as LegacyArena,
)
from conductor.arena.arena import (
    BenchmarkResult as LegacyBenchmarkResult,
)
from conductor.arena.arena import (
    Scenario as LegacyScenario,
)
from conductor.arena.arena import (
    ScenarioResult as LegacyScenarioResult,
)
from organs.D_Execution.organs.arena_harness import (
    Arena,
    BenchmarkResult,
    Scenario,
    ScenarioResult,
)


def test_new_governance_arena_path_exports_harness_types():
    assert Arena is not None
    assert Scenario is not None
    assert ScenarioResult is not None
    assert BenchmarkResult is not None


def test_legacy_conductor_arena_module_reexports_governance_types():
    assert LegacyArena is Arena
    assert LegacyScenario is Scenario
    assert LegacyScenarioResult is ScenarioResult
    assert LegacyBenchmarkResult is BenchmarkResult
