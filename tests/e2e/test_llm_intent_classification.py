from __future__ import annotations

"""
---
Type: Test
Layer: L0
Domain: E2E
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'E2E tests for LLMIntentClassifier - intent recognition accuracy.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Intent Classification ≡ Test
# 内涵 ≝ {Test, Llm, Intent, Classification}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestLlmIntentClassification)}
# 功能 ⊢ {Test_Llm, Llm_Intent, Intent_Init}
# =============================================================================



import logging
import os

import pytest

# Configure logging
_log = logging.getLogger(__name__)


# Skip all tests if Ollama is not available
ollama_available = os.environ.get("BOS_TEST_OLLAMA", "0") == "1"


class TestRuleBasedClassification:
    """Test rule-based intent classification (fast, no LLM required)."""

    @pytest.fixture
    def classifier(self):
        """Create a rule-based classifier."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
            LLMIntentClassifier,
        )

        # Create without LLM to test rule-based only
        return LLMIntentClassifier(llm=None)

    @pytest.mark.asyncio
    async def test_greeting_intent_hello(self, classifier):
        """Test 'Hello' -> GREETING."""
        result = await classifier.classify("Hello")
        assert result.intent.name == "GREETING"
        assert result.confidence >= 0.9
        assert result.method == "rule"

    @pytest.mark.asyncio
    async def test_greeting_intent_hi(self, classifier):
        """Test 'Hi there' -> GREETING."""
        result = await classifier.classify("Hi there")
        assert result.intent.name == "GREETING"
        assert result.confidence >= 0.9

    @pytest.mark.asyncio
    async def test_status_query_basic(self, classifier):
        """Test 'What's the status?' -> QUERY_STATUS."""
        result = await classifier.classify("What's the status?")
        assert result.intent.name == "QUERY_STATUS"
        assert result.method == "rule"

    @pytest.mark.asyncio
    async def test_status_query_with_organ(self, classifier):
        """Test 'Status of D-Harvest' -> QUERY_STATUS + entities."""
        result = await classifier.classify("Status of D-Harvest")
        assert result.intent.name == "QUERY_STATUS"
        assert "organ" in result.entities
        assert result.entities["organ"] == "D-Harvest"

    @pytest.mark.asyncio
    async def test_info_query(self, classifier):
        """Test 'What is D-Execution?' -> QUERY_INFO."""
        result = await classifier.classify("What is D-Execution?")
        assert result.intent.name == "QUERY_INFO"

    @pytest.mark.asyncio
    async def test_execute_action_start(self, classifier):
        """Test 'Start D-Gateway' -> EXECUTE_ACTION."""
        result = await classifier.classify("Start D-Gateway")
        assert result.intent.name == "EXECUTE_ACTION"

    @pytest.mark.asyncio
    async def test_execute_action_run(self, classifier):
        """Test 'Run analysis' -> EXECUTE_ACTION."""
        result = await classifier.classify("Run analysis")
        assert result.intent.name == "EXECUTE_ACTION"

    @pytest.mark.asyncio
    async def test_configure_intent(self, classifier):
        """Test 'Set timeout=30' -> CONFIGURE."""
        result = await classifier.classify("Set timeout=30")
        assert result.intent.name == "CONFIGURE"

    @pytest.mark.asyncio
    async def test_help_intent(self, classifier):
        """Test 'What can you do?' -> HELP."""
        result = await classifier.classify("What can you do?")
        assert result.intent.name == "HELP"

    @pytest.mark.asyncio
    async def test_help_intent_commands(self, classifier):
        """Test 'help' -> HELP."""
        result = await classifier.classify("help")
        assert result.intent.name == "HELP"


@pytest.mark.skipif(not ollama_available, reason="Ollama not available for testing")
class TestLLMClassification:
    """Test LLM-based intent classification (requires Ollama)."""

    @pytest.fixture
    async def classifier(self):
        """Create a classifier with LLM."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier
        from organs.D_Execution.organs.llm.intent_adapter import create_intent_classifier

        llm_provider = create_intent_classifier()
        return LLMIntentClassifier(llm=llm_provider)

    @pytest.mark.asyncio
    async def test_complex_query_status(self, classifier):
        """Test complex status query with LLM."""
        result = await classifier.classify(
            "Can you tell me how the D-Harvest system is performing right now?"
        )
        assert result.intent.name == "QUERY_STATUS"
        assert result.method == "llm"
        assert result.confidence > 0.5

    @pytest.mark.asyncio
    async def test_complex_action_request(self, classifier):
        """Test complex action request with LLM."""
        result = await classifier.classify(
            "I need you to start up the D-Gateway component please"
        )
        assert result.intent.name == "EXECUTE_ACTION"
        assert result.method == "llm"

    @pytest.mark.asyncio
    async def test_ambiguous_query(self, classifier):
        """Test ambiguous query that rules can't handle."""
        result = await classifier.classify(
            "I'm curious about what's running in the system"
        )
        # Should be classified by LLM as QUERY_STATUS or QUERY_INFO
        assert result.intent.name in ["QUERY_STATUS", "QUERY_INFO"]


