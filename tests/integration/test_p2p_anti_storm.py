"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P2p Anti Storm ≡ Test
# 内涵 ≝ {Test, P2p, Anti, Storm}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP2pAntiStorm)}
# 功能 ⊢ {Test_P2p, P2p_Anti, Anti_Init}
# =============================================================================

import asyncio
from unittest.mock import AsyncMock

import pytest

from organs.D_Gateway.organs.federation_router import FederationRouter


@pytest.mark.asyncio
async def test_anti_storm_rate_limiting():
    """验证高频请求被令牌桶拦截。"""
    # 建立一个低容量的限流器进行测试 (Capacity=5, Fill=1)
    router = FederationRouter()
    router._limiter.capacity = 5
    router._limiter.tokens = 5
    router._limiter.fill_rate = 1

    router.register_node("node-1", "http://localhost:8080")

    # Mock HTTP 客户端始终成功
    mock_http = AsyncMock()
    mock_http.post.return_value = {"status": "success"}
    router._http = mock_http

    # 发起 10 次请求
    tasks = [router.route_to_node("node-1", {"msg": "test"}) for _ in range(10)]
    results = await asyncio.gather(*tasks)

    # 统计成功和被限流的数量
    success_count = len([r for r in results if r.get("status") == "success"])
    limited_count = len([r for r in results if "429" in str(r.get("error", ""))])

    assert success_count == 5
    assert limited_count == 5


@pytest.mark.asyncio
async def test_circuit_breaker_recovery_flow():
    """验证从熔断到恢复的完整集成流程。"""
    router = FederationRouter()
    router.register_node("node-fail", "http://localhost:9999")
    cb = router._breakers["node-fail"]
    cb.FAILURE_THRESHOLD = 3
    cb.OPEN_DURATION_S = 0.2

    # 1. 模拟 3 次失败触发熔断
    for _ in range(3):
        await router.route_to_node("node-fail", {"msg": "bad"})

    assert cb._state.value == "open"

    # 2. 熔断中，立即拒绝
    res = await router.route_to_node("node-fail", {"msg": "test"})
    assert "Circuit breaker OPEN" in res["error"]

    # 3. 等待冷却期
    await asyncio.sleep(0.3)

    # 4. 模拟探测成功（HALF-OPEN -> CLOSED）
    mock_http = AsyncMock()
    mock_http.post.return_value = {"status": "success"}
    router._http = mock_http

    res = await router.route_to_node("node-fail", {"msg": "probe"})
    assert res["status"] == "success"
    assert cb._state.value == "closed"
