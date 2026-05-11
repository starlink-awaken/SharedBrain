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
# Test Federated Inference ≡ Test
# 内涵 ≝ {Test, Federated, Inference}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFederatedInference)}
# 功能 ⊢ {Test_Federated, Federated_Inference, Inference_Init}
# =============================================================================

import asyncio
import os
from contextlib import contextmanager
from unittest.mock import AsyncMock, patch


@contextmanager
def _prime_token(value: str):
    previous = os.environ.get("BOS_PRIME_TOKEN")
    os.environ["BOS_PRIME_TOKEN"] = value
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("BOS_PRIME_TOKEN", None)
        else:
            os.environ["BOS_PRIME_TOKEN"] = previous


async def test_federated_inference():
    with _prime_token("test-inference-token"):
        from organs.D_Memory.organs.fact_graph import FactGraph

        print("🚀 Testing Federated Inference (Knowledge Routing)...")

        # 1. 准备本地数据
        db_path = "data/db/organs/memory/test_inference.db"
        if os.path.exists(db_path): os.remove(db_path)

        graph = FactGraph(db_path=db_path)
        graph.add_fact("B-OS", "status", "BETA")
        print("  - Local fact added: (B-OS, status, BETA)")

        # 2. 模拟联邦环境
        # 我们 mock Discovery.lookup 使其返回一个“远程节点”
        # 我们 mock FederationRouter.route_to_node 使其返回远程事实
        with patch("nucleus.Z_Microkernel.mesh.discovery.distributed_discovery.DistributedDiscovery.lookup") as mock_lookup, \
             patch("organs.D_Gateway.organs.federation_router.FederationRouter.route_to_node", new_callable=AsyncMock) as mock_route:

            mock_lookup.return_value = [{"node_id": "REMOTE-NODE-X", "endpoint": "http://remote:7420"}]

            # 模拟远程节点返回的结果
            mock_route.return_value = [
                {"sub": "Alice", "pred": "knows", "obj": "B-OS", "timestamp": 123456789.0}
            ]

            print("  - Executing federated query for 'Alice'...")
            # 执行针对 Alice 的查询（本地肯定没有）
            results = await graph.federated_query({"sub": "Alice", "hop_count": 1})

            print(f"  - Query results found: {len(results)}")
            for r in results:
                print(f"    Fact: ({r['sub']}, {r['pred']}, {r['obj']})")

            # 3. 验证
            if any(r['sub'] == "Alice" and r['pred'] == "knows" for r in results):
                print("✅ SUCCESS: Federated inference retrieved remote knowledge from Alice!")
            else:
                print("❌ FAILURE: Knowledge routing failed.")

        if os.path.exists(db_path): os.remove(db_path)

if __name__ == "__main__":
    asyncio.run(test_federated_inference())
