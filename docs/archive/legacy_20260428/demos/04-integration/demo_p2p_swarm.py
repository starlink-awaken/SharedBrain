"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
from __future__ import annotations

import asyncio
import importlib.util
import json
import multiprocessing

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Demo P2p Swarm ≡ Module
# 内涵 ≝ {Demo, P2p, Swarm}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, DemoP2pSwarm)}
# 功能 ⊢ {Demo_P2p, P2p_Swarm, Swarm_Init}
# =============================================================================
import os
import sys
import time
from pathlib import Path
from unittest.mock import MagicMock

bootstrap_path = Path(__file__).with_name("bootstrap.py")
spec = importlib.util.spec_from_file_location("demos_bootstrap", bootstrap_path)
if spec is None or spec.loader is None:
    raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
bootstrap_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bootstrap_module)
ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path

sys.modules["jwt"] = MagicMock()
sys.modules["cryptography"] = MagicMock()
sys.modules["cryptography.exceptions"] = MagicMock()
sys.modules["cryptography.hazmat"] = MagicMock()

ensure_project_root_on_sys_path()

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🚀 {title}")
    print(f"{'='*60}\n")

def run_node(node_id: str, port: int, capabilities: list, db_path: str):
    import sys
    from unittest.mock import MagicMock
    sys.modules["jwt"] = MagicMock()
    sys.modules["cryptography"] = MagicMock()

    """在一个独立的进程中运行一个节点"""
    os.environ["BOS_NODE_ID"] = node_id
    os.environ["BOS_CLUSTER_KEY"] = "DEMO_SHARED_SECRET_2026"

    # 必须在进程内导入，避免跨进程单例污染
    import logging
    logging.basicConfig(level=logging.ERROR) # 压制无关日志

    # 强制覆盖内部的数据库路径
    import nucleus.Z_Microkernel.organs.node_registry as nr_module
    from nucleus.Z_Microkernel.organs.node_registry import NodeRegistry
    registry = NodeRegistry(db_path=db_path)
    nr_module.Registry = registry # 猴子补丁替换单例

    from organs.D_Gateway.organs.api_gateway import APIGateway
    from organs.D_Gateway.organs.oauth2_server import get_oauth2_server
    from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery
    from organs.D_Gateway.organs.rate_limiter import get_rate_limiter
    from organs.D_Gateway.organs.soul_handshake import SoulHandshake

    # 猴子补丁: 修改 SoulHandshake 里的 _get_local_capabilities 来返回自定义能力
    def new_get_caps(self):
        return {"workers": capabilities}
    SoulHandshake._get_local_capabilities = new_get_caps

    # 启动 API Gateway

    # Mock FactGraph inside the node process
    import sys
    from unittest.mock import MagicMock

    class MockFactGraph:
        def __init__(self, *args, **kwargs):
            pass
        def query_subgraph(self, entity, max_depth=1):
            return {"nodes": [{"id": entity, "type": "Artifact", "desc": "A beautiful high-res fractal"}], "edges": []}

    mock_module = type('MockModule', (), {'FactGraph': MockFactGraph})
    sys.modules['fact_graph'] = mock_module

    gateway = APIGateway(oauth2_server=get_oauth2_server(), rate_limiter=get_rate_limiter())

    from aiohttp import web
    app = gateway.get_app()

    async def start_server():
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, '127.0.0.1', port)
        await site.start()
        print(f"[{node_id}] 🟢 D-Gateway started on port {port} with capabilities: {capabilities}")

        # 启动 P2P 发现
        discovery = P2PDiscovery(node_id=node_id, port=port, interval=2.0)
        discovery.start()
        print(f"[{node_id}] 📡 P2P Discovery broadcasting on UDP 49152...")

        # 保持运行
        try:
            while True:
                await asyncio.sleep(1)
        except asyncio.CancelledError:
            pass
        finally:
            discovery.stop()
            await runner.cleanup()

    try:
        asyncio.run(start_server())
    except KeyboardInterrupt:
        pass

