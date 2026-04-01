# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

from nucleus.Z_Spore.archetypes.organs import kiro_adapter as kiro_adapter_module


def test_base_adapter_daemon_deliver_task_delegates_to_kiro_adapter(monkeypatch) -> None:
    calls: list[dict[str, object]] = []

    class FakeKiroAdapterDaemon:
        def deliver_task(self, task):
            calls.append(task)
            return "task-123"

    monkeypatch.setattr(kiro_adapter_module, "KiroAdapterDaemon", FakeKiroAdapterDaemon)

    task_id = kiro_adapter_module.BaseAdapterDaemon.deliver_task({"payload": "hello"})

    assert task_id == "task-123"
    assert calls == [{"payload": "hello"}]


def test_base_adapter_daemon_poll_response_delegates_to_kiro_adapter(monkeypatch) -> None:
    calls: list[tuple[str, int]] = []

    class FakeKiroAdapterDaemon:
        def poll_response(self, task_id: str, timeout: int):
            calls.append((task_id, timeout))
            return {"success": True, "task_id": task_id}

    monkeypatch.setattr(kiro_adapter_module, "KiroAdapterDaemon", FakeKiroAdapterDaemon)

    result = kiro_adapter_module.BaseAdapterDaemon.poll_response("task-123", 42)

    assert result == {"success": True, "task_id": "task-123"}
    assert calls == [("task-123", 42)]
