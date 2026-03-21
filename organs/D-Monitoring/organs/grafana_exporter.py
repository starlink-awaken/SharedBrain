"""
---
domain: D-Monitoring
layer: organ
status: active
Version: 1.0.0
Summary: "Prometheus Metrics Exporter for Grafana Dashboards."
---
"""
from __future__ import annotations

import logging
import threading
import time
from typing import Any

from prometheus_client import start_http_server, Gauge, Counter, Histogram

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

class GrafanaExporter(BaseMembrane):
    """
    [RFC-034] 暴露 Prometheus 兼容的指标用于大屏监控。
    """
    
    _instance = None
    
    def __init__(self, port: int = 9090):
        super().__init__(metadata_path="organs/D-Monitoring/organs/grafana_exporter.py")
        self.port = port
        self._running = False
        self._thread = None
        
        # 1. 经济脉搏 (Economic Pulse)
        self.metric_eu_reserve = Gauge('bos_eu_reserve_total', 'Total EU reserved in AMM pool')
        self.metric_token_reserve = Gauge('bos_token_reserve_total', 'Total Tokens reserved in AMM pool')
        self.metric_swap_count = Counter('bos_amm_swaps_total', 'Total number of swaps executed')
        
        # 2. 执行矩阵 (Execution Matrix)
        self.metric_tasks_pending = Gauge('bos_tasks_pending', 'Number of pending tasks')
        self.metric_tasks_running = Gauge('bos_tasks_running', 'Number of running tasks')
        self.metric_tasks_completed = Counter('bos_tasks_completed_total', 'Total completed tasks')
        
        # 3. 突触活跃度 (Synapse Activity)
        self.metric_synapse_hits = Counter('bos_synapse_cache_hits_total', 'Association engine cache hits')
        self.metric_synapse_misses = Counter('bos_synapse_cache_misses_total', 'Association engine cache misses')
        self.metric_rerank_duration = Histogram('bos_rerank_duration_seconds', 'Time spent on semantic reranking')

    @classmethod
    def get_instance(cls, port: int = 9090) -> GrafanaExporter:
        if cls._instance is None:
            cls._instance = cls(port)
        return cls._instance

    def start(self):
        """启动独立的 Prometheus HTTP Server。"""
        if self._running:
            return
            
        try:
            start_http_server(self.port)
            self._running = True
            
            # 启动一个后台线程定期轮询状态并更新 Gauges
            self._thread = threading.Thread(target=self._poll_metrics, daemon=True)
            self._thread.start()
            
            _log.info(f"📊 [GrafanaExporter] Prometheus metrics server started on port {self.port}")
        except Exception as e:
            _log.error(f"❌ [GrafanaExporter] Failed to start metrics server: {e}")

    def _poll_metrics(self):
        """轮询底层的存储和引擎，同步到 Prometheus。"""
        while self._running:
            try:
                # 同步执行域指标
                try:
                    from organs.D_Execution.organs.engine.task_store import TaskStore, TaskState
                    store = TaskStore()
                    self.metric_tasks_pending.set(store.count_by_state(TaskState.pending))
                    self.metric_tasks_running.set(store.count_by_state(TaskState.running))
                except Exception:
                    pass

                # 同步经济域指标
                try:
                    from organs.D_Economy.organs.amm_controller import AMMController
                    amm = AMMController()
                    self.metric_eu_reserve.set(amm.rep_pool.reserve_eu)
                    self.metric_token_reserve.set(amm.rep_pool.reserve_token)
                except Exception:
                    pass
                    
                # 同步突触指标 (通过查询 LRU)
                try:
                    from organs.D_Execution.organs.engine.association_engine import AssociationEngine
                    engine = AssociationEngine.get_instance()
                    stats = engine._pattern_cache.stats()
                    # Prometheus Counter 不能直接 set 减小的值，我们在触发处 inc，这里只读日志。
                    # 为了纯监控，我们这里仅作为挂载点。真实的 inc 动作会在 AssociationEngine 内部调用。
                except Exception:
                    pass

            except Exception as e:
                _log.debug(f"[GrafanaExporter] Poll error: {e}")
                
            time.sleep(5.0)  # 5 秒采样一次，避免过度消耗 IO
