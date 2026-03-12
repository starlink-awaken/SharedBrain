"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] METABOLIC_RESOURCE_MONITORING_WITH_AUTO_SCALING"
Summary: 'MetabolicMonitor — The metabolic monitoring system of the microkernel'
Tags:
- metabolic
- monitoring
- resource
- scaling
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metabolic Monitor ≡ Monitor
# 内涵 ≝ {Metabolic, Monitor}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MetabolicMonitor)}
# 功能 ⊢ {Metabolic_Monitor, Init_Metabolic, Validate_Monitor}
# =============================================================================
# 📈 MetabolicMonitor - The metabolic monitoring system
# Purpose: Monitor resource consumption and metabolic rates in the microkernel
import logging
import os
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

import logging

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)



class ResourceType(Enum):
    """Types of resources that can be monitored"""

    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    NETWORK = "network"
    ENERGY_UNITS = "eu"


@dataclass
class ResourceUsage:
    """Current resource usage for a process/component"""

    resource_type: ResourceType
    current_usage: float  # Current usage percentage or absolute value
    peak_usage: float  # Peak usage recorded
    average_usage: float  # Average usage over time window
    timestamp: float  # Time of measurement
    unit: str  # Unit of measurement (%, MB, GB, etc.)
    threshold: float  # Warning threshold


@dataclass
class MetabolicRate:
    """Metabolic rate calculation for a process/component"""

    resource_type: ResourceType
    rate_per_second: float  # Rate of resource consumption per second
    window_start: float  # Start time of measurement window
    window_end: float  # End time of measurement window
    total_consumed: float  # Total consumed in this window


