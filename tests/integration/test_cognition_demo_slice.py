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
# Test Cognition Demo Slice ≡ Test
# 内涵 ≝ {Test, Cognition, Demo, Slice}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCognitionDemoSlice)}
# 功能 ⊢ {Test_Cognition, Cognition_Demo, Demo_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from organs.D_Execution.organs.engine.event_bus import EventBus, make_event
from organs.D_Execution.organs.perception_manager import PerceptionManager
from organs.D_Governance.organs.approval_router import ApprovalRouter
from organs.D_Governance.organs.cognitive_loop import CognitiveLoop
from organs.D_Governance.organs.thinking_paths import ThinkingPathLibrary


def test_cognition_demo_slice(tmp_path) -> None:
    perception_db = tmp_path / "perception.db"
    perception = PerceptionManager(db_path=str(perception_db))
    event_id = perception.trigger_event(
        "architecture_signal",
        {"problem_type": "architecture", "prompt": "Need a routing decision"},
        source="test-suite",
    )
    assert event_id

    thinking_path = ThinkingPathLibrary.council()
    assert thinking_path.name == "Council of Perspectives"

    loop_db = tmp_path / "cognitive_loop.db"
    loop = CognitiveLoop(db_path=str(loop_db))
    iteration = loop.run_iteration(
        {
            "problem_type": "architecture",
            "perception_event_id": event_id,
            "prompt": "Need a routing decision",
        }
    )
    assert iteration.outputs["think"]["problem_type"] == "architecture"
    assert iteration.outputs["act"]["action"].startswith("execute_")

    router = ApprovalRouter()
    request = router.submit_request(
        "architecture",
        {
            "event_id": event_id,
            "recommended_mode": iteration.outputs["think"]["recommended_mode"],
            "action": iteration.outputs["act"]["action"],
        },
        requester="@Architect",
    )
    assert request.status == "pending"
    assert router.route_to_committee(request.id, "architecture-committee") is True
    assert (
        router.record_decision(
            request.id,
            "approved",
            "Cognition slice recommends a valid architecture action.",
            "@Prime",
        )
        is True
    )

    bus = EventBus.get_instance()
    listener_id = bus.add_listener()
    bus.publish(
        make_event(
            "agent_completed",
            "cognition_demo_slice",
            {
                "event_id": event_id,
                "request_id": request.id,
                "loop_iteration_id": iteration.id,
                "result": "executed",
            },
        )
    )
    events = bus.get_events(listener_id)
    assert events
    assert events[-1].payload["request_id"] == request.id
    assert events[-1].source == "cognition_demo_slice"
