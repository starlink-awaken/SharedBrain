"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] SYSTEM_HEALTH_MONITORING_AND_ALERTING"
Summary: 'HealthMonitor — The health monitoring system of the microkernel'
Tags:
- health
- monitoring
- alerting
- status
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Health Monitor ≡ Monitor
# 内涵 ≝ {Health, Monitor}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HealthMonitor)}
# 功能 ⊢ {Health_Monitor, Init_Health, Validate_Monitor}
# =============================================================================
# 💚 HealthMonitor - The health monitoring system
# Purpose: Monitor system health and provide health checks
import logging
import os
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    import os
    import sys

    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    import os
    import sys

    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)



@dataclass
class HealthCheckResult:
    """Result of a health check"""

    component: str
    status: str  # 'healthy', 'degraded', 'unhealthy'
    details: dict[str, Any]
    timestamp: float
    duration_ms: float


class HealthMonitor(IOrgan):
    """
    The health monitoring system of the microkernel.

    Responsibilities:
    - Monitor component health
    - Perform periodic health checks
    - Aggregate health status
    - Trigger alerts for unhealthy components
    """

    def __init__(self, config: dict[str, any] | None = None):
        """
        Initialize the HealthMonitor.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/health_monitor.py"
        self.organ_name = "HealthMonitor"
        self.organ_id = f"HM-{id(self):x}"
        self.status = "INITIALIZING"

        # Health check configuration
        self.config = config or {}
        self.check_interval = self.config.get("check_interval", 30)  # seconds
        self.health_threshold = self.config.get("health_threshold", 0.7)  # 70% healthy

        # Registered health check functions
        self.health_checks: dict[str, Callable[[], dict[str, Any]]] = {}

        # Health history
        self.health_history: list[HealthCheckResult] = []

        # Threading for background monitoring
        self.monitor_thread: threading.Thread | None = None
        self.monitor_stop_event = threading.Event()

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the health monitor."""
        self.status = "ACTIVE"
        _log.info("[HealthMonitor] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the health monitor."""
        self.monitor_stop_event.set()
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join()
        self.status = "SHUTDOWN"
        _log.info("[HealthMonitor] {self.organ_id} shutdown")

    def register_health_check(
        self, component_name: str, check_func: Callable[[], dict[str, Any]]
    ) -> None:
        """Register a health check function for a component."""
        self.health_checks[component_name] = check_func

    def unregister_health_check(self, component_name: str) -> None:
        """Unregister a health check function."""
        if component_name in self.health_checks:
            del self.health_checks[component_name]

    def run_single_health_check(self, component_name: str) -> HealthCheckResult:
        """Run a single health check for a component."""
        start_time = time.time()

        if component_name not in self.health_checks:
            return HealthCheckResult(
                component=component_name,
                status="unknown",
                details={"error": f"No health check registered for {component_name}"},
                timestamp=time.time(),
                duration_ms=(time.time() - start_time) * 1000,
            )

        try:
            details = self.health_checks[component_name]()
            status = details.get("status", "healthy")

            # Validate status
            if status not in ["healthy", "degraded", "unhealthy"]:
                status = "degraded"
                details["warning"] = f"Invalid status value: {status}, defaulted to degraded"

        except Exception as e:  # noqa: BLE001
            status = "unhealthy"
            details = {"error": str(e), "traceback": __import__("traceback").format_exc()}

        duration_ms = (time.time() - start_time) * 1000

        result = HealthCheckResult(
            component=component_name,
            status=status,
            details=details,
            timestamp=time.time(),
            duration_ms=duration_ms,
        )

        # Store in history (keep last 100 checks)
        self.health_history.append(result)
        if len(self.health_history) > 100:
            self.health_history.pop(0)

        return result

    def run_all_health_checks(self) -> dict[str, HealthCheckResult]:
        """Run all registered health checks."""
        results = {}
        for component in self.health_checks:
            results[component] = self.run_single_health_check(component)
        return results

    def get_health_status(self) -> dict[str, Any]:
        """Get aggregated health status."""
        all_results = self.run_all_health_checks()

        healthy_count = sum(1 for result in all_results.values() if result.status == "healthy")
        total_count = len(all_results)

        overall_status = "healthy"
        if total_count > 0:
            healthy_ratio = healthy_count / total_count
            if healthy_ratio < self.health_threshold:
                overall_status = "unhealthy"
            elif healthy_ratio < 0.9:
                overall_status = "degraded"

        return {
            "overall_status": overall_status,
            "components_checked": total_count,
            "healthy_components": healthy_count,
            "unhealthy_components": total_count - healthy_count,
            "timestamp": time.time(),
            "results": {
                comp: {
                    "status": result.status,
                    "details": result.details,
                    "duration_ms": result.duration_ms,
                }
                for comp, result in all_results.items()
            },
        }

    def start_monitoring(self) -> None:
        """Start background health monitoring."""
        if self.monitor_thread and self.monitor_thread.is_alive():
            return

        self.monitor_stop_event.clear()
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self) -> None:
        """Stop background health monitoring."""
        self.monitor_stop_event.set()
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join()

    def _monitor_loop(self) -> None:
        """Background monitoring loop."""
        while not self.monitor_stop_event.is_set():
            try:
                self.run_all_health_checks()
                # Wait for the check interval or until stop event
                if self.monitor_stop_event.wait(timeout=self.check_interval):
                    break
            except Exception:  # noqa: BLE001
                _log.info("[HealthMonitor] Error in monitoring loop: {e}")
                # Wait a bit before trying again
                if self.monitor_stop_event.wait(timeout=5):
                    break

    def get_component_health(self, component_name: str) -> HealthCheckResult | None:
        """Get health result for a specific component."""
        # Find the most recent health check for this component
        for result in reversed(self.health_history):
            if result.component == component_name:
                return result
        return None

    def get_health_history(
        self, component_name: str | None = None, limit: int = 10
    ) -> list[HealthCheckResult]:
        """Get health check history."""
        if component_name:
            history = [r for r in self.health_history if r.component == component_name]
        else:
            history = self.health_history

        return history[-limit:]


def get_health_monitor(config: dict[str, any] | None = None) -> HealthMonitor:
    """Get a HealthMonitor instance."""
    return HealthMonitor(config)
