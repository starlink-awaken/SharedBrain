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
# Factory ≡ Module
# 内涵 ≝ {Factory}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Factory)}
# 功能 ⊢ {Init_Factory, Execute_Factory, Validate_Factory}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

from .base import LLMProvider
from .providers import OllamaProvider, OpenAIProvider
from .types import LLMConfig


class LLMProviderFactory:
    """Factory for creating LLM provider instances."""

    def __init__(self) -> None:
        self._providers: dict[str, type[LLMProvider]] = {}
        self._register_builtin_providers()

    def _register_builtin_providers(self) -> None:
        self.register("ollama", OllamaProvider)
        self.register("openai", OpenAIProvider)

    def register(
        self,
        name: str,
        provider_class: type[LLMProvider],
        allow_override: bool = False,
    ) -> None:
        if not issubclass(provider_class, LLMProvider):
            raise TypeError(
                f"Provider class must inherit from LLMProvider, got {provider_class.__name__}"
            )
        if name in self._providers and not allow_override:
            raise ValueError(
                f"Provider '{name}' is already registered. Use allow_override=True to replace."
            )
        self._providers[name] = provider_class

    def create(
        self,
        name: str,
        config: LLMConfig | dict | None = None,
        **kwargs,
    ) -> LLMProvider:
        if name not in self._providers:
            available = ", ".join(self.list_providers())
            raise KeyError(f"Unknown provider '{name}'. Available providers: {available}")

        provider_class = self._providers[name]
        if isinstance(config, dict):
            config = LLMConfig(**config)
        return provider_class(config=config, **kwargs)

    def unregister(self, name: str) -> None:
        if name in self._providers:
            del self._providers[name]

    def list_providers(self) -> list[str]:
        return sorted(self._providers.keys())

    def get_provider_class(self, name: str) -> type[LLMProvider]:
        if name not in self._providers:
            raise KeyError(f"Provider '{name}' not found")
        return self._providers[name]

    def is_registered(self, name: str) -> bool:
        return name in self._providers

    def clear(self) -> None:
        self._providers.clear()
