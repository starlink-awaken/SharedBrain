"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for main.py'
Tags:
- auto-metadata
---
"""

import asyncio
import os
import sys

import psutil
from fastapi import FastAPI
from pydantic import BaseModel

# Ensure BOS_ROOT is in path
if "BOS_ROOT" not in os.environ:
    os.environ["BOS_ROOT"] = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
sys.path.insert(0, os.environ["BOS_ROOT"])

from nucleus.Z_Microkernel.engine.distributed_discovery import Discovery
from nucleus.Z_Microkernel.engine.session_manager import SessionManager

from nucleus.Z_Microkernel.organs.uri_router import Router

app = FastAPI(title="SharedBrain B-OS Daemon")
session_manager = SessionManager()


class RpcRequest(BaseModel):
    uri: str
    params: dict = {}


@app.post("/bos/rpc")
async def rpc_endpoint(req: RpcRequest):
    """
    接收并处理来自其他节点或本地 CLI 的 bos:// 调用
    """
    print(f"📥 [Daemon] Received RPC: {req.uri}")
    try:
        result = await Router.call(req.uri, req.params)
        return result
    except Exception as e:
        return {"status": "error", "message": str(e)}


class SessionCreateRequest(BaseModel):
    soul_data: dict


@app.post("/bos/session/create")
async def create_session(req: SessionCreateRequest):
    """
    创建一个新的 Agent 会话（灵魂注入）
    """
    print(
        f"🎭 [Daemon] Creating session for role: {req.soul_data.get('identity', {}).get('role_id')}"
    )
    try:
        session_id = session_manager.create_session(req.soul_data)
        return {"status": "success", "session_id": session_id}
    except Exception as e:
        return {"status": "error", "message": str(e)}


@app.get("/bos/session/{session_id}")
async def get_session(session_id: str):
    """
    获取指定会话的信息
    """
    role = session_manager.get_current_role(session_id)
    if role:
        return {"status": "success", "soul": role.soul.__dict__}
    return {"status": "error", "message": "Session not found"}


async def heartbeat_loop():
    """定期向本地 Discovery DB 注册（广播）本节点的状态与能力"""
    while True:
        try:
            # 简单计算负载分 (CPU + 内存 / 2)
            cpu = psutil.cpu_percent()
            mem = psutil.virtual_memory().percent
            load = (cpu + mem) / 200.0  # 0.0 ~ 1.0

            # 本节点能力标签
            caps = {"arch": "mac", "llm_capable": True}

            # 注册本地可提供的服务
            # 真实环境中应该根据已注册的路由来动态广播
            # 这里简化为广播特定的测试服务
            Discovery.register("bos://test/remote", "http://localhost:8000", caps, load)

            # 真实环境还应支持向局域网内其他节点发送心跳，目前由于是原型，
            # 其他节点可能挂载同一个网络磁盘 (SQLite) 或者通过另一个 Gateway 接收。
        except Exception as e:
            print(f"⚠️ [Daemon Heartbeat] {e}")
        await asyncio.sleep(15)


@app.on_event("startup")
async def startup_event():
    asyncio.create_task(heartbeat_loop())
    print("🚀 [Daemon] B-OS Heartbeat activated.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
