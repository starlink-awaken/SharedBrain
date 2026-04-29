# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.reflection facades."""
from __future__ import annotations

import importlib


class TestReflectionCompatibility:
    def test_bridge_delegates_public_api_to_workflow_bridge(self) -> None:
        script = importlib.import_module("scripts.reflection.bridge")
        workflow = importlib.import_module("workflows.reflection.bridge")

        assert script.record_retrospective is workflow.record_retrospective
        assert script.extract_lessons is workflow.extract_lessons
        assert script.detect_patterns is workflow.detect_patterns
        assert script.run_reflect is workflow.run_reflect
