# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---
"""
Compatibility façade for the Z-Microkernel LLM provider seam.
"""

from __future__ import annotations

try:
    from ._llm_provider import (
        LLMConfig,
        LLMProvider,
        LLMProviderFactory,
        LLMResponse,
        LLMRouter,
        OllamaProvider,
        OpenAIProvider,
    )
    from ._llm_provider.demo import run_demo
except ImportError:  # pragma: no cover - script execution fallback
    from nucleus.Z_Microkernel.organs.microkernel._llm_provider import (
        LLMConfig,
        LLMProvider,
        LLMProviderFactory,
        LLMResponse,
        LLMRouter,
        OllamaProvider,
        OpenAIProvider,
    )
    from nucleus.Z_Microkernel.organs.microkernel._llm_provider.demo import run_demo

__all__ = [
    "LLMResponse",
    "LLMConfig",
    "LLMProvider",
    "OllamaProvider",
    "OpenAIProvider",
    "LLMProviderFactory",
    "LLMRouter",
]


if __name__ == "__main__":
    run_demo()
