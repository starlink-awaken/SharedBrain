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
# Test Amm Uri Flow ≡ Test
# 内涵 ≝ {Test, Amm, Uri, Flow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAmmUriFlow)}
# 功能 ⊢ {Test_Amm, Amm_Uri, Uri_Init}
# =============================================================================

import pytest

from nucleus.Z_Microkernel.organs.uri_router import Router


@pytest.mark.asyncio
async def test_amm_uri_integration():
    """验证通过 Router 调用 bos://economy/amm/status。"""
    # 触发 D-Economy 路由注册
    from organs.D_Economy.organs.uri_registrar import register_economy_routes

    register_economy_routes(Router)

    # 模拟路由调用
    result = await Router.call("bos://economy/amm/status", {})

    assert result["status"] == "success"
    assert "reserve_eu" in result["data"]["nectar"]
    assert result["data"]["nectar"]["reserve_eu"] > 0


@pytest.mark.asyncio
async def test_amm_swap_uri_integration():
    """验证通过 Router 调用 bos://economy/amm/swap。"""
    params = {"direction": "eu_to_rep", "amount": 50.0}

    result = await Router.call("bos://economy/amm/swap", params)

    assert result["status"] == "success"
    assert result["amount_in"] == 50.0
    assert result["amount_out"] > 0
