"""
---
Type: Module
Status: ACTIVE
Version: 1.1.0
Layer: L3
Summary: LMStudio Provider (OpenAI Compatible)
---
"""

from __future__ import annotations

import os

import yaml

from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider


class LMStudioProvider(OpenAIProvider):
    """LMStudio Provider using local OpenAI-compatible API."""

    @property
    def provider_name(self) -> str:
        return "lmstudio"

    def __init__(self) -> None:
        # Default config
        base_url = "http://localhost:1234/v1"
        api_key = "lm-studio"
        default_model = "qwen/qwen3.6-27b"

        # Try to load from config
        config_path = os.path.join(os.environ.get("BOS_ROOT", "."), "config/ai_models.yaml")
        if os.path.exists(config_path):
            try:
                with open(config_path) as f:
                    cfg = yaml.safe_load(f)
                    lm_cfg = cfg.get("lmstudio", {})
                    if lm_cfg.get("enabled"):
                        base_url = lm_cfg.get("base_url", base_url)
                        api_key = lm_cfg.get("api_key", api_key)
                        default_model = lm_cfg.get("model", default_model)
            except Exception:  # noqa: BLE001
                pass

        # Pass parameters to OpenAIProvider parent
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            default_model=default_model
        )

    def is_available(self) -> bool:
        # Since it's local, we just check if the SDK is there (inherited)
        return super().is_available()
