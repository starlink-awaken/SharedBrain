"""
Baseten提供商实现
"""
import json
import logging
import time
from typing import Any

from .base import BaseProvider, ProviderError, RateLimitError

logger = logging.getLogger(__name__)


class BasetenProvider(BaseProvider):
    """Baseten提供商"""

    def __init__(self, config: dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # Baseten特定配置
        self.base_url = self.base_url or "https://api.baseten.co/v1"
        self.headers = {
            "Authorization": f"Api-Key {self.api_key}",
            "Content-Type": "application/json",
        }

    def get_available_models(self) -> list[str]:
        """
        获取可用模型列表

        Baseten主要模型:
        - llama-3.3-70b-instruct: 70B Llama 3.3（推荐）
        - llama-3.1-70b-instruct: 70B Llama 3.1
        - llama-3.1-8b-instruct: 8B Llama 3.1
        - mistral-7b-instruct-v0.2: Mistral 7B
        - gpt-3.5-turbo: OpenAI GPT-3.5 (通过Baseten)
        """
        return [
            "llama-3.3-70b-instruct",
            "llama-3.1-70b-instruct",
            "llama-3.1-8b-instruct",
            "mistral-7b-instruct-v0.2",
            "gpt-3.5-turbo",
        ]

    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """
        聊天接口

        Baseten提供类似OpenAI的API格式

        Args:
            messages: 消息列表，格式: [{"role": "user", "content": "..."}]
            model: 模型名称
            temperature: 温度参数 (0-2)
            max_tokens: 最大token数
            **kwargs: 其他参数 (stream, top_p, etc.)

        Returns:
            {
                "content": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "credit_used": float,
                "latency": float,
            }
        """
        import urllib.error
        import urllib.request

        start_time = time.time()

        # 构建请求体
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        # 添加其他参数
        payload.update(kwargs)

        # 发起请求
        url = f"{self.base_url}/chat/completions"
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=self.headers,
            method="POST",
        )

        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))

        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8")
            logger.error(f"Baseten HTTP错误: {e.code} - {error_body}")

            # 处理限流错误 (429)
            if e.code == 429:
                raise RateLimitError("Baseten: 速率限制已触发") from e

            # 处理认证错误 (401)
            if e.code == 401:
                raise ProviderError("Baseten: API Key无效") from e

            # 处理余额不足 (402 Payment Required)
            if e.code == 402:
                raise ProviderError("Baseten: 余额不足") from e

            raise ProviderError(f"Baseten API错误: {e.code} - {error_body}") from e

        except urllib.error.URLError as e:
            raise ProviderError(f"Baseten网络错误: {e}") from e

        except json.JSONDecodeError as e:
            raise ProviderError(f"Baseten响应解析失败: {e}") from e

        # 解析响应
        try:
            choice = data["choices"][0]
            content = choice["message"]["content"]
            tokens_used = data.get("usage", {}).get("total_tokens", 0)

            # Baseten可能返回credit使用量
            # 如果没有，则估算（$0.0001 per 1K tokens是常见价格）
            credit_used = data.get("credit_used", tokens_used * 0.0001 / 1000)

            latency = time.time() - start_time

            return {
                "content": content,
                "model": model,
                "provider": self.name,
                "tokens_used": tokens_used,
                "credit_used": credit_used,
                "latency": latency,
                "finish_reason": choice.get("finish_reason"),
                "raw_response": data,
            }

        except (KeyError, IndexError) as e:
            raise ProviderError(f"Baseten响应格式错误: {e}") from e
