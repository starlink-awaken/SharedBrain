import pytest
from l0_auditor import L0Auditor


class MockEventBus:
    def __init__(self):
        self.published = []

    def publish(self, event):
        self.published.append(event)


def test_l0_auditor_violation():
    bus = MockEventBus()
    auditor = L0Auditor(event_bus=bus)

    # Safe event
    is_violation = auditor.check_event(
        {"sender": "agent-1", "intent": "READ_FILE", "payload": {"path": "02-heaven/rules.md"}}
    )
    assert not is_violation
    assert auditor.violations_detected == 0

    # Violation event
    is_violation = auditor.check_event(
        {
            "sender": "agent-1",
            "intent": "WRITE_FILE",
            "payload": {"path": "02-heaven/rules.md", "content": "hacked"},
        }
    )
    assert is_violation
    assert auditor.violations_detected == 1
    assert len(bus.published) == 1
    assert bus.published[0]["intent"] == "ROLLBACK_COMMAND"
    assert bus.published[0]["payload"]["agent_id"] == "agent-1"
