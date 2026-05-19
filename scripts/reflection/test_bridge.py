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
# Test Bridge ≡ Test
# 内涵 ≝ {Test, Bridge}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestBridge)}
# 功能 ⊢ {Test_Bridge, Init_Test, Validate_Bridge}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility tests for scripts.reflection facades."""

import importlib


class TestReflectionCompatibility:
    def test_bridge_delegates_public_api_to_workflow_bridge(self) -> None:
        script = importlib.import_module("scripts.reflection.bridge")
        workflow = importlib.import_module("workflows.reflection.bridge")

        assert script.record_retrospective is workflow.record_retrospective
        assert script.extract_lessons is workflow.extract_lessons
        assert script.detect_patterns is workflow.detect_patterns
        assert script.run_reflect is workflow.run_reflect
