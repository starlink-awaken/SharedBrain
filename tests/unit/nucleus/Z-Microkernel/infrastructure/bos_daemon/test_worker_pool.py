import pytest
import time
import multiprocessing
import os
import signal
from nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm import WorkerProcessPool

def dummy_worker_fn(worker_id, persona, caps):
    # 模拟一个持续运行的 Worker 进程
    try:
        while True:
            time.sleep(0.1)
    except KeyboardInterrupt:
        pass

def test_worker_pool_initialization():
    pool = WorkerProcessPool(size=2)
    assert pool.size == 2
    assert len(pool.processes) == 0

def test_worker_pool_start_and_stop():
    pool = WorkerProcessPool(size=2)
    # 模拟启动
    pool.start(target=dummy_worker_fn, args=("test_worker", "Tester", ["test.cap"]))
    
    assert len(pool.processes) == 2
    for p in pool.processes.values():
        assert p.is_alive()
    
    pool.stop()
    time.sleep(0.2) # 等待进程退出
    for p in pool.processes.values():
        assert not p.is_alive()
