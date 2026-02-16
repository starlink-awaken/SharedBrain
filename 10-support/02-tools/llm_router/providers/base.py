"""
提供商基类模块
"""
from abc import ABC, abstractmethod
from typing import Dict, Optional, Any
import time
import logging


logger = logging.getLogger(__name__)


class BaseProvider(ABC):
    """提供商基类"""

    def __init__(self, config: Dict, rate_limiter):
        """
        初始化提供商

        Args:
            config: 提供商配置
            rate_limiter: 限流器实例
        """
        self.config = config
        self.rate_limiter = rate_limiter
        self.name = config.get("name", "unknown")
        self.base_url = config.get("base_url")
        self.api_key = config.get("api_key")
        self.timeout = config.get("timeout", 30)
        self.daily_limit = config.get("daily_limit", 0)
        self.token_limit = config.get("token_limit")
        self.credit_limit = config.get("credits")

        if not self.api_key:
            logger.warning(f"{self.name}: 未配置 API Key")

    @abstractmethod
    def chat(
        self,
        messages: list,
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        聊天接口

        Args:
            messages: 消息列表
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大 token 数
            **kwargs: 其他参数

        Returns:
            {
                "content": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "latency": float,
            }
        """
        pass

    @abstractmethod
    def get_available_models(self) -> list[str]:
        """获取可用模型列表"""
        pass

    def check_rate_limit(self) -> tuple[bool, str]:
        """检查限流"""
        return self.rate_limiter.check_rate_limit(
            provider=self.name,
            daily_limit=self.daily_limit,
            token_limit=self.token_limit,
            credit_limit=self.credit_limit,
        )

    def record_usage(self, tokens_used: int = 0, credit_used: float = 0.0):
        """记录使用"""
        self.rate_limiter.record_request(
            provider=self.name,
            tokens_used=tokens_used,
            credit_used=credit_used,
        )

    def get_usage_stats(self) -> Dict:
        """获取使用统计"""
        return self.rate_limiter.get_usage_stats(self.name)

    def call_with_retry(
        self,
        func,
        max_retries: int = 3,
        retry_delay: float = 1.0,
        **kwargs,
    ):
        """
        带重试的调用

        Args:
            func: 调用函数
            max_retries: 最大重试次数
            retry_delay: 重试延迟（秒）
            **kwargs: 函数参数

        Returns:
            函数返回值
        """
        last_error = None

        for attempt in range(max_retries + 1):
            try:
                # 检查限流
                allowed, reason = self.check_rate_limit()
                if not allowed:
                    raise RateLimitError(reason)

                # 执行调用
                result = func(**kwargs)

                # 记录使用
                tokens_used = result.get("tokens_used", 0)
                credit_used = result.get("credit_used", 0.0)
                self.record_usage(tokens_used, credit_used)

                return result

            except RateLimitError:
                # 限流错误不重试
                raise

            except Exception as e:
                last_error = e
                if attempt < max_retries:
                    logger.warning(
                        f"{self.name}: 调用失败 (尝试 {attempt + 1}/{max_retries}): {e}"
                    )
                    time.sleep(retry_delay * (attempt + 1))
                else:
                    logger.error(f"{self.name}: 调用失败，已达最大重试次数: {e}")
                    raise ProviderError(f"{self.name}: {e}") from e

        if last_error:
            raise last_error


class RateLimitError(Exception):
    """限流错误"""

    pass


class ProviderError(Exception):
    """提供商错误"""

    pass
