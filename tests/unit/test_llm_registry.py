"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: "Unit tests for LLM registry, IntentClassifier, NLRouter, and WorkerExecutionBounds."
Tags:
  - test
  - llm
  - registry
  - intent
  - routing
  - worker-bounds
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Llm Registry ≡ Module
# 内涵 ≝ {Tests}
# 外延 ≝ {e | e ∈ Tests ∧ validates(e, LlmRegistry)}
# 功能 ⊢ {Test_Registry, Test_Providers, Test_Classifier, Test_Router, Test_Bounds}
# =============================================================================
from pathlib import Path
from unittest.mock import MagicMock

import pytest

if __package__ in (None, ""):
    from bootstrap import ensure_project_root_on_sys_path
else:
    from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[2])

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from bin.bos_cli.ask import NLRouter
from nucleus.Z_Spore.interfaces.intent_classifier import (
    ComplexityLevel,
    IntentClassifier,
)
from nucleus.Z_Spore.interfaces.worker_context import (
    MaxIterationsExceeded,
    WorkerExecutionBounds,
    enforce_bounds,
)
from organs.D_Execution.llm_registry import (
    AnthropicProvider,
    GoogleGeminiProvider,
    LLMProviderRegistry,
    LLMResponse,
    OllamaProvider,
    OpenAIProvider,
)

# =============================================================================
# 1. LLMResponse dataclass
# =============================================================================


class TestLLMResponse:
    def test_required_fields(self) -> None:
        resp = LLMResponse(text="hello", model="llama3.2", provider="ollama")
        assert resp.text == "hello"
        assert resp.model == "llama3.2"
        assert resp.provider == "ollama"

    def test_default_numeric_fields(self) -> None:
        resp = LLMResponse(text="", model="m", provider="p")
        assert resp.tokens_used == 0
        assert resp.latency_ms == 0.0
        assert resp.cost_eu == 0.0
        assert resp.error == ""

    def test_error_field(self) -> None:
        resp = LLMResponse(text="", model="m", provider="p", error="timeout")
        assert resp.error == "timeout"


# =============================================================================
# 2. LLMProviderRegistry
# =============================================================================


class TestLLMProviderRegistry:
    def test_register_and_get(self) -> None:
        registry = LLMProviderRegistry()
        mock_provider = MagicMock()
        registry.register("mock", mock_provider)
        assert registry.get("mock") is mock_provider

    def test_get_missing_returns_none(self) -> None:
        registry = LLMProviderRegistry()
        assert registry.get("nonexistent") is None

    def test_get_best_prefer_local_returns_ollama_when_available(self) -> None:
        registry = LLMProviderRegistry()
        ollama = MagicMock()
        ollama.is_available.return_value = True
        openai = MagicMock()
        openai.is_available.return_value = True
        registry.register("ollama", ollama)
        registry.register("openai", openai)
        assert registry.get_best(prefer_local=True) is ollama

    def test_get_best_falls_back_to_cloud_when_ollama_unavailable(self) -> None:
        registry = LLMProviderRegistry()
        ollama = MagicMock()
        ollama.is_available.return_value = False
        openai = MagicMock()
        openai.is_available.return_value = True
        registry.register("ollama", ollama)
        registry.register("openai", openai)
        # prefer_local=True but ollama unavailable → openai
        best = registry.get_best(prefer_local=True)
        assert best is openai

    def test_get_best_no_prefer_local_skips_ollama_first(self) -> None:
        registry = LLMProviderRegistry()
        ollama = MagicMock()
        ollama.is_available.return_value = True
        openai = MagicMock()
        openai.is_available.return_value = True
        registry.register("ollama", ollama)
        registry.register("openai", openai)
        best = registry.get_best(prefer_local=False)
        # openai should come first when prefer_local=False
        assert best is openai

    def test_get_best_raises_when_no_providers(self) -> None:
        registry = LLMProviderRegistry()
        with pytest.raises(RuntimeError, match="no providers registered"):
            registry.get_best()

    def test_list_available_filters_unavailable(self) -> None:
        registry = LLMProviderRegistry()
        p1 = MagicMock()
        p1.is_available.return_value = True
        p2 = MagicMock()
        p2.is_available.return_value = False
        registry.register("p1", p1)
        registry.register("p2", p2)
        assert registry.list_available() == ["p1"]

    def test_from_env_registers_four_providers(self) -> None:
        registry = LLMProviderRegistry.from_env()
        assert registry.get("ollama") is not None
        assert registry.get("openai") is not None
        assert registry.get("anthropic") is not None
        assert registry.get("google") is not None


