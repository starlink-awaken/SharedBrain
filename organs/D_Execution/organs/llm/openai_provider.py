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
# ---
# domain: D-Execution
# layer: organ
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "OpenAIProvider — GPT-4o/turbo/3.5 via openai SDK (migrated from llm_registry.py)"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---

import importlib as _importlib
import logging
import os
from collections.abc import AsyncIterator, Callable
from typing import TypeVar

from organs.D_Execution.organs.llm.provider import LLMProvider, LLMRequest, LLMResponse

try:
    _llm_retry_mod = _importlib.import_module("organs.D_Immunity.organs.llm_retry")
    with_llm_retry = _llm_retry_mod.with_llm_retry
except ImportError:
    import time as _time

    _log_retry = logging.getLogger(__name__)
    _log_retry.info("D-Immunity llm_retry unavailable — using built-in exponential backoff")

    _T = TypeVar("_T")

    def with_llm_retry(
        fn: Callable[[], _T],
        max_retries: int = 3,
        base_delay: float = 1.0,
        **_kw: object,
    ) -> _T:
        last_exc: Exception | None = None
        for attempt in range(max_retries + 1):
            try:
                return fn()
            except (OSError, ValueError, RuntimeError) as exc:
                last_exc = exc
                if attempt < max_retries:
                    delay = base_delay * (2**attempt)
                    _log_retry.warning(
                        "LLM call failed (attempt %d/%d): %s — retrying in %.1fs",
                        attempt + 1,
                        max_retries,
                        exc,
                        delay,
                    )
                    _time.sleep(delay)
        if last_exc is not None:
            raise last_exc
        raise RuntimeError("LLM retry exhausted without a captured exception")


from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# OpenAI_Provider ≡ LLMProvider
# 内涵 ≝ {ChatCompletions_API, Optional_SDK, API_Key_Guard}
# 外延 ≝ {p | p ∈ D-Execution ∧ backend(p) = "openai"}
# 功能 ⊢ {GenerateGPT, CheckAvailability, BuildMessages}
# =============================================================================

_log = logging.getLogger(__name__)


class OpenAIProvider(LLMProvider, BaseMembrane):
    """OpenAI ChatCompletions provider via the ``openai`` SDK (optional dependency).

    Migrated from ``organs/D-Execution/llm_registry.py``.

    Environment variables:
        OPENAI_API_KEY: OpenAI API key.

    The provider is unavailable when:
    - ``api_key`` is empty or ``"MOCK_KEY"``
    - The ``openai`` package is not installed
    """

    @property
    def provider_name(self) -> str:
        return "openai"

    @property
    def available_models(self) -> list[str]:
        return ["gpt-4o", "gpt-4-turbo", "gpt-3.5-turbo"]

    def __init__(
        self,
        api_key: str | None = None,
        default_model: str = "gpt-4o",
        base_url: str | None = None,
    ) -> None:
        super().__init__()
        self._api_key: str = api_key or os.environ.get("OPENAI_API_KEY", "")
        self.default_model: str = default_model
        self.base_url: str | None = base_url
        self._client: object | None = None

    # ------------------------------------------------------------------
    # Availability
    # ------------------------------------------------------------------

    def is_available(self) -> bool:
        """Return True iff API key is set (non-empty) and SDK installed."""
        if not self._api_key or self._api_key == "MOCK_KEY":
            return False
        try:
            import openai  # noqa: F401

            return True
        except ImportError:
            _log.debug("openai SDK not installed — OpenAIProvider unavailable")
            return False

    # ------------------------------------------------------------------
    # Client (lazy)
    # ------------------------------------------------------------------

    def _get_client(self) -> object:
        if self._client is None:
            import openai

            self._client = openai.OpenAI(api_key=self._api_key, base_url=self.base_url)
        return self._client

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Call OpenAI Chat Completions API and return a unified LLMResponse."""
        try:
            client = self._get_client()
            messages: list[dict] = []
            if request.system:
                messages.append({"role": "system", "content": request.system})
            messages.extend(request.context)
            messages.append({"role": "user", "content": request.prompt})

            model = request.model or self.default_model
            resp = with_llm_retry(
                lambda: client.chat.completions.create(  # type: ignore[attr-defined]
                    model=model,
                    messages=messages,
                    max_tokens=request.max_tokens,
                    temperature=request.temperature,
                ),
                max_retries=3,
                base_delay=1.0,
            )
            choice = resp.choices[0]
            return LLMResponse(
                content=choice.message.content or "",
                model=model,
                provider=self.provider_name,
                input_tokens=resp.usage.prompt_tokens if resp.usage else 0,
                output_tokens=resp.usage.completion_tokens if resp.usage else 0,
                finish_reason=choice.finish_reason or "stop",
            )
        except Exception as exc:
            _log.error("OpenAIProvider.generate failed: %s", exc)
            raise

    async def stream_generate(self, request: LLMRequest) -> AsyncIterator[str]:  # type: ignore[override]
        """True token-by-token streaming via the OpenAI async Chat Completions SSE API."""
        try:
            import openai

            client = openai.AsyncOpenAI(api_key=self._api_key)
            messages: list[dict] = []
            if request.system:
                messages.append({"role": "system", "content": request.system})
            messages.extend(request.context)
            messages.append({"role": "user", "content": request.prompt})

            model = request.model or self.default_model
            stream = await client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=request.max_tokens,
                temperature=request.temperature,
                stream=True,
            )
            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as exc:
            _log.error("OpenAIProvider.stream_generate failed: %s", exc)
            raise
