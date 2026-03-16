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
from __future__ import annotations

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
            "type" in c.rationale.lower() or "annotation" in c.rationale.lower()
            for c in candidates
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
            "bare" in c.rationale.lower() and "except" in c.rationale.lower()
            for c in candidates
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