class MetabolicMonitor(IOrgan):
    """
    The metabolic monitoring system of the microkernel.

    Responsibilities:
    - Monitor resource consumption
    - Calculate metabolic rates
    - Track energy unit (EU) usage
    - Alert on resource thresholds
    - Support auto-scaling decisions
    """

    def __init__(self, config: dict[str, any] | None = None):
        """
        Initialize the MetabolicMonitor.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/metabolic_monitor.py"
        self.organ_name = "MetabolicMonitor"
        self.organ_id = f"MM-{id(self):x}"
        self.status = "INITIALIZING"

        # Configuration
        self.config = config or {}
        self.monitor_interval = self.config.get("monitor_interval", 5.0)  # seconds
        self.history_window = self.config.get("history_window", 300)  # seconds (5 minutes)
        self.cpu_threshold = self.config.get("cpu_threshold", 80.0)  # percent
        self.memory_threshold = self.config.get("memory_threshold", 85.0)  # percent
        self.eu_starvation_threshold = self.config.get(
            "eu_starvation_threshold", 0.10
        )  # 10% remaining

        # Resource usage tracking
        self.resource_usage: dict[str, ResourceUsage] = {}  # component_id -> usage
        self.metabolic_rates: dict[str, MetabolicRate] = {}  # component_id -> rate
        self.usage_history: dict[str, list] = {}  # component_id -> list of ResourceUsage
        self.eu_balances: dict[
            str, dict[str, float]
        ] = {}  # component_id -> {budget, consumed, remaining}

        # Callback for threshold alerts
        self.threshold_callback: Callable[[str, ResourceType, float], None] | None = None

        # Threading for background monitoring
        self.monitor_thread: threading.Thread | None = None
        self.monitor_stop_event = threading.Lock()
        self._stop_flag = False

        # Lock for thread safety
        self._lock = threading.RLock()

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the metabolic monitor."""
        self.status = "ACTIVE"
        _log.info("[MetabolicMonitor] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the metabolic monitor."""
        self._stop_flag = True
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join()
        self.status = "SHUTDOWN"
        _log.info("[MetabolicMonitor] {self.organ_id} shutdown")

    def start_monitoring(self) -> None:
        """Start background resource monitoring."""
        if self.monitor_thread and self.monitor_thread.is_alive():
            return

        self._stop_flag = False
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()

    def stop_monitoring(self) -> None:
        """Stop background resource monitoring."""
        self._stop_flag = True
        if self.monitor_thread and self.monitor_thread.is_alive():
            self.monitor_thread.join()

    def _monitor_loop(self) -> None:
        """Background monitoring loop."""
        while not self._stop_flag:
            try:
                self._collect_resource_usage()
                # Sleep for the monitoring interval or until stop event
                for _ in range(int(self.monitor_interval)):
                    if self._stop_flag:
                        break
                    time.sleep(1.0)
            except Exception:  # noqa: BLE001
                _log.info("[MetabolicMonitor] Error in monitoring loop: {e}")
                time.sleep(5)  # Wait a bit before trying again

    def _collect_resource_usage(self) -> None:
        """Collect current resource usage for registered components."""
        # In a real implementation, this would collect actual resource metrics
        # For now, we'll simulate resource usage for demonstration
        import psutil

        # Get system-level metrics
        with self._lock:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            self.update_resource_usage(
                "system_cpu", ResourceType.CPU, cpu_percent, "percent", self.cpu_threshold
            )

            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            self.update_resource_usage(
                "system_memory",
                ResourceType.MEMORY,
                memory_percent,
                "percent",
                self.memory_threshold,
            )

    def update_resource_usage(
        self,
        component_id: str,
        resource_type: ResourceType,
        current_usage: float,
        unit: str,
        threshold: float = 100.0,
    ) -> None:
        """Update resource usage for a component."""
        with self._lock:
            # Update current usage
            current_ts = time.time()
            new_usage = ResourceUsage(
                resource_type=resource_type,
                current_usage=current_usage,
                peak_usage=max(
                    current_usage,
                    self.resource_usage.get(
                        component_id, ResourceUsage(resource_type, 0, 0, 0, 0, "", 0)
                    ).peak_usage,
                ),
                average_usage=self._calculate_average(component_id, resource_type, current_usage),
                timestamp=current_ts,
                unit=unit,
                threshold=threshold,
            )
            self.resource_usage[component_id] = new_usage

            # Store in history
            if component_id not in self.usage_history:
                self.usage_history[component_id] = []
            self.usage_history[component_id].append(new_usage)

            # Trim history to window size
            cutoff_time = current_ts - self.history_window
            self.usage_history[component_id] = [
                usage for usage in self.usage_history[component_id] if usage.timestamp > cutoff_time
            ]

            # Calculate metabolic rate
            self._calculate_metabolic_rate(component_id, resource_type, current_usage, current_ts)

            # Check thresholds
            if current_usage > threshold:
                if self.threshold_callback:
                    self.threshold_callback(component_id, resource_type, current_usage)

    def _calculate_average(
        self, component_id: str, resource_type: ResourceType, current_value: float
    ) -> float:
        """Calculate average usage for a component over the history window."""
        if component_id not in self.usage_history:
            return current_value

        recent_usages = [
            usage.current_usage
            for usage in self.usage_history[component_id]
            if usage.resource_type == resource_type
        ][-10:]  # Use last 10 measurements for average

        if not recent_usages:
            return current_value

        return sum(recent_usages) / len(recent_usages)

    def _calculate_metabolic_rate(
        self, component_id: str, resource_type: ResourceType, current_usage: float, timestamp: float
    ) -> None:
        """Calculate the metabolic rate for a component."""
        # Get the previous measurement to calculate rate
        if component_id in self.usage_history and len(self.usage_history[component_id]) >= 2:
            history = [
                u for u in self.usage_history[component_id] if u.resource_type == resource_type
            ]
            if len(history) >= 2:
                prev_usage = history[-2]
                curr_usage = history[-1]

                time_diff = curr_usage.timestamp - prev_usage.timestamp
                if time_diff > 0:
                    rate = (curr_usage.current_usage - prev_usage.current_usage) / time_diff
                    metabolic_rate = MetabolicRate(
                        resource_type=resource_type,
                        rate_per_second=rate,
                        window_start=prev_usage.timestamp,
                        window_end=curr_usage.timestamp,
                        total_consumed=curr_usage.current_usage,
                    )
                    self.metabolic_rates[component_id] = metabolic_rate

    def register_component(self, component_id: str, initial_budget: float | None = None) -> None:
        """Register a component for metabolic monitoring."""
        with self._lock:
            # Initialize EU tracking if budget provided
            if initial_budget is not None:
                self.eu_balances[component_id] = {
                    "budget": initial_budget,
                    "consumed": 0.0,
                    "remaining": initial_budget,
                }

    def unregister_component(self, component_id: str) -> None:
        """Unregister a component from metabolic monitoring."""
        with self._lock:
            self.resource_usage.pop(component_id, None)
            self.metabolic_rates.pop(component_id, None)
            self.usage_history.pop(component_id, None)
            self.eu_balances.pop(component_id, None)

    def consume_eu(self, component_id: str, amount: float) -> bool:
        """Consume energy units for a component. Returns True if successful."""
        with self._lock:
            if component_id not in self.eu_balances:
                # Component not registered, treat as unlimited consumption
                return True

            balances = self.eu_balances[component_id]
            if balances["remaining"] >= amount:
                balances["consumed"] += amount
                balances["remaining"] -= amount
                return True
            else:
                # Not enough EU remaining
                return False

    def get_eu_balance(self, component_id: str) -> dict[str, float] | None:
        """Get EU balance for a component."""
        with self._lock:
            if component_id in self.eu_balances:
                balances = self.eu_balances[component_id].copy()
                # Calculate percentage remaining
                if balances["budget"] > 0:
                    balances["percent_remaining"] = (
                        balances["remaining"] / balances["budget"]
                    ) * 100
                    balances["percent_consumed"] = (balances["consumed"] / balances["budget"]) * 100
                else:
                    balances["percent_remaining"] = 100.0
                    balances["percent_consumed"] = 0.0
                return balances
            return None

    def is_starving(self, component_id: str) -> bool:
        """Check if a component is starving (low on EU)."""
        balance = self.get_eu_balance(component_id)
        if balance is None:
            return False

        return balance["percent_remaining"] < (self.eu_starvation_threshold * 100)

    def get_resource_usage(self, component_id: str) -> ResourceUsage | None:
        """Get current resource usage for a component."""
        with self._lock:
            return self.resource_usage.get(component_id)

    def get_metabolic_rate(self, component_id: str) -> MetabolicRate | None:
        """Get metabolic rate for a component."""
        with self._lock:
            return self.metabolic_rates.get(component_id)

    def get_usage_history(
        self, component_id: str, resource_type: ResourceType | None = None
    ) -> list:
        """Get usage history for a component."""
        with self._lock:
            if component_id not in self.usage_history:
                return []

            if resource_type is None:
                return self.usage_history[component_id]
            else:
                return [
                    usage
                    for usage in self.usage_history[component_id]
                    if usage.resource_type == resource_type
                ]

    def set_threshold_callback(self, callback: Callable[[str, ResourceType, float], None]) -> None:
        """Set callback for threshold alerts."""
        self.threshold_callback = callback

    def get_status(self) -> dict[str, Any]:
        """Get the status of the metabolic monitor."""
        with self._lock:
            return {
                "status": self.status,
                "monitored_components": len(self.resource_usage),
                "active_monitoring": self.monitor_thread is not None
                and self.monitor_thread.is_alive(),
                "cpu_threshold": self.cpu_threshold,
                "memory_threshold": self.memory_threshold,
                "eu_starvation_threshold": self.eu_starvation_threshold,
                "timestamp": time.time(),
            }


def get_metabolic_monitor(config: dict[str, any] | None = None) -> MetabolicMonitor:
    """Get a MetabolicMonitor instance."""
    return MetabolicMonitor(config)