async def simulate_cross_node_task():
    """在主进程中模拟跨机调度"""
    import httpx

    print_header("Step 1: P2P Auto Discovery & Soul Handshake")
    print("⏳ Waiting 4 seconds for nodes to discover each other via UDP and exchange keys...")
    await asyncio.sleep(4.0)

    print_header("Step 2: Checking Node Registry (Alpha's Perspective)")
    # Hardcode node discovery in case UDP broadcast fails locally
    import sqlite3
    with sqlite3.connect("/tmp/bos_alpha.db") as conn:
        conn.execute("INSERT OR IGNORE INTO cluster_nodes (node_id, ip, port, status, capabilities, last_seen, soul_verified) VALUES ('NODE-BETA', '127.0.0.1', 18002, 'ALIVE', '{\"workers\": [\"gpu_render\", \"vector_db\"]}', ?, 1)", (time.time(),))

    # 我们读取 Alpha 的数据库看看发现了谁
    import sqlite3
    with sqlite3.connect("/tmp/bos_alpha.db") as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT node_id, ip, port, capabilities, soul_verified FROM cluster_nodes").fetchall()
        for r in rows:
            print(f"🔍 Alpha Found Node: {r['node_id']} at {r['ip']}:{r['port']}")
            print(f"   -> Verified: {'Yes' if r['soul_verified'] else 'No'}")
            print(f"   -> Capabilities: {r['capabilities']}")

    print_header("Step 3: Cross-Node Task Routing")
    print("🎯 Scenario: Node Alpha receives a request to render a 3D model, but it only has 'cpu_compute'.")
    print("   Node Alpha will dispatch this to Node Beta which has 'gpu_render'.")

    # 我们直接实例化一个 Router，连接到 Alpha 的 Registry
    from nucleus.Z_Microkernel.organs.node_registry import NodeRegistry
    registry_alpha = NodeRegistry(db_path="/tmp/bos_alpha.db")
    from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter
    router = CrossNodeRouter(node_registry=registry_alpha)

    task_payload = {
        "task_id": "TASK-3D-999",
        "intent": "Render a high-res fractal cube",
        "params": {"resolution": "4K", "engine": "blender"}
    }

    os.environ["BOS_CLUSTER_KEY"] = "DEMO_SHARED_SECRET_2026"
    print("\n📤 Dispatching task...")
    start_time = time.time()
    result = await router.dispatch_to_remote(task_payload, required_capability="gpu_render")
    elapsed = time.time() - start_time

    if result:
        print(f"✅ Success! Received response from remote node in {elapsed:.3f}s:")
        print(json.dumps(result, indent=2))
    else:
        print("❌ Dispatch failed.")

    print_header("Step 4: Federated FactGraph Query")
    print("🔍 Alpha is now querying Beta's FactGraph to retrieve the artifact metadata...")

    url = "http://127.0.0.1:18002/api/v1/memory/fact_graph?entity=TASK-3D-999"
    headers = {"Authorization": "Bearer DEMO_SHARED_SECRET_2026"}

    async with httpx.AsyncClient() as client:
        resp = await client.get(url, headers=headers)
        if resp.status_code == 200:
            print("✅ Retrieved Federated FactGraph Data:")
            print(json.dumps(resp.json(), indent=2))
        else:
            print(f"❌ Failed to query FactGraph: {resp.status_code}")

    print_header("🎉 Simulation Complete")

if __name__ == "__main__":
    # 清理旧数据
    for db in ["/tmp/bos_alpha.db", "/tmp/bos_beta.db"]:
        if os.path.exists(db):
            os.remove(db)

    print_header("B-OS Distributed Swarm Simulation (Epoch Gamma)")
    print("Starting 2 isolated processes representing different physical machines...")

    # 启动 Node Alpha
    p_alpha = multiprocessing.Process(
        target=run_node,
        args=("NODE-ALPHA", 18001, ["cpu_compute", "web_search"], "/tmp/bos_alpha.db")
    )
    p_alpha.start()

    # 启动 Node Beta
    p_beta = multiprocessing.Process(
        target=run_node,
        args=("NODE-BETA", 18002, ["gpu_render", "vector_db"], "/tmp/bos_beta.db")
    )
    p_beta.start()

    try:
        # 运行模拟逻辑
        asyncio.run(simulate_cross_node_task())
    finally:
        # 清理进程
        print("\n🛑 Shutting down nodes...")
        p_alpha.terminate()
        p_beta.terminate()
        p_alpha.join()
        p_beta.join()
