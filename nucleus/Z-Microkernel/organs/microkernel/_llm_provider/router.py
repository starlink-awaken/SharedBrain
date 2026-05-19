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
# Router ≡ Router
# 内涵 ≝ {Router}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Router)}
# 功能 ⊢ {Init_Router, Execute_Router, Validate_Router}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

import logging

from .base import LLMProvider
from .factory import LLMProviderFactory
from .types import LLMConfig, LLMResponse

_log = logging.getLogger(__name__)


class LLMRouter:
    """Router for managing multiple LLM providers with fallback."""

    def __init__(self, factory: LLMProviderFactory | None = None):
        self._factory = factory or LLMProviderFactory()
        self._providers: dict[str, tuple[LLMProvider, int]] = {}
        self._default_provider: str | None = None

    def add_provider(
        self,
        name: str,
        config: LLMConfig | None = None,
        priority: int = 1,
        **kwargs,
    ) -> LLMProvider:
        provider = self._factory.create(name, config=config, **kwargs)
        self._providers[name] = (provider, priority)
        if self._default_provider is None:
            self._default_provider = name
        return provider

    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
        fallback: bool = True,
    ) -> LLMResponse:
        sorted_providers = sorted(
            self._providers.items(),
            key=lambda x: x[1][1],
        )
        last_error: Exception | None = None

        for _name, (provider, _) in sorted_providers:
            try:
                if not provider.health_check():
                    continue

                return provider.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
            except Exception as e:  # noqa: BLE001
                last_error = e
                if not fallback:
                    break
                continue

        if last_error:
            raise RuntimeError(f"All providers failed. Last error: {last_error}")
        raise RuntimeError("No healthy providers available")

    def get_healthy_providers(self) -> list[str]:
        healthy = []
        for name, (provider, _) in self._providers.items():
            try:
                if provider.health_check():
                    healthy.append(name)
            except Exception as e:  # noqa: BLE001
                _log.warning("provider health check failed: %s", e)
        return healthy

    def health_check_all(self) -> dict[str, bool]:
        return {name: provider.health_check() for name, (provider, _) in self._providers.items()}

    def remove_provider(self, name: str) -> None:
        if name in self._providers:
            provider, _ = self._providers[name]
            provider.shutdown()
            del self._providers[name]
            if self._default_provider == name:
                self._default_provider = None

    def shutdown_all(self) -> None:
        for provider, _ in self._providers.values():
            provider.shutdown()
        self._providers.clear()
        self._default_provider = None
