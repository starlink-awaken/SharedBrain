from __future__ import annotations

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
# Test Delivery Loop Bridge ≡ Test
# 内涵 ≝ {Test, Delivery, Loop, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDeliveryLoopBridge)}
# 功能 ⊢ {Test_Delivery, Delivery_Loop, Loop_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from organs.D_Economy.organs.reward_bridge import RewardBridge
from organs.D_Governance.organs.delivery_loop_bridge import DeliveryLoopBridge


def test_delivery_loop_bridge_closes_verified_delivery(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    reward_bridge = RewardBridge()
    reward_bridge.register_reward_source("delivery-loop")

    bridge = DeliveryLoopBridge()
    result = bridge.close_delivery(
        work_id="delivery-bridge-001",
        title="Close delivery loop",
        owner="@Builder",
        reward_distributor=reward_bridge,
        reward_amount=5.0,
        reward_reason="verified delivery closed",
        reward_domain="delivery-loop",
    )

    assert result.gate_passed is True
    assert result.reward_amount == 5.0
    assert result.retro_entry_id
    assert result.retro_entry_id in result.harvested_source_ids
