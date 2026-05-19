from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'IsolatedProcessRunner: True hardware-level isolation for Sub-Agent execution.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Isolated Process Runner ≡ Module
# 内涵 ≝ {Isolated, Process, Runner}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IsolatedProcessRunner)}
# 功能 ⊢ {Isolated_Process, Process_Runner, Runner_Init}
# =============================================================================



import asyncio
import logging
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor

_log = logging.getLogger(__name__)

def _worker_wrapper(func: Callable[..., object], *args: object, **kwargs: object) -> object:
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

    async def run_isolated(
        self, func: Callable[..., object], *args: object, **kwargs: object
    ) -> object:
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

    def shutdown(self) -> None:
        """关闭进程池。"""
        self._executor.shutdown(wait=True)
