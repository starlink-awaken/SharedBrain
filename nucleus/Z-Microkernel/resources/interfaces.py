from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Interfaces ≡ Module
# 内涵 ≝ {Interfaces}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Interfaces)}
# 功能 ⊢ {Init_Interfaces, Execute_Interfaces, Validate_Interfaces}
# =============================================================================

"""
Resource Controller Interfaces for B-OS Distributed Core.

Provides abstract interfaces for resource isolation and management,
enabling control over CPU, memory, and other system resources.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
---
"""


import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass

_log = logging.getLogger(__name__)


@dataclass
class ResourceLimits:
    """Resource limits for a process or group.

    Attributes:
        cpu_percent: Maximum CPU usage as percentage (0-100)
        memory_bytes: Maximum memory in bytes
        max_processes: Maximum number of processes
        io_read_bytes_per_sec: Maximum read I/O (0 = unlimited)
        io_write_bytes_per_sec: Maximum write I/O (0 = unlimited)
    """

    cpu_percent: float | None = None
    memory_bytes: int | None = None
    max_processes: int | None = None
    io_read_bytes_per_sec: int | None = None
    io_write_bytes_per_sec: int | None = None

    def __post_init__(self):
        """Validate resource limits."""
        if self.cpu_percent is not None and not (0 <= self.cpu_percent <= 100):
            raise ValueError("cpu_percent must be between 0 and 100")
        if self.memory_bytes is not None and self.memory_bytes < 0:
            raise ValueError("memory_bytes must be non-negative")
        if self.max_processes is not None and self.max_processes < 0:
            raise ValueError("max_processes must be non-negative")


@dataclass
class ResourceUsage:
    """Current resource usage statistics.

    Attributes:
        cpu_percent: Current CPU usage percentage
        memory_bytes: Current memory usage in bytes
        memory_percent: Memory usage as percentage of limit
        process_count: Number of active processes
        io_read_bytes: Bytes read since last check
        io_write_bytes: Bytes written since last check
    """

    cpu_percent: float
    memory_bytes: int
    memory_percent: float
    process_count: int
    io_read_bytes: int
    io_write_bytes: int


class IResourceController(ABC):
    """Base interface for resource controllers.

    Provides methods to enforce resource limits on processes or groups.
    Implementations may use cgroups (Linux), resource forks (macOS), or
    other platform-specific mechanisms.

    Example:
        controller = CgroupResourceController()
        controller.apply_limits(1234, ResourceLimits(cpu_percent=50))
        usage = controller.get_usage(1234)
    """

    @abstractmethod
    def apply_limits(self, pid: int, limits: ResourceLimits) -> bool:
        """Apply resource limits to a process.

        Args:
            pid: Process ID to apply limits to
            limits: Resource limits to apply

        Returns:
            True if limits were applied successfully
        """
        pass

    @abstractmethod
    def get_usage(self, pid: int) -> ResourceUsage | None:
        """Get current resource usage for a process.

        Args:
            pid: Process ID to query

        Returns:
            Current usage statistics, or None if process not found
        """
        pass

    @abstractmethod
    def remove_limits(self, pid: int) -> bool:
        """Remove resource limits from a process.

        Args:
            pid: Process ID to remove limits from

        Returns:
            True if limits were removed successfully
        """
        pass

    @abstractmethod
    def is_available(self) -> bool:
        """Check if resource control is available on this platform.

        Returns:
            True if resource control features are available
        """
        pass

    @abstractmethod
    def get_platform(self) -> str:
        """Get the platform name for this controller.

        Returns:
            Platform name (e.g., "cgroup.v1", "cgroup.v2", "darwin", "none")
        """
        pass
