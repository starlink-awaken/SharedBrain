"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: LMStudio Provider (OpenAI Compatible)
---
"""

from __future__ import annotations
import os
import yaml
from typing import Any
from .openai_provider import OpenAIProvider

class LMStudioProvider(OpenAIProvider):
    """LMStudio Provider using local OpenAI-compatible API."""

    def __init__(self):
        # Default config
        base_url = "http://localhost:1234/v1"
        api_key = "lm-studio"
        
        # Try to load from config
        config_path = os.path.join(os.environ.get("BOS_ROOT", "."), "config/ai_models.yaml")
        if os.path.exists(config_path):
            try:
                with open(config_path, "r") as f:
                    cfg = yaml.safe_load(f)
                    lm_cfg = cfg.get("lmstudio", {})
                    if lm_cfg.get("enabled"):
                        base_url = lm_cfg.get("base_url", base_url)
                        api_key = lm_cfg.get("api_key", api_key)
            except Exception:
                pass

        super().__init__()
        # Override OpenAI settings
        self.base_url = base_url
        self.api_key = api_key

    def is_available(self) -> bool:
        # For local dev, we assume it's true if configured
        return True
