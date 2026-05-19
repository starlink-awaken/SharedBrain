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
# Test Scenario3 ≡ Test
# 内涵 ≝ {Test, Scenario3}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestScenario3)}
# 功能 ⊢ {Test_Scenario3, Init_Test, Validate_Scenario3}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.scenario3 facades."""

import importlib


class TestScenario3Compatibility:
    def test_task_decomposer_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario3.task_decomposer")
        workflow = importlib.import_module("workflows.scenario3.task_decomposer")

        assert script.DecomposedTask is workflow.DecomposedTask
        assert script.DecompositionResult is workflow.DecompositionResult
        assert script.decompose is workflow.decompose
        assert script.DependencyGraph is workflow.DependencyGraph

    def test_knowledge_retriever_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario3.knowledge_retriever")
        workflow = importlib.import_module("workflows.scenario3.knowledge_retriever")

        assert script.query_factgraph is workflow.query_factgraph
        assert script.retrieve is workflow.retrieve

    def test_insight_generator_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario3.insight_generator")
        workflow = importlib.import_module("workflows.scenario3.insight_generator")

        assert script.analyze_facts is workflow.analyze_facts
        assert script.update_graph is workflow.update_graph

    def test_pipeline_delegates_to_workflows(self) -> None:
        script = importlib.import_module("scripts.scenario3.run_pipeline")
        workflow = importlib.import_module("workflows.scenario3.run_pipeline")

        assert script.phase1_decompose is workflow.phase1_decompose
        assert script.phase4_verify is workflow.phase4_verify
