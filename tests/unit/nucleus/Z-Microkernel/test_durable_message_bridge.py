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
# Test Durable Message Bridge ≡ Test
# 内涵 ≝ {Test, Durable, Message, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDurableMessageBridge)}
# 功能 ⊢ {Test_Durable, Durable_Message, Message_Init}
# =============================================================================


from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge


def test_stage_and_ack_delivery(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    bridge = DurableMessageBridge(EventStore())

    outbox, inbox = bridge.stage_delivery(
        source_id="role:planner",
        target_id="role:worker",
        topic="execution.task",
        payload={"task_id": "task-001"},
        trace_id="trace-1",
        correlation_id="corr-1",
    )

    assert outbox["status"] == "queued"
    assert inbox["status"] == "queued"
    assert bridge.list_outbox(source_id="role:planner")[0]["message_id"] == outbox["message_id"]
    assert bridge.list_inbox(target_id="role:worker")[0]["status"] == "queued"

    acked = bridge.ack_delivery(message_id=outbox["message_id"], target_id="role:worker")

    assert acked["status"] == "acked"
    assert bridge.list_inbox(target_id="role:worker")[0]["status"] == "acked"
    assert bridge.list_outbox(source_id="role:planner")[0]["status"] == "acked"


def test_retry_and_dead_letter_delivery(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    bridge = DurableMessageBridge(EventStore())

    outbox, _ = bridge.stage_delivery(
        source_id="role:planner",
        target_id="role:worker",
        topic="execution.task",
        payload={"task_id": "task-002"},
    )

    retry = bridge.retry_delivery(
        message_id=outbox["message_id"],
        target_id="role:worker",
        reason="worker unavailable",
        attempt_count=1,
        max_attempts=3,
        retry_after_s=30.0,
    )

    assert retry["message_id"] == outbox["message_id"]
    assert bridge.list_retries(message_id=outbox["message_id"])[0]["reason"] == "worker unavailable"
    assert bridge.list_inbox(target_id="role:worker")[0]["status"] == "retrying"
    assert bridge.list_outbox(source_id="role:planner")[0]["status"] == "retrying"

    dead_letter = bridge.move_to_dead_letter(
        message_id=outbox["message_id"],
        target_id="role:worker",
        reason="max retries exceeded",
    )

    assert dead_letter["message_id"] == outbox["message_id"]
    assert bridge.list_dead_letters(target_id="role:worker")[0]["reason"] == "max retries exceeded"
    assert bridge.list_inbox(target_id="role:worker")[0]["status"] == "dead_letter"
    assert bridge.list_outbox(source_id="role:planner")[0]["status"] == "dead_letter"
