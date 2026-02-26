"""
NVIDIA NIM 提供商实现
"""
import json
import logging
import time
from typing import Any

from .base import BaseProvider, ProviderError, RateLimitError

logger = logging.getLogger(__name__)


class NvidiaProvider(BaseProvider):
    """NVIDIA NIM 提供商 (OpenAI 兼容网关)"""

    def __init__(self, config: dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # NVIDIA NIM Base URL
        self.base_url = self.base_url or "https://integrate.api.nvidia.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def get_available_models(self) -> list[str]:
        """
        获取可用模型列表
        实际列表可通过 GET https://integrate.api.nvidia.com/v1/models 获取
        """
        return [
            "meta/llama-3.1-405b-instruct",
            "meta/llama-3.1-70b-instruct",
            "meta/llama-3.1-8b-instruct",
            "nvidia/llama-3.1-nemotron-70b-instruct",
            "nvidia/nemotron-4-340b-instruct",
            "mistralai/mixtral-8x22b-instruct-v0.1",
        ]

    def chat(
        self,
        messages: list[dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: int | None = None,
        **kwargs,
    ) -> dict[str, Any]:
        """聊天接口"""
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
            try:
                error_body = e.read().decode("utf-8")
            except Exception:
                error_body = str(e)
            logger.error(f"NVIDIA HTTP错误: {e.code} - {error_body}")

            if e.code == 429:
                raise RateLimitError("NVIDIA: 速率限制已触发") from e
            if e.code == 401:
                raise ProviderError("NVIDIA: API Key无效") from e

            raise ProviderError(f"NVIDIA API错误: {e.code} - {error_body}") from e

        except urllib.error.URLError as e:
            raise ProviderError(f"NVIDIA网络错误: {e}") from e

        except json.JSONDecodeError as e:
            raise ProviderError(f"NVIDIA响应解析失败: {e}") from e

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
            raise ProviderError(f"NVIDIA响应格式错误: {e}") from e
