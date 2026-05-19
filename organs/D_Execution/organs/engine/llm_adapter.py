from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


import importlib
import json
import logging
import os
import random
import time
import urllib.error
import urllib.request

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.1.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-09_cognitive_cpu_axiom.md
Class: Organ
Created: '2026-03-01'
Updated: '2026-03-01'
Summary: 语义 CPU 的最小物理适配器，支持在附身模式缺失时进行受控的 API 调用。
Tags: ["llm", "adapter", "bootstrap"]
Layer: L-∞ (Origin)
---
"""
# 🧠 语义适配器 (LLM Adapter - LA-01) v1.1.0
# 职责: 提供标准化的 LLM 通信能力，作为 CognitiveBus 的底层驱动。
# 环境变量:
#   BOS_LLM_KEY      — API 密钥 (默认: MOCK_KEY → 触发 mock 模式)
#   BOS_LLM_BASE_URL — OpenAI-compatible endpoint (默认: https://api.openai.com/v1)
#   BOS_LLM_MODEL    — 模型名称 (默认: gpt-4o-mini)

_log = logging.getLogger(__name__)
_MOCK_KEY_SENTINEL = "MOCK_KEY"

# ---------------------------------------------------------------------------
# Rate-limit retry configuration
# ---------------------------------------------------------------------------

_RATE_LIMIT_MAX_RETRIES = 3
_RATE_LIMIT_BASE_DELAY = 2.0  # seconds; doubles each attempt


class LLMRateLimitExhausted(RuntimeError):
    """Raised when LLM rate-limit retries are exhausted after max attempts."""


def _is_rate_limit_error(exc: Exception) -> bool:
    """Return True if *exc* represents an HTTP 429 / rate-limit response."""
    name = type(exc).__name__
    # openai.RateLimitError, anthropic.RateLimitError, etc.
    if "RateLimit" in name:
        return True
    # openai.APIStatusError / anthropic.APIStatusError carry .status_code
    status = getattr(exc, "status_code", None) or getattr(exc, "http_status", None)
    if status == 429:
        return True
    # urllib.error.HTTPError (used in this adapter's raw HTTP calls)
    if isinstance(exc, urllib.error.HTTPError) and exc.code == 429:
        return True
    return False


def _try_import_mock_provider() -> tuple[object | None, object | None]:
    """懒加载 MockLLMProvider，避免循环依赖。"""
    try:
        provider_module = importlib.import_module("organs.D_Execution.organs.llm.provider")
        LLMRequest = provider_module.LLMRequest
        MockLLMProvider = provider_module.MockLLMProvider
        return MockLLMProvider, LLMRequest
    except ImportError:
        return None, None


class StandardAdapter(BaseMembrane):
    def __init__(self, model_name: str | None = None) -> None:
        super().__init__()
        self.api_key = os.environ.get("BOS_LLM_KEY", _MOCK_KEY_SENTINEL)
        self.base_url = os.environ.get("BOS_LLM_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model_name = model_name or os.environ.get("BOS_LLM_MODEL", "gpt-4o-mini")

        # Determine protocol
        if "anthropic" in self.base_url.lower() or "claude" in self.model_name.lower():
            self.protocol = "anthropic"
        else:
            self.protocol = "openai"

    @property
    def is_mock(self) -> bool:
        return self.api_key == _MOCK_KEY_SENTINEL

    def chat(self, prompt: str, context: list | None = None, schema: dict | None = None) -> dict:
        """[原子] 发起模型对话。未配置 BOS_LLM_KEY 时返回 mock 响应。

        当 BOS_LLM_KEY == MOCK_KEY 时，优先尝试通过 LLMProvider 抽象层
        （MockLLMProvider）返回响应，回退到内置 _mock_response。
        """
        _log.info(
            f"📡 [LA-01] {self.model_name} ({self.protocol}) — {'MOCK' if self.is_mock else 'LIVE'}"
        )
        if self.is_mock:
            # 尝试委托给 LLMProvider 抽象层（向后兼容：失败则 fallback）
            MockLLMProvider, LLMRequest = _try_import_mock_provider()
            if MockLLMProvider is not None and LLMRequest is not None:
                try:
                    mock = MockLLMProvider()
                    req = LLMRequest(
                        prompt=prompt,
                        context=context or [],
                        max_tokens=4096,
                    )
                    resp = mock.generate(req)
                    return {
                        "response": resp.content,
                        "model": resp.model,
                        "usage": {
                            "prompt_tokens": resp.input_tokens,
                            "completion_tokens": resp.output_tokens,
                            "total_tokens": resp.total_tokens,
                        },
                    }
                except (OSError, ValueError, AttributeError) as exc:
                    _log.debug(
                        "[LA-01] LLMProvider mock delegation failed: %s — using built-in mock", exc
                    )
            return self._mock_response(prompt)

        if self.protocol == "anthropic":
            return self._anthropic_call(prompt, context)
        return self._openai_call(prompt, context, schema)

    def _mock_response(self, prompt: str) -> dict:
        """Return error response when no LLM provider is available."""
        _log.warning("[LA-01] No LLM provider available — returning error response")
        return {
            "response": "",
            "model": self.model_name or "unavailable",
            "error": "No LLM provider configured",
            "usage": {
                "prompt_tokens": len(prompt.split()),
                "completion_tokens": 0,
                "total_tokens": len(prompt.split()),
            },
        }

    def _openai_call(self, prompt: str, context: list | None, schema: dict | None) -> dict:
        """向 OpenAI-compatible API 发起请求。Retries up to _RATE_LIMIT_MAX_RETRIES on 429."""
        messages = list(context) if context else []
        messages.append({"role": "user", "content": prompt})

        payload: dict = {"model": self.model_name, "messages": messages}
        if schema:
            payload["response_format"] = {"type": "json_object"}

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/chat/completions",
            data=data,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        for attempt in range(_RATE_LIMIT_MAX_RETRIES + 1):
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                content = body["choices"][0]["message"]["content"]
                return {
                    "response": content,
                    "model": body.get("model", self.model_name),
                    "usage": body.get("usage", {}),
                }
            except (json.JSONDecodeError, ValueError, OSError) as exc:
                if _is_rate_limit_error(exc):
                    if isinstance(exc, urllib.error.HTTPError):
                        exc.close()
                    if attempt < _RATE_LIMIT_MAX_RETRIES:
                        delay = _RATE_LIMIT_BASE_DELAY * (2**attempt) + random.uniform(0, 0.5)
                        _log.warning(
                            "[LA-01] OpenAI rate limited (attempt %d/%d), retrying in %.1fs",
                            attempt + 1,
                            _RATE_LIMIT_MAX_RETRIES,
                            delay,
                        )
                        time.sleep(delay)
                        continue
                    raise LLMRateLimitExhausted(
                        f"[LA-01] LLM rate limit exhausted after {_RATE_LIMIT_MAX_RETRIES} retries"
                    ) from exc
                # Non-rate-limit HTTP errors — re-raise with context
                if isinstance(exc, urllib.error.HTTPError):
                    try:
                        error_body = exc.read().decode("utf-8", errors="replace")
                    finally:
                        exc.close()
                    raise RuntimeError(
                        f"[LA-01] OpenAI API Error {exc.code}: {error_body}"
                    ) from exc
                raise
        # Should never reach here — loop always returns or raises
        raise RuntimeError("[LA-01] Unexpected exit from retry loop")  # pragma: no cover

    def _anthropic_call(self, prompt: str, context: list | None) -> dict:
        """向 Anthropic-compatible API 发起请求。Retries up to _RATE_LIMIT_MAX_RETRIES on 429."""
        messages = []
        system_prompt = None

        if context:
            for m in context:
                if m.get("role") == "system":
                    system_prompt = m.get("content")
                else:
                    messages.append(m)

        messages.append({"role": "user", "content": prompt})

        payload: dict = {"model": self.model_name, "max_tokens": 4096, "messages": messages}
        if system_prompt:
            payload["system"] = system_prompt

        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            f"{self.base_url}/v1/messages",
            data=data,
            headers={
                "Content-Type": "application/json",
                "x-api-key": self.api_key,
                "Authorization": f"Bearer {self.api_key}",
                "anthropic-version": "2023-06-01",
            },
        )
        for attempt in range(_RATE_LIMIT_MAX_RETRIES + 1):
            try:
                with urllib.request.urlopen(req, timeout=30) as resp:
                    body = json.loads(resp.read().decode("utf-8"))

                content = body["content"][0]["text"]
                return {
                    "response": content,
                    "model": body.get("model", self.model_name),
                    "usage": {
                        "prompt_tokens": body.get("usage", {}).get("input_tokens", 0),
                        "completion_tokens": body.get("usage", {}).get("output_tokens", 0),
                    },
                }
            except (json.JSONDecodeError, ValueError, OSError) as exc:
                if _is_rate_limit_error(exc):
                    if isinstance(exc, urllib.error.HTTPError):
                        exc.close()
                    if attempt < _RATE_LIMIT_MAX_RETRIES:
                        delay = _RATE_LIMIT_BASE_DELAY * (2**attempt) + random.uniform(0, 0.5)
                        _log.warning(
                            "[LA-01] Anthropic rate limited (attempt %d/%d), retrying in %.1fs",
                            attempt + 1,
                            _RATE_LIMIT_MAX_RETRIES,
                            delay,
                        )
                        time.sleep(delay)
                        continue
                    raise LLMRateLimitExhausted(
                        f"[LA-01] LLM rate limit exhausted after {_RATE_LIMIT_MAX_RETRIES} retries"
                    ) from exc
                if isinstance(exc, urllib.error.HTTPError):
                    try:
                        error_body = exc.read().decode("utf-8", errors="replace")
                    finally:
                        exc.close()
                    raise RuntimeError(
                        f"[LA-01] Anthropic API Error {exc.code}: {error_body}"
                    ) from exc
                raise
        raise RuntimeError("[LA-01] Unexpected exit from retry loop")  # pragma: no cover


def get_default_adapter() -> StandardAdapter:
    return StandardAdapter()


# Alias for backward-compatibility
LLMAdapter = StandardAdapter
