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
# Test Llm Provider ≡ Test
# 内涵 ≝ {Test, Llm, Provider}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLlmProvider)}
# 功能 ⊢ {Test_Llm, Llm_Provider, Provider_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "12+ unit tests for LLMProvider ABC abstraction layer (AGENT-01)"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---
"""
Tests for organs.D_Execution.organs.llm  (AGENT-01 LLM Provider abstraction layer).

Coverage:
  - LLMRequest / LLMResponse dataclass construction
  - MockLLMProvider behaviour
  - LLMProviderFactory registration, retrieval, fallback chain
  - ABC cannot be instantiated directly
  - Priority ordering and unavailable-provider skipping
"""


import pytest

from organs.D_Execution.organs.llm.provider import (
    LLMProvider,
    LLMRequest,
    LLMResponse,
    MockLLMProvider,
)
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory

# ---------------------------------------------------------------------------
# Test helpers / stubs
# ---------------------------------------------------------------------------


class _UnavailableProvider(LLMProvider):
    """Stub provider that is never available."""

    @property
    def provider_name(self) -> str:
        return "unavailable"

    @property
    def available_models(self) -> list[str]:
        return []

    def is_available(self) -> bool:
        return False

    def generate(self, request: LLMRequest) -> LLMResponse:  # pragma: no cover
        raise RuntimeError("Should never be called — provider is unavailable")


class _HighPriorityProvider(LLMProvider):
    """Stub provider that is available; should be preferred over mock when registered first."""

    @property
    def provider_name(self) -> str:
        return "high-priority"

    @property
    def available_models(self) -> list[str]:
        return ["hp-model-1"]

    def is_available(self) -> bool:
        return True

    def generate(self, request: LLMRequest) -> LLMResponse:
        return LLMResponse(
            content="[HIGH-PRIORITY] pong",
            model="hp-model-1",
            provider="high-priority",
            input_tokens=1,
            output_tokens=3,
        )


# =============================================================================
# TC-01  LLMRequest dataclass — default construction
# =============================================================================


def test_llm_request_default_construction():
    req = LLMRequest(prompt="Hello, world!")
    assert req.prompt == "Hello, world!"
    assert req.context == []
    assert req.system == ""
    assert req.max_tokens == 4096
    assert req.temperature == 0.7
    assert req.model == ""


# =============================================================================
# TC-02  LLMRequest dataclass — custom values
# =============================================================================


def test_llm_request_custom_values():
    req = LLMRequest(
        prompt="Test",
        context=[{"role": "user", "content": "prior"}],
        system="Be concise.",
        max_tokens=512,
        temperature=0.1,
        model="gpt-4o",
    )
    assert req.max_tokens == 512
    assert req.temperature == 0.1
    assert req.model == "gpt-4o"
    assert len(req.context) == 1


# =============================================================================
# TC-03  LLMResponse dataclass — construction and total_tokens property
# =============================================================================


def test_llm_response_construction():
    resp = LLMResponse(
        content="Hello",
        model="gpt-4o",
        provider="openai",
        input_tokens=10,
        output_tokens=5,
        finish_reason="stop",
    )
    assert resp.content == "Hello"
    assert resp.provider == "openai"
    assert resp.finish_reason == "stop"
    assert resp.total_tokens == 15


# =============================================================================
# TC-04  LLMResponse dataclass — defaults
# =============================================================================


def test_llm_response_defaults():
    resp = LLMResponse(content="x", model="m", provider="p")
    assert resp.input_tokens == 0
    assert resp.output_tokens == 0
    assert resp.finish_reason == "stop"
    assert resp.metadata == {}
    assert resp.total_tokens == 0


# =============================================================================
# TC-05  MockLLMProvider.is_available() is True
# =============================================================================


def test_mock_provider_is_available():
    mock = MockLLMProvider()
    assert mock.is_available() is True


# =============================================================================
# TC-06  MockLLMProvider.generate() returns LLMResponse with correct fields
# =============================================================================


