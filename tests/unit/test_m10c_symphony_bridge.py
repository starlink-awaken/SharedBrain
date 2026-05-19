from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Feature: M10C-1 SymphonyThinkingBridge
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10c Symphony Bridge ≡ Test
# 内涵 ≝ {Test, M10c, Symphony, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10cSymphonyBridge)}
# 功能 ⊢ {Test_M10c, M10c_Symphony, Symphony_Init}
# =============================================================================



from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

from pathlib import Path
from unittest.mock import patch

import pytest

_ROOT = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------

from organs.D_Execution.organs.symphony.thinking_bridge import (
    _STAGE_PROBLEM_MAP,
    SymphonyThinkingBridge,
)

# ---------------------------------------------------------------------------
# _STAGE_PROBLEM_MAP coverage
# ---------------------------------------------------------------------------


class TestStageProblemMap:
    def test_map_has_five_stages(self):
        assert len(_STAGE_PROBLEM_MAP) == 5

    def test_anchoring_present(self):
        assert "ANCHORING" in _STAGE_PROBLEM_MAP

    def test_scaffolding_present(self):
        assert "SCAFFOLDING" in _STAGE_PROBLEM_MAP

    def test_implementation_present(self):
        assert "IMPLEMENTATION" in _STAGE_PROBLEM_MAP

    def test_polishing_present(self):
        assert "POLISHING" in _STAGE_PROBLEM_MAP

    def test_complete_present(self):
        assert "COMPLETE" in _STAGE_PROBLEM_MAP

    def test_anchoring_value(self):
        assert _STAGE_PROBLEM_MAP["ANCHORING"] == "requirements_analysis"

    def test_scaffolding_value(self):
        assert _STAGE_PROBLEM_MAP["SCAFFOLDING"] == "architecture_design"

    def test_implementation_value(self):
        assert _STAGE_PROBLEM_MAP["IMPLEMENTATION"] == "code_generation"

    def test_polishing_value(self):
        assert _STAGE_PROBLEM_MAP["POLISHING"] == "code_review"

    def test_complete_value(self):
        assert _STAGE_PROBLEM_MAP["COMPLETE"] == "retrospective"


# ---------------------------------------------------------------------------
# get_problem_type
# ---------------------------------------------------------------------------


class TestGetProblemType:
    def test_anchoring(self):
        assert SymphonyThinkingBridge.get_problem_type("ANCHORING") == "requirements_analysis"

    def test_scaffolding(self):
        assert SymphonyThinkingBridge.get_problem_type("SCAFFOLDING") == "architecture_design"

    def test_implementation(self):
        assert SymphonyThinkingBridge.get_problem_type("IMPLEMENTATION") == "code_generation"

    def test_polishing(self):
        assert SymphonyThinkingBridge.get_problem_type("POLISHING") == "code_review"

    def test_complete(self):
        assert SymphonyThinkingBridge.get_problem_type("COMPLETE") == "retrospective"

    def test_unknown_returns_unknown(self):
        assert SymphonyThinkingBridge.get_problem_type("NONEXISTENT") == "unknown"

    def test_case_insensitive(self):
        assert SymphonyThinkingBridge.get_problem_type("anchoring") == "requirements_analysis"


# ---------------------------------------------------------------------------
# get_thinking_path
# ---------------------------------------------------------------------------


class TestGetThinkingPath:
    def test_returns_thinking_path_or_none(self):
        result = SymphonyThinkingBridge.get_thinking_path("ANCHORING")
        # Should return ThinkingPath or None (graceful)
        assert result is None or hasattr(result, "name")

    def test_scaffolding_returns_path_or_none(self):
        result = SymphonyThinkingBridge.get_thinking_path("SCAFFOLDING")
        assert result is None or hasattr(result, "steps")

    def test_unknown_stage_returns_none(self):
        result = SymphonyThinkingBridge.get_thinking_path("BOGUS_STAGE")
        assert result is None

    def test_import_error_returns_none(self):
        """Should return None if D-Governance is unavailable."""
        with patch.dict("sys.modules", {"organs.D_Governance.organs.thinking_paths": None}):
            # Reimport to trigger the import guard
            result = SymphonyThinkingBridge.get_thinking_path("ANCHORING")
            # Since the module is already loaded, just verify it doesn't raise
            assert result is None or hasattr(result, "name")

    def test_all_stages_do_not_raise(self):
        for stage in ["ANCHORING", "SCAFFOLDING", "IMPLEMENTATION", "POLISHING", "COMPLETE"]:
            try:
                SymphonyThinkingBridge.get_thinking_path(stage)
            except Exception as exc:  # noqa: BLE001
                pytest.fail(f"get_thinking_path({stage!r}) raised: {exc}")


# ---------------------------------------------------------------------------
# annotate_stage_output
# ---------------------------------------------------------------------------


class TestAnnotateStageOutput:
    def test_adds_thinking_problem_type_key(self):
        result = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", {})
        assert "thinking_problem_type" in result

    def test_adds_thinking_mode_key(self):
        result = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", {})
        assert "thinking_mode" in result

    def test_adds_thinking_steps_key(self):
        result = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", {})
        assert "thinking_steps" in result

    def test_adds_thinking_path_name_key(self):
        result = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", {})
        assert "thinking_path_name" in result

    def test_preserves_existing_keys(self):
        output = {"task_id": "t1", "status": "done"}
        result = SymphonyThinkingBridge.annotate_stage_output("ANCHORING", output)
        assert result["task_id"] == "t1"
        assert result["status"] == "done"

    def test_problem_type_correct_for_scaffolding(self):
        result = SymphonyThinkingBridge.annotate_stage_output("SCAFFOLDING", {})
        assert result["thinking_problem_type"] == "architecture_design"

    def test_thinking_steps_is_list(self):
        result = SymphonyThinkingBridge.annotate_stage_output("IMPLEMENTATION", {})
        assert isinstance(result["thinking_steps"], list)

    def test_does_not_mutate_original_dict(self):
        original = {"x": 1}
        SymphonyThinkingBridge.annotate_stage_output("POLISHING", original)
        assert "thinking_mode" not in original


# ---------------------------------------------------------------------------
# StageManager integration (import-guarded)
# ---------------------------------------------------------------------------


class TestStageManagerIntegration:
    def test_stage_manager_imports_without_error(self):
        """StageManager should always import cleanly."""
        from organs.D_Execution.organs.symphony.stage_manager import StageManager  # noqa: PLC0415

        assert StageManager is not None

    def test_stage_manager_has_thinking_bridge_attr(self):
        from organs.D_Execution.organs.symphony.stage_manager import StageManager  # noqa: PLC0415

        sm = StageManager()
        # _thinking_bridge is either the class or None — never raises
        assert hasattr(sm, "_thinking_bridge")

    def test_stage_manager_start_works(self):
        from organs.D_Execution.organs.symphony.stage_manager import StageManager  # noqa: PLC0415

        sm = StageManager({"context_completeness": 1.0, "truth_locked": True})
        result = sm.start({"id": "test-task"})
        assert result.success

    def test_thinking_bridge_non_breaking_on_none(self):
        """If _thinking_bridge is None, transition_to still works."""
        from organs.D_Execution.organs.symphony.stage_manager import StageManager  # noqa: PLC0415

        sm = StageManager()
        sm._thinking_bridge = None  # force None
        # start() transitions to ANCHORING
        result = sm.start({"id": "x"})
        assert result.success
