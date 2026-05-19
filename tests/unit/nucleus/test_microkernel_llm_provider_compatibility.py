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
# Test Microkernel Llm Provider Compatibility ≡ Test
# 内涵 ≝ {Test, Microkernel, Llm, Provider, Compatibility}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMicrokernelLlmProviderCompatibility)}
# 功能 ⊢ {Test_Microkernel, Microkernel_Llm, Llm_Init}
# =============================================================================


from importlib import import_module

EXPECTED_EXPORTS = [
    "LLMResponse",
    "LLMConfig",
    "LLMProvider",
    "OllamaProvider",
    "OpenAIProvider",
    "LLMProviderFactory",
    "LLMRouter",
]


def test_llm_provider_facade_reexports_expected_public_symbols() -> None:
    facade = import_module("nucleus.Z_Microkernel.organs.microkernel.llm_provider")
    internal = import_module("nucleus.Z_Microkernel.organs.microkernel._llm_provider")

    assert facade.__all__ == EXPECTED_EXPORTS

    for name in EXPECTED_EXPORTS:
        assert getattr(facade, name) is getattr(internal, name)
