"""
LLM客户端门面模块
"""
from typing import Optional, Dict, Any, List
import logging

from .router import LLMRouter

logger = logging.getLogger(__name__)


class LLMClient:
    """
    LLM客户端门面

    提供最简化的调用接口，完全屏蔽底层实现细节
    """

    def __init__(self, router: Optional[LLMRouter] = None, config_path: Optional[str] = None):
        """
        初始化客户端

        Args:
            router: LLMRouter实例（可选）
            config_path: 配置文件路径（可选）
        """
        if router:
            self.router = router
        else:
            self.router = LLMRouter(config_path)

    def chat(
        self,
        prompt: str,
        model: Optional[str] = None,
        **kwargs,
    ) -> str:
        """
        单轮聊天（最简接口）

        Args:
            prompt: 用户输入
            model: 模型名称（可选，自动选择）
            **kwargs: 其他参数

        Returns:
            LLM响应内容（字符串）

        Example:
            >>> client = LLMClient()
            >>> response = client.chat("你好，请介绍一下自己")
            >>> print(response)
        """
        result = self.router.chat(prompt, model=model, **kwargs)
        return result["content"]

    def complete(
        self,
        prompt: str,
        model: Optional[str] = None,
        **kwargs,
    ) -> str:
        """
        文本补全（chat的别名）

        Args:
            prompt: 输入文本
            model: 模型名称（可选）
            **kwargs: 其他参数

        Returns:
            补全结果
        """
        return self.chat(prompt, model=model, **kwargs)

    def chat_history(
        self,
        messages: List[Dict],
        model: Optional[str] = None,
        **kwargs,
    ) -> str:
        """
        多轮对话

        Args:
            messages: 消息列表
                      格式: [{"role": "user", "content": "你好"},
                             {"role": "assistant", "content": "你好！"},
                             {"role": "user", "content": "请介绍一下自己"}]
            model: 模型名称（可选）
            **kwargs: 其他参数

        Returns:
            LLM响应内容

        Example:
            >>> client = LLMClient()
            >>> messages = [
            ...     {"role": "user", "content": "你好"},
            ...     {"role": "assistant", "content": "你好！"},
            ...     {"role": "user", "content": "请介绍一下自己"}
            ... ]
            >>> response = client.chat_history(messages)
            >>> print(response)
        """
        result = self.router.chat_completion(messages, model=model, **kwargs)
        return result["content"]

    def chat_with_details(
        self,
        prompt: str,
        model: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        聊天（返回详细信息）

        Args:
            prompt: 用户输入
            model: 模型名称（可选）
            **kwargs: 其他参数

        Returns:
            完整响应字典
            {
                "content": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "latency": float,
                ...
            }
        """
        return self.router.chat(prompt, model=model, **kwargs)

    def chat_history_with_details(
        self,
        messages: List[Dict],
        model: Optional[str] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        多轮对话（返回详细信息）

        Args:
            messages: 消息列表
            model: 模型名称（可选）
            **kwargs: 其他参数

        Returns:
            完整响应字典
        """
        return self.router.chat_completion(messages, model=model, **kwargs)

    def get_stats(self) -> Dict:
        """
        获取使用统计

        Returns:
            所有provider的使用统计
        """
        return self.router.get_stats()

    def get_available_models(self) -> Dict[str, List[str]]:
        """
        获取可用模型

        Returns:
            所有provider的可用模型列表
        """
        return self.router.get_available_models()

    # 便捷方法：指定provider调用
    def with_provider(self, provider_name: str) -> "LLMClient":
        """
        创建使用指定provider的客户端

        Args:
            provider_name: provider名称 (cerebras/groq/cloudflare/baseten)

        Returns:
            新的LLMClient实例

        Example:
            >>> client = LLMClient()
            >>> groq_client = client.with_provider("groq")
            >>> response = groq_client.chat("你好")
        """
        # 创建一个wrapper类，强制使用指定provider
        class ProviderBoundClient(LLMClient):
            def __init__(self, router, provider):
                super().__init__(router)
                self._provider = provider

            def chat(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
                return super().chat(prompt, model=model, provider=self._provider, **kwargs)

            def chat_history(self, messages: List, model: Optional[str] = None, **kwargs) -> str:
                return super().chat_history(messages, model=model, provider=self._provider, **kwargs)

            def chat_with_details(self, prompt: str, model: Optional[str] = None, **kwargs) -> Dict:
                return super().chat_with_details(prompt, model=model, provider=self._provider, **kwargs)

            def chat_history_with_details(self, messages: List, model: Optional[str] = None, **kwargs) -> Dict:
                return super().chat_history_with_details(messages, model=model, provider=self._provider, **kwargs)

        return ProviderBoundClient(self.router, provider_name)

    # 便捷方法：指定路由策略
    def with_strategy(self, strategy: str) -> "LLMClient":
        """
        创建使用指定路由策略的客户端

        Args:
            strategy: 路由策略 (cost/performance/availability/random)

        Returns:
            新的LLMClient实例

        Example:
            >>> client = LLMClient()
            >>> perf_client = client.with_strategy("performance")
            >>> response = perf_client.chat("你好")
        """
        class StrategyBoundClient(LLMClient):
            def __init__(self, router, strategy):
                super().__init__(router)
                self._strategy = strategy

            def chat(self, prompt: str, model: Optional[str] = None, **kwargs) -> str:
                return super().chat(prompt, model=model, strategy=self._strategy, **kwargs)

            def chat_history(self, messages: List, model: Optional[str] = None, **kwargs) -> str:
                return super().chat_history(messages, model=model, strategy=self._strategy, **kwargs)

            def chat_with_details(self, prompt: str, model: Optional[str] = None, **kwargs) -> Dict:
                return super().chat_with_details(prompt, model=model, strategy=self._strategy, **kwargs)

            def chat_history_with_details(self, messages: List, model: Optional[str] = None, **kwargs) -> Dict:
                return super().chat_history_with_details(messages, model=model, strategy=self._strategy, **kwargs)

        return StrategyBoundClient(self.router, strategy)
