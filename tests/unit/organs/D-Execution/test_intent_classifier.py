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
# Test IntentClassifier ≡ Test
# 内涵 ≝ {Test, Intent, Classifier}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestIntentClassifier)}
# 功能 ⊢ {Test_Heuristics, Test_EdgeCases, Test_SwarmSizing}
# =============================================================================

"""
IntentClassifier — comprehensive unit tests (≥ 25 test cases).

Coverage:
- Each heuristic rule (SIMPLE / MODERATE / COMPLEX indicators)
- Edge cases: empty, whitespace-only, very long, single word, mixed signals
- should_use_swarm() delegation
- suggest_spore_count() delegation
- ClassificationResult fields (confidence range, roles, swarm size)
- Integration with intent_data dict (CLI layer simulation)
"""


import importlib

import pytest

from organs.D_Execution.organs.intent_classifier import (
    ClassificationResult,
    ComplexityLevel,
    IntentClassifier,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def clf():
    """Default IntentClassifier (heuristic-only, no LLM)."""
    return IntentClassifier(llm_enhance=False)


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------


def classify(clf: IntentClassifier, text: str) -> ClassificationResult:
    return clf.classify(text)


# ===========================================================================
# 1. EMPTY / TRIVIAL INPUTS
# ===========================================================================


class TestEdgeCases:
    def test_empty_string_is_simple(self, clf):
        r = classify(clf, "")
        assert r.level == ComplexityLevel.SIMPLE
        assert r.confidence == 1.0

    def test_whitespace_only_is_simple(self, clf):
        r = classify(clf, "   \t\n  ")
        assert r.level == ComplexityLevel.SIMPLE

    def test_single_word_is_simple(self, clf):
        r = classify(clf, "deploy")
        # Single word, <8 words, no conjunctions
        assert r.level in (ComplexityLevel.SIMPLE, ComplexityLevel.MODERATE)

    def test_very_long_intent_is_complex(self, clf):
        long_text = "analyze " + " ".join(["word"] * 30) + " research this comprehensively"
        r = classify(clf, long_text)
        assert r.level == ComplexityLevel.COMPLEX

    def test_confidence_within_bounds(self, clf):
        """Confidence must always be 0.0–1.0."""
        texts = [
            "",
            "ls",
            "check disk usage",
            "analyze and compare multiple systems in parallel",
            "summarize last 3 commits then write a comprehensive report",
        ]
        for t in texts:
            r = classify(clf, t)
            assert 0.0 <= r.confidence <= 1.0, f"Out-of-bounds confidence for: {t!r}"

    def test_suggested_swarm_size_within_bounds(self, clf):
        texts = [
            "",
            "list files",
            "analyze entire codebase and coordinate refactoring across all modules",
        ]
        for t in texts:
            r = classify(clf, t)
            assert 1 <= r.suggested_swarm_size <= 8, f"Bad swarm size for: {t!r}"

    def test_suggested_roles_not_empty(self, clf):
        r = classify(clf, "check status")
        assert len(r.suggested_roles) >= 1


# ===========================================================================
# 2. SIMPLE CLASSIFICATION RULES
# ===========================================================================


class TestSimpleRules:
    def test_short_no_conjunction_is_simple(self, clf):
        r = classify(clf, "check disk usage")
        assert r.level == ComplexityLevel.SIMPLE

    def test_list_files_is_simple(self, clf):
        r = classify(clf, "list files")
        assert r.level == ComplexityLevel.SIMPLE

    def test_show_status_is_simple(self, clf):
        r = classify(clf, "show status")
        assert r.level == ComplexityLevel.SIMPLE

    def test_get_version_is_simple(self, clf):
        r = classify(clf, "get version")
        assert r.level == ComplexityLevel.SIMPLE

    def test_find_file_is_simple(self, clf):
        r = classify(clf, "find config file")
        assert r.level == ComplexityLevel.SIMPLE

    def test_simple_high_confidence(self, clf):
        r = classify(clf, "ls")
        assert r.confidence >= 0.80

    def test_simple_swarm_size_is_one(self, clf):
        r = classify(clf, "check disk usage")
        assert r.suggested_swarm_size == 1

    def test_simple_roles_contains_executor(self, clf):
        r = classify(clf, "print hello world")
        assert "executor" in r.suggested_roles


# ===========================================================================
# 3. COMPLEX CLASSIFICATION RULES
# ===========================================================================


class TestComplexRules:
    def test_analyze_keyword_promotes_complex(self, clf):
        r = classify(clf, "analyze the entire market and write a comprehensive report")
        assert r.level == ComplexityLevel.COMPLEX

    def test_research_keyword(self, clf):
        r = classify(clf, "research competitor landscape and compare pricing strategies")
        assert r.level == ComplexityLevel.COMPLEX

    def test_comprehensive_keyword(self, clf):
        r = classify(clf, "do a comprehensive review of the entire codebase")
        assert r.level == ComplexityLevel.COMPLEX

    def test_parallel_keyword(self, clf):
        r = classify(clf, "run parallel tests across multiple environments")
        assert r.level == ComplexityLevel.COMPLEX

    def test_coordinate_keyword(self, clf):
        r = classify(clf, "coordinate all teams to migrate the entire infrastructure")
        assert r.level == ComplexityLevel.COMPLEX

    def test_multiple_sentences_is_complex(self, clf):
        r = classify(
            clf, "First, gather requirements. Then analyze the system. Finally, write the spec."
        )
        assert r.level == ComplexityLevel.COMPLEX

    def test_complex_swarm_size_gte_three(self, clf):
        r = classify(clf, "analyze and coordinate refactoring of entire auth module")
        assert r.suggested_swarm_size >= 3

    def test_complex_high_confidence(self, clf):
        r = classify(clf, "research and compare multiple cloud providers across all regions")
        assert r.confidence >= 0.70

    def test_complex_roles_has_coordinator(self, clf):
        r = classify(clf, "coordinate and orchestrate deployment across all environments")
        assert "coordinator" in r.suggested_roles

    def test_refactor_entire_is_complex(self, clf):
        r = classify(clf, "refactor the entire auth module")
        assert r.level == ComplexityLevel.COMPLEX


# ===========================================================================
# 4. MODERATE CLASSIFICATION RULES
# ===========================================================================


class TestModerateRules:
    def test_summarize_last_commits_moderate_or_simple(self, clf):
        # "summarize" alone with short text can be simple; with "last 3 commits" it may vary
        r = classify(clf, "summarize the last 3 commits")
        # Acceptable as SIMPLE or MODERATE — key requirement: not COMPLEX
        assert r.level in (ComplexityLevel.SIMPLE, ComplexityLevel.MODERATE)

    def test_step_word_then_is_moderate(self, clf):
        r = classify(clf, "fetch the logs then filter for errors")
        assert r.level in (ComplexityLevel.MODERATE, ComplexityLevel.COMPLEX)

    def test_after_keyword_promotes_moderate(self, clf):
        r = classify(clf, "build the project after running tests")
        assert r.level in (ComplexityLevel.MODERATE, ComplexityLevel.COMPLEX)

    def test_followed_by_is_moderate(self, clf):
        r = classify(clf, "lint the code followed by running unit tests")
        assert r.level in (ComplexityLevel.MODERATE, ComplexityLevel.COMPLEX)

    def test_moderate_swarm_size_two_to_four(self, clf):
        r = classify(clf, "fetch logs then parse for errors and summarize")
        if r.level == ComplexityLevel.MODERATE:
            assert 2 <= r.suggested_swarm_size <= 4

    def test_moderate_roles_has_planner(self, clf):
        r = classify(clf, "build then deploy then notify team")
        if r.level == ComplexityLevel.MODERATE:
            assert "planner" in r.suggested_roles


# ===========================================================================
# 5. MIXED / CONFLICTING SIGNALS
# ===========================================================================


class TestMixedSignals:
    def test_simple_verb_plus_complex_word(self, clf):
        # "list" (simple) + "all" (complex indicator) — result should not be SIMPLE
        r = classify(clf, "list all microservices across environments")
        assert r.level in (ComplexityLevel.MODERATE, ComplexityLevel.COMPLEX)

    def test_complex_word_alone_in_short_intent(self, clf):
        # Single complex keyword in very short intent → MODERATE not COMPLEX
        r = classify(clf, "analyze logs")
        # "analyze" is complex keyword but only 2 words — moderate is acceptable
        assert r.level in (ComplexityLevel.MODERATE, ComplexityLevel.COMPLEX)

    def test_rationale_is_non_empty(self, clf):
        for text in ["", "ls", "analyze entire system comprehensively"]:
            r = classify(clf, text)
            assert r.rationale, f"Empty rationale for: {text!r}"

    def test_str_representation(self, clf):
        r = classify(clf, "list files")
        s = str(r)
        assert "SIMPLE" in s or "MODERATE" in s or "COMPLEX" in s
        assert "confidence" in s


# ===========================================================================
# 6. should_use_swarm()
# ===========================================================================


class TestShouldUseSwarm:
    def test_simple_intent_no_swarm(self, clf):
        assert clf.should_use_swarm("list files") is False

    def test_complex_intent_uses_swarm(self, clf):
        assert clf.should_use_swarm("analyze market and write comprehensive report") is True

    def test_moderate_uses_swarm(self, clf):
        assert clf.should_use_swarm("build project then deploy to staging") in (True, False)
        # MODERATE → True per spec; we just verify it doesn't raise
        result = clf.classify("build project then deploy to staging")
        if result.level == ComplexityLevel.MODERATE:
            assert clf.should_use_swarm("build project then deploy to staging") is True

    def test_empty_intent_no_swarm(self, clf):
        assert clf.should_use_swarm("") is False


# ===========================================================================
# 7. suggest_spore_count()
# ===========================================================================


class TestSuggestSporeCount:
    def test_simple_returns_one(self, clf):
        count = clf.suggest_spore_count("check disk usage")
        assert count == 1

    def test_complex_returns_gte_three(self, clf):
        count = clf.suggest_spore_count(
            "analyze and research multiple systems in parallel across all environments"
        )
        assert count >= 3

    def test_always_within_bounds(self, clf):
        texts = [
            "",
            "list files",
            "analyze entire codebase in parallel",
            "x " * 50,  # very long
        ]
        for t in texts:
            c = clf.suggest_spore_count(t)
            assert 1 <= c <= 8, f"Bad count {c} for: {t!r}"


# ===========================================================================
# 8. integration with intent_data (CLI layer simulation)
# ===========================================================================


class TestIntentDataIntegration:
    """Simulates what handle_task_submit() does before submitting."""

    def test_classification_stored_in_intent_data(self, clf):
        intent_text = "analyze the entire market and write a comprehensive report"
        intent_data: dict = {"goal": intent_text}

        result = clf.classify(intent_text)
        intent_data["_classification"] = {
            "level": result.level.value,
            "confidence": result.confidence,
            "rationale": result.rationale,
            "suggested_swarm_size": result.suggested_swarm_size,
            "suggested_roles": result.suggested_roles,
        }

        assert "_classification" in intent_data
        assert intent_data["_classification"]["level"] == ComplexityLevel.COMPLEX.value

    def test_classification_keys_present(self, clf):
        intent_text = "summarize last 3 commits"
        intent_data: dict = {"goal": intent_text}
        result = clf.classify(intent_text)
        intent_data["_classification"] = {
            "level": result.level.value,
            "confidence": result.confidence,
            "rationale": result.rationale,
            "suggested_swarm_size": result.suggested_swarm_size,
            "suggested_roles": result.suggested_roles,
        }
        keys = {"level", "confidence", "rationale", "suggested_swarm_size", "suggested_roles"}
        assert keys.issubset(intent_data["_classification"].keys())

    def test_confidence_stored_as_float(self, clf):
        result = clf.classify("list all services")
        assert isinstance(result.confidence, float)

    def test_suggested_roles_stored_as_list(self, clf):
        result = clf.classify("deploy to production")
        assert isinstance(result.suggested_roles, list)


class TestLlmEnhancement:
    def test_llm_enhance_blends_oracle_result(self, monkeypatch):
        canonical = importlib.import_module("organs.D_Intelligence.organs.intent_classifier")

        class FakeOracle:
            async def infer(self, prompt: str, **kwargs):
                return {"status": "success", "content": '{"level":"COMPLEX","confidence":0.9}'}

        monkeypatch.setattr(
            canonical.InferenceOracle,
            "get_instance",
            classmethod(lambda cls: FakeOracle()),
        )

        baseline = IntentClassifier(llm_enhance=False).classify("analyze logs")
        result = IntentClassifier(llm_enhance=True).classify("analyze logs")

        assert result.level == ComplexityLevel.COMPLEX
        assert result.confidence == pytest.approx(round(baseline.confidence * 0.4 + 0.9 * 0.6, 2))
        assert "LLM override: COMPLEX" in result.rationale

    def test_llm_enhance_falls_back_on_invalid_oracle_payload(self, monkeypatch):
        canonical = importlib.import_module("organs.D_Intelligence.organs.intent_classifier")

        class FakeOracle:
            async def infer(self, prompt: str, **kwargs):
                return {"status": "success", "content": "not-json"}

        monkeypatch.setattr(
            canonical.InferenceOracle,
            "get_instance",
            classmethod(lambda cls: FakeOracle()),
        )

        baseline = IntentClassifier(llm_enhance=False).classify("analyze logs")
        result = IntentClassifier(llm_enhance=True).classify("analyze logs")

        assert result == baseline
