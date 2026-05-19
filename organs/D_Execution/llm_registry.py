from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: D-Execution
Summary: "LLM Provider Registry — Ollama/OpenAI/Anthropic/Google via raw HTTP (no SDK)."
Tags:
  - llm
  - provider
  - registry
  - ollama
  - openai
  - anthropic
  - gemini
Authority: organs/D-Execution/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Registry ≡ Module
# 内涵 ≝ {LLMProvider, LLMResponse, LLMProviderRegistry}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, LLMProvider)}
# 功能 ⊢ {Register_Provider, Get_Provider, Complete_Prompt}
# =============================================================================
import logging
import os
import time
from abc import abstractmethod
from dataclasses import dataclass

import httpx

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


class OracleBridgeError(RuntimeError):
    """Raised when the sync bridge to InferenceOracle cannot complete."""

# ---------------------------------------------------------------------------
# Response model
# ---------------------------------------------------------------------------


@dataclass
class LLMResponse:
    """Unified response from any LLM backend.

    Attributes:
        text:       Generated text content.
        model:      Model identifier used for the completion.
        provider:   Provider name (e.g. "ollama", "openai").
        tokens_used: Total token count (prompt + completion). 0 when unknown.
        latency_ms:  Round-trip latency in milliseconds.
        cost_eu:    Energy Units cost. Always 0 for local (Ollama) inference.
        error:      Non-empty string if the call failed; *text* will be empty.
    """

    text: str
    model: str
    provider: str
    tokens_used: int = 0
    latency_ms: float = 0.0
    cost_eu: float = 0.0
    error: str = ""


# ---------------------------------------------------------------------------
# Abstract base
# ---------------------------------------------------------------------------


class LLMProvider(BaseMembrane):
    """Abstract base class for all LLM provider implementations."""

    @abstractmethod
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        """Generate a completion for *prompt*.

        Args:
            prompt:      Input text.
            model:       Override the default model for this call.
            max_tokens:  Maximum tokens in the generated response.
            temperature: Sampling temperature (0–2).

        Returns:
            :class:`LLMResponse` — always returns; never raises on provider error.
        """

    @abstractmethod
    def is_available(self) -> bool:
        """Return *True* if this provider is configured and reachable."""


# ---------------------------------------------------------------------------
# Ollama provider (local)
# ---------------------------------------------------------------------------


