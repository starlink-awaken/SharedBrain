"""
OpenCode Zen 提供商实现
"""
import json
import time
from typing import Dict, Optional, Any, List
import logging

from .base import BaseProvider, RateLimitError, ProviderError

logger = logging.getLogger(__name__)


class OpenCodeProvider(BaseProvider):
    """OpenCode Zen 提供商 (OpenAI 兼容网关)"""

    def __init__(self, config: Dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # OpenCode Zen Base URL
        self.base_url = self.base_url or "https://opencode.ai/zen/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        }

    def get_available_models(self) -> List[str]:
        """
        获取可用模型列表 (部分常用模型)
        实际列表可以通过 https://opencode.ai/zen/v1/models 获取
        """
        return [
            "minimax-m2.5-free",
            "kimi-k2.5-free",
            "glm-5-free",
            "trinity-large-preview-free",
            "big-pickle",
            "claude-sonnet-4",
            "gpt-5.1-codex",
        ]

    def chat(
        self,
        messages: List[Dict],
        model: str,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """聊天接口"""
        import urllib.request
        import urllib.error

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
            except:
                error_body = str(e)
            logger.error(f"OpenCode HTTP错误: {e.code} - {error_body}")

            if e.code == 429:
                raise RateLimitError("OpenCode: 速率限制已触发")
            if e.code == 401:
                raise ProviderError("OpenCode: API Key无效")

            raise ProviderError(f"OpenCode API错误: {e.code} - {error_body}")

        except urllib.error.URLError as e:
            raise ProviderError(f"OpenCode网络错误: {e}")

        except json.JSONDecodeError as e:
            raise ProviderError(f"OpenCode响应解析失败: {e}")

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
            raise ProviderError(f"OpenCode响应格式错误: {e}")
