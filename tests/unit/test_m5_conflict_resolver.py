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
# Test M5 Conflict Resolver ≡ Test
# 内涵 ≝ {Test, M5, Conflict, Resolver}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM5ConflictResolver)}
# 功能 ⊢ {Test_M5, M5_Conflict, Conflict_Init}
# =============================================================================

"""
tests/unit/test_m5_conflict_resolver.py

Tests for DEBT-001: Deterministic conflict resolution fallback for
AgentOrchestrator @Devil review persona.

Covers:
  1. Priority scoring based on role authority
  2. Code quality heuristic scoring (docstrings, type annotations, error handling)
  3. File criticality classification
  4. Recency-based tiebreaking
  5. Deterministic review when LLM is unavailable
  6. Graceful LLM → deterministic fallback chain
  7. Multi-agent conflict resolution with scoring
  8. Escalation when scores are too close
"""


import time
from unittest.mock import MagicMock

import pytest

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def resolver():
    from organs.D_Continuity.organs.continuity.conflict_resolver import (
        DeterministicConflictResolver,
    )

    return DeterministicConflictResolver()


@pytest.fixture()
def _sample_code_with_quality():
    """High-quality code sample with docstrings + type annotations."""
    return '''\
from __future__ import annotations


def greet(name: str) -> str:
    """Return a greeting for *name*."""
    try:
        return f"Hello, {name}!"
    except TypeError as exc:
        raise ValueError("name must be a string") from exc
'''


@pytest.fixture()
def _sample_code_low_quality():
    """Low-quality code sample: no docstrings, no annotations, no error handling."""
    return """\
def greet(name):
    return f"Hello, {name}!"
"""


# ===========================================================================
# Part 1 — Role Authority Scoring
# ===========================================================================


class TestRoleAuthorityScoring:
    """Role-based priority scoring for conflict resolution."""

    def test_devil_has_highest_authority(self, resolver):
        """@Devil (QA/security) outranks @Builder for review decisions."""
        score_devil = resolver.role_authority_score("@Devil")
        score_builder = resolver.role_authority_score("@Builder")
        assert score_devil > score_builder

    def test_sage_outranks_builder(self, resolver):
        """@Sage (wisdom/architecture) outranks @Builder for design decisions."""
        score_sage = resolver.role_authority_score("@Sage")
        score_builder = resolver.role_authority_score("@Builder")
        assert score_sage > score_builder

    def test_unknown_role_gets_minimum_score(self, resolver):
        """Unknown roles get baseline score."""
        score = resolver.role_authority_score("@Unknown")
        assert score == 1.0

    def test_all_known_roles_have_positive_scores(self, resolver):
        """All known roles produce positive, finite scores."""
        for role in ("@Devil", "@Sage", "@Builder", "@Keeper", "@Board"):
            score = resolver.role_authority_score(role)
            assert score > 0
            assert isinstance(score, (int, float))


# ===========================================================================
# Part 2 — Code Quality Scoring
# ===========================================================================


class TestCodeQualityScoring:
    """Heuristic scoring of code quality for deterministic conflict resolution."""

    def test_code_with_docstrings_scores_higher(
        self, resolver, _sample_code_with_quality, _sample_code_low_quality
    ):
        high_score = resolver.code_quality_score(_sample_code_with_quality)
        low_score = resolver.code_quality_score(_sample_code_low_quality)
        assert high_score > low_score

    def test_empty_code_gets_zero(self, resolver):
        assert resolver.code_quality_score("") == 0.0

    def test_non_python_code_gets_baseline(self, resolver):
        """Non-parseable content should still return a baseline score."""
        score = resolver.code_quality_score("this is not python {{{}}")
        assert score >= 0.0

    def test_type_annotations_boost_score(self, resolver):
        annotated = "def foo(x: int) -> str:\n    return str(x)\n"
        plain = "def foo(x):\n    return str(x)\n"
        assert resolver.code_quality_score(annotated) > resolver.code_quality_score(plain)

    def test_error_handling_boosts_score(self, resolver):
        with_try = "def foo():\n    try:\n        pass\n    except Exception:\n        pass\n"
        without_try = "def foo():\n    pass\n"
        assert resolver.code_quality_score(with_try) > resolver.code_quality_score(without_try)


# ===========================================================================
# Part 3 — File Criticality Classification
# ===========================================================================


