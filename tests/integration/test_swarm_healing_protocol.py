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
# Test Swarm Healing Protocol ≡ Test
# 内涵 ≝ {Test, Swarm, Healing, Protocol}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSwarmHealingProtocol)}
# 功能 ⊢ {Test_Swarm, Swarm_Healing, Healing_Init}
# =============================================================================

import pytest

from nucleus.Z_Microkernel.organs.uri_router import Router


@pytest.mark.asyncio
async def test_swarm_heal_uri_registration():
    """验证 bos://gateway/swarm/heal 接口是否正确注册。"""
    # 触发 D-Gateway 路由注册
    from organs.D_Gateway.organs.uri_registrar import register_gateway_routes

    register_gateway_routes(Router)

    # 模拟接收来自远程节点的故障感知包
    params = {
        "source_node": "remote-node-1",
        "failure_pattern": "RuntimeError in metabolic_monitor",
        "context": {"file": "metabolic_monitor.py", "line": 42},
    }

    # 执行调用
    result = await Router.call("bos://gateway/swarm/heal", params)

    # 预期：如果未注册，通常 Router 会返回错误或者分发器报错
    assert result["status"] == "success"
    assert "healing_initiated" in result
