from threading import Lock, Thread
from typing import Dict, List, Optional
import time
import logging

from worker_abstraction import WorkerAbstract, WorkerType, WorkerStatus

# Configure logging
logger = logging.getLogger(__name__)

class WorkerRegistry:
    """Worker 注册表"""
    
    def __init__(self, health_check_interval: int = 30):
        self._workers: Dict[str, WorkerAbstract] = {}
        self._lock = Lock()
        self._health_check_interval = health_check_interval
        self._stop_monitor = False
        self._monitor_thread = None
    
    def start_monitor(self):
        """Start the health check monitor thread"""
        if self._monitor_thread and self._monitor_thread.is_alive():
            return
        
        self._stop_monitor = False
        self._monitor_thread = Thread(target=self._monitor_loop, daemon=True)
        self._monitor_thread.start()
        logger.info("Worker health monitor started")
        
    def stop_monitor(self):
        """Stop the health check monitor thread"""
        self._stop_monitor = True
        if self._monitor_thread:
            self._monitor_thread.join(timeout=1.0)
            logger.info("Worker health monitor stopped")

    def _monitor_loop(self):
        """Background loop for health checks"""
        while not self._stop_monitor:
            try:
                self.health_check_all()
            except Exception as e:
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
            except Exception as e:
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
            except Exception as e:
                logger.error(f"Shutdown error for {worker_id}: {e}")
                
            del self._workers[worker_id]
            logger.info(f"Worker {worker_id} unregistered")
            return True
    
    def get_worker(self, worker_id: str) -> Optional[WorkerAbstract]:
        """获取 Worker"""
        with self._lock:
            return self._workers.get(worker_id)
    
    def list_workers(self, 
                     worker_type: Optional[WorkerType] = None,
                     status: Optional[WorkerStatus] = None) -> List[WorkerAbstract]:
        """列出 Workers"""
        with self._lock:
            workers = list(self._workers.values())
        
        if worker_type:
            workers = [w for w in workers if w.worker_type == worker_type]
        
        if status:
            workers = [w for w in workers if w.status == status]
        
        return workers
    
    def find_available_workers(self, role_profile) -> List[WorkerAbstract]:
        """查找可用的 Workers"""
        available = []
        
        with self._lock:
            candidates = list(self._workers.values())
            
        for worker in candidates:
            # 检查状态
            if worker.status not in [WorkerStatus.IDLE, WorkerStatus.BUSY]:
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
    
    def health_check_all(self) -> Dict[str, bool]:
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
                    
            except Exception as e:
                logger.error(f"Health check exception for {worker_id}: {e}")
                results[worker_id] = False
                worker.status = WorkerStatus.OFFLINE
        
        return results
