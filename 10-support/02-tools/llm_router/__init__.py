"""
SharedBrain LLM Router Tool

统一的免费 LLM API 路由器，支持多提供商自动切换、限流管理、错误重试。

主要提供商:
- Cerebras: 14,400 req/day, 大模型（120B, 235B）
- Groq: 1,000-14,400 req/day, 低延迟
- Cloudflare Workers AI: 10,000 neurons/day, 60+ 模型
- Baseten: $30 试用, 按计算时间计费

使用示例:
    from llm_router import LLMRouter

    router = LLMRouter()
    response = router.chat("Hello, world!", model="llama-3.3-70b")
"""

__version__ = "1.0.0"
__author__ = "SharedBrain Team"

from .client import LLMClient
from .router import LLMRouter

__all__ = ["LLMClient", "LLMRouter"]
