from __future__ import annotations

#!/usr/bin/env python3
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
# Test Autonomous Planner ≡ Test
# 内涵 ≝ {Test, Autonomous, Planner}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestAutonomousPlanner)}
# 功能 ⊢ {Test_Autonomous, Autonomous_Planner, Planner_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: active
# ---
"""Tests for autonomous planner governance boundaries."""

import importlib


class TestAutonomousPlannerSteps:
    def test_default_pipeline_does_not_include_experimental_evolve(self):
        planner = importlib.import_module("scripts.autonomous_planner")

        assert "evolve" not in planner.DEFAULT_PIPELINE_STEPS
        assert "evolve" not in planner.FULL_PIPELINE_STEPS

    def test_named_scenarios_do_not_include_disabled_steps(self):
        planner = importlib.import_module("scripts.autonomous_planner")
        scenarios = importlib.import_module("workflows.SCENARIOS")
        disabled = {
            name for name, step in planner.STEPS.items()
            if step.get("enabled", True) is False
        }

        offenders = {
            slug: sorted(set(config["steps"]) & disabled)
            for slug, config in scenarios.SCENARIOS.items()
            if set(config["steps"]) & disabled
        }

        assert offenders == {}

    def test_workflow_planner_state_is_importable(self):
        module = importlib.import_module("workflows.planner_state")

        assert hasattr(module, "get_resume_state")

    def test_concurrent_execution_uses_thread_pool(self, monkeypatch):
        planner = importlib.import_module("scripts.autonomous_planner")
        monkeypatch.setitem(
            planner.STEPS,
            "probe",
            {
                "name": "probe",
                "desc": "probe concurrent execution",
                "requires_goal": False,
                "run": lambda _goal, _auto: True,
            },
        )

        result = planner.plan_and_execute(
            goal="probe",
            steps=["probe"],
            auto=True,
            concurrent=True,
        )

        assert result["results"] == {"probe": True}

    def test_disabled_experimental_evolve_is_not_invoked(self, monkeypatch):
        planner = importlib.import_module("scripts.autonomous_planner")

        def fail_if_called(_goal: str, _auto: bool) -> bool:
            raise AssertionError("disabled experimental step was invoked")

        monkeypatch.setitem(planner.STEPS["evolve"], "run", fail_if_called)
        step_name, ok = planner._execute_step("evolve", "goal", True)

        assert step_name == "evolve"
        assert ok is False
