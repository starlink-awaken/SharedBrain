from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo ≡ Module
# 内涵 ≝ {Demo}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Demo)}
# 功能 ⊢ {Init_Demo, Execute_Demo, Validate_Demo}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

import logging

from . import LLMConfig, LLMProvider, LLMProviderFactory, LLMResponse, LLMRouter

_log = logging.getLogger(__name__)


class _MockProvider(LLMProvider):
    provider_name = "mock"

    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        del system_prompt, max_tokens, temperature
        return LLMResponse(
            text=f"Mock response to: {prompt[:20]}...",
            tokens_used=10,
            latency_ms=100.0,
            provider="mock",
            model="mock-model",
        )

    def health_check(self) -> bool:
        return True

    def estimate_tokens(self, text: str) -> int:
        return len(text) // 4


def run_demo() -> None:
    """Run the llm provider usage examples."""
    _log.info("=" * 60)
    _log.info("LLM Provider Abstraction Layer - Usage Examples")
    _log.info("=" * 60)

    _log.info("\n1. Factory Pattern - Creating Providers")
    _log.info("-" * 40)
    factory = LLMProviderFactory()
    _log.info("Registered providers: %s", factory.list_providers())

    _log.info("\n2. Ollama Provider Configuration")
    _log.info("-" * 40)
    ollama_config = LLMConfig(
        model="llama3.2",
        base_url="http://localhost:11434",
        temperature=0.8,
        max_tokens=500,
    )
    _log.info("Config: model=%s, temp=%s", ollama_config.model, ollama_config.temperature)

    _log.info("\n3. OpenAI Provider Configuration")
    _log.info("-" * 40)
    openai_config = LLMConfig(
        model="gpt-4",
        api_key="${OPENAI_API_KEY}",
        temperature=0.7,
        max_tokens=1000,
    )
    _log.info("Config: model=%s, temp=%s", openai_config.model, openai_config.temperature)

    _log.info("\n4. Custom Provider Registration")
    _log.info("-" * 40)
    factory.register("mock", _MockProvider)
    _log.info("After registration: %s", factory.list_providers())

    _log.info("\n5. Router with Fallback Support")
    _log.info("-" * 40)
    LLMRouter(factory)
    _log.info("Router initialized (providers would be added here)")
    _log.info("Priority-based routing with automatic health-based fallback")

    _log.info("\n6. Token Estimation")
    _log.info("-" * 40)
    test_text = "Hello, this is a test message for token estimation."
    provider = _MockProvider()
    estimated = provider.estimate_tokens(test_text)
    _log.info("Text: '%s'", test_text)
    _log.info("Estimated tokens: %s", estimated)

    _log.info("\n" + "=" * 60)
    _log.info("Examples complete. Import and use in your application:")
    _log.info("  from llm_provider import LLMProviderFactory, OllamaProvider")
    _log.info("=" * 60)