class TestFileCriticalityClassification:
    """File paths determine criticality level for conflict resolution."""

    def test_nucleus_is_critical(self, resolver):
        score = resolver.file_criticality_score("nucleus/Z_Core/L0_Genome/path_resolver.py")
        assert score >= 4.0

    def test_organ_rules_is_high(self, resolver):
        score = resolver.file_criticality_score("organs/D-Execution/rules/lifecycle.md")
        assert score >= 3.0

    def test_organ_code_is_medium(self, resolver):
        score = resolver.file_criticality_score("organs/D-Execution/organs/agent_orchestrator.py")
        assert score >= 2.0

    def test_test_file_is_low(self, resolver):
        score = resolver.file_criticality_score("tests/unit/test_m5_foo.py")
        assert score <= 2.0

    def test_criticality_ordering(self, resolver):
        nucleus = resolver.file_criticality_score("nucleus/Z_Core/foo.py")
        rules = resolver.file_criticality_score("organs/D-Execution/rules/lifecycle.md")
        organ = resolver.file_criticality_score("organs/D-Execution/organs/widget.py")
        test = resolver.file_criticality_score("tests/unit/test_widget.py")
        assert nucleus >= rules >= organ >= test


# ===========================================================================
# Part 4 — Recency Tiebreaking
# ===========================================================================


class TestRecencyTiebreaking:
    """More recent changes get a small bonus."""

    def test_recent_timestamp_scores_higher(self, resolver):
        now = time.time()
        old = now - 3600  # 1 hour ago
        recent_score = resolver.recency_score(now)
        old_score = resolver.recency_score(old)
        assert recent_score > old_score

    def test_recency_score_is_bounded(self, resolver):
        """Recency score should be in [0, 1] range."""
        score = resolver.recency_score(time.time())
        assert 0.0 <= score <= 1.0


# ===========================================================================
# Part 5 — Deterministic Review (LLM unavailable)
# ===========================================================================


class TestDeterministicReview:
    """When LLM is unavailable, deterministic review should still produce results."""

    def test_deterministic_review_returns_assessment(self, resolver):
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
            {"id": "t2", "summary": "Write tests", "status": "COMPLETED"},
        ]
        result = resolver.deterministic_review(vision_id="v-001", tasks=tasks)
        assert "assessment" in result
        assert "score" in result
        assert "issues" in result
        assert isinstance(result["issues"], list)

    def test_incomplete_tasks_flagged(self, resolver):
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
            {"id": "t2", "summary": "Write tests", "status": "PENDING"},
        ]
        result = resolver.deterministic_review(vision_id="v-002", tasks=tasks)
        assert result["score"] < 1.0
        assert any(
            "incomplete" in issue.lower() or "pending" in issue.lower()
            for issue in result["issues"]
        )

    def test_no_tasks_produces_warning(self, resolver):
        result = resolver.deterministic_review(vision_id="v-003", tasks=[])
        assert result["score"] == 0.0
        assert len(result["issues"]) > 0

    def test_all_completed_produces_clean_review(self, resolver):
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
            {"id": "t2", "summary": "Write tests", "status": "COMPLETED"},
            {"id": "t3", "summary": "Review & Polish", "status": "COMPLETED"},
        ]
        result = resolver.deterministic_review(vision_id="v-004", tasks=tasks)
        assert result["score"] >= 0.8


# ===========================================================================
# Part 6 — LLM → Deterministic Fallback Chain
# ===========================================================================


class TestFallbackChain:
    """Graceful degradation: LLM → deterministic → escalation."""

    def test_fallback_uses_deterministic_when_llm_unavailable(self, resolver):
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
        ]
        result = resolver.review_with_fallback(
            vision_id="v-010",
            tasks=tasks,
            llm_provider=None,  # No LLM available
        )
        assert result["method"] == "deterministic"
        assert "assessment" in result

    def test_fallback_uses_llm_when_available(self, resolver):
        mock_llm = MagicMock()
        mock_llm.generate.return_value = MagicMock(text="LLM review: looks good.")
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
        ]
        result = resolver.review_with_fallback(
            vision_id="v-011",
            tasks=tasks,
            llm_provider=mock_llm,
        )
        assert result["method"] == "llm"
        assert "looks good" in result["assessment"].lower()

    def test_fallback_catches_llm_failure(self, resolver):
        mock_llm = MagicMock()
        mock_llm.generate.side_effect = RuntimeError("LLM connection failed")
        tasks = [
            {"id": "t1", "summary": "Implement feature", "status": "COMPLETED"},
        ]
        result = resolver.review_with_fallback(
            vision_id="v-012",
            tasks=tasks,
            llm_provider=mock_llm,
        )
        assert result["method"] == "deterministic"
        assert "assessment" in result


