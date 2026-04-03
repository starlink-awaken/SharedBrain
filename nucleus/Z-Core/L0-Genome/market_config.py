"""
---
Type: Genomic Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L0
Summary: 'MarketConfig: Centralized authority for Hive Market parameters.'
---
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional

_log = logging.getLogger(__name__)

class MarketConfig:
    """
    [TRK-040] 市场配置层 (MarketConfig)
    负责从 config/core/market_params.json 加载博弈系数。
    """

    def __init__(self, config_path: Optional[str] = None):
        if config_path:
            self.config_path = Path(config_path)
        else:
            from .path_resolver import PathResolver
            self.config_path = PathResolver.get_config_dir() / "core" / "market_params.json"
        
        self.epsilon = 0.05
        self.weight_reputation = 0.5
        self.weight_price = 0.3
        self.weight_capability = 0.2
        self.reputation_floor = 0.4
        
        self.load()

    def load(self) -> None:
        """加载配置文件。"""
        if not self.config_path.exists():
            _log.warning("⚠️ [MarketConfig] Config file missing: %s. Using defaults.", self.config_path)
            return

        try:
            with open(self.config_path, "r") as f:
                data = json.load(f)
                self.epsilon = data.get("epsilon", self.epsilon)
                self.weight_reputation = data.get("weight_reputation", self.weight_reputation)
                self.weight_price = data.get("weight_price", self.weight_price)
                self.weight_capability = data.get("weight_capability", self.weight_capability)
                self.reputation_floor = data.get("reputation_floor", self.reputation_floor)
                _log.info("📊 [MarketConfig] Market parameters loaded from %s", self.config_path)
        except (json.JSONDecodeError, OSError) as e:
            _log.error("❌ [MarketConfig] Failed to load config: %s", e)

    def to_dict(self) -> Dict[str, Any]:
        """导出为字典。"""
        return {
            "epsilon": self.epsilon,
            "weight_reputation": self.weight_reputation,
            "weight_price": self.weight_price,
            "weight_capability": self.weight_capability,
            "reputation_floor": self.reputation_floor
        }

_market_config: Optional[MarketConfig] = None

def get_market_config() -> MarketConfig:
    """获取 MarketConfig 全局单例。"""
    global _market_config
    if _market_config is None:
        _market_config = MarketConfig()
    return _market_config
