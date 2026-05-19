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
# summary: "GeminiProvider stub — Gemini 1.5/2.0 Pro/Flash via google-generativeai SDK"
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
    ) -> _T:  # type: ignore[misc]
        last_exc = None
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
        raise last_exc  # type: ignore[misc]


from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gemini_Provider ≡ LLMProvider
# 内涵 ≝ {GenerativeAI_API, Optional_SDK, API_Key_Guard}
# 外延 ≝ {p | p ∈ D-Execution ∧ backend(p) = "gemini"}
# 功能 ⊢ {GenerateGemini, CheckAvailability, ConfigureSDK}
# NOTE: Stub implementation — production hardening TBD (streaming, history)
# =============================================================================

_log = logging.getLogger(__name__)


class GeminiProvider(LLMProvider, BaseMembrane):
    """Google Gemini provider via the ``google-generativeai`` SDK (optional dependency).

    This is a stub implementation supporting single-turn text generation.
    Multi-turn conversations and streaming are not yet implemented.

    Environment variables:
        GOOGLE_API_KEY: Google AI Studio API key.

    The provider is unavailable when:
    - ``api_key`` is empty or ``"MOCK_KEY"``
    - The ``google-generativeai`` package is not installed
    """

    @property
    def provider_name(self) -> str:
        return "gemini"

    @property
    def available_models(self) -> list[str]:
        return ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0-flash"]

    def __init__(self, api_key: str | None = None) -> None:
        super().__init__()
        self._api_key: str = api_key or os.environ.get("GOOGLE_API_KEY", "")

    # ------------------------------------------------------------------
    # Availability
    # ------------------------------------------------------------------

    def is_available(self) -> bool:
        """Return True iff API key is set (non-empty, non-MOCK) and SDK installed."""
        if not self._api_key or self._api_key == "MOCK_KEY":
            return False
        try:
            import google.generativeai  # noqa: F401

            return True
        except ImportError:
            _log.debug("google-generativeai SDK not installed — GeminiProvider unavailable")
            return False

    # ------------------------------------------------------------------
    # Generation
    # ------------------------------------------------------------------

    def generate(self, request: LLMRequest) -> LLMResponse:
        """Call Gemini GenerativeModel API and return a unified LLMResponse."""
        try:
            import google.generativeai as genai  # type: ignore[import]

            genai.configure(api_key=self._api_key)
            model_name = request.model or self.available_models[0]
            model = genai.GenerativeModel(model_name)
            response = with_llm_retry(
                lambda: model.generate_content(request.prompt),
                max_retries=3,
                base_delay=1.0,
            )
            return LLMResponse(
                content=response.text,
                model=model_name,
                provider=self.provider_name,
                # google-generativeai SDK does not always expose token counts
                input_tokens=getattr(
                    getattr(response, "usage_metadata", None), "prompt_token_count", 0
                )
                or 0,
                output_tokens=getattr(
                    getattr(response, "usage_metadata", None), "candidates_token_count", 0
                )
                or 0,
                finish_reason="stop",
            )
        except Exception as exc:
            _log.error("GeminiProvider.generate failed: %s", exc)
            raise

    async def stream_generate(self, request: LLMRequest) -> AsyncIterator[str]:  # type: ignore[override]
        """Stream tokens from Gemini using generate_content(stream=True).

        Yields string chunks as they arrive.  Falls back to the base-class
        default (single-shot split) when the SDK is unavailable or an error
        occurs so callers are never left hanging.
        """
        if not self.is_available():
            async for chunk in super().stream_generate(request):
                yield chunk
            return
        try:
            import google.generativeai as genai  # type: ignore[import]  # noqa: PLC0415

            genai.configure(api_key=self._api_key)
            model_name = request.model or self.available_models[0]
            model = genai.GenerativeModel(model_name)
            # google-generativeai stream is synchronous; we iterate it here
            # and yield chunks to the async caller.
            response = model.generate_content(request.prompt, stream=True)
            for chunk in response:
                text = getattr(chunk, "text", None)
                if text:
                    yield text
        except (ImportError, KeyError, AttributeError) as exc:
            _log.warning("GeminiProvider.stream_generate fell back to base: %s", exc)
            async for chunk in super().stream_generate(request):
                yield chunk
