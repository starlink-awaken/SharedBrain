from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Resource Quota Policy ≡ Module
# 内涵 ≝ {Resource, Quota, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ResourceQuotaPolicy)}
# 功能 ⊢ {Resource_Quota, Quota_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Memory / CPU / disk quota enforcement with real OS calls.
import os
import resource
import shutil
import threading

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict


class ResourceQuotaPolicy:
    """Enforce resource consumption quotas.

    Parameters
    ----------
    memory_limit_mb : float
        Max resident-set-size in MiB (0 = unlimited).
    disk_min_free_mb : float
        Minimum free disk space in MiB before denying writes.
    max_open_files : int
        Max open file descriptors (0 = use OS default).
    """

    def __init__(
        self,
        memory_limit_mb: float = 1024.0,
        disk_min_free_mb: float = 512.0,
        max_open_files: int = 0,
    ) -> None:
        self._memory_limit_mb = memory_limit_mb
        self._disk_min_free_mb = disk_min_free_mb
        self._max_open_files = max_open_files
        self._lock = threading.Lock()

    def _get_rss_mb(self) -> float:
        """Current process RSS in MiB."""
        usage = resource.getrusage(resource.RUSAGE_SELF)
        # ru_maxrss is in KiB on Linux, bytes on macOS
        if hasattr(os, "uname") and os.uname().sysname == "Darwin":
            return usage.ru_maxrss / (1024 * 1024)
        return usage.ru_maxrss / 1024

    def _get_disk_free_mb(self, path: str = "/") -> float:
        """Free disk space in MiB for the filesystem containing *path*."""
        st = shutil.disk_usage(path)
        return st.free / (1024 * 1024)

    def _get_open_files(self) -> int:
        """Current soft limit for open file descriptors."""
        soft, _hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        return soft

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate resource quotas.

        context keys:
            check : str — one of "memory", "disk", "files", "all" (default "all")
            disk_path : str — filesystem path to check disk usage (default "/")
        """
        check: str = context.get("check", "all")
        disk_path: str = context.get("disk_path", "/")
        violations: list[str] = []
        meta: dict = {}

        with self._lock:
            if check in ("memory", "all") and self._memory_limit_mb > 0:
                rss = self._get_rss_mb()
                meta["rss_mb"] = round(rss, 2)
                if rss > self._memory_limit_mb:
                    violations.append(
                        f"RSS {rss:.1f} MiB exceeds limit {self._memory_limit_mb:.0f} MiB"
                    )

            if check in ("disk", "all"):
                free = self._get_disk_free_mb(disk_path)
                meta["disk_free_mb"] = round(free, 2)
                if free < self._disk_min_free_mb:
                    violations.append(
                        f"Disk free {free:.1f} MiB below minimum {self._disk_min_free_mb:.0f} MiB"
                    )

            if check in ("files", "all") and self._max_open_files > 0:
                soft_limit = self._get_open_files()
                meta["open_files_limit"] = soft_limit
                if soft_limit < self._max_open_files:
                    violations.append(
                        f"Open file limit {soft_limit} below required {self._max_open_files}"
                    )

        if violations:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="ResourceQuotaPolicy",
                reason="; ".join(violations),
                metadata=meta,
            )
        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="ResourceQuotaPolicy",
            reason="Resource quotas within limits",
            metadata=meta,
        )
