"""
Groq提供商实现
"""
import json
import logging
import time
from typing import Any

from .base import BaseProvider, ProviderError, RateLimitError

logger = logging.getLogger(__name__)


class GroqProvider(BaseProvider):
    """Groq提供商"""

    def __init__(self, config: dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # Groq特定配置
        self.base_url = self.base_url or "https://api.groq.com/openai/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def get_available_models(self) -> list[str]:
        """
        获取可用模型列表

        Groq主要模型:
        - llama-3.3-70b-versatile: 70B Llama（推荐）
        - llama-3.1-70b-versatile: 70B Llama
        - llama-3.1-8b-instant: 8B Llama（超快）
        - mixtral-8x7b-32768: Mixtral模型
        - gemma2-9b-it: Google Gemma 2
        """
        return [
            "llama-3.3-70b-versatile",
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma2-9b-it",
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
            logger.error(f"Groq HTTP错误: {e.code} - {error_body}")

            # 处理限流错误 (429)
            if e.code == 429:
                raise RateLimitError("Groq: 速率限制已触发") from e

            # 处理认证错误 (401)
            if e.code == 401:
                raise ProviderError("Groq: API Key无效") from e

            raise ProviderError(f"Groq API错误: {e.code} - {error_body}") from e

        except urllib.error.URLError as e:
            raise ProviderError(f"Groq网络错误: {e}") from e

        except json.JSONDecodeError as e:
            raise ProviderError(f"Groq响应解析失败: {e}") from e

        # 解析响应
        try:
            choice = data["choices"][0]
            content = choice["message"]["content"]
            tokens_used = data.get("usage", {}).get("total_tokens", 0)

            latency = time.time() - start_time

            return {
                "content": content,
                "model": model,
                "provider": self.name,
                "tokens_used": tokens_used,
                "latency": latency,
                "finish_reason": choice.get("finish_reason"),
                "raw_response": data,
            }

        except (KeyError, IndexError) as e:
            raise ProviderError(f"Groq响应格式错误: {e}") from e
