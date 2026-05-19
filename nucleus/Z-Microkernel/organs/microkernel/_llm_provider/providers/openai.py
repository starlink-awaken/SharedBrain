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
# Openai ≡ Module
# 内涵 ≝ {Openai}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Openai)}
# 功能 ⊢ {Init_Openai, Execute_Openai, Validate_Openai}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

import time
from typing import ClassVar

from ..base import LLMProvider
from ..types import LLMConfig, LLMResponse


class OpenAIProvider(LLMProvider):
    """LLM provider for OpenAI-compatible APIs."""

    provider_name: ClassVar[str] = "openai"
    DEFAULT_BASE_URL: ClassVar[str] = "https://api.openai.com/v1"

    def __init__(self, config: LLMConfig | None = None, **kwargs):
        super().__init__(config, **kwargs)
        self._client = None
        self._base_url = self.config.base_url or self.DEFAULT_BASE_URL

    def initialize(self) -> None:
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI

            client_kwargs = {
                "base_url": self._base_url,
                "timeout": self.config.timeout,
            }
            if self.config.api_key:
                client_kwargs["api_key"] = self.config.api_key

            self._client = OpenAI(**client_kwargs)
            self._initialized = True
        except ImportError:
            raise RuntimeError(
                "OpenAIProvider requires 'openai' package. Install with: pip install openai"
            ) from None

    def shutdown(self) -> None:
        """Cleanup OpenAI client."""
        self._client = None
        self._initialized = False

    def generate(
        self,
        prompt: str,
        system_prompt: str = "",
        max_tokens: int | None = None,
        temperature: float | None = None,
    ) -> LLMResponse:
        """Generate text using OpenAI API."""
        if not self._initialized:
            self.initialize()

        max_tokens = max_tokens or self.config.max_tokens
        temperature = temperature if temperature is not None else self.config.temperature

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        completion_kwargs = {
            "model": self.config.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": self.config.top_p,
            "frequency_penalty": self.config.frequency_penalty,
            "presence_penalty": self.config.presence_penalty,
        }
        if self.config.extra_params:
            completion_kwargs.update(self.config.extra_params)

        start_time = time.time()
        try:
            response = self._client.chat.completions.create(**completion_kwargs)
            latency_ms = (time.time() - start_time) * 1000
            choice = response.choices[0]
            usage = response.usage

            return LLMResponse(
                text=choice.message.content or "",
                tokens_used=usage.total_tokens if usage else 0,
                latency_ms=latency_ms,
                provider=self.provider_name,
                model=response.model,
                finish_reason=choice.finish_reason or "",
                metadata={
                    "prompt_tokens": usage.prompt_tokens if usage else 0,
                    "completion_tokens": usage.completion_tokens if usage else 0,
                    "system_fingerprint": response.system_fingerprint or "",
                },
            )
        except Exception as e:
            error_msg = str(e).lower()
            if "connection" in error_msg:
                raise ConnectionError(f"Cannot connect to OpenAI API: {e}") from e
            if "timeout" in error_msg:
                raise TimeoutError(f"OpenAI API request timed out: {e}") from e
            raise RuntimeError(f"OpenAI API error: {e}") from e

    def health_check(self) -> bool:
        """Check if OpenAI API is accessible."""
        if not self._initialized:
            try:
                self.initialize()
            except RuntimeError:
                return False

        try:
            self._client.models.list()
            return True
        except (OSError, ValueError):
            return False

    def estimate_tokens(self, text: str) -> int:
        """Estimate token count using OpenAI's tiktoken when available."""
        if not text:
            return 0

        try:
            import tiktoken

            try:
                encoding = tiktoken.encoding_for_model(self.config.model)
            except KeyError:
                encoding = tiktoken.get_encoding("cl100k_base")

            return len(encoding.encode(text))
        except ImportError:
            return self._estimate_tokens_generic(text, chars_per_token=4)

    def list_models(self) -> list[str]:
        """List available models from OpenAI API."""
        if not self._initialized:
            self.initialize()

        try:
            models = self._client.models.list()
            return [m.id for m in models.data]
        except (OSError, ValueError):
            return []
