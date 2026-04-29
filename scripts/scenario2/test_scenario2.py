# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.scenario2 facades."""
from __future__ import annotations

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
