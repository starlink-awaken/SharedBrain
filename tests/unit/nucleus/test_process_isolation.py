"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: Unit tests for multi-process isolation and supervisor resilience.
---
"""
import pytest
import os
import signal
import time
import asyncio
from unittest.mock import MagicMock

# 预期实现的类路径
# from nucleus.Z_Microkernel.infrastructure.ipc.process_pool import WorkerProcessPool
# from nucleus.Z_Microkernel.infrastructure.ipc.supervisor import ProcessSupervisor

@pytest.mark.asyncio
async def test_worker_process_crash_resilience():
    """验证 Worker 进程崩溃不影响系统稳定性。"""
    from nucleus.Z_Microkernel.infrastructure.ipc.process_pool import WorkerProcessPool, ProcessSupervisor
    
    pool = WorkerProcessPool()
    supervisor = ProcessSupervisor(pool)
    await supervisor.start()
    
    worker_id = await pool.spawn_worker("test_agent")
    
    # 获取 PID 并强行 kill
    pid = pool.get_worker_pid(worker_id)
    os.kill(pid, signal.SIGKILL)
    
    # 等待 Supervisor 处理
    await asyncio.sleep(1.0)
    
    # 验证系统状态
    assert pool.is_worker_alive(worker_id) is False
    assert pool.get_system_status() == "HEALTHY"
    
    await supervisor.stop()
    await pool.cleanup()

@pytest.mark.asyncio
async def test_ipc_gateway_connectivity():
    """验证 AsyncIPCGateway 的基本连接性。"""
    from nucleus.Z_Microkernel.infrastructure.ipc.gateway import AsyncIPCGateway
        
    gateway = AsyncIPCGateway(socket_path="/tmp/bos_test.sock")
    await gateway.start()
    
    # 尝试发送消息
    res = await gateway.call("ping")
    assert res == "pong"
    
    await gateway.stop()
