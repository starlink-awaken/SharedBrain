# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.scenario3 facades."""
from __future__ import annotations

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
