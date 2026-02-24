"""
本地 LM Studio 提供商实现
"""
import json
import time
from typing import Dict, Optional, Any, List
import logging

from .base import BaseProvider, RateLimitError, ProviderError

logger = logging.getLogger(__name__)


class LocalProvider(BaseProvider):
    """本地 LM Studio 提供商 (OpenAI 兼容)"""

    def __init__(self, config: Dict, rate_limiter):
        super().__init__(config, rate_limiter)

        # 默认使用本地地址，如果配置中没提供
        self.base_url = self.base_url or "http://192.168.31.128:1234/v1"
        self.headers = {
            "Content-Type": "application/json",
        }
        # 如果有 API Key (LM Studio 默认不需要，但有些本地网关需要)
        if self.api_key:
            self.headers["Authorization"] = f"Bearer {self.api_key}"

    def get_available_models(self) -> List[str]:
        """
        获取可用模型列表
        
        对于本地提供商，通常返回配置中指定的模型或用户提到的模型
        """
        return [
            "zai-org/glm-4.6v-flash",
            "local-model",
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
            logger.error(f"Local LLM HTTP错误: {e.code} - {error_body}")
            raise ProviderError(f"Local LLM API错误: {e.code} - {error_body}")

        except urllib.error.URLError as e:
            logger.error(f"Local LLM 连接失败: {e}. 请确保 192.168.31.128:1234 服务已启动。")
            raise ProviderError(f"Local LLM 连接失败: {e}")

        except json.JSONDecodeError as e:
            raise ProviderError(f"Local LLM 响应解析失败: {e}")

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
            raise ProviderError(f"Local LLM 响应格式错误: {e}")
