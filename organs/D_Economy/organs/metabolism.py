from __future__ import annotations

import logging
import threading
import time

_log = logging.getLogger(__name__)

import psutil

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "MetabolicMonitor requires BaseMembrane for metabolic enforcement; "
        "refusing to degrade silently to a plain object."
    ) from exc

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Economy/organs/metabolism.py'
Tags:
- auto-metadata
Authority: organs/D-Economy/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy_Organ ≡ Resource_Manager
# 内涵 ≝ {EU_Management, Nectar_Rewarding, Quota_Allocation}
# 外延 ≝ {e | e ∈ D-Economy ∧ manages(e, Resources)}
# 功能 ⊢ {ManageEU, TrackNectar, AllocateQuota}
# =============================================================================

"""
D-Economy: Metabolic Enforcement Engine
Implements OS-level physical kill switches based on Energy Units (EU).
"""
logger = logging.getLogger("bos.economy.metabolism")


class StarvationError(Exception):
    """Raised when a Worker runs out of its Energy Budget."""

    pass


class MetabolicMonitor(BaseMembrane):
    def __init__(
        self, pid: int, worker_id: str, budget_eu: float, check_interval: float = 1.0
    ) -> None:
        """
        Monitors an OS process. Kills it if EU budget is depleted.
        1 EU = 1 second of Wall-clock time (for simplicity in v1).
        In the future: EU = a * CPU_Time + b * IO_Ops + c * LLM_Tokens
        """
        super().__init__(metadata_path="D-Economy/organs/metabolism.py")
        self.pid = pid
        self.worker_id = worker_id
        self.budget_eu = budget_eu
        self.remaining_eu = budget_eu
        self.check_interval = check_interval
        self._running = False
        self._thread = None

        try:
            self.process = psutil.Process(self.pid)
        except psutil.NoSuchProcess:
            self.process = None

    def start(self) -> None:
        if not self.process:
            logger.warning(f"[{self.worker_id}] Process {self.pid} not found. Monitor not started.")
            return

        self._running = True
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()
        logger.info(
            f"[{self.worker_id}] Metabolic monitor attached to PID {self.pid}. Budget: {self.budget_eu} EU"
        )

    def stop(self) -> float:
        self._running = False
        if self._thread:
            self._thread.join(timeout=2)
        consumed = self.budget_eu - self.remaining_eu
        logger.info(f"[{self.worker_id}] Monitor detached. Consumed: {consumed:.2f} EU")
        return consumed

    def _monitor_loop(self) -> None:
        start_time = time.time()
        while self._running:
            if not self.process.is_running():
                self._running = False
                break

            # Current naive EU calculation: 1 sec = 1 EU
            # Can be upgraded to check self.process.cpu_times().user
            elapsed_time = time.time() - start_time
            self.remaining_eu = self.budget_eu - elapsed_time

            if self.remaining_eu <= 0:
                self._enforce_starvation()
                break

            time.sleep(self.check_interval)

    def _enforce_starvation(self) -> None:
        """Physical termination of the starved process."""
        logger.critical(
            f"💀 [STARVATION] Worker {self.worker_id} (PID {self.pid}) depleted budget! Initiating SIGKILL."
        )
        try:
            # Kill all children first (e.g. if the CLI spawned sub-shells)
            children = self.process.children(recursive=True)
            for child in children:
                child.kill()
            # Kill the main process
            self.process.kill()
            self._running = False
            raise StarvationError(f"Worker {self.worker_id} terminated due to EU exhaustion.")
        except psutil.NoSuchProcess:
            pass
        except (OSError, PermissionError) as e:
            logger.error("Failed to kill starved process %s: %s", self.pid, e, exc_info=True)
