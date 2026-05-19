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
# Test Cognition Loop Bridge ≡ Test
# 内涵 ≝ {Test, Cognition, Loop, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCognitionLoopBridge)}
# 功能 ⊢ {Test_Cognition, Cognition_Loop, Loop_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from organs.D_Execution.organs.engine.event_bus import EventBus, make_event
from organs.D_Execution.organs.perception_manager import PerceptionManager
from organs.D_Governance.organs.approval_router import ApprovalRouter
from organs.D_Governance.organs.cognition_loop_bridge import CognitionLoopBridge


def test_cognition_loop_bridge_runs_governed_iteration(tmp_path) -> None:
    perception = PerceptionManager(db_path=str(tmp_path / "perception.db"))
    event_id = perception.trigger_event(
        "architecture_signal",
        {"problem_type": "architecture", "prompt": "Need a routing decision"},
        source="bridge-test",
    )

    router = ApprovalRouter()
    event_bus = EventBus.get_instance()
    listener_id = event_bus.add_listener()

    def publish(topic: str, payload: dict[str, object]) -> None:
        event_bus.publish(make_event(topic, "cognition_loop_bridge", payload))

    bridge = CognitionLoopBridge()
    result = bridge.run(
        perception_event={
            "event_id": event_id,
            "problem_type": "architecture",
            "prompt": "Need a routing decision",
        },
        approval_router=router,
        requester="@Architect",
        committee_id="architecture-committee",
        auto_approve=True,
        event_publisher=publish,
    )

    assert result.request_status == "approved"
    assert result.approved is True
    assert result.recommended_mode
    assert result.action.startswith("execute_")

    events = event_bus.get_events(listener_id)
    assert events[-1].event_type == "cognition.loop.completed"
    assert events[-1].payload["request_id"] == result.request_id