def test_mock_provider_generate_returns_llm_response():
    mock = MockLLMProvider()
    req = LLMRequest(prompt="Say hello")
    resp = mock.generate(req)

    assert isinstance(resp, LLMResponse)
    assert resp.provider == "mock"
    assert resp.model == "mock-1"
    assert "[MOCK]" in resp.content
    assert resp.output_tokens == 20


# =============================================================================
# TC-07  MockLLMProvider.estimate_tokens() gives reasonable estimates
# =============================================================================


def test_mock_provider_estimate_tokens_reasonable():
    mock = MockLLMProvider()
    # 40 characters -> roughly 10 tokens
    tokens = mock.estimate_tokens("x" * 40)
    assert tokens == 10

    # Minimum 1 for very short strings
    assert mock.estimate_tokens("hi") >= 1

    # Longer text -> more tokens
    assert mock.estimate_tokens("a" * 400) > mock.estimate_tokens("a" * 40)


# =============================================================================
# TC-08  LLMProvider ABC cannot be instantiated directly
# =============================================================================


def test_llm_provider_abc_cannot_be_instantiated():
    with pytest.raises(TypeError):
        LLMProvider()  # type: ignore[abstract]


# =============================================================================
# TC-09  LLMProviderFactory — register + get by name
# =============================================================================


def test_factory_register_and_get():
    factory = LLMProviderFactory()
    hp = _HighPriorityProvider()
    factory.register_provider("hp", hp)

    retrieved = factory.get_provider("hp")
    assert retrieved is hp


# =============================================================================
# TC-10  LLMProviderFactory — get_best_available() returns MockLLMProvider
#        when only the fallback remains
# =============================================================================


def test_factory_get_best_available_returns_mock_when_only_fallback_remains():
    factory = LLMProviderFactory()
    factory._registry = {"mock": MockLLMProvider()}
    factory._priority = ["mock"]
    best = factory.get_best_available()
    assert isinstance(best, MockLLMProvider)


# =============================================================================
# TC-11  LLMProviderFactory — get_available_providers() includes "mock"
# =============================================================================


def test_factory_get_available_providers_includes_mock():
    factory = LLMProviderFactory()
    available = factory.get_available_providers()
    assert "mock" in available


# =============================================================================
# TC-12  LLMProviderFactory — unavailable Provider is skipped in best_available
# =============================================================================


def test_factory_skips_unavailable_provider():
    factory = LLMProviderFactory()
    # Register unavailable provider at highest priority (position 0)
    factory.register_provider("unavailable", _UnavailableProvider(), priority=0)

    best = factory.get_best_available()
    # Must NOT be the unavailable one
    assert best.is_available() is True
    assert not isinstance(best, _UnavailableProvider)


# =============================================================================
# TC-13  LLMProviderFactory — priority ordering (high-priority beats builtins)
# =============================================================================


def test_factory_priority_ordering():
    factory = LLMProviderFactory()
    hp = _HighPriorityProvider()
    factory.register_provider("hp", hp, priority=0)  # insert at front

    best = factory.get_best_available()
    assert isinstance(best, _HighPriorityProvider)


# =============================================================================
# TC-14  LLMProviderFactory — KeyError on unknown provider name
# =============================================================================


def test_factory_raises_key_error_on_unknown_name():
    factory = LLMProviderFactory()
    with pytest.raises(KeyError, match="not registered"):
        factory.get_provider("nonexistent-provider-xyz")


# =============================================================================
# TC-15  LLMProviderFactory — multiple providers registered, all available listed
# =============================================================================


def test_factory_multiple_providers_all_listed():
    factory = LLMProviderFactory()
    factory.register_provider("hp", _HighPriorityProvider())
    factory.register_provider("unavail", _UnavailableProvider())

    available = factory.get_available_providers()
    assert "hp" in available
    assert "mock" in available
    # Unavailable must NOT appear
    assert "unavail" not in available
