"""
---
Type: Organ
Status: Active
Layer: L3
Summary: LLM provider abstraction with factory and stub implementation for testing.
Owner: bos-core
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Provider ≡ Module
# 内涵 ≝ {Llm, Provider}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, LlmProvider)}
# 功能 ⊢ {Llm_Provider, Init_Llm, Validate_Provider}
# =============================================================================
import logging
import uuid
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------


@dataclass
class LLMConfig:
    """
    Configuration for an LLM provider.

    All fields carry sensible defaults so the class can be instantiated with
    only the fields that differ from the defaults.
    """

    provider: str = "openai"
    model: str = "gpt-4"
    api_key: str = ""
    max_tokens: int = 2000
    temperature: float = 0.7
    # Extended fields used by HarnessController
    base_url: str = "http://localhost:11434"
    timeout: int = 30
    extra_params: dict[str, Any] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Response / Provider interfaces
# ---------------------------------------------------------------------------


@dataclass
class LLMResponse:
    """Standardised LLM response object."""

    text: str
    tokens_used: int = 0
    latency_ms: float = 0.0
    provider: str = "stub"
    model: str = "stub"
    request_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    finish_reason: str = "stop"
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "text": self.text,
            "tokens_used": self.tokens_used,
            "latency_ms": self.latency_ms,
            "provider": self.provider,
            "model": self.model,
            "request_id": self.request_id,
            "finish_reason": self.finish_reason,
        }


from abc import abstractmethod

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass


class LLMProvider(BaseMembrane):
    """Abstract base class for all LLM provider implementations."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        super().__init__()
        self._config = config or LLMConfig()

    @abstractmethod
    def generate(self, prompt: str, max_tokens: int = 500, **kwargs: Any) -> LLMResponse:
        """Generate a completion for *prompt*."""

    @abstractmethod
    def health_check(self) -> bool:
        """Return *True* if this provider is configured and reachable."""

    def estimate_tokens(self, text: str) -> int:
        """Return an estimate of the number of tokens in *text*."""
        return len(text.split())


class LongcatProvider(LLMProvider, BaseMembrane):
    """Longcat.chat API implementation of LLMProvider (OpenAI-compatible)."""

    def __init__(self, config: LLMConfig) -> None:
        super().__init__()
        self._config = config
        # Default to longcat.chat API
        if not config.base_url or config.base_url == "http://localhost:11434":
            config.base_url = "https://longcat.chat"
        self._api_base = f"{config.base_url}/v1"

    def generate(self, prompt: str, max_tokens: int = 500, **kwargs: Any) -> LLMResponse:
        """Generate completion using longcat.chat OpenAI-compatible API."""
        import time

        import httpx

        url = f"{self._api_base}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._config.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self._config.model or "gpt-4",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens or self._config.max_tokens,
            "temperature": self._config.temperature,
        }

        start_time = time.time()
        try:
            with httpx.Client(timeout=self._config.timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()

                # OpenAI-compatible response format
                choices = data.get("choices", [])
                text = choices[0]["message"]["content"] if choices else ""
                usage = data.get("usage", {})

                return LLMResponse(
                    text=text,
                    tokens_used=usage.get("total_tokens", 0),
                    latency_ms=(time.time() - start_time) * 1000,
                    provider="longcat",
                    model=self._config.model,
                )
        except (httpx.HTTPError, TypeError, ValueError, OSError, KeyError) as e:
            _log.error(f"[LongcatProvider] Generation failed: {e}")
            return LLMResponse(
                text="",
                provider="longcat",
                model=self._config.model,
                finish_reason="error",
                metadata={"error": str(e)}
            )

    def health_check(self) -> bool:
        import httpx
        try:
            with httpx.Client(timeout=5) as client:
                res = client.get(
                    f"{self._api_base}/models",
                    headers={"Authorization": f"Bearer {self._config.api_key}"}
                )
                return res.status_code == 200
        except (httpx.HTTPError, OSError, ValueError, TypeError):
            return False


class OllamaProvider(LLMProvider, BaseMembrane):
    """Ollama implementation of LLMProvider."""

    def __init__(self, config: LLMConfig) -> None:
        super().__init__()
        self._config = config

    def generate(self, prompt: str, max_tokens: int = 500, **kwargs: Any) -> LLMResponse:
        """[PB-5] 实装 Ollama 真实调用"""
        import time

        import httpx

        url = f"{self._config.base_url}/api/generate"
        payload = {
            "model": self._config.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": max_tokens or self._config.max_tokens,
                "temperature": self._config.temperature,
            },
        }

        start_time = time.time()
        try:
            with httpx.Client(timeout=self._config.timeout) as client:
                response = client.post(url, json=payload)
                response.raise_for_status()
                data = response.json()

                text = data.get("response", "")
                tokens = data.get("eval_count", 0)

                return LLMResponse(
                    text=text,
                    tokens_used=tokens,
                    latency_ms=(time.time() - start_time) * 1000,
                    provider="ollama",
                    model=self._config.model,
                )
        except (httpx.HTTPError, TypeError, ValueError, OSError) as e:
            _log.error(f"[OllamaProvider] Generation failed: {e}")
            return LLMResponse(
                text="",
                provider="ollama",
                model=self._config.model,
                finish_reason="error",
                metadata={"error": str(e)}
            )

    def health_check(self) -> bool:
        import httpx
        try:
            with httpx.Client(timeout=2) as client:
                res = client.get(f"{self._config.base_url}/api/tags")
                return res.status_code == 200
        except (httpx.HTTPError, OSError, ValueError, TypeError):
            return False


