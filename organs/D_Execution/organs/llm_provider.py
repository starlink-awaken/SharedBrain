from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: L3
Summary: LLM provider abstraction with factory and real implementations (Streaming + Async).
Owner: bos-core
Version: 2.0.0
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Llm Provider ≡ Module
# 内涵 ≝ {Llm, Provider}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LlmProvider)}
# 功能 ⊢ {Llm_Provider, Init_Llm, Validate_Provider}
# =============================================================================



import asyncio
import json
import logging
import time
import uuid
from abc import abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Config & Response
# ---------------------------------------------------------------------------


@dataclass
class LLMConfig:
    provider: str = "openai"
    model: str = "gpt-4"
    api_key: str = ""
    max_tokens: int = 2000
    temperature: float = 0.7
    base_url: str = "http://localhost:11434"
    timeout: int = 30
    extra_params: dict[str, Any] = field(default_factory=dict)


@dataclass
class LLMResponse:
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


# ---------------------------------------------------------------------------
# Base Class
# ---------------------------------------------------------------------------

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


class LLMProvider(BaseMembrane):
    """[RFC-028] Abstract base class for all LLM providers (Async/Streaming)."""

    def __init__(self, config: LLMConfig | None = None) -> None:
        super().__init__()
        self._config = config or LLMConfig()

    @abstractmethod
    async def generate(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> LLMResponse:
        """Generate a complete response."""

    async def stream(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> AsyncIterator[str]:
        """Stream response tokens.

        Legacy custom providers sometimes implement only ``generate``.
        Fall back to a single-chunk stream in that case.
        """
        response = self.generate(prompt, max_tokens=max_tokens, **kwargs)
        if asyncio.iscoroutine(response):
            response = await response
        yield response.text

    @abstractmethod
    def health_check(self) -> bool:
        """Check if provider is available."""


# ---------------------------------------------------------------------------
# Implementations
# ---------------------------------------------------------------------------


class LongcatProvider(LLMProvider):
    """OpenAI-compatible provider using httpx.AsyncClient."""

    def __init__(self, config: LLMConfig) -> None:
        super().__init__(config)
        if not config.base_url or "localhost" in config.base_url:
            config.base_url = "https://longcat.chat"
        self._api_base = f"{config.base_url}/v1"

    async def generate(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> LLMResponse:
        import httpx

        url = f"{self._api_base}/chat/completions"
        headers = {"Authorization": f"Bearer {self._config.api_key}"}
        payload = {
            "model": self._config.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens or self._config.max_tokens,
            "temperature": self._config.temperature,
            "stream": False,
        }

        start = time.time()
        try:
            async with httpx.AsyncClient(timeout=self._config.timeout) as client:
                resp = await client.post(url, json=payload, headers=headers)
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"]
                return LLMResponse(
                    text=text,
                    tokens_used=data.get("usage", {}).get("total_tokens", 0),
                    latency_ms=(time.time() - start) * 1000,
                    provider="longcat",
                    model=self._config.model,
                )
        except httpx.HTTPError as e:
            _log.error(f"[Longcat] Error: {e}")
            return LLMResponse(text="", finish_reason="error", metadata={"error": str(e)})
        except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
            _log.error(f"[Longcat] Error: {e}")
            return LLMResponse(text="", finish_reason="error", metadata={"error": str(e)})

    async def stream(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> AsyncIterator[str]:
        import httpx

        url = f"{self._api_base}/chat/completions"
        headers = {"Authorization": f"Bearer {self._config.api_key}"}
        payload = {
            "model": self._config.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens or self._config.max_tokens,
            "stream": True,
        }
        try:
            async with httpx.AsyncClient(timeout=self._config.timeout) as client:
                async with client.stream("POST", url, json=payload, headers=headers) as resp:
                    async for line in resp.aiter_lines():
                        if line.startswith("data: "):
                            if line == "data: [DONE]":
                                break
                            try:
                                data = json.loads(line[6:])
                                delta = data["choices"][0].get("delta", {})
                                if "content" in delta:
                                    yield delta["content"]
                            except json.JSONDecodeError:
                                continue
        except httpx.HTTPError as e:
            yield f"Error: {e}"
        except (KeyError, TypeError, ValueError) as e:
            yield f"Error: {e}"

    def health_check(self) -> bool:
        # Simple sync check for factory init
        import httpx

        try:
            with httpx.Client(timeout=2) as client:
                r = client.get(
                    f"{self._api_base}/models",
                    headers={"Authorization": f"Bearer {self._config.api_key}"},
                )
                return r.status_code == 200
        except (httpx.HTTPError, OSError, ValueError):
            return False


class OllamaProvider(LLMProvider):
    """Ollama Async Provider with connection pooling. (RFC-028)"""

    _client: httpx.AsyncClient | None = None
    _semaphore = asyncio.Semaphore(5)  # 限制本地并发推理数为 5

    @classmethod
    def get_client(cls, timeout: int) -> httpx.AsyncClient:
        import httpx

        if cls._client is None:
            limits = httpx.Limits(max_keepalive_connections=5, max_connections=10)
            cls._client = httpx.AsyncClient(timeout=timeout, limits=limits)
        return cls._client

    async def generate(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> LLMResponse:
        import httpx

        url = f"{self._config.base_url}/api/generate"
        payload = {
            "model": self._config.model,
            "prompt": prompt,
            "stream": False,
            "options": {"num_predict": max_tokens, "temperature": self._config.temperature},
        }
        start = time.time()
        async with self._semaphore:
            try:
                client = self.get_client(self._config.timeout)
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                data = resp.json()
                return LLMResponse(
                    text=data.get("response", ""),
                    tokens_used=data.get("eval_count", 0),
                    latency_ms=(time.time() - start) * 1000,
                    provider="ollama",
                    model=self._config.model,
                )
            except httpx.HTTPError as e:
                _log.error(f"[Ollama] Generation failed: {e}")
                return LLMResponse(text="", finish_reason="error", metadata={"error": str(e)})
            except (json.JSONDecodeError, KeyError, TypeError, ValueError) as e:
                _log.error(f"[Ollama] Generation failed: {e}")
                return LLMResponse(text="", finish_reason="error", metadata={"error": str(e)})

    async def stream(self, prompt: str, max_tokens: int = 500, **kwargs: object) -> AsyncIterator[str]:
        import httpx

        url = f"{self._config.base_url}/api/generate"
        payload = {"model": self._config.model, "prompt": prompt, "stream": True}
        async with self._semaphore:
            try:
                client = self.get_client(self._config.timeout)
                async with client.stream("POST", url, json=payload) as resp:
                    async for line in resp.aiter_lines():
                        if line:
                            try:
                                data = json.loads(line)
                                yield data.get("response", "")
                                if data.get("done"):
                                    break
                            except json.JSONDecodeError:
                                continue
            except httpx.HTTPError as e:
                yield f"Error: {e}"
            except (KeyError, TypeError, ValueError) as e:
                yield f"Error: {e}"

    def health_check(self) -> bool:
        import httpx

        try:
            with httpx.Client(timeout=2) as client:
                return client.get(f"{self._config.base_url}/api/tags").status_code == 200
        except (httpx.HTTPError, OSError, ValueError):
            return False


class _StubProvider(LLMProvider):
    def __init__(self, config: LLMConfig | None = None) -> None:
        super().__init__(config or LLMConfig())
        _log.warning(
            "🚫 No LLM provider configured — using StubProvider. "
            "Set BOS_LLM_MODEL env var to enable real LLM."
        )

    async def generate(self, prompt: str, **kwargs: object) -> LLMResponse:
        _log.warning("[StubProvider] generate() called — no real LLM available")
        return LLMResponse(
            text="",
            provider="stub",
            finish_reason="unavailable",
            metadata={"error": "No LLM provider configured", "stub": True},
        )

    async def stream(self, prompt: str, **kwargs: object) -> AsyncIterator[str]:
        yield ""

    def health_check(self) -> bool:
        return False


class LLMProviderFactory(BaseMembrane):
    def __init__(self) -> None:
        super().__init__()
        self._providers = {
            "ollama": OllamaProvider,
            "longcat": LongcatProvider,
            "openai": LongcatProvider,
        }

    def register(self, name: str, provider_cls: type[LLMProvider]) -> None:
        if not name:
            raise ValueError("provider name must not be empty")
        self._providers[name] = provider_cls

    def create(
        self, name: str | None = None, config: LLMConfig | None = None, **kwargs: object
    ) -> LLMProvider:
        if isinstance(config, dict):
            config = LLMConfig(**config)
        config = config or LLMConfig()
        p_name = name or config.provider or "stub"
        p_cls = self._providers.get(p_name, _StubProvider)
        try:
            return p_cls(config)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            _log.warning(
                "⚠️ LLM provider '%s' init failed, falling back to StubProvider: %s", p_name, exc
            )
            return _StubProvider(config)
