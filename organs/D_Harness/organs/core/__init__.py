from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
D_Harness 核心模块 -- 工具控制器、配置、日志与指标。

模块列表:
    harness_config.py     -- HarnessConfig
    harness_controller.py -- HarnessController, get_harness_controller
    harness_logger.py     -- HarnessLogger
    harness_metrics.py    -- HarnessMetrics

清理决策 (2026-05-28): 原为空 __init__.py。现导出各模块主要公共类。
harness_controller 传递依赖 D_Execution,可能因已知 bug
(cognitive_bus 动态导入缺失的 env_resolver 模块) 导致导入失败,
已用 try/except 保护。
"""

from .harness_config import HarnessConfig
from .harness_logger import HarnessLogger
from .harness_metrics import HarnessMetrics

# harness_controller 传递依赖 D_Execution,可能因 env_resolver 缺失而失败
try:
    from .harness_controller import HarnessController, get_harness_controller, reset_harness_controller
except (ImportError, SyntaxError, ModuleNotFoundError):  # pragma: no cover
    HarnessController = None
    get_harness_controller = None
    reset_harness_controller = None

__all__ = [
    "HarnessConfig",
    "HarnessController",
    "get_harness_controller",
    "reset_harness_controller",
    "HarnessLogger",
    "HarnessMetrics",
]
