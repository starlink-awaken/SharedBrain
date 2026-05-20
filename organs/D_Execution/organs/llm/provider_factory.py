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
# summary: "LLMProviderFactory — 按优先级注册、发现、回退链 Provider"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---

import logging
from collections.abc import Callable
from typing import TYPE_CHECKING, TypeVar

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.llm.anthropic_provider import AnthropicProvider
from organs.D_Execution.organs.llm.deepseek_provider import DeepSeekProvider
from organs.D_Execution.organs.llm.gemini_provider import GeminiProvider
from organs.D_Execution.organs.llm.ollama_provider import OllamaProvider
from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider
from organs.D_Execution.organs.llm.provider import (
    LLMProvider,
    MockLLMProvider,
)

if TYPE_CHECKING:
    pass

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Provider_Factory ≡ Registry + Fallback_Chain
# 内涵 ≝ {Register, Discover, Fallback}
# 外延 ≝ {f | f ∈ D-Execution ∧ manages(f, LLMProviders)}
# 功能 ⊢ {RegisterProvider, GetProvider, GetBestAvailable}
# =============================================================================

logger = logging.getLogger(__name__)
_T = TypeVar("_T")

# 默认优先级顺序（列表靠前优先级更高）
_DEFAULT_PRIORITY: list[str] = ["anthropic", "openai", "gemini", "mock"]


class LLMProviderFactory(BaseMembrane):
    """LLM Provider 工厂与注册中心。

    职责:
    - 按名称注册 Provider 实例或类
    - 按优先级链返回首个可用 Provider（故障转移）
    - 列出当前已注册的所有 Provider 名称
    """

    def __init__(self) -> None:
        # name → provider instance
        super().__init__()
        self._registry: dict[str, LLMProvider] = {}
        # 优先级顺序列表（按注册先后维护）
        self._priority: list[str] = []

        # Register concrete providers in priority order (local → cheap → premium):
        # ollama (0) → deepseek (1) → anthropic (2) → openai (3) → gemini (4) → mock (fallback)
        self.register_provider("ollama", OllamaProvider(), priority=0)
        self.register_provider("deepseek", DeepSeekProvider(), priority=1)
        self.register_provider("anthropic", AnthropicProvider(), priority=2)
        self.register_provider("openai", OpenAIProvider(), priority=3)
        self.register_provider("gemini", GeminiProvider(), priority=4)
        self.register_provider("mock", MockLLMProvider(), priority=5)

    # ------------------------------------------------------------------
    # Registration
    # ------------------------------------------------------------------

    def register_provider(
        self,
        name: str,
        provider: LLMProvider | type[LLMProvider],
        priority: int | None = None,
    ) -> None:
        """注册一个 Provider（实例或类均可）。

        Args:
            name:     Provider 唯一名称（覆盖已有同名注册）。
            provider: LLMProvider 实例，或可无参构造的子类。
            priority: 插入位置（0 = 最高优先级）；None 则追加到末尾。
        """
        instance: LLMProvider
        if isinstance(provider, type):
            instance = provider()
        else:
            instance = provider

        self._registry[name] = instance

        # 更新优先级列表
        if name in self._priority:
            self._priority.remove(name)

        if priority is not None:
            self._priority.insert(priority, name)
        else:
            self._priority.append(name)

        logger.debug(
            "[LLMProviderFactory] registered provider=%r priority_list=%r", name, self._priority
        )

    # ------------------------------------------------------------------
    # Retrieval
    # ------------------------------------------------------------------

    def get_provider(self, name: str | None = None) -> LLMProvider:
        """获取指定的或最优的可用 LLM Provider。"""
        if name is not None:
            if name in self._registry:
                return self._registry[name]
            raise KeyError(f"Provider '{name}' not registered")
        return self.get_best_available()

    def get_available_providers(self) -> list[str]:
        """返回所有已注册且 is_available() 为 True 的 Provider 名称列表（按优先级排序）。"""
        return [
            name
            for name in self._priority
            if name in self._registry and self._registry[name].is_available()
        ]

    def get_best_available(self) -> LLMProvider:
        """按优先级返回第一个可用的 Provider（故障转移 / fallback chain）。

        Returns:
            第一个 is_available() == True 的 Provider。

        Raises:
            RuntimeError: 如果没有任何 Provider 可用。
        """
        for name in self._priority:
            provider = self._registry.get(name)
            if provider is not None and provider.is_available():
                logger.debug("[LLMProviderFactory] best_available=%r", name)
                return provider
        raise RuntimeError(
            f"No LLM providers are currently available. Registered: {list(self._registry.keys())}"
        )

    def get_all_providers(self) -> dict[str, LLMProvider]:
        """返回所有已注册 Provider 的字典（name → instance）。"""
        return dict(self._registry)

    def generate_resilient(self, request: LLMRequest) -> LLMResponse:
        """[RFC-040] Execute generation with automatic multi-provider fallback and retry.

        Iterates through the priority list, trying each available provider.
        For each provider, it performs up to 2 retries with exponential backoff
        before moving to the next provider in the chain.

        Args:
            request: The generation parameters.

        Returns:
            The first successful LLMResponse.

        Raises:
            RuntimeError: If all attempts on all available providers fail.
        """
        import importlib

        try:
            with_llm_retry = importlib.import_module(
                "organs.D_Immunity.organs.llm_retry"
            ).with_llm_retry
        except ImportError:
            # Fallback to simple lambda if D-Immunity is unavailable
            def with_llm_retry(fn: Callable[[], _T], **_kw: object) -> _T:
                return fn()

        last_exc: Exception | None = None
        tried_names: list[str] = []

        for name in self._priority:
            provider = self._registry.get(name)
            if provider is not None and provider.is_available():
                tried_names.append(name)
                try:
                    logger.debug("[LLMProviderFactory] Attempting generation via %r", name)
                    # Try current provider with 2 retries
                    return with_llm_retry(lambda p=provider: p.generate(request), max_retries=2)
                except (RuntimeError, ValueError, OSError, TimeoutError, ConnectionError) as exc:
                    logger.warning(
                        "[LLMProviderFactory] Provider %r exhausted retries or failed: %s. Falling back...",
                        name,
                        exc,
                    )
                    last_exc = exc
                    continue

        if last_exc:
            raise RuntimeError(
                f"All LLM providers failed. Tried: {tried_names}. Last error: {last_exc}"
            ) from last_exc

        raise RuntimeError(
            f"No available LLM providers to try. Registered: {list(self._registry.keys())}"
        )


# ---------------------------------------------------------------------------
# Module-level singleton（可选便捷访问）
# ---------------------------------------------------------------------------

_default_factory: LLMProviderFactory | None = None


def get_default_factory() -> LLMProviderFactory:
    """返回模块级默认工厂单例（懒初始化）。"""
    global _default_factory
    if _default_factory is None:
        _default_factory = LLMProviderFactory()
    return _default_factory
