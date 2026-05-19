from __future__ import annotations

"""
---
Type: UnitTest
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: 'Unit tests for EvolutionLoop — extract→evaluate→audit→load cycle.'
Tags:
- unit
- d-genesis
- evolution-loop
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Evolution Loop ≡ Test
# 内涵 ≝ {Test, Evolution, Loop}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEvolutionLoop)}
# 功能 ⊢ {Test_Evolution, Evolution_Loop, Loop_Init}
# =============================================================================



from pathlib import Path

import pytest

from organs.D_Genesis.organs.evolution_loop import (
    EvolutionCandidate,
    EvolutionLoop,
    EvolutionResult,
)

# ── sample source snippets ──────────────────────────────────────────────

SAMPLE_GOOD_CODE = '''\
"""Sample module with valid code."""


def greet(name: str) -> str:
    """Return greeting."""
    return f"Hello, {name}"
'''

SAMPLE_BAD_HINTS = '''\
"""Sample with missing type hints."""


def compute(x, y, z):
    return x + y + z


def process(data):
    result = []
    for item in data:
        result.append(item * 2)
    return result
'''

SAMPLE_SYNTAX_ERROR = """\
def broken(
    return None
"""

SAMPLE_BARE_EXCEPT = '''\
"""Has bare except."""


def risky():
    try:
        x = 1 / 0
    except:
        pass
'''

SAMPLE_NO_DOCSTRING = """\
def no_docs():
    pass
"""


# ── mock LLM provider ──────────────────────────────────────────────────


class MockProvider:
    """Deterministic LLM provider for testing."""

    def __init__(self, response: dict | None = None) -> None:
        self._response = response or {
            "status": "success",
            "content": "Add type hints",
        }

    def call(self, prompt: str, **kwargs: object) -> dict:  # noqa: ARG002
        return self._response


# =========================================================================
# extract_candidates
# =========================================================================


class TestExtractCandidates:
    def test_finds_missing_type_hints(self, tmp_path: Path) -> None:
        target = tmp_path / "sample.py"
        target.write_text(SAMPLE_BAD_HINTS)

        candidates = EvolutionLoop().extract_candidates(str(target))

        assert len(candidates) > 0
        assert any(
            "type" in c.rationale.lower() or "annotation" in c.rationale.lower() for c in candidates
        )

    def test_finds_syntax_errors(self, tmp_path: Path) -> None:
        target = tmp_path / "broken.py"
        target.write_text(SAMPLE_SYNTAX_ERROR)

        candidates = EvolutionLoop().extract_candidates(str(target))

        assert len(candidates) == 1
        assert "syntax" in candidates[0].rationale.lower()

    def test_finds_bare_except(self, tmp_path: Path) -> None:
        target = tmp_path / "risky.py"
        target.write_text(SAMPLE_BARE_EXCEPT)

        candidates = EvolutionLoop().extract_candidates(str(target))

        assert any(
            "bare" in c.rationale.lower() and "except" in c.rationale.lower() for c in candidates
        )

    def test_finds_missing_docstring(self, tmp_path: Path) -> None:
        target = tmp_path / "no_docs.py"
        target.write_text(SAMPLE_NO_DOCSTRING)

        candidates = EvolutionLoop().extract_candidates(str(target))

        assert any("docstring" in c.rationale.lower() for c in candidates)

    def test_nonexistent_file_returns_empty(self) -> None:
        assert EvolutionLoop().extract_candidates("/nonexistent/module.py") == []

    def test_with_provider(self, tmp_path: Path) -> None:
        target = tmp_path / "sample.py"
        target.write_text(SAMPLE_GOOD_CODE)

        provider = MockProvider({"status": "success", "content": "Improve error handling"})
        candidates = EvolutionLoop(provider=provider).extract_candidates(str(target))

        assert len(candidates) == 1
        assert candidates[0].proposed_change == "Improve error handling"

    def test_with_provider_failure_returns_empty(self, tmp_path: Path) -> None:
        target = tmp_path / "sample.py"
        target.write_text(SAMPLE_GOOD_CODE)

        provider = MockProvider({"status": "error", "message": "unavailable"})
        assert EvolutionLoop(provider=provider).extract_candidates(str(target)) == []


# =========================================================================
# evaluate_candidate
# =========================================================================


class TestEvaluateCandidate:
    def test_returns_score_in_range(self) -> None:
        candidate = EvolutionCandidate("t.py", "Add hints", "Missing type annotations")
        score = EvolutionLoop().evaluate_candidate(candidate)
        assert 0.0 <= score <= 1.0

    def test_syntax_issues_score_higher_than_docstring(self) -> None:
        loop = EvolutionLoop()
        high = EvolutionCandidate("t.py", "Fix", "Module has syntax errors")
        low = EvolutionCandidate("t.py", "Add", "Module is missing a docstring")
        assert loop.evaluate_candidate(high) > loop.evaluate_candidate(low)

    def test_with_provider_parses_float(self) -> None:
        provider = MockProvider({"status": "success", "content": "0.85"})
        score = EvolutionLoop(provider=provider).evaluate_candidate(
            EvolutionCandidate("t.py", "Refactor", "Improve readability"),
        )
        assert score == pytest.approx(0.85, abs=0.01)

    def test_with_provider_clamps_value(self) -> None:
        provider = MockProvider({"status": "success", "content": "1.5"})
        score = EvolutionLoop(provider=provider).evaluate_candidate(
            EvolutionCandidate("t.py", "x", "y"),
        )
        assert score == 1.0

    def test_with_provider_bad_response_falls_back(self) -> None:
        provider = MockProvider({"status": "success", "content": "not-a-number"})
        score = EvolutionLoop(provider=provider).evaluate_candidate(
            EvolutionCandidate("t.py", "x", "Missing type annotations and hints"),
        )
        assert 0.0 <= score <= 1.0


# =========================================================================
# audit_candidate
# =========================================================================


class TestAuditCandidate:
    def test_valid_file_passes(self, tmp_path: Path) -> None:
        target = tmp_path / "good.py"
        target.write_text(SAMPLE_GOOD_CODE)

        report = EvolutionLoop().audit_candidate(
            EvolutionCandidate(str(target), "Add hints", "type safety"),
        )

        assert report["passed"] is True
        assert len(report["errors"]) == 0

    def test_nonexistent_file_fails(self) -> None:
        report = EvolutionLoop().audit_candidate(
            EvolutionCandidate("/nonexistent/file.py", "x", "y"),
        )
        assert report["passed"] is False
        assert any("not found" in e for e in report["errors"])

    def test_syntax_error_fails(self, tmp_path: Path) -> None:
        target = tmp_path / "broken.py"
        target.write_text(SAMPLE_SYNTAX_ERROR)

        report = EvolutionLoop().audit_candidate(
            EvolutionCandidate(str(target), "Fix syntax", "fix"),
        )
        assert report["passed"] is False
        assert any("syntax" in e.lower() for e in report["errors"])

    def test_dangerous_pattern_warns(self, tmp_path: Path) -> None:
        target = tmp_path / "safe.py"
        target.write_text(SAMPLE_GOOD_CODE)

        report = EvolutionLoop().audit_candidate(
            EvolutionCandidate(str(target), "result = eval(user_input)", "dynamic"),
        )
        assert any("eval(" in w for w in report["warnings"])


# =========================================================================
# run_cycle (full loop)
# =========================================================================


class TestRunCycle:
    def test_full_dry_run(self, tmp_path: Path) -> None:
        target = tmp_path / "evolve_me.py"
        target.write_text(SAMPLE_BAD_HINTS)

        results = EvolutionLoop().run_cycle(str(target), dry_run=True)

        assert len(results) > 0
        for r in results:
            assert isinstance(r, EvolutionResult)
            assert isinstance(r.candidate, EvolutionCandidate)
            assert isinstance(r.audit_report, dict)
            assert r.timestamp > 0
            assert r.audit_report.get("applied") is False

    def test_empty_good_module(self, tmp_path: Path) -> None:
        target = tmp_path / "perfect.py"
        target.write_text('"""Perfect module."""\n')

        results = EvolutionLoop().run_cycle(str(target), dry_run=True)
        assert isinstance(results, list)

    def test_nonexistent_module(self) -> None:
        assert EvolutionLoop().run_cycle("/nonexistent/m.py") == []

    def test_cycle_with_mock_provider(self, tmp_path: Path) -> None:
        target = tmp_path / "sample.py"
        target.write_text(SAMPLE_GOOD_CODE)

        provider = MockProvider({"status": "success", "content": "Improve error handling"})
        results = EvolutionLoop(provider=provider).run_cycle(str(target), dry_run=True)

        assert len(results) > 0
        assert results[0].candidate.proposed_change == "Improve error handling"


# =========================================================================
# _apply_proposal
# =========================================================================


class MockProposal:
    """Minimal mock satisfying the EvolutionProposalLike protocol."""

    def __init__(
        self,
        proposal_id: str = "proposal-1",
        proposal_type: str = "type_hint",
        finding_id: str = "finding-1",
        content: dict | None = None,
    ) -> None:
        self.proposal_id = proposal_id
        self.proposal_type = proposal_type
        self.finding_id = finding_id
        self.content = content or {}


class TestApplyProposal:
    """Tests for EvolutionLoop._apply_proposal end-to-end pipeline."""

    def test_source_not_found_returns_rejected(self) -> None:
        proposal = MockProposal(
            content={"source": "/nonexistent/file.py", "confidence": 0.9},
        )
        result = EvolutionLoop()._apply_proposal(proposal)

        assert result.accepted is False
        assert result.candidate.source_file == "/nonexistent/file.py"
        assert "not found" in result.candidate.rationale.lower()
        assert result.audit_report.get("reason") == "Source file not found"

    def test_empty_source_returns_rejected(self) -> None:
        proposal = MockProposal(content={"source": "", "confidence": 0.9})
        result = EvolutionLoop()._apply_proposal(proposal)

        assert result.accepted is False
        assert result.candidate.source_file == ""
        assert "not found" in result.candidate.rationale.lower()

    def test_missing_source_key_returns_rejected(self) -> None:
        """When content has no 'source' key, proposal is rejected."""
        proposal = MockProposal(content={"confidence": 0.9})
        result = EvolutionLoop()._apply_proposal(proposal)

        assert result.accepted is False

    def test_low_confidence_rejected(self, tmp_path: Path) -> None:
        """When confidence < 0.5, proposal is rejected regardless of dry_run."""
        target = tmp_path / "sample.py"
        target.write_text("def foo(x): return x\n")

        proposal = MockProposal(
            content={"source": str(target), "confidence": 0.3},
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=False)

        assert result.accepted is False
        assert result.candidate.fitness_score == 0.3
        assert result.audit_report.get("reason") == "low_fitness"

    def test_boundary_confidence_0_5_with_valid_patch_type(self, tmp_path: Path) -> None:
        """Confidence == 0.5 passes the fitness gate with a valid patch_type."""
        target = tmp_path / "sample.py"
        target.write_text("def foo(x):\n    return x\n")

        proposal = MockProposal(
            content={
                "source": str(target),
                "patch_type": "add_type_hint",
                "confidence": 0.5,
                "function_name": "foo",
                "return_type": True,
                "type_hint": "str",
            },
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=False)

        assert result.accepted is True
        assert result.candidate.fitness_score == 0.5

    def test_unknown_patch_type_returns_rejected(self, tmp_path: Path) -> None:
        """With valid source and high confidence but unknown patch_type,
        _generate_ast_patch returns None → proposal is rejected."""
        target = tmp_path / "sample.py"
        target.write_text("def foo(x): return x\n")

        # No patch_type key → _generate_ast_patch returns None for empty string
        proposal = MockProposal(
            content={"source": str(target), "confidence": 0.9},
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=False)

        assert result.accepted is False
        assert "Could not generate patch" in result.audit_report.get("reason", "")

    def test_add_type_hint_patch_dry_run_true(
        self, tmp_path: Path
    ) -> None:
        """dry_run=True still marks accepted but does NOT write file."""
        target = tmp_path / "sample.py"
        original = "def foo(x): return x\n"
        target.write_text(original)

        proposal = MockProposal(
            proposal_id="pid-99",
            proposal_type="type_hint",
            finding_id="fid-42",
            content={
                "source": str(target),
                "patch_type": "add_type_hint",
                "confidence": 0.9,
                "subject": "Add type hints",
                "function_name": "foo",
                "return_type": True,
                "type_hint": "str",
            },
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=True)

        assert result.accepted is True
        assert result.audit_report.get("dry_run") is True
        assert result.audit_report.get("applied") is None
        # File must NOT be modified
        assert target.read_text() == original

    def test_add_type_hint_patch_dry_run_false(
        self, tmp_path: Path
    ) -> None:
        """dry_run=False writes the patched source and marks applied=True.

        Uses a multi-line function so the return-type insertion lands cleanly
        on the closing colon of the signature (e.g. ``def foo(x)\\n    -> str:``).
        """
        target = tmp_path / "sample.py"
        original = "def foo(x):\n    return x\n"
        target.write_text(original)

        proposal = MockProposal(
            proposal_id="pid-99",
            proposal_type="type_hint",
            finding_id="fid-42",
            content={
                "source": str(target),
                "patch_type": "add_type_hint",
                "confidence": 0.9,
                "subject": "Add type hints",
                "function_name": "foo",
                "return_type": True,
                "type_hint": "str",
            },
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=False)

        assert result.accepted is True
        assert result.audit_report.get("dry_run") is False
        assert result.audit_report.get("applied") is True
        assert result.audit_report.get("validated") is True
        patched = target.read_text()
        assert "-> str" in patched
        assert "fid-42" in result.candidate.rationale

    def test_proposal_fields_preserved_in_result(self, tmp_path: Path) -> None:
        """proposal_type and finding_id are correctly propagated."""
        target = tmp_path / "sample.py"
        target.write_text("def foo(x):\n    return x\n")

        proposal = MockProposal(
            proposal_id="pid-99",
            proposal_type="refactor_long_function",
            finding_id="fid-42",
            content={
                "source": str(target),
                "patch_type": "add_type_hint",
                "confidence": 0.7,
                "subject": "Split long function",
                "function_name": "foo",
                "return_type": True,
                "type_hint": "str",
            },
        )
        result = EvolutionLoop()._apply_proposal(proposal, dry_run=False)

        assert result.candidate.source_file == str(target)
        assert result.candidate.fitness_score == 0.7
        assert result.audit_report.get("proposal_type") == "refactor_long_function"
        assert result.audit_report.get("patch_type") == "add_type_hint"
        assert "fid-42" in result.candidate.rationale
        assert result.timestamp > 0


# =========================================================================
# generate_unified_diff
# =========================================================================


class TestGenerateUnifiedDiff:
    def test_identical_sources_returns_empty_diff(self) -> None:
        source = "def foo(x):\n    return x\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(source, source)
        assert diff == ""

    def test_single_line_change(self) -> None:
        original = "def foo(x):\n    return x\n"
        patched = "def foo(x):\n    return x + 1\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(original, patched)
        assert "def foo(x):\n" in diff
        assert "---" in diff or "+++" in diff  # unified diff header
        assert "@@" in diff  # hunk marker

    def test_addition_only(self) -> None:
        original = "x = 1\n"
        patched = "x = 1\ny = 2\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(original, patched)
        assert "+y = 2" in diff

    def test_removal_only(self) -> None:
        original = "x = 1\ny = 2\n"
        patched = "x = 1\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(original, patched)
        assert "-y = 2" in diff

    def test_context_lines(self) -> None:
        original = "line1\nline2\nline3\nline4\nline5\n"
        patched = "line1\nline2\nCHANGED\nline4\nline5\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(original, patched, context_lines=2)
        assert "CHANGED" in diff
        assert "line1" in diff  # context preserved
        assert "line4" in diff  # context preserved

    def test_file_headers_present(self) -> None:
        original = "a = 1\n"
        patched = "a = 2\n"
        loop = EvolutionLoop()
        diff = loop.generate_unified_diff(original, patched, from_file="orig.py", to_file="new.py")
        assert "orig.py" in diff
        assert "new.py" in diff


# =========================================================================
# generate_and_validate_diff
# =========================================================================


class TestGenerateAndValidateDiff:
    def test_valid_patched_source(self) -> None:
        original = "def foo(x):\n    return x\n"
        patched = "def foo(x):\n    return x + 1\n"
        loop = EvolutionLoop()
        result = loop.generate_and_validate_diff(original, patched)
        assert result["valid"] is True
        assert result["has_changes"] is True
        assert "diff" in result
        assert "@@" in result["diff"]

    def test_invalid_patched_source(self) -> None:
        original = "def foo(x):\n    return x\n"
        patched = "def foo(  BROKEN SYNTAX\n"
        loop = EvolutionLoop()
        result = loop.generate_and_validate_diff(original, patched)
        assert result["valid"] is False
        assert "sandbox_msg" in result

    def test_identical_no_changes(self) -> None:
        original = "x = 1\n"
        patched = "x = 1\n"
        loop = EvolutionLoop()
        result = loop.generate_and_validate_diff(original, patched)
        assert result["has_changes"] is False
        assert result["diff"] == ""
        assert result["valid"] is True


# =========================================================================
# dataclass smoke tests
# =========================================================================


class TestDataclasses:
    def test_candidate_defaults(self) -> None:
        c = EvolutionCandidate("f.py", "change", "reason")
        assert c.fitness_score == 0.0

    def test_candidate_fields(self) -> None:
        c = EvolutionCandidate("a.py", "ch", "why", fitness_score=0.75)
        assert c.source_file == "a.py"
        assert c.fitness_score == 0.75

    def test_result_defaults(self) -> None:
        c = EvolutionCandidate("f.py", "c", "r")
        r = EvolutionResult(candidate=c, accepted=True)
        assert r.accepted is True
        assert isinstance(r.audit_report, dict)
        assert r.timestamp > 0