class OllamaProvider(LLMProvider, BaseMembrane):
    """Local Ollama provider using the ``/api/generate`` endpoint.

    Environment variables:
        BOS_OLLAMA_URL:   Base URL (default ``http://localhost:11434``).
        BOS_OLLAMA_MODEL: Default model (default ``llama3.2``).
    """

    _NAME = "ollama"

    def __init__(self) -> None:
        super().__init__()
        self._base_url: str = os.environ.get("BOS_OLLAMA_URL", "http://localhost:11434").rstrip("/")
        self._default_model: str = os.environ.get("BOS_OLLAMA_MODEL", "llama3.2")

    # ------------------------------------------------------------------
    def is_available(self) -> bool:
        """Return *True* when a base URL is configured (URL always has a default)."""
        return bool(self._base_url)

    # ------------------------------------------------------------------
    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        used_model = model or self._default_model
        t0 = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    f"{self._base_url}/api/generate",
                    json={
                        "model": used_model,
                        "prompt": prompt,
                        "stream": False,
                        "options": {"temperature": temperature, "num_predict": max_tokens},
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except (OSError, ValueError) as exc:
            _log.warning("OllamaProvider error: %s", exc)
            return LLMResponse(
                text="",
                model=used_model,
                provider=self._NAME,
                latency_ms=(time.monotonic() - t0) * 1000,
                error=str(exc),
            )

        return LLMResponse(
            text=data.get("response", ""),
            model=data.get("model", used_model),
            provider=self._NAME,
            tokens_used=data.get("prompt_eval_count", 0) + data.get("eval_count", 0),
            latency_ms=(time.monotonic() - t0) * 1000,
            cost_eu=0.0,
        )


# ---------------------------------------------------------------------------
# OpenAI provider
# ---------------------------------------------------------------------------


class OpenAIProvider(LLMProvider, BaseMembrane):
    """OpenAI Chat Completions provider via raw HTTP.

    Environment variables:
        OPENAI_API_KEY:    Required — provider is unavailable if missing.
        BOS_OPENAI_MODEL:  Default model (default ``gpt-4o-mini``).
    """

    _NAME = "openai"
    _API_URL = "https://api.openai.com/v1/chat/completions"

    def __init__(self) -> None:
        super().__init__()
        self._api_key: str = os.environ.get("OPENAI_API_KEY", "")
        self._default_model: str = os.environ.get("BOS_OPENAI_MODEL", "gpt-4o-mini")

    def is_available(self) -> bool:
        return bool(self._api_key)

    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(
                text="",
                model=model or self._default_model,
                provider=self._NAME,
                error="OPENAI_API_KEY not set",
            )

        used_model = model or self._default_model
        t0 = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    self._API_URL,
                    headers={
                        "Authorization": f"Bearer {self._api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": used_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens,
                        "temperature": temperature,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except (OSError, ValueError) as exc:
            _log.warning("OpenAIProvider error: %s", exc)
            return LLMResponse(
                text="",
                model=used_model,
                provider=self._NAME,
                latency_ms=(time.monotonic() - t0) * 1000,
                error=str(exc),
            )

        choice = data.get("choices", [{}])[0]
        usage = data.get("usage", {})
        return LLMResponse(
            text=choice.get("message", {}).get("content", ""),
            model=data.get("model", used_model),
            provider=self._NAME,
            tokens_used=usage.get("total_tokens", 0),
            latency_ms=(time.monotonic() - t0) * 1000,
            cost_eu=0.0,
        )


# ---------------------------------------------------------------------------
# Anthropic provider
# ---------------------------------------------------------------------------


class AnthropicProvider(LLMProvider, BaseMembrane):
    """Anthropic Messages API provider via raw HTTP.

    Environment variables:
        ANTHROPIC_API_KEY:    Required — provider unavailable if missing.
        BOS_ANTHROPIC_MODEL:  Default model (default ``claude-3-haiku-20240307``).
    """

    _NAME = "anthropic"
    _API_URL = "https://api.anthropic.com/v1/messages"
    _API_VERSION = "2023-06-01"

    def __init__(self) -> None:
        super().__init__()
        self._api_key: str = os.environ.get("ANTHROPIC_API_KEY", "")
        self._default_model: str = os.environ.get("BOS_ANTHROPIC_MODEL", "claude-3-haiku-20240307")

    def is_available(self) -> bool:
        return bool(self._api_key)

    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(
                text="",
                model=model or self._default_model,
                provider=self._NAME,
                error="ANTHROPIC_API_KEY not set",
            )

        used_model = model or self._default_model
        t0 = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    self._API_URL,
                    headers={
                        "x-api-key": self._api_key,
                        "anthropic-version": self._API_VERSION,
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": used_model,
                        "messages": [{"role": "user", "content": prompt}],
                        "max_tokens": max_tokens,
                        "temperature": temperature,
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except (OSError, ValueError) as exc:
            _log.warning("AnthropicProvider error: %s", exc)
            return LLMResponse(
                text="",
                model=used_model,
                provider=self._NAME,
                latency_ms=(time.monotonic() - t0) * 1000,
                error=str(exc),
            )

        content_blocks = data.get("content", [])
        text = "".join(b.get("text", "") for b in content_blocks if b.get("type") == "text")
        usage = data.get("usage", {})
        return LLMResponse(
            text=text,
            model=data.get("model", used_model),
            provider=self._NAME,
            tokens_used=usage.get("input_tokens", 0) + usage.get("output_tokens", 0),
            latency_ms=(time.monotonic() - t0) * 1000,
            cost_eu=0.0,
        )


# ---------------------------------------------------------------------------
# Google Gemini provider
# ---------------------------------------------------------------------------


class GoogleGeminiProvider(LLMProvider, BaseMembrane):
    """Google Gemini provider via the ``generateContent`` REST endpoint.

    Environment variables:
        GOOGLE_API_KEY:    Required — provider unavailable if missing.
        BOS_GOOGLE_MODEL:  Default model (default ``gemini-2.0-flash``).
    """

    _NAME = "google"

    def __init__(self) -> None:
        super().__init__()
        self._api_key: str = os.environ.get("GOOGLE_API_KEY", "")
        self._default_model: str = os.environ.get("BOS_GOOGLE_MODEL", "gemini-2.0-flash")

    def is_available(self) -> bool:
        return bool(self._api_key)

    def _api_url(self, model: str) -> str:
        return (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={self._api_key}"
        )

    async def complete(
        self,
        prompt: str,
        *,
        model: str | None = None,
        max_tokens: int = 1024,
        temperature: float = 0.7,
    ) -> LLMResponse:
        if not self.is_available():
            return LLMResponse(
                text="",
                model=model or self._default_model,
                provider=self._NAME,
                error="GOOGLE_API_KEY not set",
            )

        used_model = model or self._default_model
        t0 = time.monotonic()
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(
                    self._api_url(used_model),
                    headers={"Content-Type": "application/json"},
                    json={
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "maxOutputTokens": max_tokens,
                            "temperature": temperature,
                        },
                    },
                )
                resp.raise_for_status()
                data = resp.json()
        except (OSError, ValueError) as exc:
            _log.warning("GoogleGeminiProvider error: %s", exc)
            return LLMResponse(
                text="",
                model=used_model,
                provider=self._NAME,
                latency_ms=(time.monotonic() - t0) * 1000,
                error=str(exc),
            )

        candidates = data.get("candidates", [{}])
        parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
        text = "".join(p.get("text", "") for p in parts)
        usage = data.get("usageMetadata", {})
        return LLMResponse(
            text=text,
            model=used_model,
            provider=self._NAME,
            tokens_used=usage.get("totalTokenCount", 0),
            latency_ms=(time.monotonic() - t0) * 1000,
            cost_eu=0.0,
        )


# ---------------------------------------------------------------------------
# Registry
# ---------------------------------------------------------------------------


class LLMProviderRegistry(BaseMembrane):
    """Central registry for LLM providers.

    Providers are registered by name and resolved at query time.  The registry
    ships a convenience factory method :meth:`from_env` that auto-registers all
    built-in providers using environment variables.

    Example::

        registry = LLMProviderRegistry.from_env()
        provider = registry.get_best(prefer_local=True)
        response = await provider.complete("Hello!")
    """

    def __init__(self) -> None:
        super().__init__()
        self._providers: dict[str, LLMProvider] = {}
        # Ordered preference list for get_best() — first local, then cloud
        self._preference_order: list[str] = ["ollama", "openai", "anthropic", "google"]

    # ------------------------------------------------------------------
    def register(self, name: str, provider: LLMProvider) -> None:
        """Register *provider* under *name*.

        Args:
            name:     Short identifier (e.g. ``"ollama"``).
            provider: Configured :class:`LLMProvider` instance.
        """
        self._providers[name] = provider
        _log.debug("LLMProviderRegistry: registered '%s'", name)

        # [Evolution V4] Bridge to Kernel InferenceOracle
        try:
            from nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle import InferenceOracle

            oracle = InferenceOracle.get_instance()

            # Wrapper to bridge async complete to Oracle's expectation
            class OracleBridge:
                def __init__(self, p: LLMProvider) -> None:
                    self.p = p

                def complete(self, prompt: str, **kwargs: object) -> dict[str, object]:
                    import asyncio

                    try:
                        asyncio.get_running_loop()
                    except RuntimeError:
                        pass
                    else:
                        raise OracleBridgeError(
                            "Nested loop: OracleBridge cannot synchronously complete inside a running event loop"
                        )

                    try:
                        return asyncio.run(self.p.complete(prompt, **kwargs)).__dict__
                    except OracleBridgeError:
                        raise
                    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                        raise OracleBridgeError(f"OracleBridge failed: {e}") from e

            oracle.register_provider(name, OracleBridge(provider))
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.debug(f"Failed to bridge provider {name} to Oracle: {e}")

    # ------------------------------------------------------------------
    def get(self, name: str) -> LLMProvider | None:
        """Return the provider registered as *name*, or *None* if absent."""
        return self._providers.get(name)

    # ------------------------------------------------------------------
    def get_best(self, *, prefer_local: bool = True) -> LLMProvider:
        """Return the best available provider.

        Args:
            prefer_local: When *True* (default) Ollama is tried first; if
                          unavailable the first available cloud provider wins.

        Returns:
            An available :class:`LLMProvider`.

        Raises:
            RuntimeError: If no provider is registered or none is available.
        """
        order = self._preference_order[:]
        if not prefer_local:
            # Move Ollama to the end
            local_providers = ["ollama"]
            order = [p for p in order if p not in local_providers] + local_providers

        for name in order:
            provider = self._providers.get(name)
            if provider and provider.is_available():
                return provider

        # Fall back to any registered provider even if unavailable (callers get error response)
        if self._providers:
            return next(iter(self._providers.values()))

        raise RuntimeError("LLMProviderRegistry: no providers registered")

    # ------------------------------------------------------------------
    def list_available(self) -> list[str]:
        """Return names of currently available providers."""
        return [name for name, p in self._providers.items() if p.is_available()]

    # ------------------------------------------------------------------
    @classmethod
    def from_env(cls) -> LLMProviderRegistry:
        """Construct a registry pre-populated with all built-in providers.

        Reads configuration from environment variables.  Providers without
        required API keys are registered but marked unavailable via
        :meth:`LLMProvider.is_available`.

        Returns:
            Fully initialised :class:`LLMProviderRegistry`.
        """
        registry = cls()
        registry.register("ollama", OllamaProvider())
        registry.register("openai", OpenAIProvider())
        registry.register("anthropic", AnthropicProvider())
        registry.register("google", GoogleGeminiProvider())
        return registry


# ---------------------------------------------------------------------------
# Module-level singleton (lazy)
# ---------------------------------------------------------------------------

_registry: LLMProviderRegistry | None = None


def get_registry() -> LLMProviderRegistry:
    """Return (or create) the process-level :class:`LLMProviderRegistry` singleton."""
    global _registry  # noqa: PLW0603
    if _registry is None:
        _registry = LLMProviderRegistry.from_env()
    return _registry