# =============================================================================
# 3. Individual providers — is_available()
# =============================================================================


class TestOllamaProvider:
    def test_available_by_default_has_url(self) -> None:
        """Ollama has a default URL so it's always 'configured'."""
        p = OllamaProvider()
        assert p.is_available() is True

    def test_unavailable_when_url_cleared(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BOS_OLLAMA_URL", "")
        p = OllamaProvider()
        assert p.is_available() is False

    def test_custom_url_and_model(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("BOS_OLLAMA_URL", "http://myhost:11434")
        monkeypatch.setenv("BOS_OLLAMA_MODEL", "mistral")
        p = OllamaProvider()
        assert p._base_url == "http://myhost:11434"
        assert p._default_model == "mistral"


class TestOpenAIProvider:
    def test_unavailable_when_key_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        p = OpenAIProvider()
        assert p.is_available() is False

    def test_available_when_key_set(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
        p = OpenAIProvider()
        assert p.is_available() is True

    @pytest.mark.asyncio
    async def test_complete_returns_error_response_without_key(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("OPENAI_API_KEY", raising=False)
        p = OpenAIProvider()
        resp = await p.complete("hello")
        assert resp.error != ""
        assert resp.provider == "openai"


class TestAnthropicProvider:
    def test_unavailable_when_key_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        p = AnthropicProvider()
        assert p.is_available() is False

    def test_available_when_key_set(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")
        p = AnthropicProvider()
        assert p.is_available() is True

    @pytest.mark.asyncio
    async def test_complete_returns_error_response_without_key(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
        p = AnthropicProvider()
        resp = await p.complete("hello")
        assert resp.error != ""
        assert resp.provider == "anthropic"


class TestGoogleGeminiProvider:
    def test_unavailable_when_key_missing(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        p = GoogleGeminiProvider()
        assert p.is_available() is False

    @pytest.mark.asyncio
    async def test_complete_returns_error_response_without_key(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
        p = GoogleGeminiProvider()
        resp = await p.complete("hello")
        assert resp.error != ""
        assert resp.provider == "google"


# =============================================================================
# 4. IntentClassifier
# =============================================================================


class TestIntentClassifier:
    def setup_method(self) -> None:
        self.clf = IntentClassifier()

    # SIMPLE
    def test_greeting_is_simple(self) -> None:
        result = self.clf.classify("hello")
        assert result.complexity == ComplexityLevel.SIMPLE

    def test_hi_is_simple(self) -> None:
        result = self.clf.classify("hi")
        assert result.complexity == ComplexityLevel.SIMPLE

    def test_status_query_is_simple(self) -> None:
        result = self.clf.classify("status")
        assert result.complexity == ComplexityLevel.SIMPLE

    def test_short_what_is_simple(self) -> None:
        result = self.clf.classify("What is my balance?")
        assert result.complexity == ComplexityLevel.SIMPLE

    # COMPLEX
    def test_analyze_is_complex(self) -> None:
        result = self.clf.classify("analyze the system logs")
        assert result.complexity == ComplexityLevel.COMPLEX

    def test_compare_is_complex(self) -> None:
        result = self.clf.classify("compare OpenAI vs Anthropic models")
        assert result.complexity == ComplexityLevel.COMPLEX

    def test_research_is_complex(self) -> None:
        result = self.clf.classify("research the best embedding strategies")
        assert result.complexity == ComplexityLevel.COMPLEX

    def test_long_text_is_complex(self) -> None:
        long_text = "I need you to " + ("do something " * 20)
        result = self.clf.classify(long_text)
        assert result.complexity == ComplexityLevel.COMPLEX

    def test_step_by_step_is_complex(self) -> None:
        result = self.clf.classify("explain step-by-step how distributed systems work")
        assert result.complexity == ComplexityLevel.COMPLEX

    # MODERATE
    def test_medium_query_is_moderate(self) -> None:
        result = self.clf.classify("show me the swarm nodes")
        assert result.complexity == ComplexityLevel.MODERATE

    def test_task_submission_is_moderate(self) -> None:
        result = self.clf.classify("submit a task to fix the bug")
        assert result.complexity == ComplexityLevel.MODERATE

    def test_result_has_raw_text(self) -> None:
        result = self.clf.classify("  hello  ")
        assert result.raw_text == "hello"

    def test_classification_result_has_signals(self) -> None:
        result = self.clf.classify("analyze logs thoroughly")
        assert len(result.signals) > 0

    def test_confidence_is_float_in_range(self) -> None:
        result = self.clf.classify("hello")
        assert 0.0 <= result.confidence <= 1.0


# =============================================================================
# 5. NLRouter
# =============================================================================


class TestNLRouter:
    def setup_method(self) -> None:
        self.router = NLRouter()

    def test_health_query(self) -> None:
        method, path = self.router.route("How is the system running?")
        assert method == "GET"
        assert path == "/health"

    def test_balance_query(self) -> None:
        method, path = self.router.route("What is my EU balance?")
        assert method == "POST"
        assert path == "bos://economy/ledger/balance"

    def test_swarm_query(self) -> None:
        method, path = self.router.route("Show me the swarm radar")
        assert method == "POST"
        assert path == "bos://execution/swarm/radar"

    def test_task_submit(self) -> None:
        method, path = self.router.route("submit task: analyze logs")
        assert method == "POST"
        assert path == "bos://execution/intent/digest"

    def test_memory_query(self) -> None:
        method, path = self.router.route("remember this fact for later")
        assert method == "POST"
        assert path == "bos://memory/fact_graph/query"

    def test_log_query(self) -> None:
        method, path = self.router.route("show recent logs")
        assert method == "POST"
        assert path == "bos://execution/log"

    def test_unknown_falls_back_to_status(self) -> None:
        method, path = self.router.route("xyzzy plugh")
        assert method == "GET"
        assert path == "/health"

    def test_case_insensitive(self) -> None:
        method, path = self.router.route("HEALTH CHECK PLEASE")
        assert path == "/health"


# =============================================================================
# 6. WorkerExecutionBounds / enforce_bounds
# =============================================================================


class TestWorkerExecutionBounds:
    def test_default_max_iterations(self) -> None:
        bounds = WorkerExecutionBounds()
        assert bounds.max_iterations == 15

    def test_default_timeout(self) -> None:
        bounds = WorkerExecutionBounds()
        assert bounds.worker_timeout_sec == 300

    def test_default_fallback_on_exceed(self) -> None:
        bounds = WorkerExecutionBounds()
        assert bounds.fallback_on_exceed is True

    def test_custom_values(self) -> None:
        bounds = WorkerExecutionBounds(
            max_iterations=5, worker_timeout_sec=60, fallback_on_exceed=False
        )
        assert bounds.max_iterations == 5
        assert bounds.worker_timeout_sec == 60
        assert bounds.fallback_on_exceed is False

    def test_enforce_bounds_within_limit_no_raise(self) -> None:
        bounds = WorkerExecutionBounds(max_iterations=15)
        enforce_bounds(15, bounds)  # exactly at limit → OK

    def test_enforce_bounds_raises_on_exceed(self) -> None:
        bounds = WorkerExecutionBounds(max_iterations=15)
        with pytest.raises(MaxIterationsExceeded):
            enforce_bounds(16, bounds)

    def test_enforce_bounds_raises_at_one_over(self) -> None:
        bounds = WorkerExecutionBounds(max_iterations=3)
        with pytest.raises(MaxIterationsExceeded, match="3"):
            enforce_bounds(4, bounds)

    def test_max_iterations_exceeded_is_runtime_error(self) -> None:
        exc = MaxIterationsExceeded("test")
        assert isinstance(exc, RuntimeError)
