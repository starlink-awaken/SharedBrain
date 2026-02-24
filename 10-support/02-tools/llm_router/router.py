"""
LLM路由器核心模块
"""
import random
from typing import Dict, Optional, Any, List
import logging

from .config import get_config
from .rate_limiter import get_rate_limiter
from .providers.base import BaseProvider, ProviderError, RateLimitError

# Import all provider implementations
from .providers.cerebras import CerebrasProvider
from .providers.groq import GroqProvider
from .providers.cloudflare import CloudflareProvider
from .providers.baseten import BasetenProvider
from .providers.longcat import LongCatProvider
from .providers.local import LocalProvider
from .providers.ollama import OllamaProvider
from .providers.opencode import OpenCodeProvider
from .providers.nvidia import NvidiaProvider
from .providers.siliconflow import SiliconFlowProvider

logger = logging.getLogger(__name__)


class LLMRouter:
    """
    LLM路由器

    提供统一的LLM调用接口，支持多provider和智能路由策略
    """

    # Provider注册表
    PROVIDER_REGISTRY = {
        "cerebras": CerebrasProvider,
        "groq": GroqProvider,
        "cloudflare": CloudflareProvider,
        "baseten": BasetenProvider,
        "longcat": LongCatProvider,
        "local": LocalProvider,
        "ollama": OllamaProvider,
        "opencode": OpenCodeProvider,
        "nvidia": NvidiaProvider,
        "siliconflow": SiliconFlowProvider,
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化路由器

        Args:
            config_path: 配置文件路径（可选）
        """
        # 加载配置
        self.config = get_config(config_path)

        # 获取rate limiter
        self.rate_limiter = get_rate_limiter()

        # 初始化providers
        self.providers: Dict[str, BaseProvider] = {}
        self._initialize_providers()

        # 设置默认路由策略
        self.router_strategy = self.config.get("router", {}).get("strategy", "cost")

        logger.info(f"LLMRouter初始化完成，已加载 {len(self.providers)} 个provider")

    def _initialize_providers(self):
        """初始化所有已配置的providers"""
        provider_configs = self.config.get("providers", {})

        for provider_name, provider_config in provider_configs.items():
            enabled = provider_config.get("enabled", True)

            if not enabled:
                logger.info(f"跳过已禁用的provider: {provider_name}")
                continue

            # 检查是否有API key
            api_key = provider_config.get("api_key")
            if not api_key:
                logger.warning(f"{provider_name}: 未配置API Key，跳过")
                continue

            try:
                # 从注册表获取provider类
                provider_class = self.PROVIDER_REGISTRY.get(provider_name)

                if not provider_class:
                    logger.warning(f"{provider_name}: 未找到provider实现，跳过")
                    continue

                # 创建provider实例
                provider = provider_class(provider_config, self.rate_limiter)
                self.providers[provider_name] = provider

                logger.info(f"成功加载provider: {provider_name}")

            except Exception as e:
                logger.error(f"初始化provider {provider_name} 失败: {e}")

        if not self.providers:
            raise RuntimeError("没有可用的provider，请配置至少一个有效的API Key")

    def route(self, model: str, strategy: Optional[str] = None) -> BaseProvider:
        """
        根据模型和策略选择provider

        Args:
            model: 模型名称
            strategy: 路由策略 (cost/performance/availability/random)
                     - cost: 成本最优（默认）
                     - performance: 性能最优（延迟最低）
                     - availability: 可用性最优（成功率最高）
                     - random: 随机选择

        Returns:
            选择的provider实例
        """
        strategy = strategy or self.router_strategy

        # 获取所有支持该模型的provider
        available_providers = []
        for provider in self.providers.values():
            models = provider.get_available_models()
            if model in models:
                available_providers.append(provider)

        if not available_providers:
            raise ValueError(f"没有provider支持模型: {model}")

        # 根据策略选择provider
        if strategy == "random":
            return random.choice(available_providers)

        elif strategy == "cost":
            # 成本最优：选择未超限且最便宜的provider
            # 简化实现：优先选择有额度的provider
            candidates = []
            for provider in available_providers:
                allowed, _ = provider.check_rate_limit()
                if allowed:
                    stats = provider.get_usage_stats()
                    candidates.append((stats.get("request_count", 0), provider))

            # 选择请求次数最少的（假设成本与使用量相关）
            if candidates:
                candidates.sort(key=lambda x: x[0])
                return candidates[0][1]

        elif strategy == "performance":
            # 性能最优：选择历史延迟最低的provider
            candidates = []
            for provider in available_providers:
                allowed, _ = provider.check_rate_limit()
                if allowed:
                    stats = provider.get_usage_stats()
                    avg_latency = stats.get("avg_latency", float("inf"))
                    candidates.append((avg_latency, provider))

            if candidates:
                candidates.sort(key=lambda x: x[0])
                return candidates[0][1]

        elif strategy == "availability":
            # 可用性最优：选择成功率最高的provider
            candidates = []
            for provider in available_providers:
                allowed, _ = provider.check_rate_limit()
                if allowed:
                    stats = provider.get_usage_stats()
                    success_rate = stats.get("success_rate", 0.0)
                    candidates.append((success_rate, provider))

            if candidates:
                candidates.sort(key=lambda x: x[0], reverse=True)
                return candidates[0][1]

        # 默认：返回第一个可用的provider
        return available_providers[0]

    def chat(
        self,
        prompt: str,
        model: Optional[str] = None,
        provider: Optional[str] = None,
        strategy: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        聊天接口

        Args:
            prompt: 用户输入（单轮聊天）
            model: 模型名称（可选，自动选择）
            provider: 指定provider（可选）
            strategy: 路由策略（可选）
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数

        Returns:
            {
                "content": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "latency": float,
            }

        Raises:
            ProviderError: 当所有provider都失败时
        """
        # 转换为消息格式
        messages = [{"role": "user", "content": prompt}]

        return self.chat_completion(
            messages=messages,
            model=model,
            provider=provider,
            strategy=strategy,
            temperature=temperature,
            max_tokens=max_tokens,
            **kwargs,
        )

    def chat_completion(
        self,
        messages: List[Dict],
        model: Optional[str] = None,
        provider: Optional[str] = None,
        strategy: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        聊天补全接口（多轮对话）

        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            model: 模型名称
            provider: 指定provider
            strategy: 路由策略
            temperature: 温度参数
            max_tokens: 最大token数
            **kwargs: 其他参数

        Returns:
            响应字典

        Raises:
            ProviderError: 当所有provider都失败时
        """
        # 如果指定了provider，直接使用
        if provider:
            if provider not in self.providers:
                raise ValueError(f"未知的provider: {provider}")

            target_provider = self.providers[provider]

            # 如果没有指定model，使用该provider的第一个模型
            if not model:
                models = target_provider.get_available_models()
                model = models[0] if models else None

            if not model:
                raise ValueError(f"Provider {provider} 没有可用模型")

            return target_provider.chat(
                messages=messages,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                **kwargs,
            )

        # 自动路由
        # 如果没有指定model，使用第一个provider的第一个模型
        if not model:
            first_provider = list(self.providers.values())[0]
            models = first_provider.get_available_models()
            model = models[0] if models else None

        if not model:
            raise ValueError("没有可用的模型")

        # 尝试使用选定的provider，失败则自动failover
        selected_provider = self.route(model, strategy)

        errors = []
        for attempt in range(len(self.providers)):
            try:
                result = selected_provider.chat(
                    messages=messages,
                    model=model,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs,
                )
                return result

            except RateLimitError as e:
                # 限流错误，尝试下一个provider
                logger.warning(f"{selected_provider.name}: {e}")
                errors.append((selected_provider.name, str(e)))

                # 尝试下一个provider
                provider_names = list(self.providers.keys())
                current_idx = provider_names.index(selected_provider.name)
                next_idx = (current_idx + 1) % len(provider_names)
                next_provider_name = provider_names[next_idx]
                selected_provider = self.providers[next_provider_name]

            except ProviderError as e:
                # Provider错误，尝试下一个provider
                logger.error(f"{selected_provider.name}: {e}")
                errors.append((selected_provider.name, str(e)))

                # 尝试下一个provider
                provider_names = list(self.providers.keys())
                current_idx = provider_names.index(selected_provider.name)
                next_idx = (current_idx + 1) % len(provider_names)
                next_provider_name = provider_names[next_idx]
                selected_provider = self.providers[next_provider_name]

        # 所有provider都失败
        error_summary = "; ".join([f"{p}: {e}" for p, e in errors])
        raise ProviderError(f"所有provider都失败: {error_summary}")

    def get_stats(self) -> Dict:
        """
        获取所有provider的使用统计

        Returns:
            {
                "cerebras": {...},
                "groq": {...},
                ...
            }
        """
        stats = {}
        for name, provider in self.providers.items():
            stats[name] = provider.get_usage_stats()
        return stats

    def get_available_models(self) -> Dict[str, List[str]]:
        """
        获取所有provider的可用模型

        Returns:
            {
                "cerebras": ["llama-3.3-70b", ...],
                "groq": ["llama-3.3-70b-versatile", ...],
                ...
            }
        """
        models = {}
        for name, provider in self.providers.items():
            models[name] = provider.get_available_models()
        return models
