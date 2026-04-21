# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from .types import LLMConfig, LLMResponse


class LLMProvider(ABC):
    """Abstract base class for all LLM providers."""

    provider_name: ClassVar[str] = "base"

    def __init__(self, config: LLMConfig | None = None, **kwargs):
        if config is None:
            config = LLMConfig(**kwargs)
        self.config = config
        self._initialized = False

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """Generate text completion from the LLM."""

    @abstractmethod
    def health_check(self) -> bool:
        """Check if the provider is healthy and accessible."""

    @abstractmethod
    def estimate_tokens(self, text: str) -> int:
        """Estimate the number of tokens in the given text."""

    def initialize(self) -> None:
        """Initialize the provider connection."""
        self._initialized = True

    def shutdown(self) -> None:
        """Cleanup provider resources."""
        self._initialized = False

    def _estimate_tokens_generic(self, text: str, chars_per_token: int = 4) -> int:
        """Generic token estimation based on character count."""
        if not text:
            return 0
        return max(1, len(text) // chars_per_token)
