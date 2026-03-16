# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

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
