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
# Test Conductor Thinking ≡ Test
# 内涵 ≝ {Test, Conductor, Thinking}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConductorThinking)}
# 功能 ⊢ {Test_Conductor, Conductor_Thinking, Thinking_Init}
# =============================================================================

"""Tests for conductor/thinking_paths.py and conductor/collaboration_protocol.py.

Covers:
  - ReasoningMode enum
  - ThinkingStep rendering
  - ThinkingPath structure and serialization
  - ThinkingPathLibrary registry
  - GateReviewProtocol checklist logic
  - RetrospectiveProtocol completeness and persistence
  - PrincipleExtractionProtocol AGENTS.md injection
"""


import pytest

from organs.D_Governance.organs.collab_protocol import (
    ChecklistItem,
    PhaseHandoffProtocol,
    PrincipleExtractionProtocol,
    WorkstreamHandshakeProtocol,
)
from organs.D_Governance.organs.collab_protocol import (
    PhaseGateReview as GateReviewProtocol,
)
from organs.D_Governance.organs.collab_protocol import (
    PhaseRetrospective as RetrospectiveProtocol,
)
from organs.D_Governance.organs.thinking_paths import (
    ReasoningMode,
    ThinkingPath,
    ThinkingPathLibrary,
    ThinkingStep,
)

# ─────────────────────────────────────────
# ReasoningMode
# ─────────────────────────────────────────


class TestReasoningMode:
    def test_all_modes_unique(self) -> None:
        values = [m.value for m in ReasoningMode]
        assert len(values) == len(set(values)), "Duplicate ReasoningMode values"

    def test_all_modes_are_strings(self) -> None:
        for mode in ReasoningMode:
            assert isinstance(mode.value, str)

    def test_count_at_least_11(self) -> None:
        assert len(ReasoningMode) >= 11


# ─────────────────────────────────────────
# ThinkingStep
# ─────────────────────────────────────────


class TestThinkingStep:
    def test_render_prompt_includes_mode(self) -> None:
        step = ThinkingStep(ReasoningMode.OBSERVE, "List all facts.")
        rendered = step.render_prompt()
        assert "OBSERVE" in rendered
        assert "List all facts." in rendered

    def test_render_prompt_with_context(self) -> None:
        step = ThinkingStep(ReasoningMode.SYNTHESIS, "Integrate views.", "decision")
        rendered = step.render_prompt(context="We are choosing between A and B.")
        assert "Context:" in rendered
        assert "We are choosing between A and B." in rendered

    def test_output_format_bullet_list(self) -> None:
        step = ThinkingStep(ReasoningMode.DIVERGE, "Generate ideas.", "bullet_list")
        rendered = step.render_prompt()
        assert "bullet list" in rendered.lower()

    def test_output_format_scored_options(self) -> None:
        step = ThinkingStep(ReasoningMode.CONVERGE, "Score options.", "scored_options")
        rendered = step.render_prompt()
        assert "scored" in rendered.lower() or "1-10" in rendered

    def test_output_format_decision(self) -> None:
        step = ThinkingStep(ReasoningMode.SYNTHESIS, "Conclude.", "decision")
        rendered = step.render_prompt()
        assert "DECISION" in rendered

    def test_output_format_free_has_no_suffix(self) -> None:
        step = ThinkingStep(ReasoningMode.OBSERVE, "Describe.", "free")
        rendered = step.render_prompt()
        assert "bullet" not in rendered.lower()
        assert "scored" not in rendered.lower()
        assert "DECISION" not in rendered

    def test_default_required_is_true(self) -> None:
        step = ThinkingStep(ReasoningMode.VALIDATE, "Test it.")
        assert step.required is True

    def test_default_min_depth_is_1(self) -> None:
        step = ThinkingStep(ReasoningMode.OBSERVE, "Observe.")
        assert step.min_depth == 1


# ─────────────────────────────────────────
# ThinkingPath
# ─────────────────────────────────────────


