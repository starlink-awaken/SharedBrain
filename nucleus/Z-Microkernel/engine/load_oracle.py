"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Summary: System Load Oracle for AMM dynamic pricing.
---
"""

import logging

import psutil

_log = logging.getLogger(__name__)


class LoadOracle:
    """[PB-5] 实时感知物理机资源负载。"""

    @staticmethod
    def get_current_load() -> float:
        """获取综合负载指数 (0.0 - 1.0)。"""
        try:
            cpu = psutil.cpu_percent(interval=0.1) / 100.0
            mem = psutil.virtual_memory().percent / 100.0
            # 综合计算，CPU 权重 0.7，内存 0.3
            load = (cpu * 0.7) + (mem * 0.3)
            return round(load, 4)
        except OSError as e:
            _log.error(f"Failed to sense system load: {e}")
            return 0.5  # 默认中等负载

    @staticmethod
    def get_load_report() -> dict[str, float]:
        return {
            "cpu_percent": psutil.cpu_percent(),
            "memory_percent": psutil.virtual_memory().percent,
            "combined_index": LoadOracle.get_current_load(),
        }
