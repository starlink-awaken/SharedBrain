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
# Darwin Fallback ≡ Module
# 内涵 ≝ {Darwin, Fallback}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DarwinFallback)}
# 功能 ⊢ {Darwin_Fallback, Init_Darwin, Validate_Fallback}
# =============================================================================

"""
Darwin/macOS Fallback Resource Controller.

Provides a no-op fallback for macOS systems where cgroups are not available.
Resource limits are tracked but not enforced.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
Platform: macOS/Darwin only
---
"""


import logging

from .interfaces import IResourceController, ResourceLimits, ResourceUsage

_log = logging.getLogger(__name__)


class DarwinResourceController(IResourceController):
    """Darwin/macOS fallback resource controller.

    On macOS, true resource control requires using private APIs or
    launching processes with `taskpolicy` and other tools. This
    implementation provides a compatible interface that tracks
    limits but does not enforce them.

    For production use on macOS, consider using:
    - `launchd` limits (SessionCreate)
    - `taskpolicy` for CPU scheduling
    - `ulimit` for resource limits

    Example:
        controller = DarwinResourceController()
        controller.apply_limits(1234, ResourceLimits(cpu_percent=50))
    """

    def __init__(self) -> None:
        """Initialize Darwin resource controller."""
        self._tracked_limits: dict[int, ResourceLimits] = {}
        _log.info("[DarwinController] Initialized (fallback mode - limits not enforced)")

    def apply_limits(self, pid: int, limits: ResourceLimits) -> bool:
        """Track resource limits (not enforced on Darwin)."""
        self._tracked_limits[pid] = limits
        _log.info(
            f"[DarwinController] Tracking limits for PID {pid}: "
            f"cpu={limits.cpu_percent}%, memory={limits.memory_bytes} bytes "
            "(not enforced on macOS)"
        )
        return True

    def get_usage(self, pid: int) -> ResourceUsage | None:
        """Get current resource usage for a process."""
        try:
            # Use ps to get process statistics
            import subprocess

            # Get CPU and memory usage
            result = subprocess.run(
                ["ps", "-p", str(pid), "-o", "pcpu,rss"],
                capture_output=True,
                text=True,
                timeout=1,
            )

            if result.returncode != 0:
                return None

            lines = result.stdout.strip().split("\n")
            if len(lines) < 2:
                return None

            # Parse output (skip header)
            parts = lines[1].strip().split()
            if len(parts) < 2:
                return None

            cpu_percent = float(parts[0])
            memory_bytes = int(parts[1]) * 1024  # ps reports in KB

            return ResourceUsage(
                cpu_percent=cpu_percent,
                memory_bytes=memory_bytes,
                memory_percent=0.0,
                process_count=1,
                io_read_bytes=0,
                io_write_bytes=0,
            )
        except (OSError, subprocess.TimeoutExpired, ValueError):
            return None

    def remove_limits(self, pid: int) -> bool:
        """Remove tracked resource limits."""
        if pid in self._tracked_limits:
            del self._tracked_limits[pid]
            _log.info(f"[DarwinController] Removed limits for PID {pid}")
            return True
        return False

    def is_available(self) -> bool:
        """Check if resource control is available (always true on Darwin)."""
        return True

    def get_platform(self) -> str:
        """Get platform name."""
        return "darwin"
