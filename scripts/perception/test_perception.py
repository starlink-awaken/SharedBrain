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
# Test Perception ≡ Test
# 内涵 ≝ {Test, Perception}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestPerception)}
# 功能 ⊢ {Test_Perception, Init_Test, Validate_Perception}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.perception facades."""

import importlib


class TestPerceptionCompatibility:
    def test_search_delegates_to_workflow_search(self) -> None:
        script = importlib.import_module("scripts.perception.search")
        workflow = importlib.import_module("workflows.perception.search")

        assert script.web_search is workflow.web_search

    def test_scrape_delegates_to_workflow_scrape(self) -> None:
        script = importlib.import_module("scripts.perception.scrape")
        workflow = importlib.import_module("workflows.perception.scrape")

        assert script.scrape_url is workflow.scrape_url

    def test_fact_injector_delegates_to_workflow_injector(self) -> None:
        script = importlib.import_module("scripts.perception.fact_injector")
        workflow = importlib.import_module("workflows.perception.fact_injector")

        assert script.inject_facts is workflow.inject_facts

    def test_run_perception_delegates_to_workflow_runner(self) -> None:
        script = importlib.import_module("scripts.perception.run_perception")
        workflow = importlib.import_module("workflows.perception.run_perception")

        assert script.run_perceive is workflow.run_perceive
