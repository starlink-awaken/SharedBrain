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
# Test Fed Amm ≡ Test
# 内涵 ≝ {Test, Fed, Amm}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestFedAmm)}
# 功能 ⊢ {Test_Fed, Fed_Amm, Amm_Init}
# =============================================================================

from importlib import import_module

import pytest

from organs.D_Economy.organs.amm_controller import AMMController, AMMPool


@pytest.fixture
def controller_factory(tmp_path, monkeypatch):
    counter = 0
    amm_controller_module = import_module("organs.D_Economy.organs.amm_controller")

    def _isolated_pool(*args, **kwargs):
        nonlocal counter
        kwargs.setdefault("db_path", str(tmp_path / f"fed_amm_pool_{counter}.db"))
        counter += 1
        return AMMPool(*args, **kwargs)

    monkeypatch.setattr(amm_controller_module, "AMMPool", _isolated_pool)

    def _build() -> AMMController:
        return AMMController()

    return _build


def test_amm_controller_swap_eu_to_rep(controller_factory):
    """验证 AMM 控制器处理 EU 到 Reputation 的兑换请求。"""
    # 初始化控制器（使用默认 10k/10k 池）
    controller = controller_factory()

    # 模拟 BOS-URI 调用: bos://economy/amm/swap
    params = {"direction": "eu_to_rep", "amount": 100.0}

    result = controller.call("swap", params)

    assert result["status"] == "success"
    assert result["amount_in"] == 100.0
    assert result["amount_out"] > 0
    assert result["price_impact"] > 0


def test_amm_controller_status(controller_factory):
    """验证 AMM 控制器返回市场状态。"""
    controller = controller_factory()

    result = controller.call("status", {})

    assert result["status"] == "success"
    assert "data" in result
    data = result["data"]
    assert "reputation" in data
    assert data["reputation"]["reserve_eu"] == 10000.0
