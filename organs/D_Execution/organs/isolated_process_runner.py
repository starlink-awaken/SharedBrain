"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'IsolatedProcessRunner: True hardware-level isolation for Sub-Agent execution.'
---
"""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from typing import Any

_log = logging.getLogger(__name__)

def _worker_wrapper(func: Callable, *args: object, **kwargs: Any) -> Any:
    """内部工作进程包装器，支持异步函数（在子进程中同步运行）。"""
    if asyncio.iscoroutinefunction(func):
        return asyncio.run(func(*args, **kwargs))
    return func(*args, **kwargs)

class IsolatedProcessRunner:
    """
    [TRK-034] 隔离进程运行器 (IsolatedProcessRunner)
    利用 multiprocessing 实现 Sub-Agent 的硬件级隔离。
    """

    def __init__(self, max_workers: int = 4) -> None:
        self._executor = ProcessPoolExecutor(max_workers=max_workers)

    async def run_isolated(self, func: Callable, *args: object, **kwargs: Any) -> Any:
        """
        在独立的 OS 进程中运行函数。
        """
        loop = asyncio.get_running_loop()
        _log.info("🛡️ [Execution] Dispatching task to isolated process...")

        try:
            # 使用 run_in_executor 将同步的 ProcessPoolExecutor 桥接到 asyncio
            result = await loop.run_in_executor(
                self._executor,
                _worker_wrapper,
                func,
                *args,
                **kwargs
            )
            return result
        except Exception as e:
            _log.error("❌ [Execution] Isolated task execution failed: %s", e)
            raise

    def shutdown(self):
        """关闭进程池。"""
        self._executor.shutdown(wait=True)
