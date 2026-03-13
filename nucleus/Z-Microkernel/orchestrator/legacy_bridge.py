"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L0
Summary: LegacyBridge — Ensures compatibility between new distributed core and legacy single-process workers.
---
"""
from __future__ import annotations

import logging

_log = logging.getLogger(__name__)

class LegacyBridge:
    """[PB-5] 兼容桥接器：决定任务是分发到本地进程池还是走旧的进程内逻辑。"""

    def __init__(self, use_distributed: bool = None):
        # 默认从环境变量读取，支持平滑切换
        import os
        self.use_distributed = use_distributed if use_distributed is not None else (
            os.environ.get("BOS_DISTRIBUTED_CORE", "false").lower() == "true"
        )
        self._pool = None

    def _get_pool(self):
        if self._pool is None:
            from nucleus.Z_Microkernel.infrastructure.ipc.process_pool import WorkerProcessPool
            self._pool = WorkerProcessPool()
        return self._pool

    async def dispatch(self, capability: str, params: dict) -> dict:
        """分发任务。"""
        if self.use_distributed:
            _log.info(f"🌐 [LegacyBridge] Dispatching '{capability}' to Distributed Pool")
            pool = self._get_pool()
            # 简化逻辑：每个任务启动一个临时 Worker 进程（后续可优化为复用）
            worker_id = await pool.spawn_worker(f"worker_{capability}_{params.get('task_id', 'cmd')}")
            # 注意: 真实的 IPC 交互将在 Phase 2 完善通信协议后闭环
            return {"status": "ok", "mode": "distributed", "worker_id": worker_id}
        else:
            _log.info(f"🏠 [LegacyBridge] Falling back to Legacy In-Process execution for '{capability}'")
            # 模拟旧版逻辑返回
            return {"status": "ok", "mode": "legacy"}