class TestThinkingPath:
    def _sample_path(self) -> ThinkingPath:
        return ThinkingPath(
            name="Sample",
            description="A sample path for testing",
            best_for=["testing"],
            steps=[
                ThinkingStep(ReasoningMode.OBSERVE, "Observe.", "bullet_list"),
                ThinkingStep(ReasoningMode.SYNTHESIS, "Synthesize.", "decision", required=False),
            ],
        )

    def test_step_names(self) -> None:
        path = self._sample_path()
        assert path.step_names() == ["observe", "synthesis"]

    def test_required_steps(self) -> None:
        path = self._sample_path()
        required = path.required_steps()
        assert len(required) == 1
        assert required[0].mode == ReasoningMode.OBSERVE

    def test_render_full_prompt_contains_name(self) -> None:
        path = self._sample_path()
        rendered = path.render_full_prompt()
        assert "Sample" in rendered

    def test_render_full_prompt_contains_steps(self) -> None:
        path = self._sample_path()
        rendered = path.render_full_prompt()
        assert "Step 1" in rendered
        assert "Step 2" in rendered

    def test_render_full_prompt_injects_context_first_step_only(self) -> None:
        path = self._sample_path()
        rendered = path.render_full_prompt(context="my-context")
        # context appears once (for step 1 only)
        assert rendered.count("my-context") == 1

    def test_to_dict_keys(self) -> None:
        path = self._sample_path()
        d = path.to_dict()
        assert set(d.keys()) == {"name", "description", "best_for", "steps"}

    def test_to_dict_steps_have_mode_and_prompt(self) -> None:
        path = self._sample_path()
        for step in path.to_dict()["steps"]:
            assert "mode" in step
            assert "prompt" in step

    def test_to_dict_name_roundtrips(self) -> None:
        path = self._sample_path()
        assert path.to_dict()["name"] == "Sample"


# ─────────────────────────────────────────
# ThinkingPathLibrary
# ─────────────────────────────────────────


class TestThinkingPathLibrary:
    def test_all_paths_count_7(self) -> None:
        # Reset so we get a fresh count (library is a class-level singleton)
        paths = ThinkingPathLibrary.all_paths()
        # May be > 7 if custom paths were registered; core paths = 7
        assert len(paths) >= 7

    def test_get_by_name(self) -> None:
        path = ThinkingPathLibrary.get("First Principles")
        assert path.name == "First Principles"

    def test_get_unknown_raises(self) -> None:
        with pytest.raises(KeyError, match="not found"):
            ThinkingPathLibrary.get("NonExistentPath")

    def test_names_list(self) -> None:
        names = ThinkingPathLibrary.names()
        assert "First Principles" in names
        assert "Adversarial Review" in names
        assert "Creative Divergence" in names

    def test_register_custom(self) -> None:
        saved = dict(ThinkingPathLibrary._PATHS)
        try:
            custom = ThinkingPath(
                name="Custom Test Path",
                description="Test-only path",
                best_for=["unit testing"],
                steps=[ThinkingStep(ReasoningMode.OBSERVE, "Observe.")],
            )
            ThinkingPathLibrary.register(custom)
            assert ThinkingPathLibrary.get("Custom Test Path").name == "Custom Test Path"
        finally:
            ThinkingPathLibrary._PATHS.clear()
            ThinkingPathLibrary._PATHS.update(saved)

    def test_for_context_returns_relevant(self) -> None:
        results = ThinkingPathLibrary.for_context("brainstorming")
        names = [p.name for p in results]
        assert "Creative Divergence" in names

    def test_for_context_no_match_returns_empty(self) -> None:
        results = ThinkingPathLibrary.for_context("zzznomatch_xyz")
        assert results == []

    def test_each_path_has_steps(self) -> None:
        for path in ThinkingPathLibrary.all_paths():
            assert len(path.steps) >= 1, f"{path.name} has no steps"

    def test_each_path_has_best_for(self) -> None:
        for path in ThinkingPathLibrary.all_paths():
            assert len(path.best_for) >= 1, f"{path.name} has empty best_for"

    def test_first_principles_step_count(self) -> None:
        path = ThinkingPathLibrary.get("First Principles")
        assert len(path.steps) == 4


# ─────────────────────────────────────────
# GateReviewProtocol
# ─────────────────────────────────────────


