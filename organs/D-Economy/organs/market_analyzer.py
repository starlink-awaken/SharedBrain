"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Authority: organs/D-Economy/AGENTS.md
---
"""
from __future__ import annotations

import logging
import os
import time
from typing import Any

_log = logging.getLogger(__name__)

class MarketAnalyzer:
    """
    [RFC-007] 代谢市场分析器。
    职责: 根据系统实时状态计算 EU 扣费倍率。
    """

    def __init__(self):
        self._last_update = 0.0
        self._cached_multiplier = 1.0
        self._update_interval = 10.0 # 10秒刷新一次

    def get_current_multiplier(self) -> float:
        """获取当前的代谢扣费倍率。"""
        now = time.time()
        if now - self._last_update > self._update_interval:
            self._cached_multiplier = self._calculate_multiplier()
            self._last_update = now
        return self._cached_multiplier

    def _calculate_multiplier(self) -> float:
        """
        计算逻辑：
        Multiplier = 1.0 (基础) + Load_Impact + Scarcity_Impact
        """
        multiplier = 1.0
        
        # 1. CPU 负载影响 (Load Factor)
        try:
            load1, _, _ = os.getloadavg()
            # 负载超过 2.0 开始加价，每增加 1.0 负载加价 20%
            if load1 > 2.0:
                load_impact = (load1 - 2.0) * 0.2
                multiplier += load_impact
        except (AttributeError, OSError):
            pass

        # 2. 深度影响 (由调用方传入 Depth，这里只做系统级全局基础调节)
        # TODO: 从 D-Execution 获取当前活跃任务数
        
        _log.debug("[Market] Current EU Multiplier calculated: %.2f (Load: %.2f)", multiplier, load1 if 'load1' in locals() else 0)
        return round(multiplier, 2)

# 全局单例
analyzer = MarketAnalyzer()
