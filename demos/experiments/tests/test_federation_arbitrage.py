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
# Test Federation Arbitrage ≡ Test
# 内涵 ≝ {Test, Federation, Arbitrage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFederationArbitrage)}
# 功能 ⊢ {Test_Federation, Federation_Arbitrage, Arbitrage_Init}
# =============================================================================

import asyncio
from unittest.mock import AsyncMock, patch

from organs.D_Gateway.organs.federation_router import FederationRouter


async def test_arbitrage_protection():
    print("🚀 Testing Federated Arbitrage Protection (Tariff Deduction)...")

    # 初始化路由并注册模拟节点
    router = FederationRouter()
    router.register_node("REMOTE-NODE-001", "http://1.2.3.4:7420")

    # 模拟网络请求：
    # 1. 模拟 /market/status 返回一个极高的汇率 (5.0)
    # 2. 模拟 /synapse/accept 返回成功
    async def mock_post(url, payload):
        if "market/status" in url:
            return {"status": "success", "eu_multiplier": 5.0}
        return {"status": "accepted"}

    router._post = mock_post

    # 我们拦截 Coordinator.call 来观察扣费金额
    with patch("organs.D_Execution.organs.execution_coordinator.Coordinator.call", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"status": "success", "balance": 100.0}

        # 发起路由
        print("  - Routing task to REMOTE-NODE-001...")
        result = await router.route_to_node("REMOTE-NODE-001", {"intent": "Do work"})

        print(f"  - Dispatch result: {result}")

        # 验证 Coordinator.call 被触发，且参数中扣除的金额是 5.0 (base) * 5.0 (multiplier) = 25.0
        if mock_call.called:
            args, kwargs = mock_call.call_args
            uri = args[0]
            params = args[1]
            print(f"  - Sent to Ledger: URI={uri}, Amount={params.get('amount')}")

            if uri == "bos://economy/ledger/consume" and params.get("amount") == 25.0:
                print("✅ SUCCESS: Arbitrage Protection worked! Dynamic tariff of 25.0 EU applied based on remote load.")
            else:
                print("❌ FAILURE: Wrong EU amount deducted.")
        else:
            print("❌ FAILURE: Ledger was not called.")

if __name__ == "__main__":
    asyncio.run(test_arbitrage_protection())