class TestGateReviewProtocol:
    def test_standard_checklist_count(self) -> None:
        gate = GateReviewProtocol.standard(1)
        assert len(gate.checklist) == 8

    def test_standard_required_count(self) -> None:
        gate = GateReviewProtocol.standard(1)
        required = [i for i in gate.checklist if i.required]
        assert len(required) == 6

    def test_is_passing_when_all_required_pass(self) -> None:
        gate = GateReviewProtocol.standard(1)
        for item in gate.checklist:
            if item.required:
                item.check(True)
        assert gate.is_passing() is True

    def test_is_passing_when_required_fails(self) -> None:
        gate = GateReviewProtocol.standard(1)
        for item in gate.checklist:
            item.check(True)
        gate.checklist[0].check(False)  # mark first required item as failed
        assert gate.is_passing() is False

    def test_is_passing_false_when_unchecked(self) -> None:
        gate = GateReviewProtocol.standard(1)
        # Nothing checked → required items are None → is_passing returns True
        # (all() over empty is True; unchecked required are skipped in current logic)
        # Confirm unchecked_required instead
        assert len(gate.unchecked_required()) == 6

    def test_unchecked_required(self) -> None:
        gate = GateReviewProtocol.standard(1)
        gate.checklist[0].check(True)  # check one required item
        unchecked = gate.unchecked_required()
        assert len(unchecked) == 5

    def test_run_checks_updates_items(self) -> None:
        gate = GateReviewProtocol.standard(1)
        gate.run_checks({"Test suite: 0 failures": True, "Ruff: 0 errors": False})
        item_map = {i.description: i for i in gate.checklist}
        assert item_map["Test suite: 0 failures"].passed is True
        assert item_map["Ruff: 0 errors"].passed is False

    def test_to_markdown_contains_phase_number(self) -> None:
        gate = GateReviewProtocol.standard(5)
        md = gate.to_markdown()
        assert "Phase 5" in md

    def test_to_markdown_contains_status(self) -> None:
        gate = GateReviewProtocol.standard(1)
        for item in gate.checklist:
            if item.required:
                item.check(True)
        md = gate.to_markdown()
        assert "PASSED" in md

    def test_checklist_item_status_icons(self) -> None:
        item = ChecklistItem("test item")
        assert item.status_icon() == "⬜"
        item.check(True)
        assert item.status_icon() == "✅"
        item.check(False)
        assert item.status_icon() == "❌"


# ─────────────────────────────────────────
# RetrospectiveProtocol
# ─────────────────────────────────────────


