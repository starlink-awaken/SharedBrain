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
import json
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
async def test_ipc_gateway_full_communication():
    """验证 AsyncIPCGateway 的完整通信链路（注册处理器、客户端连接、消息交换）。"""
    from nucleus.Z_Microkernel.infrastructure.ipc.gateway import AsyncIPCGateway
    import socket
    
    socket_path = "/tmp/bos_full_test.sock"
    gateway = AsyncIPCGateway(socket_path=socket_path)
    
    # 注册自定义处理器
    async def mock_handler(params):
        return {"echo": params.get("text")}
    
    gateway.register_handler("echo", mock_handler)
    await gateway.start()
    
    # 模拟客户端 (Worker) 连接
    reader, writer = await asyncio.open_unix_connection(socket_path)
    
    # 发送消息
    request = {
        "jsonrpc": "2.0",
        "method": "echo",
        "params": {"text": "hello_ipc"},
        "id": 1
    }
    writer.write(json.dumps(request).encode())
    await writer.drain()
    
    # 读取响应
    data = await reader.read(4096)
    response = json.loads(data.decode())
    
    assert response["result"]["echo"] == "hello_ipc"
    assert response["id"] == 1
    
    # 测试未定义的处理器
    request_unknown = {"jsonrpc": "2.0", "method": "unknown", "id": 2}
    writer.write(json.dumps(request_unknown).encode())
    await writer.drain()
    data = await reader.read(4096)
    response_error = json.loads(data.decode())
    assert "error" in response_error
    assert response_error["error"]["code"] == -32601
    
    writer.close()
    await writer.wait_closed()
    await gateway.stop()

@pytest.mark.asyncio
async def test_worker_pool_cleanup():
    """验证进程池的清理功能。"""
    from nucleus.Z_Microkernel.infrastructure.ipc.process_pool import WorkerProcessPool
    pool = WorkerProcessPool()
    await pool.spawn_worker("cleanup_test")
    assert pool.is_worker_alive("cleanup_test") is True
    
    await pool.cleanup()
    assert pool.is_worker_alive("cleanup_test") is False
