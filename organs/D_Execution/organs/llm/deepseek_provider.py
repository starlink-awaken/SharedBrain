from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: "DeepSeekProvider — DeepSeek API via OpenAI-compatible interface"
---
"""

import logging
import os

from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider

_log = logging.getLogger(__name__)


class DeepSeekProvider(OpenAIProvider):
    """DeepSeek LLM provider via OpenAI-compatible API.

    Extends OpenAIProvider with DeepSeek-specific defaults:
      - base_url: https://api.deepseek.com/v1
      - default_model: deepseek-chat (or BOS_DEEPSEEK_MODEL env)

    Environment variables:
        DEEPSEEK_API_KEY: DeepSeek API key (falls back to OPENAI_API_KEY)
        BOS_DEEPSEEK_MODEL: Model name (default: deepseek-chat)
    """

    @property
    def provider_name(self) -> str:
        return "deepseek"

    @property
    def available_models(self) -> list[str]:
        return ["deepseek-chat", "deepseek-reasoner"]

    def __init__(
        self,
        api_key: str | None = None,
        default_model: str | None = None,
        base_url: str | None = None,
    ) -> None:
        _api_key = api_key or os.environ.get("DEEPSEEK_API_KEY") or os.environ.get("OPENAI_API_KEY", "")
        _model = default_model or os.environ.get("BOS_DEEPSEEK_MODEL", "deepseek-chat")
        _base_url = base_url or "https://api.deepseek.com/v1"
        super().__init__(api_key=_api_key, default_model=_model, base_url=_base_url)
