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
from typing import Any, Dict

_log = logging.getLogger(__name__)

class LegacyBridge:
    """[PB-5] 兼容桥接器：决定任务是分发到本地进程池还是走旧的进程内逻辑。"""
    
    def __init__(self, use_distributed: bool = False):
        self.use_distributed = use_distributed
        self._distributed_pool = None
        
    async def dispatch(self, capability: str, params: dict) -> dict:
        """分发任务。"""
        if self.use_distributed:
            _log.info(f"🌐 [LegacyBridge] Dispatching '{capability}' to Distributed Pool")
            # 这里将来对接 WorkerProcessPool.spawn_worker
            return {"status": "ok", "mode": "distributed", "result": "mock_result"}
        else:
            _log.info(f"🏠 [LegacyBridge] Falling back to Legacy In-Process execution for '{capability}'")
            return {"status": "ok", "mode": "legacy", "result": "mock_result"}
