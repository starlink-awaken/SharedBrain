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
        "context": {"file": "metabolic_monitor.py", "line": 42}
    }
    
    # 执行调用
    result = await Router.call("bos://gateway/swarm/heal", params)
    
    # 预期：如果未注册，通常 Router 会返回错误或者分发器报错
    assert result["status"] == "success"
    assert "healing_initiated" in result
