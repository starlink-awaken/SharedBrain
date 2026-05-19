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
# Test Healer Broadcast ≡ Test
# 内涵 ≝ {Test, Healer, Broadcast}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestHealerBroadcast)}
# 功能 ⊢ {Test_Healer, Healer_Broadcast, Broadcast_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Genesis.organs.auto_healer import AutoHealer


@pytest.mark.asyncio
async def test_auto_healer_broadcasts_facts():
    """验证 AutoHealer 在修复成功后会广播事实。"""
    healer = AutoHealer()

    # 模拟 heal 方法内部需要的组件
    target_file = "test_file.py"
    proposed_code = "print('fixed')"

    # Mock 核心组件
    # 注意：difflib 要求输入是 string 列表
    mock_open = patch("builtins.open", MagicMock()).start()
    mock_open.return_value.__enter__.return_value.read.return_value = "print('old')"

    with patch.object(healer, "_run_sandbox_validation", return_value=(True, "OK")):
        with patch.object(healer, "_analyze_impact_scope", return_value=[]):
            with patch.object(healer, "_identify_related_tests", return_value=[]):
                # 关键：Mock Router.call 以截获广播
                with patch(
                    "nucleus.Z_Microkernel.organs.uri_router.Router.call", new_callable=AsyncMock
                ) as mock_router_call:
                    mock_router_call.return_value = {"status": "success"}

                    # 运行 async heal
                    await healer.heal("failure pattern", target_file, proposed_code=proposed_code)

                    # 验证是否发起了广播调用
                    broadcast_calls = [
                        call
                        for call in mock_router_call.call_args_list
                        if "gateway/p2p/broadcast" in str(call)
                    ]
                    assert len(broadcast_calls) > 0

                    # 验证广播的内容包含 Fact
                    facts = broadcast_calls[0].args[1].get("facts", [])
                    assert len(facts) > 0
                    assert facts[0]["pred"] == "healed_by"

    patch.stopall()