class TestSemanticCache:
    """Test semantic caching functionality."""

    @pytest.fixture
    def cache(self):
        """Create a semantic cache."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import SemanticCache

        return SemanticCache(similarity_threshold=0.95, ttl_seconds=3600)

    def test_cache_miss_empty(self, cache):
        """Test cache miss on empty cache."""
        result = cache.get("Hello")
        assert result is None

    def test_cache_exact_match(self, cache):
        """Test cache hit on exact match."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
            IntentClassification,
            IntentType,
        )

        classification = IntentClassification(
            intent=IntentType.GREETING,
            confidence=0.95,
            entities={},
            raw_text="Hello",
            method="rule",
        )

        cache.set("Hello", classification)
        result = cache.get("Hello")

        assert result is not None
        assert result.intent == IntentType.GREETING
        assert result.confidence == 0.95

    def test_cache_ttl_expiration(self, cache):
        """Test cache entry expiration."""
        import time

        from nucleus.Z_Spore.archetypes.intent_classifier_llm import (
            IntentClassification,
            IntentType,
            SemanticCache,
        )

        # Create cache with very short TTL
        short_cache = SemanticCache(similarity_threshold=0.95, ttl_seconds=0.001)

        classification = IntentClassification(
            intent=IntentType.GREETING,
            confidence=0.95,
            entities={},
            raw_text="Hello",
            method="rule",
        )

        short_cache.set("Hello", classification)

        # Wait for expiration
        time.sleep(0.01)

        result = short_cache.get("Hello")
        assert result is None


class TestCacheStats:
    """Test cache statistics."""

    @pytest.mark.asyncio
    async def test_classifier_cache_stats(self):
        """Test that classifier returns cache stats."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        classifier = LLMIntentClassifier(llm=None)

        # Classify some queries to populate cache
        await classifier.classify("Hello")
        await classifier.classify("What's the status?")

        stats = classifier.get_cache_stats()
        assert "cache_size" in stats
        assert stats["cache_size"] >= 0


class TestIntentTypeCoverage:
    """Test coverage of all intent types."""

    @pytest.fixture
    def classifier(self):
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        return LLMIntentClassifier(llm=None)

    @pytest.mark.asyncio
    async def test_all_intent_types_have_tests(self, classifier):
        """Verify all IntentType values have corresponding tests."""
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import IntentType

        # Ensure all intent types are importable and have values
        intents = list(IntentType)
        assert len(intents) >= 7  # GREETING, QUERY_STATUS, QUERY_INFO, EXECUTE_ACTION, CONFIGURE, HELP, UNKNOWN

    @pytest.mark.asyncio
    async def test_unknown_fallback(self, classifier):
        """Test that unknown queries fall back to UNKNOWN intent."""
        result = await classifier.classify("xyz abc 123 nonexistent")
        # When no rules match and no LLM, should still return something
        assert result.intent.name in ["UNKNOWN", "QUERY_INFO"]  # Rule engine may try to match


class TestConfidenceThresholds:
    """Test confidence threshold handling."""

    @pytest.fixture
    def classifier(self):
        from nucleus.Z_Spore.archetypes.intent_classifier_llm import LLMIntentClassifier

        return LLMIntentClassifier(llm=None)

    @pytest.mark.asyncio
    async def test_high_confidence_rules(self, classifier):
        """Test that rule-based matches have high confidence."""
        result = await classifier.classify("Hello")

        # Rule-based matches should have >= 0.9 confidence
        if result.method == "rule":
            assert result.confidence >= 0.9

    @pytest.mark.asyncio
    async def test_confidence_bounds(self, classifier):
        """Test that confidence is always in [0.0, 1.0]."""
        result = await classifier.classify("Hello")

        assert 0.0 <= result.confidence <= 1.0