class _StubProvider(LLMProvider, BaseMembrane):
    """
    No-op LLM provider returned when no real backend is configured.

    Exists so that HarnessController can be instantiated in environments
    without Ollama / OpenAI credentials; calls return empty strings.
    """

    def __init__(self, config: LLMConfig) -> None:
        super().__init__()
        self._config = config
        _log.debug(
            "StubProvider initialised (model=%s, base_url=%s)",
            config.model,
            config.base_url,
        )

    def generate(
        self, prompt: str, max_tokens: int = 500, **kwargs: Any
    ) -> LLMResponse:  # noqa: ARG002
        """Return an empty stub response."""
        return LLMResponse(
            text="",
            tokens_used=0,
            latency_ms=0.0,
            provider="stub",
            model=self._config.model,
        )

    def health_check(self) -> bool:
        return False


# ---------------------------------------------------------------------------
# Factory
# ---------------------------------------------------------------------------


class LLMProviderFactory(BaseMembrane):
    """
    Factory that creates LLM provider instances.

    Providers may be registered explicitly.  If an unknown provider name is
    requested the factory silently falls back to :class:`_StubProvider` so
    that HarnessController initialization never fails due to a missing
    backend.
    """

    def __init__(self) -> None:
        super().__init__()
        self._providers: dict[str, type] = {
            "ollama": OllamaProvider,
            "longcat": LongcatProvider,
            "openai": LongcatProvider,  # OpenAI-compatible via longcat
        }

    def register(self, name: str, provider_class: type) -> None:
        self._providers[name] = provider_class

    def list_providers(self) -> list[str]:
        return list(self._providers)

    def create(
        self,
        name: str | None = None,
        config: LLMConfig | dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> _StubProvider:
        """
        Create and return a provider instance.

        Falls back to :class:`_StubProvider` for unknown/unregistered names so
        that callers never receive an exception at construction time.
        """
        if isinstance(config, dict):
            config = LLMConfig(
                **{k: v for k, v in config.items() if k in LLMConfig.__dataclass_fields__}
            )
        if config is None:
            config = LLMConfig()

        provider_name = name or config.provider or "stub"
        provider_class = self._providers.get(provider_name, _StubProvider)
        try:
            return provider_class(config=config, **kwargs)
        except (ImportError, OSError, ValueError):
            _log.debug("Provider %r init failed; falling back to stub", provider_name)
            return _StubProvider(config)
