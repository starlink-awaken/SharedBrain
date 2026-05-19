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
# Test Scenario2 ≡ Test
# 内涵 ≝ {Test, Scenario2}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestScenario2)}
# 功能 ⊢ {Test_Scenario2, Init_Test, Validate_Scenario2}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.scenario2 facades."""

import importlib


class TestScenario2Compatibility:
    def test_apply_weighted_merge_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario2.apply_weighted_merge")
        workflow = importlib.import_module("workflows.scenario2.apply_weighted_merge")

        assert script.load_and_weight is workflow.load_and_weight
        assert script.apply_weights is workflow.apply_weights

    def test_detect_conflicts_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario2.detect_conflicts")
        workflow = importlib.import_module("workflows.scenario2.detect_conflicts")

        assert script.get_all_conflicts is workflow.get_all_conflicts
        assert script.get_conflict_via_definitions is workflow.get_conflict_via_definitions

    def test_council_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario2.run_council_deliberation")
        workflow = importlib.import_module("workflows.scenario2.run_council_deliberation")

        assert script.run_deterministic_council is workflow.run_deterministic_council
        assert script.run_llm_council is workflow.run_llm_council

    def test_pipeline_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario2.run_pipeline")
        workflow = importlib.import_module("workflows.scenario2.run_pipeline")

        assert script.phase1_inject is workflow.phase1_inject
        assert script.phase5_verify is workflow.phase5_verify
