"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import logging
import time
from threading import Lock, Thread

from .worker_abstraction import WorkerAbstract, WorkerStatus, WorkerType

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# 📝 Worker 注册表 (Worker Registry)
# 目的: 注册、管理和监控 Worker 的健康状况

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class WorkerRegistry(BaseMembrane):
    """Worker 注册表"""

    def __init__(self, health_check_interval: int = 30) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/worker_registry.py")
        self._workers: dict[str, WorkerAbstract] = {}
        self._lock = Lock()
        self._health_check_interval = health_check_interval
        self._stop_monitor = False
        self._monitor_thread = None

    def start_monitor(self) -> None:
        """Start the health check monitor thread"""
        if self._monitor_thread and self._monitor_thread.is_alive():
            return

        self._stop_monitor = False
        self._monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info("Worker health monitor started")

    def stop_monitor(self) -> None:
        """Stop the health check monitor thread"""
        self._stop_monitor = True
        if self._monitor_thread:
            self._monitor_thread.join(timeout=1.0)
            logger.info("Worker health monitor stopped")

    def _monitor_loop(self) -> None:
        """Background loop for health checks"""
        while not self._stop_monitor:
            try:
                self.health_check_all()
            except (asyncio.TimeoutError, asyncio.CancelledError) as e:
                logger.error(f"Error in health monitor: {e}")
            time.sleep(self._health_check_interval)

    def register(self, worker: WorkerAbstract) -> bool:
        """注册 Worker"""
        with self._lock:
            if worker.worker_id in self._workers:
                raise ValueError(f"Worker {worker.worker_id} already registered")

            # 初始化 Worker
            try:
                if not worker.initialize():
                    raise RuntimeError(f"Failed to initialize worker {worker.worker_id}")
            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"Initialization failed for {worker.worker_id}: {e}")
                return False

            self._workers[worker.worker_id] = worker
            logger.info(f"Worker {worker.worker_id} registered")
            return True

    def unregister(self, worker_id: str) -> bool:
        """注销 Worker"""
        with self._lock:
            if worker_id not in self._workers:
                return False

            worker = self._workers[worker_id]
            try:
                worker.shutdown()
            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"Shutdown error for {worker_id}: {e}")

            del self._workers[worker_id]
            logger.info(f"Worker {worker_id} unregistered")
            return True

    def get_worker(self, worker_id: str) -> WorkerAbstract | None:
        """获取 Worker"""
        with self._lock:
            return self._workers.get(worker_id)

    def update_worker_status(self, worker_id: str, status: WorkerStatus) -> bool:
        """更新 Worker 状态"""
        with self._lock:
            if worker_id not in self._workers:
                return False
            self._workers[worker_id].status = status
            logger.info(f"Worker {worker_id} status updated to {status}")
            return True

    def list_workers(
        self, worker_type: WorkerType | None = None, status: WorkerStatus | None = None
    ) -> list[WorkerAbstract]:
        """列出 Workers"""
        with self._lock:
            workers = list(self._workers.values())

        if worker_type:
            workers = [w for w in workers if w.worker_type == worker_type]

        if status:
            workers = [w for w in workers if w.status == status]

        return workers

    def find_available_workers(self, role_profile) -> list[WorkerAbstract]:
        """查找可用的 Workers"""
        available = []

        with self._lock:
            candidates = list(self._workers.values())

        for worker in candidates:
            # 检查状态 (compare by value for cross-module enum compatibility)
            if worker.status.value not in [WorkerStatus.IDLE.value, WorkerStatus.BUSY.value]:
                continue

            # 检查健康 (simple check based on last status, deep check is async)
            # if not worker.health_check():
            #    continue

            # 检查能力匹配
            if not worker.can_accept_role(role_profile):
                continue

            available.append(worker)

        # 按负载排序
        available.sort(key=lambda w: w.get_load_score())

        return available

    def health_check_all(self) -> dict[str, bool]:
        """检查所有 Worker 健康状态"""
        results = {}

        # Snapshot keys to avoid holding lock during checks
        with self._lock:
            worker_ids = list(self._workers.keys())

        for worker_id in worker_ids:
            worker = self.get_worker(worker_id)
            if not worker:
                continue

            try:
                is_healthy = worker.health_check()
                results[worker_id] = is_healthy

                # 更新状态
                if not is_healthy:
                    worker.status = WorkerStatus.OFFLINE
                    logger.warning(f"Worker {worker_id} health check failed")
                else:
                    # Refresh metrics if healthy
                    worker.get_metrics()
                    worker.last_heartbeat = time.time()

            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"Health check exception for {worker_id}: {e}")
                results[worker_id] = False
                worker.status = WorkerStatus.OFFLINE

        return results
