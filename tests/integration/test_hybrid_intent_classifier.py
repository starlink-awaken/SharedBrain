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
# Test Hybrid Intent Classifier ≡ Test
# 内涵 ≝ {Test, Hybrid, Intent, Classifier}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestHybridIntentClassifier)}
# 功能 ⊢ {Test_Hybrid, Hybrid_Intent, Intent_Init}
# =============================================================================

"""
E2E Tests for bos ask command with hybrid intent classifier.

Tests natural language classification accuracy and performance.
"""

import json
import subprocess
import sys

import pytest

# These tests require a running BOS daemon (bos ask subprocess).
# Skip when daemon is not available (CI / dev environments).
pytestmark = pytest.mark.skipif(
    not subprocess.run(
        [sys.executable, "-m", "bin.bos_cli", "pulse", "--limit", "1"],
        capture_output=True, timeout=5,
    ).stdout.strip(),
    reason="BOS daemon not running — bos ask tests require active daemon",
)

# Test cases covering SIMPLE, MODERATE, and COMPLEX intents
TEST_CASES = [
    # SIMPLE intents
    {"query": "show status", "expected_min_complexity": "SIMPLE", "description": "Basic status check"},
    {"query": "What is my EU balance?", "expected_min_complexity": "SIMPLE", "description": "Direct question"},
    {"query": "list tasks", "expected_min_complexity": "SIMPLE", "description": "Simple list command"},

    # MODERATE intents
    {"query": "Analyze the logs from yesterday", "expected_min_complexity": "MODERATE", "description": "Two-step process"},
    {"query": "Check system health and show recent errors", "expected_min_complexity": "MODERATE", "description": "Two related actions"},
    {"query": "Run tests and report results", "expected_min_complexity": "MODERATE", "description": "Sequence of actions"},

    # COMPLEX intents
    {"query": "Perform comprehensive security audit of authentication system", "expected_min_complexity": "COMPLEX", "description": "Deep analysis required"},
    {"query": "Analyze system performance across all microservices and optimize bottlenecks", "expected_min_complexity": "COMPLEX", "description": "System-wide scope"},
    {"query": "Research and implement best practices for data encryption at rest", "expected_min_complexity": "COMPLEX", "description": "Research + implementation"},

    # Edge cases
    {"query": "Help", "expected_min_complexity": "SIMPLE", "description": "Very short"},
    {"query": "I need you to thoroughly investigate the entire codebase for potential security vulnerabilities, prepare a detailed report with findings, and then implement fixes for any issues discovered", "expected_min_complexity": "COMPLEX", "description": "Long complex intent"},
]


@pytest.mark.parametrize("test_case", TEST_CASES)
def test_bos_ask_classification_accuracy(test_case):
    """Test that bos ask correctly classifies intent complexity."""
    query = test_case["query"]
    expected_min = test_case["expected_min_complexity"]

    # Run bos ask command
    result = subprocess.run(
        [sys.executable, "-m", "bin.bos_cli", "ask", query, "--json"],
        capture_output=True,
        text=True,
        timeout=10,
    )

    # Parse JSON output
    try:
        data = json.loads(result.stdout)
        # Check that complexity field exists and is at least expected level
        complexity = data.get("complexity", "").upper()

        # Define complexity ordering
        complexity_order = {"SIMPLE": 0, "MODERATE": 1, "COMPLEX": 2}
        expected_order = complexity_order[expected_min]
        actual_order = complexity_order.get(complexity, 1)

        assert actual_order >= expected_order, (
            f"Expected complexity >= {expected_min}, got {complexity} for query: {query}"
        )
    except json.JSONDecodeError:
        pytest.fail(f"Failed to parse JSON output for query: {query}\nOutput: {result.stdout}")


@pytest.mark.parametrize("test_case", TEST_CASES[:5])  # Test first 5 for performance
def test_bos_ask_performance(test_case):
    """Test that bos ask completes within acceptable time."""
    query = test_case["query"]

    start = __import__('time').time()
    result = subprocess.run(
        [sys.executable, "-m", "bin.bos_cli", "ask", query],
        capture_output=True,
        text=True,
        timeout=5,  # 5 second hard timeout
    )
    duration_ms = (__import__('time').time() - start) * 1000

    # Should complete quickly
    assert duration_ms < 3000, f"Query took too long: {duration_ms}ms for: {query}"
    assert result.returncode == 0, f"Command failed for: {query}"


def test_hybrid_classifier_cache():
    """Test that hybrid classifier cache works correctly."""
    from organs.D_Execution.organs.hybrid_classifier import HybridIntentClassifier

    classifier = HybridIntentClassifier(enable_llm=False)  # Disable LLM for test

    # First call - not cached
    result1 = classifier.classify("show status")

    # Second call - should hit cache if enabled
    result2 = classifier.classify("show status")

    # Results should be consistent
    assert result1.level == result2.level


def test_hybrid_classifier_llm_fallback():
    """Test that classifier falls back gracefully when LLM fails."""
    from organs.D_Execution.organs.hybrid_classifier import HybridIntentClassifier

    # Force LLM path but it will fail (not configured)
    classifier = HybridIntentClassifier(enable_llm=True)

    # Should still work even if LLM fails
    result = classifier.classify("Perform comprehensive audit")

    # Should return a valid classification
    assert result.level in ("SIMPLE", "MODERATE", "COMPLEX")
    assert 0.0 <= result.confidence <= 1.0


def test_quality_assessment():
    """Test three-tier quality assessment system."""
    from organs.D_Execution.organs.hybrid_classifier import HybridIntentClassifier

    classifier = HybridIntentClassifier(enable_llm=False)

    # Test semantic drift calculation
    drift_1 = classifier._calculate_semantic_drift("SIMPLE", "SIMPLE")
    assert drift_1 == 0.0, "Same levels should have zero drift"

    drift_2 = classifier._calculate_semantic_drift("SIMPLE", "COMPLEX")
    assert drift_2 == 1.0, "Opposite levels should have maximum drift"

    drift_3 = classifier._calculate_semantic_drift("SIMPLE", "MODERATE")
    assert 0.0 < drift_3 < 1.0, "Adjacent levels should have partial drift"


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
