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
# Test Reputation Selection ≡ Test
# 内涵 ≝ {Test, Reputation, Selection}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestReputationSelection)}
# 功能 ⊢ {Test_Reputation, Reputation_Selection, Selection_Init}
# =============================================================================

import asyncio
import os
from contextlib import contextmanager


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


async def test_reputation_and_handover():
    with _prime_token("test-reputation-token"):
        from nucleus.Z_Microkernel.organs.uri_router import Router
        from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator

        print("🚀 Testing Reputation Ledger and Reputable Handover...")

        # 清理旧 DB
        db_path = "data/db/core/reputation.db"
        if os.path.exists(db_path): os.remove(db_path)

        # 1. 模拟上报执行结果
        print("  - Reporting outcomes for two nodes...")
        # 节点 A: 表现优秀 (100% 成功, 0.9 质量)
        await Router.call("bos://economy/reputation/report", {"node_id": "NODE-EXCELLENT", "success": True, "quality": 0.9})
        await Router.call("bos://economy/reputation/report", {"node_id": "NODE-EXCELLENT", "success": True, "quality": 0.9})

        # 节点 B: 表现平平 (50% 成功, 0.4 质量)
        await Router.call("bos://economy/reputation/report", {"node_id": "NODE-MEDIOCRE", "success": True, "quality": 0.4})
        await Router.call("bos://economy/reputation/report", {"node_id": "NODE-MEDIOCRE", "success": False, "quality": 0.1})

        # 2. 验证声誉排名
        print("  - Fetching top nodes...")
        top_nodes = await Router.call("bos://economy/reputation/top", {"limit": 5})
        for i, node in enumerate(top_nodes):
            print(f"    {i+1}. {node['node_id']}: Reputation={node['reputation']:.3f}")

        if top_nodes[0]['node_id'] == "NODE-EXCELLENT":
            print("✅ SUCCESS: NODE-EXCELLENT is ranked #1.")
        else:
            print("❌ FAILURE: Wrong ranking.")

        # 3. 验证 handover_baton 的自动选择逻辑
        print("\n  - Testing reputable handover selection...")
        # 准备一个本地愿景
        exec_db = "data/db/organs/execution/reputation_test.db"
        if os.path.exists(exec_db): os.remove(exec_db)

        orch = ArterialOrchestrator(db_path=exec_db)
        vision_id = orch.receive_vision("A test vision")
        orch.checkpoint_vision(vision_id, "IMPLEMENTATION", {"data": 123})

        # 模拟 FederationRouter.route_to_node 始终返回成功
        # 这样我们可以观察 handover_baton 选择的目标
        import unittest.mock as mock
        with mock.patch("organs.D_Gateway.organs.federation_router.FederationRouter.route_to_node",
                       new_callable=mock.AsyncMock) as mock_route:
            mock_route.return_value = {"status": "success"}

            # 触发交接，不指定目标
            await orch.handover_baton(vision_id)

            # 验证是否选择了声誉最高的节点
            if mock_route.called:
                target_node = mock_route.call_args[0][0]
                print(f"    Handover target selected: {target_node}")
                if target_node == "NODE-EXCELLENT":
                    print("✅ SUCCESS: Handover correctly selected the most reputable node!")
                else:
                    print(f"❌ FAILURE: Selected {target_node} instead of NODE-EXCELLENT.")

        if os.path.exists(exec_db): os.remove(exec_db)

if __name__ == "__main__":
    asyncio.run(test_reputation_and_handover())
