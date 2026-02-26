"""
Cloudflare Workers AI提供商实现
"""
import json
import logging
import time
from typing import Any

from .base import BaseProvider, ProviderError, RateLimitError

logger = logging.getLogger(__name__)


class CloudflareProvider(BaseProvider):
    """Cloudflare Workers AI提供商"""

    # Neurons to tokens转换系数（估算值）
    NEURON_TO_TOKEN_RATIO = 1000  # 1 neuron ≈ 1000 tokens

    def __init__(self, config: dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # Cloudflare特定配置
        self.account_id = config.get("account_id")
        self.base_url = self.base_url or f"https://api.cloudflare.com/client/v4/accounts/{self.account_id}/ai/run"

        if not self.account_id:
            logger.warning(f"{self.name}: 未配置 account_id")

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

    def get_available_models(self) -> list[str]:
        """
        获取可用模型列表

        Cloudflare Workers AI主要模型:
        - @cf/meta/llama-3.3-70b-instruct: 70B Llama 3.3（推荐）
        - @cf/meta/llama-2-7b-chat-int8: 7B Llama 2
        - @cf/meta/llama-2-7b-chat-fp16: 7B Llama 2 (FP16)
        - @cf/mistral/mistral-7b-instruct-v0.2: Mistral 7B
        - @cf/openai/whisper: 语音转文字
        """
        return [
            "@cf/meta/llama-3.3-70b-instruct",
            "@cf/meta/llama-2-7b-chat-int8",
            "@cf/meta/llama-2-7b-chat-fp16",
            "@cf/mistral/mistral-7b-instruct-v0.2",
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

        注意：Cloudflare Workers AI的API格式与OpenAI不同
        它接收messages数组，但格式略有差异

        Args:
            messages: 消息列表，格式: [{"role": "user", "content": "..."}]
            model: 模型名称
            temperature: 温度参数
            max_tokens: 最大token数（Cloudflare会转换为neurons）
            **kwargs: 其他参数

        Returns:
            {
                "content": str,
                "model": str,
                "provider": str,
                "tokens_used": int,
                "neurons_used": int,
                "latency": float,
            }
        """
        import urllib.error
        import urllib.request

        start_time = time.time()

        # 构建请求体（Cloudflare特定格式）
        payload = {"messages": messages}

        if temperature is not None:
            payload["temperature"] = temperature

        if max_tokens is not None:
            # Cloudflare使用neurons，这里进行转换
            payload["max_tokens"] = max_tokens

        # 添加其他参数
        payload.update(kwargs)

        # 发起请求
        # Cloudflare的URL包含模型名称
        url = f"{self.base_url}/{model}"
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
            logger.error(f"Cloudflare HTTP错误: {e.code} - {error_body}")

            # 处理限流错误 (429)
            if e.code == 429:
                raise RateLimitError("Cloudflare: 速率限制已触发") from e

            # 处理认证错误 (401)
            if e.code == 401:
                raise ProviderError("Cloudflare: API Key无效或权限不足") from e

            raise ProviderError(f"Cloudflare API错误: {e.code} - {error_body}") from e

        except urllib.error.URLError as e:
            raise ProviderError(f"Cloudflare网络错误: {e}") from e

        except json.JSONDecodeError as e:
            raise ProviderError(f"Cloudflare响应解析失败: {e}") from e

        # 解析响应
        try:
            # Cloudflare Workers AI的响应格式
            if data.get("success"):
                result = data["result"]
                content = result.get("response", "")

                # Cloudflare返回neurons使用量
                neurons_used = result.get("neurons_used", 0)
                tokens_used = int(neurons_used / self.NEURON_TO_TOKEN_RATIO)

                latency = time.time() - start_time

                return {
                    "content": content,
                    "model": model,
                    "provider": self.name,
                    "tokens_used": tokens_used,
                    "neurons_used": neurons_used,
                    "latency": latency,
                    "raw_response": data,
                }
            else:
                errors = data.get("errors", [])
                error_msg = "; ".join([e.get("message", "") for e in errors])
                raise ProviderError(f"Cloudflare业务错误: {error_msg}")

        except (KeyError, IndexError) as e:
            raise ProviderError(f"Cloudflare响应格式错误: {e}") from e
