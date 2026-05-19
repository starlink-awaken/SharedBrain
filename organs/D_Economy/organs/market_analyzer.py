from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Market Analyzer ≡ Module
# 内涵 ≝ {Market, Analyzer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MarketAnalyzer)}
# 功能 ⊢ {Market_Analyzer, Init_Market, Validate_Analyzer}
# =============================================================================



import logging
import os
import time

_log = logging.getLogger(__name__)


class MarketAnalyzer:
    """
    [RFC-007] 代谢市场分析器。
    职责: 根据系统实时状态计算 EU 扣费倍率。
    """

    def __init__(self) -> None:
        self._last_update = 0.0
        self._cached_multiplier = 1.0
        self._update_interval = 10.0  # 10秒刷新一次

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

        # 2. 任务压力影响 (Execution Load Scarcity)
        try:
            from organs.D_Execution.organs.execution_coordinator import Coordinator

            active_tasks = (
                len(Coordinator.list_active_sessions())
                if hasattr(Coordinator, "list_active_sessions")
                else 0
            )
            # 每 5 个活跃任务增加 10% 溢价
            task_impact = (active_tasks // 5) * 0.1
            multiplier += task_impact
        except (ImportError, AttributeError):
            active_tasks = 0

        _log.debug(
            "[Market] Current EU Multiplier calculated: %.2f (Load: %.2f, ActiveTasks: %d)",
            multiplier,
            load1 if "load1" in locals() else 0,
            active_tasks,
        )
        return round(multiplier, 2)


# 全局单例
analyzer = MarketAnalyzer()
