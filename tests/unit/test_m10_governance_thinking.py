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
# Test M10 Governance Thinking ≡ Test
# 内涵 ≝ {Test, M10, Governance, Thinking}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10GovernanceThinking)}
# 功能 ⊢ {Test_M10, M10_Governance, Governance_Init}
# =============================================================================

"""Unit tests for ThinkingPathLibrary — all 17 ThinkingMode values.

Uses pytest.mark.parametrize for exhaustive mode coverage.
"""


import pytest

from organs.D_Governance.organs.thinking_paths import (
    ThinkingMode,
    ThinkingPath,
    ThinkingPathLibrary,
)

# All 17 ThinkingMode enum values
ALL_MODES = list(ThinkingMode)

# The 7 path-level modes that have a from_mode() factory
PATH_LEVEL_MODES = [
    "first_principles",
    "council",
    "red_team",
    "socratic",
    "delphi",
    "synthesis",
    "systems_thinking",
]

# Named paths registered in _PATHS (conductor-style, title-case)
NAMED_PATHS = [
    ("First Principles", "first_principles"),
    ("Adversarial Review", "adversarial_review"),
    ("Constraint First", "constraint_first"),
    ("Multi-Perspective", "multi_perspective"),
    ("Scientific Validation", "scientific_validation"),
    ("Retrospective Extraction", "retrospective_extraction"),
    ("Creative Divergence", "creative_divergence"),
]


class TestThinkingModeEnum:
    def test_all_17_modes_exist(self) -> None:
        assert len(ALL_MODES) == 17

    @pytest.mark.parametrize("mode", ALL_MODES)
    def test_mode_has_string_value(self, mode: ThinkingMode) -> None:
        assert isinstance(mode.value, str)
        assert len(mode.value) > 0

    def test_reasoning_mode_alias(self) -> None:
        from organs.D_Governance.organs.thinking_paths import ReasoningMode

        assert ReasoningMode is ThinkingMode


class TestThinkingPathLibrary:
    @pytest.mark.parametrize("mode_str", PATH_LEVEL_MODES)
    def test_from_mode_returns_path(self, mode_str: str) -> None:
        path = ThinkingPathLibrary.from_mode(mode_str)
        assert path is not None
        assert isinstance(path, ThinkingPath)

    def test_from_mode_unknown_returns_none(self) -> None:
        path = ThinkingPathLibrary.from_mode("nonexistent_mode")
        assert path is None

    @pytest.mark.parametrize("title,snake", NAMED_PATHS)
    def test_get_named_path(self, title: str, snake: str) -> None:
        path = ThinkingPathLibrary.get(title)
        assert isinstance(path, ThinkingPath)

    def test_get_unknown_raises(self) -> None:
        with pytest.raises(KeyError):
            ThinkingPathLibrary.get("does_not_exist")

    def test_all_paths_returns_list(self) -> None:
        paths = ThinkingPathLibrary.all_paths()
        assert isinstance(paths, list)
        assert len(paths) >= 7

    @pytest.mark.parametrize(
        "problem_type,expected_mode",
        [
            ("architecture", ThinkingMode.COUNCIL),
            ("root_cause", ThinkingMode.SOCRATIC),
            ("security", ThinkingMode.RED_TEAM),
            ("innovation", ThinkingMode.FIRST_PRINCIPLES),
            ("consensus", ThinkingMode.DELPHI),
            ("summary", ThinkingMode.SYNTHESIS),
            ("complex_system", ThinkingMode.SYSTEMS_THINKING),
        ],
    )
    def test_recommend_returns_correct_mode(
        self, problem_type: str, expected_mode: ThinkingMode
    ) -> None:
        path = ThinkingPathLibrary.recommend(problem_type)
        assert path.mode == expected_mode

    def test_recommend_unknown_defaults_to_council(self) -> None:
        path = ThinkingPathLibrary.recommend("unknown_type")
        assert path.mode == ThinkingMode.COUNCIL

    def test_from_name_alias(self) -> None:
        path = ThinkingPathLibrary.from_name("First Principles")
        assert path is not None

    def test_from_name_unknown_returns_none(self) -> None:
        assert ThinkingPathLibrary.from_name("nope") is None


class TestThinkingPath:
    def test_path_has_steps(self) -> None:
        path = ThinkingPathLibrary.from_mode("first_principles")
        assert len(path.steps) > 0

    def test_path_step_names(self) -> None:
        path = ThinkingPathLibrary.from_mode("council")
        names = path.step_names()
        assert isinstance(names, list)
        assert len(names) > 0

    def test_render_full_prompt(self) -> None:
        path = ThinkingPathLibrary.from_mode("red_team")
        prompt = path.render_full_prompt(context="B-OS architecture")
        assert isinstance(prompt, str)
        assert len(prompt) > 0

    def test_to_dict(self) -> None:
        path = ThinkingPathLibrary.from_mode("delphi")
        d = path.to_dict()
        assert isinstance(d, dict)
        assert "name" in d or "mode" in d

    def test_summary(self) -> None:
        path = ThinkingPathLibrary.from_mode("synthesis")
        summary = path.summary()
        assert isinstance(summary, str)
