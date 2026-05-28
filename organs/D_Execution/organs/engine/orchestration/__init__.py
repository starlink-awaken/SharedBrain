from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md
Layer: L3
---
D_Execution 引擎编排模块 -- Vision执行器与Worker管理。

模块列表:
    vision_executor.py -- VisionExecutor
    worker_manager.py  -- WorkerManager

清理决策 (2026-05-28): 原为空 __init__.py。现导出编排层公共类。
"""

from .vision_executor import VisionExecutor
from .worker_manager import WorkerManager

__all__ = [
    "VisionExecutor",
    "WorkerManager",
]
