from __future__ import annotations

"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: HealthThresholdTrigger - Autonomous monitoring and self-healing trigger.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Trigger ≡ Module
# 内涵 ≝ {Health, Trigger}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HealthTrigger)}
# 功能 ⊢ {Health_Trigger, Init_Health, Validate_Trigger}
# =============================================================================



import asyncio
import inspect
import logging
from collections.abc import Callable
from typing import Any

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
        self.handlers: list[Callable[[float, dict[str, object]], Any]] = []
        self.running = False
        self._task: asyncio.Task[Any] | None = None

    def add_handler(self, handler: Callable[[float, dict[str, object]], Any]) -> None:
        """
        Register a new recovery handler.

        Args:
            handler: Callable taking (score, context).
        """
        self.handlers.append(handler)

    async def start(self) -> None:
        self.running = True
        self._task = asyncio.current_task()
        _log.info("🛡️ [HealthTrigger] Started monitoring (Threshold: %s)", self.threshold)
        try:
            while self.running:
                score = self.oracle.get_system_health_score()
                if score < self.threshold:
                    _log.warning("⚠️ [HealthTrigger] Health score breached: %.1f/100", score * 100)
                    report = self.oracle.get_slo_report()
                    context = {"slo_report": report}
                    for handler in self.handlers:
                        if inspect.iscoroutinefunction(handler):
                            await handler(score, context)
                        else:
                            handler(score, context)
                else:
                    _log.debug("[HealthTrigger] System healthy: %.1f/100", score * 100)

                await asyncio.sleep(self.check_interval)
        finally:
            self._task = None

    def stop(self) -> None:
        self.running = False
        current_task = asyncio.current_task()
        if self._task and self._task is not current_task:
            self._task.cancel()