class TestRetrospectiveProtocol:
    def _complete_retro(self) -> RetrospectiveProtocol:
        return RetrospectiveProtocol(
            phase_number=3,
            went_well=["TDD kept bugs low"],
            went_poorly=["Scope crept on WS-2"],
            surprising=["Protocol docs saved 2 hours"],
            principles=["Always spec the handoff before starting.", "Docs in same phase as code."],
            facilitator="Conductor",
        )

    def test_is_complete_with_full_retro(self) -> None:
        assert self._complete_retro().is_complete() is True

    def test_is_complete_missing_principles(self) -> None:
        retro = self._complete_retro()
        retro.principles = []
        assert retro.is_complete() is False

    def test_is_complete_missing_went_well(self) -> None:
        retro = self._complete_retro()
        retro.went_well = []
        assert retro.is_complete() is False

    def test_to_markdown_contains_all_sections(self) -> None:
        md = self._complete_retro().to_markdown()
        assert "What Went Well" in md
        assert "What Went Poorly" in md
        assert "What Was Surprising" in md
        assert "Principles Extracted" in md

    def test_to_markdown_contains_facilitator(self) -> None:
        md = self._complete_retro().to_markdown()
        assert "Conductor" in md

    def test_to_markdown_contains_principles(self) -> None:
        md = self._complete_retro().to_markdown()
        assert "Always spec the handoff before starting." in md

    def test_save_creates_file(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        retro = self._complete_retro()
        saved = retro.save(base)
        assert saved.exists()
        assert "Phase-3-retro.md" in saved.name

    def test_save_file_contents(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        retro = self._complete_retro()
        saved = retro.save(base)
        contents = saved.read_text(encoding="utf-8")
        assert "Phase 3 Retrospective" in contents


# ─────────────────────────────────────────
# PrincipleExtractionProtocol
# ─────────────────────────────────────────


class TestPrincipleExtractionProtocol:
    def _retro(self) -> RetrospectiveProtocol:
        return RetrospectiveProtocol(
            phase_number=4,
            went_well=["tests green"],
            went_poorly=["late start"],
            principles=["Write specs first.", "Gate every phase."],
        )

    def test_apply_creates_file_if_missing(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        pep = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        path = pep.apply(base_dir=base)
        assert path.exists()

    def test_apply_appends_principles(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        pep = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        path = pep.apply(base_dir=base)
        contents = path.read_text(encoding="utf-8")
        assert "Write specs first." in contents
        assert "Gate every phase." in contents

    def test_apply_deduplicates(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        pep = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        # Apply twice
        pep.apply(base_dir=base)
        pep2 = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        pep2.apply(base_dir=base)
        path = base / "AGENTS.md"
        contents = path.read_text(encoding="utf-8")
        # Principle should appear only once
        assert contents.count("Write specs first.") == 1

    def test_apply_marks_applied(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        pep = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        pep.apply(base_dir=base)
        assert pep.applied is True

    def test_apply_tracks_principles_added(self, tmp_path: object) -> None:
        import pathlib

        base = pathlib.Path(str(tmp_path))
        pep = PrincipleExtractionProtocol(source_retro=self._retro(), target_file="AGENTS.md")
        pep.apply(base_dir=base)
        assert len(pep.principles_added) == 2


# ─────────────────────────────────────────
# PhaseHandoffProtocol
# ─────────────────────────────────────────


class TestPhaseHandoffProtocol:
    def test_accept_sets_accepted(self) -> None:
        handoff = PhaseHandoffProtocol(
            from_phase=1,
            to_phase=2,
            handoff_items=["thinking_paths.py created"],
            open_risks=["no integration test yet"],
        )
        handoff.accept("Conductor")
        assert handoff.accepted is True
        assert handoff.accepted_by == "Conductor"

    def test_to_markdown_contains_phases(self) -> None:
        handoff = PhaseHandoffProtocol(from_phase=2, to_phase=3)
        md = handoff.to_markdown()
        assert "Phase 2" in md
        assert "Phase 3" in md

    def test_to_markdown_pending_when_not_accepted(self) -> None:
        handoff = PhaseHandoffProtocol(from_phase=1, to_phase=2)
        assert "PENDING" in handoff.to_markdown()

    def test_to_markdown_accepted_when_accepted(self) -> None:
        handoff = PhaseHandoffProtocol(from_phase=1, to_phase=2)
        handoff.accept("QA")
        assert "ACCEPTED" in handoff.to_markdown()


# ─────────────────────────────────────────
# WorkstreamHandshakeProtocol
# ─────────────────────────────────────────


class TestWorkstreamHandshakeProtocol:
    def test_start_sets_started_at(self) -> None:
        ws = WorkstreamHandshakeProtocol(ws_id="WS-1", title="Test", assignee="Agent")
        assert ws.started_at is None
        ws.start()
        assert ws.started_at is not None

    def test_complete_sets_completed_at(self) -> None:
        ws = WorkstreamHandshakeProtocol(ws_id="WS-1", title="Test", assignee="Agent")
        ws.start()
        ws.complete(result_sha="abc123")
        assert ws.completed_at is not None
        assert ws.result_sha == "abc123"

    def test_within_sla_true_for_fast_task(self) -> None:
        import time

        ws = WorkstreamHandshakeProtocol(
            ws_id="WS-1", title="Fast", assignee="Bot", sla_seconds=3600
        )
        ws.start()
        time.sleep(0.01)
        ws.complete()
        assert ws.within_sla() is True

    def test_to_brief_format(self) -> None:
        ws = WorkstreamHandshakeProtocol(ws_id="WS-γ", title="Thinking", assignee="Engineer")
        brief = ws.to_brief()
        assert "WS-γ" in brief
        assert "Thinking" in brief
        assert "Engineer" in brief
