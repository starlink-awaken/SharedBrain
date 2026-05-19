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
# Llm Provider ≡ Module
# 内涵 ≝ {Llm, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LlmProvider)}
# 功能 ⊢ {Llm_Provider, Init_Llm, Validate_Provider}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---
"""
Compatibility façade for the Z-Microkernel LLM provider seam.
"""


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
