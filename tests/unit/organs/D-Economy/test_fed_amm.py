import pytest
from organs.D_Economy.organs.amm_controller import AMMController

def test_amm_controller_swap_eu_to_rep():
    """验证 AMM 控制器处理 EU 到 Reputation 的兑换请求。"""
    # 初始化控制器（使用默认 10k/10k 池）
    controller = AMMController()
    
    # 模拟 BOS-URI 调用: bos://economy/amm/swap
    params = {
        "direction": "eu_to_rep",
        "amount": 100.0
    }
    
    result = controller.call("swap", params)
    
    assert result["status"] == "success"
    assert result["amount_in"] == 100.0
    assert result["amount_out"] > 0
    assert result["price_impact"] > 0

def test_amm_controller_status():
    """验证 AMM 控制器返回市场状态。"""
    controller = AMMController()
    
    result = controller.call("status", {})
    
    assert result["status"] == "success"
    assert "reserve_eu" in result
    assert "reserve_reputation" in result
    assert result["reserve_eu"] == 10000.0
