# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.planner_state."""
from __future__ import annotations

import importlib


class TestPlannerStateCompatibility:
    def test_planner_state_delegates_public_api_to_workflow_state(self) -> None:
        script = importlib.import_module("scripts.planner_state")
        workflow = importlib.import_module("workflows.planner_state")

        assert script.StepCheckpoint is workflow.StepCheckpoint
        assert script.PipelineState is workflow.PipelineState
        assert script.save_pipeline_state is workflow.save_pipeline_state
        assert script.checkpoint_step is workflow.checkpoint_step
        assert script.get_resume_state is workflow.get_resume_state
        assert script.clear_state is workflow.clear_state