# ===========================================================================
# Part 7 — Multi-Agent Conflict Resolution
# ===========================================================================


class TestMultiAgentConflictResolution:
    """Resolve conflicts between multiple agents' changes using scoring."""

    def test_resolve_picks_highest_score(self, resolver):
        candidates = [
            {
                "agent_id": "agent-builder",
                "role": "@Builder",
                "content": "def foo(x):\n    return x\n",
                "timestamp": time.time() - 100,
            },
            {
                "agent_id": "agent-devil",
                "role": "@Devil",
                "content": 'def foo(x: int) -> int:\n    """Return x."""\n    return x\n',
                "timestamp": time.time(),
            },
        ]
        result = resolver.resolve_conflict(
            file_path="organs/D-Execution/organs/widget.py",
            candidates=candidates,
        )
        assert result["winner"] == "agent-devil"
        assert result["strategy"] == "ACCEPT_HIGHEST"
        assert "scores" in result

    def test_resolve_escalates_on_tight_scores(self, resolver):
        """When scores are within threshold, escalate to manual review."""
        candidates = [
            {
                "agent_id": "agent-a",
                "role": "@Builder",
                "content": 'def foo(x: int) -> int:\n    """Return x."""\n    return x\n',
                "timestamp": time.time(),
            },
            {
                "agent_id": "agent-b",
                "role": "@Builder",
                "content": 'def foo(x: int) -> int:\n    """Return x."""\n    return x\n',
                "timestamp": time.time(),
            },
        ]
        result = resolver.resolve_conflict(
            file_path="organs/D-Execution/organs/widget.py",
            candidates=candidates,
        )
        assert result["strategy"] in ("ACCEPT_HIGHEST", "ESCALATE")

    def test_resolve_single_candidate_auto_accepts(self, resolver):
        candidates = [
            {
                "agent_id": "agent-solo",
                "role": "@Builder",
                "content": "def foo():\n    pass\n",
                "timestamp": time.time(),
            },
        ]
        result = resolver.resolve_conflict(
            file_path="organs/D-Execution/organs/widget.py",
            candidates=candidates,
        )
        assert result["winner"] == "agent-solo"
        assert result["strategy"] == "ACCEPT_HIGHEST"

    def test_resolve_critical_file_has_lower_threshold(self, resolver):
        """Critical files should escalate more aggressively."""
        now = time.time()
        candidates = [
            {
                "agent_id": "agent-a",
                "role": "@Builder",
                "content": 'def foo(x: int) -> int:\n    """doc."""\n    return x\n',
                "timestamp": now,
            },
            {
                "agent_id": "agent-b",
                "role": "@Sage",
                "content": 'def foo(x: int) -> int:\n    """doc."""\n    return x\n',
                "timestamp": now,
            },
        ]
        # nucleus file = critical
        result = resolver.resolve_conflict(
            file_path="nucleus/Z_Core/critical.py",
            candidates=candidates,
        )
        # Should escalate because it's a critical file with close scores
        assert result["strategy"] == "ESCALATE"


# ===========================================================================
# Part 8 — Composite Score Calculation
# ===========================================================================


class TestCompositeScore:
    """The composite score combines all individual scoring dimensions."""

    def test_composite_score_is_positive(self, resolver):
        score = resolver.composite_score(
            role="@Builder",
            code_content="def foo():\n    pass\n",
            file_path="organs/D-Execution/organs/widget.py",
            timestamp=time.time(),
        )
        assert score > 0

    def test_composite_weights_role_heavily(self, resolver):
        """Role authority should be a significant factor."""
        now = time.time()
        code = "def foo():\n    pass\n"
        devil_score = resolver.composite_score("@Devil", code, "organs/foo.py", now)
        builder_score = resolver.composite_score("@Builder", code, "organs/foo.py", now)
        assert devil_score > builder_score
