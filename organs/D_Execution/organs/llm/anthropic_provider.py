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
# summary: "AnthropicProvider — Claude Messages API (optional anthropic SDK dependency)"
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
# Anthropic_Provider ≡ LLMProvider
# 内涵 ≝ {Claude_Messages_API, Optional_SDK, API_Key_Guard}
# 外延 ≝ {p | p ∈ D-Execution ∧ backend(p) = "anthropic"}
# 功能 ⊢ {GenerateClaude, CheckAvailability, LazyClient}
# =============================================================================

_log = logging.getLogger(__name__)


class AnthropicProvider(LLMProvider, BaseMembrane):
    """Claude API provider via the ``anthropic`` SDK (optional dependency).

    Environment variables:
        ANTHROPIC_API_KEY: Anthropic API key.

    The provider is unavailable when:
    - ``api_key`` is empty or ``"MOCK_KEY"``
    - The ``anthropic`` package is not installed
    """

    @property
    def provider_name(self) -> str:
        return "anthropic"

    @property
    def available_models(self) -> list[str]:
        return [
            "claude-3-5-sonnet-20241022",
            "claude-3-haiku-20240307",
            "claude-3-opus-20240229",
        ]

    def __init__(
        self,
        api_key: str | None = None,
        default_model: str = "claude-3-5-sonnet-20241022",
    ) -> None:
        super().__init__()
        self._api_key: str = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.default_model: str = default_model
        self._client: object | None = None

    # ------------------------------------------------------------------
    # Availability
    # ------------------------------------------------------------------

    def is_available(self) -> bool:
        """Return True iff API key is set (non-empty, non-MOCK) and SDK installed."""
        if not self._api_key or self._api_key == "MOCK_KEY":
            return False
        try:
            import anthropic  # noqa: F401

            return True
        except ImportError:
            _log.debug("anthropic SDK not installed — AnthropicProvider unavailable")
            return False

    # ------------------------------------------------------------------
    # Client (lazy)
    # ------------------------------------------------------------------

    def _get_client(self) -> object:
        if self._client is None:
            import anthropic

            self._client = anthropic.Anthropic(api_key=self._api_key)
        return self._client

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Call Claude Messages API and return a unified LLMResponse."""
        try:
            client = self._get_client()
            # Build messages array: context history + current user turn
            messages: list[dict] = list(request.context) + [
                {"role": "user", "content": request.prompt}
            ]
            model = request.model or self.default_model
            response = with_llm_retry(
                lambda: client.messages.create(  # type: ignore[attr-defined]
                    model=model,
                    max_tokens=request.max_tokens,
                    system=request.system or "You are a helpful assistant.",
                    messages=messages,
                ),
                max_retries=3,
                base_delay=1.0,
            )
            content: str = response.content[0].text if response.content else ""
            return LLMResponse(
                content=content,
                model=model,
                provider=self.provider_name,
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                finish_reason=response.stop_reason or "stop",
            )
        except Exception as exc:
            _log.error("AnthropicProvider.generate failed: %s", exc)
            raise

    async def stream_generate(self, request: LLMRequest) -> AsyncIterator[str]:  # type: ignore[override]
        """True token-by-token streaming via the Anthropic async Messages stream API."""
        try:
            import anthropic

            client = anthropic.AsyncAnthropic(api_key=self._api_key)
            model = request.model or self.default_model
            messages: list[dict] = list(request.context) + [
                {"role": "user", "content": request.prompt}
            ]
            async with client.messages.stream(
                model=model,
                max_tokens=request.max_tokens,
                system=request.system or "You are a helpful assistant.",
                messages=messages,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        except Exception as exc:
            _log.error("AnthropicProvider.stream_generate failed: %s", exc)
            raise
