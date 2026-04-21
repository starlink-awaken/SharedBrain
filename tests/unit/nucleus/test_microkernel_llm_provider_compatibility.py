from __future__ import annotations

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
