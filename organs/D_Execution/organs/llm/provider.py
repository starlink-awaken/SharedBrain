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
# summary: "统一 LLM Provider 抽象层 — LLMProvider ABC, LLMRequest/LLMResponse dataclasses, MockLLMProvider"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---

import logging
from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from organs.D_Execution.organs.tool_registry import ToolCall, ToolResult, ToolSchema

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# LLM_Provider ≡ Abstraction_Layer
# 内涵 ≝ {Generate, Estimate, Fallback}
# 外延 ≝ {p | p ∈ D-Execution ∧ provides(p, LLM_Capability)}
# 功能 ⊢ {UnifyProviders, EnableFallback, CountTokens}
# =============================================================================

logger = logging.getLogger(__name__)


@dataclass
class LLMResponse:
    """统一 LLM 响应对象 — 所有 Provider 返回此结构。"""

    content: str
    model: str
    provider: str
    input_tokens: int = 0
    output_tokens: int = 0
    finish_reason: str = "stop"
    metadata: dict = field(default_factory=dict)
    # Optional tool calls requested by the LLM (populated when LLM requests tool use)
    tool_calls: list[ToolCall] | None = None

    @property
    def text(self) -> str:
        """Alias for content to support legacy callers."""
        return self.content

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens


@dataclass
class LLMRequest:
    """统一 LLM 请求对象 — 调用方填充此结构后传给 Provider。"""

    prompt: str
    context: list[dict] = field(default_factory=list)
    system: str = ""
    max_tokens: int = 4096
    temperature: float = 0.7
    model: str = ""
    # Optional tool support — if set, provider should use tool calling
    tools: list[ToolSchema] | None = None
    # Results from previous tool calls to feed back to the LLM
    tool_results: list[ToolResult] | None = None


class LLMProvider(ABC):
    """统一 LLM Provider 抽象层。

    所有具体 Provider（Anthropic, OpenAI, Gemini, Mock …）必须实现此接口，
    从而支持故障转移、自动降级和统一 token 计数。
    """

    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Provider 唯一名称，小写字母，如 'anthropic', 'openai', 'mock'。"""
        ...

    @property
    @abstractmethod
    def available_models(self) -> list[str]:
        """此 Provider 支持的模型列表。"""
        ...

    @abstractmethod
    def is_available(self) -> bool:
        """返回 True 当且仅当此 Provider 已配置且可用。"""
        ...

    @abstractmethod
    def generate(self, request: LLMRequest) -> LLMResponse:
        """Synchronous generation (blocking)."""
        ...

    async def async_generate(self, request: LLMRequest) -> LLMResponse:
        """Async generation — default runs sync generate() in a threadpool executor.

        Concrete providers may override this for native async implementations.
        """
        import asyncio

        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.generate, request)

    async def stream_generate(self, request: LLMRequest) -> AsyncIterator[str]:
        """Default streaming fallback — yields entire response as single chunk.

        Subclasses (OpenAIProvider, AnthropicProvider) override this with
        true token-by-token SSE streaming.  This base implementation exists
        to ensure all providers have a ``stream_generate`` method.
        """
        response = await self.async_generate(request)
        yield response.content

    def estimate_tokens(self, text: str) -> int:
        """粗略估算 token 数量：4 字符 ≈ 1 token（适用于英文/中文混合文本）。"""
        return max(1, len(text) // 4)


class MockLLMProvider(LLMProvider):
    """测试专用 Mock Provider — 无需任何 API 密钥，始终返回确定性响应。"""

    @property
    def provider_name(self) -> str:
        return "mock"

    @property
    def available_models(self) -> list[str]:
        return ["mock-1"]

    def is_available(self) -> bool:
        return True

    def generate(self, request: LLMRequest) -> LLMResponse:
        logger.debug("[MockLLMProvider] generate called — prompt=%r", request.prompt[:40])
        return LLMResponse(
            content=f"[MOCK] Response to: {request.prompt[:50]}",
            model="mock-1",
            provider="mock",
            input_tokens=self.estimate_tokens(request.prompt),
            output_tokens=20,
        )
