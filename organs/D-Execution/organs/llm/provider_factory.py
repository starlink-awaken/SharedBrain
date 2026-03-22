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
from __future__ import annotations

import logging
from typing import TYPE_CHECKING

from organs.D_Execution.organs.llm.anthropic_provider import AnthropicProvider
from organs.D_Execution.organs.llm.gemini_provider import GeminiProvider
from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider
from organs.D_Execution.organs.llm.provider import (
    LLMProvider,
    MockLLMProvider,
)

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs):
            pass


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

# 默认优先级顺序（列表靠前优先级更高）
_DEFAULT_PRIORITY: list[str] = ["anthropic", "openai", "gemini", "ollama", "mock"]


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

        # Register concrete providers in priority order:
        # anthropic (1) → openai (2) → gemini (3) → mock (fallback)
        self.register_provider("anthropic", AnthropicProvider(), priority=0)
        self.register_provider("openai", OpenAIProvider(), priority=1)
        self.register_provider("gemini", GeminiProvider(), priority=2)
        self.register_provider("mock", MockLLMProvider(), priority=3)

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

    def get_provider(self, name: str) -> LLMProvider:
        """按名称获取已注册的 Provider。

        Raises:
            KeyError: 如果指定名称未注册。
        """
        if name not in self._registry:
            raise KeyError(
                f"LLMProvider {name!r} not registered. Available: {self.get_available_providers()}"
            )
        return self._registry[name]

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
