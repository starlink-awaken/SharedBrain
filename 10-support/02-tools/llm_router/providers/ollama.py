"""
Ollama 提供商实现
"""
import json
import time
from typing import Dict, Optional, Any, List
import logging

from .base import BaseProvider, ProviderError

logger = logging.getLogger(__name__)


class OllamaProvider(BaseProvider):
    """Ollama 提供商 (支持原生 API 及 OpenAI 兼容接口)"""

    def __init__(self, config: Dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # Ollama 默认地址
        self.base_url = self.base_url or "http://127.0.0.1:11434/v1"
        self.headers = {
            "Content-Type": "application/json",
        }

    def get_available_models(self) -> List[str]:
        """获取可用模型列表"""
        return [
            "deepseek-r1:8b",
            "llama3.2:latest",
            "qwen2.5:latest",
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

        # 构建请求体 (OpenAI 兼容格式)
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        payload.update(kwargs)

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

        except urllib.error.URLError as e:
            logger.error(f"Ollama 连接失败: {e}. 请确保 192.168.31.128:11434 服务已启动且防火墙已开启。")
            raise ProviderError(f"Ollama 连接失败: {e}")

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
                "raw_response": data,
            }

        except (KeyError, IndexError) as e:
            raise ProviderError(f"Ollama 响应格式错误: {e}")
