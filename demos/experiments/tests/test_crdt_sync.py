"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Crdt Sync ≡ Test
# 内涵 ≝ {Test, Crdt, Sync}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCrdtSync)}
# 功能 ⊢ {Test_Crdt, Crdt_Sync, Sync_Init}
# =============================================================================

import asyncio
import os

from organs.D_Gateway.organs.api_handlers_mixin import _APIHandlersMixin
from organs.D_Gateway.organs.api_types import APIRequest


# Mock a dummy APIGateway to test the handler
class MockGateway(_APIHandlersMixin):
    pass

async def test_crdt_merge():
    print("🚀 Testing CRDT Memory Sync (LWW)...")

    # 模拟环境
    os.environ["BOS_NODE_ID"] = "NODE-LOCAL"
    os.environ["BOS_CLUSTER_KEY"] = "secret123"

    # 1. 向本地 D-Memory 写入一条初始数据
    from organs.D_Execution.organs.execution_coordinator import Coordinator
    await Coordinator.call("bos://memory/write", {
        "key": "crdt_test_key",
        "value": "V1_Local",
        "metadata": {"timestamp": 100.0} # 故意设为很旧的时间
    })

    # 2. 模拟收到远程 Push 请求
    # - "crdt_test_key": Remote time (200.0) > Local time (100.0) -> Should Merge
    # - "crdt_test_key_stale": Remote time (50.0) < Local time -> Local wins (simulated)
    # - "crdt_new_key": Not exists -> Should Merge
    remote_payload = {
        "entries": [
            {
                "key": "crdt_test_key",
                "value": "V2_Remote",
                "node_id": "NODE-REMOTE",
                "timestamp": 200.0
            },
            {
                "key": "crdt_new_key",
                "value": "V1_New_Remote",
                "node_id": "NODE-REMOTE",
                "timestamp": 200.0
            }
        ]
    }

    req = APIRequest(
        method="POST",
        path="/api/v1/sync/push",
        headers={"Authorization": "Bearer secret123"},
        query_params={},
        body=remote_payload,
        client_ip="1.1.1.1"
    )

    gateway = MockGateway()

    # 3. 执行合并
    print("  - Injecting remote payload...")
    res = await gateway.memory_sync_push_handler(req)

    print(f"  - Merge Result: {res.body}")

    if res.status_code == 200 and res.body.get("data", {}).get("merged") == 2:
        print("✅ SUCCESS: Successfully merged 2 remote CRDT entries into Local D-Memory!")

        # 验证底层存储
        final_read = await Coordinator.call("bos://memory/query", {"q": "crdt_test_key"})
        print(f"  - Post-merge local read: {final_read.get('items', [])[:1]}")
    else:
        print(f"❌ FAILURE: Expected 2 merges, got {res.body.get('data', {}).get('merged')}")

if __name__ == "__main__":
    asyncio.run(test_crdt_merge())
