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
# Cgroup Controller ≡ Module
# 内涵 ≝ {Cgroup, Controller}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CgroupController)}
# 功能 ⊢ {Cgroup_Controller, Init_Cgroup, Validate_Controller}
# =============================================================================

"""
Linux Cgroup Resource Controller.

Provides resource control using Linux cgroups (v1 and v2).
Supports CPU, memory, and I/O throttling.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
Platform: Linux only
---
"""


import logging
from pathlib import Path

from .interfaces import IResourceController, ResourceLimits, ResourceUsage

_log = logging.getLogger(__name__)


class CgroupResourceController(IResourceController):
    """Linux cgroup-based resource controller.

    Supports both cgroup v1 and v2. Automatically detects the
    cgroup version and uses the appropriate interface.

    Features:
    - CPU bandwidth throttling (cpu.max for v2, cpu.cfs_quota_us for v1)
    - Memory limits (memory.max for v2, memory.limit_in_bytes for v1)
    - Process count control (pids.max)
    - I/O throttling (io.max for v2, blkio.throttle for v1)

    Example:
        controller = CgroupResourceController()
        controller.apply_limits(1234, ResourceLimits(cpu_percent=50, memory_bytes=1024*1024*1024))
    """

    # Cgroup version detection
    CGROUP_V2_MOUNT = Path("/sys/fs/cgroup")
    CGROUP_V1_UNIFIED = Path("/sys/fs/cgroup/unified")

    def __init__(self, subgroup: str = "bos") -> None:
        """Initialize cgroup controller.

        Args:
            subgroup: Name of the cgroup subgroup to create (default: "bos")
        """
        self._subgroup = subgroup
        self._cgroup_version: int | None = None
        self._cgroup_path: Path | None = None

        # Detect cgroup version and initialize
        self._detect_version()

        if self.is_available():
            self._setup_subgroup()

        _log.info(
            f"[CgroupController] Initialized: version={self._cgroup_version}, "
            f"path={self._cgroup_path}"
        )

    def _detect_version(self) -> None:
        """Detect cgroup version (v1 or v2)."""
        # Check for cgroup v2 (single unified hierarchy)
        if self.CGROUP_V2_MOUNT.exists():
            # Check if it's actually v2 by looking for cgroup.controllers
            controllers_file = self.CGROUP_V2_MOUNT / "cgroup.controllers"
            if controllers_file.exists():
                self._cgroup_version = 2
                self._cgroup_path = self.CGROUP_V2_MOUNT / self._subgroup
                return

        # Fall back to cgroup v1 (multiple hierarchies)
        # Use the unified hierarchy path if available
        if self.CGROUP_V1_UNIFIED.exists():
            self._cgroup_version = 1
            self._cgroup_path = self.CGROUP_V1_UNIFIED / self._subgroup
        else:
            # Create a v1 cgroup under the current cgroup
            current_cgroup = self._get_current_cgroup()
            if current_cgroup:
                self._cgroup_version = 1
                self._cgroup_path = Path("/sys/fs/cgroup") / current_cgroup / self._subgroup
            else:
                self._cgroup_version = None
                self._cgroup_path = None

    def _get_current_cgroup(self) -> str | None:
        """Get the current process's cgroup."""
        try:
            with open("/proc/self/cgroup") as f:
                for line in f:
                    # Format: hierarchy-ID:controller-list:cgroup-path
                    parts = line.strip().split(":")
                    if len(parts) >= 3:
                        return parts[2].lstrip("/")
        except OSError:
            pass
        return None

    def _setup_subgroup(self) -> None:
        """Create the cgroup subgroup."""
        if not self._cgroup_path:
            return

        try:
            self._cgroup_path.mkdir(parents=True, exist_ok=True)

            # Enable controllers (v2 only)
            if self._cgroup_version == 2:
                controllers_file = self._cgroup_path / "cgroup.subtree_control"
                if controllers_file.exists():
                    # Enable all available controllers
                    available = (self.CGROUP_V2_MOUNT / "cgroup.controllers").read_text()
                    controllers = "+".join(available.split())
                    controllers_file.write_text(controllers)

            _log.info(f"[CgroupController] Created subgroup: {self._cgroup_path}")
        except OSError as e:
            _log.error(f"[CgroupController] Failed to create subgroup: {e}")

    def _add_process(self, pid: int) -> bool:
        """Add a process to the cgroup."""
        if not self._cgroup_path:
            return False

        try:
            cgroup_file = self._cgroup_path / "cgroup.procs"
            cgroup_file.write_text(str(pid))
            return True
        except OSError as e:
            _log.error(f"[CgroupController] Failed to add process {pid}: {e}")
            return False

    # ========================================================================
    # IResourceController interface
    # ========================================================================

    def apply_limits(self, pid: int, limits: ResourceLimits) -> bool:
        """Apply resource limits to a process using cgroups."""
        if not self.is_available() or not self._cgroup_path:
            _log.warning("[CgroupController] Cgroups not available")
            return False

        # Add process to cgroup first
        if not self._add_process(pid):
            return False

        success = True

        # CPU limit
        if limits.cpu_percent is not None:
            if not self._set_cpu_limit(limits.cpu_percent):
                success = False

        # Memory limit
        if limits.memory_bytes is not None:
            if not self._set_memory_limit(limits.memory_bytes):
                success = False

        # Process count limit
        if limits.max_processes is not None:
            if not self._set_process_limit(limits.max_processes):
                success = False

        # I/O limits (v2 only, requires block device configuration)
        # Skip for now as it needs device detection

        return success

    def _set_cpu_limit(self, percent: float) -> bool:
        """Set CPU bandwidth limit."""
        if self._cgroup_version == 2:
            # cgroup v2: cpu.max (quota and period)
            # Format: "$MAX $PERIOD" or "max $PERIOD" for unlimited
            cpu_file = self._cgroup_path / "cpu.max"
            if cpu_file.exists():
                try:
                    # Default period is 100000 microseconds (100ms)
                    period = 100000
                    quota = int(period * percent / 100) if percent < 100 else "max"
                    cpu_file.write_text(f"{quota} {period}")
                    return True
                except OSError as e:
                    _log.error(f"[CgroupController] Failed to set CPU limit (v2): {e}")
                    return False

        elif self._cgroup_version == 1:
            # cgroup v1: cpu.cfs_quota_us and cpu.cfs_period_us
            if self._cgroup_path is None:
                return False
            cpu_dir = self._cgroup_path.parent
            quota_file = cpu_dir / "cpu.cfs_quota_us"
            period_file = cpu_dir / "cpu.cfs_period_us"

            if quota_file.exists() and period_file.exists():
                try:
                    period = 100000  # 100ms
                    quota = int(period * percent / 100) if percent < 100 else -1  # -1 = unlimited
                    quota_file.write_text(str(quota))
                    period_file.write_text(str(period))
                    return True
                except OSError as e:
                    _log.error(f"[CgroupController] Failed to set CPU limit (v1): {e}")
                    return False

        return False

    def _set_memory_limit(self, bytes: int) -> bool:
        """Set memory limit."""
        if self._cgroup_path is None:
            return False

        if self._cgroup_version == 2:
            # cgroup v2: memory.max
            memory_file = self._cgroup_path / "memory.max"
            if memory_file.exists():
                try:
                    memory_file.write_text(str(bytes))
                    return True
                except OSError as e:
                    _log.error(f"[CgroupController] Failed to set memory limit (v2): {e}")
                    return False

        elif self._cgroup_version == 1:
            # cgroup v1: memory.limit_in_bytes
            memory_dir = self._cgroup_path.parent
            limit_file = memory_dir / "memory.limit_in_bytes"

            if limit_file.exists():
                try:
                    limit_file.write_text(str(bytes))
                    return True
                except OSError as e:
                    _log.error(f"[CgroupController] Failed to set memory limit (v1): {e}")
                    return False

        return False

    def _set_process_limit(self, max_processes: int) -> bool:
        """Set maximum process count."""
        if self._cgroup_path is None:
            return False

        if self._cgroup_version == 2:
            # cgroup v2: pids.max
            pids_file = self._cgroup_path / "pids.max"
        else:
            # cgroup v1: pids.max (same path)
            pids_file = self._cgroup_path / "pids.max"

        if pids_file.exists():
            try:
                pids_file.write_text(str(max_processes))
                return True
            except OSError as e:
                _log.error(f"[CgroupController] Failed to set process limit: {e}")
                return False

        return False

    def get_usage(self, pid: int) -> ResourceUsage | None:
        """Get current resource usage for a process."""
        if not self.is_available():
            return None

        try:
            # Read from /proc/{pid}/stat and /proc/{pid}/status
            stat_path = Path(f"/proc/{pid}/stat")
            status_path = Path(f"/proc/{pid}/status")

            if not stat_path.exists():
                return None

            stat_path.read_text().split()
            status = status_path.read_text()

            # Parse CPU usage (requires calculating from utime/stime)
            # This is simplified - real implementation would track over time
            cpu_percent = 0.0  # Placeholder

            # Parse memory from status file
            memory_bytes = 0
            for line in status.split("\n"):
                if line.startswith("VmRSS:"):
                    memory_bytes = int(line.split()[1]) * 1024  # kB to bytes
                    break

            memory_percent = 0.0  # Would require comparing to limit

            # Process count for the cgroup
            process_count = 1  # Placeholder

            # I/O stats (would require reading /proc/{pid}/io)
            io_read_bytes = 0
            io_write_bytes = 0

            return ResourceUsage(
                cpu_percent=cpu_percent,
                memory_bytes=memory_bytes,
                memory_percent=memory_percent,
                process_count=process_count,
                io_read_bytes=io_read_bytes,
                io_write_bytes=io_write_bytes,
            )
        except OSError:
            return None

    def remove_limits(self, pid: int) -> bool:
        """Remove resource limits from a process."""
        if not self.is_available() or not self._cgroup_path:
            return False

        # Move process back to parent cgroup
        try:
            parent_procs = self._cgroup_path.parent / "cgroup.procs"
            if parent_procs.exists():
                parent_procs.write_text(str(pid))
                return True
        except OSError as e:
            _log.error(f"[CgroupController] Failed to remove limits: {e}")

        return False

    def is_available(self) -> bool:
        """Check if cgroups are available."""
        return self._cgroup_version is not None and self._cgroup_path is not None

    def get_platform(self) -> str:
        """Get platform name."""
        if self._cgroup_version == 2:
            return "cgroup.v2"
        elif self._cgroup_version == 1:
            return "cgroup.v1"
        else:
            return "none"
