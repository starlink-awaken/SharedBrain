
"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: HealthThresholdTrigger - Autonomous monitoring and self-healing trigger.
---
"""

from __future__ import annotations

import logging
import asyncio
import time
import inspect
from typing import Any, Callable, List, Optional
from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle

_log = logging.getLogger(__name__)

class HealthThresholdTrigger:
    """
    [PB-5] 自动监控健康阈值并在劣化时触发自愈流程。
    """

    def __init__(self, threshold: float = 0.8, check_interval: float = 60.0):
        """
        Initialize the trigger.

        Args:
            threshold: Health score threshold (0.0 - 1.0).
            check_interval: Seconds between checks.
        """
        self.oracle = MetricsOracle()
        self.threshold = threshold
        self.check_interval = check_interval
        self.handlers: List[Callable[[float, dict], Any]] = []
        self.running = False
        self._task: Optional[asyncio.Task] = None

    def add_handler(self, handler: Callable[[float, dict], Any]):
        """
        Register a new recovery handler.

        Args:
            handler: Callable taking (score, context).
        """
        self.handlers.append(handler)

    async def start(self):
        self.running = True
        _log.info(f"🛡️ [HealthTrigger] Started monitoring (Threshold: {self.threshold})")
        while self.running:
            try:
                score = self.oracle.get_system_health_score()
                if score < self.threshold:
                    _log.warning(f"⚠️ [HealthTrigger] Health score breached: {score*100:.1f}/100")
                    report = self.oracle.get_slo_report()
                    # Trigger handlers
                    for handler in self.handlers:
                        if inspect.iscoroutinefunction(handler):
                            await handler(score, {"slo_report": report})
                        else:
                            handler(score, {"slo_report": report})
                else:
                    _log.debug(f"[HealthTrigger] System healthy: {score*100:.1f}/100")
            except Exception as e:
                _log.error(f"[HealthTrigger] Error during check: {e}")
            
            await asyncio.sleep(self.check_interval)

    def stop(self):
        self.running = False
        if self._task:
            self._task.cancel()
