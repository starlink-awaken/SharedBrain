from __future__ import annotations

import sqlite3
from typing import Any

from organs.D_Gateway.mcp_server import server


def _build_message_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE messages (
            id TEXT PRIMARY KEY,
            source TEXT,
            target TEXT,
            phase INTEGER DEFAULT 0,
            summary TEXT,
            content TEXT,
            constraints TEXT,
            status TEXT DEFAULT 'pending',
            created_at REAL,
            energy_consumed REAL DEFAULT 0,
            roi_score REAL DEFAULT 0
        );
        CREATE TABLE message_dependencies (
            message_id TEXT,
            depends_on_id TEXT
        );
        """
    )
    return conn


def test_message_tools_return_structured_payloads_with_format_version(
    monkeypatch: Any,
) -> None:
    conn = _build_message_db()

    monkeypatch.setattr(server, "_get_connection", lambda max_retries=5: conn)
    monkeypatch.setattr(server, "_get_global_forge", lambda: None)

    send_result = server.agent_send("writer", "reviewer", 1, "handoff", "payload")
    assert send_result["format_version"] == server.FORMAT_VERSION
    assert "message" in send_result

    receive_result = server.agent_receive("reviewer", mark_read=False)
    assert receive_result["format_version"] == server.FORMAT_VERSION
    assert receive_result["target"] == "reviewer"
    assert receive_result["count"] == 1

    message_id = receive_result["messages"][0]["id"]
    ack_result = server.agent_ack(message_id)
    assert ack_result == {
        "status": "processed",
        "message_id": message_id,
        "format_version": server.FORMAT_VERSION,
    }

    status_result = server.workflow_status()
    assert status_result["format_version"] == server.FORMAT_VERSION
    assert status_result["pending"] == {}
    assert status_result["recently_completed"][0]["id"] == message_id


def test_memory_tools_return_structured_payloads_with_format_version(
    monkeypatch: Any,
) -> None:
    class FakeMemoryGateway:
        def read_memory(self, uri: str, token: str) -> list[dict[str, str]]:
            return [{"timestamp": "2026-05-25", "content": f"{uri}:{token}"}]

        def write_memory(self, uri: str, token: str, content: str) -> str:
            return f"mem:{uri}:{token}:{content}"

    class FakeVectorGateway:
        def search_memory(
            self, uri: str, token: str, query: str, limit: int
        ) -> list[dict[str, object]]:
            return [
                {
                    "timestamp": "2026-05-25",
                    "content": f"{query}:{limit}",
                    "distance": 0.1,
                }
            ]

        def write_memory(self, uri: str, token: str, content: str) -> str:
            return f"vec:{uri}:{token}:{content}"

    class FakeHoloMemory:
        def read(self, uri: str) -> str:
            return f"artifact:{uri}"

        def write(self, key: str, value: str, sacred: bool) -> None:
            self.last_write = (key, value, sacred)

        def consolidate(self, uri: str) -> None:
            self.last_consolidated = uri

    def fake_loader(module_path: str, attr_name: str) -> object:
        if attr_name == "global_memory_gateway":
            return FakeMemoryGateway()
        if attr_name == "global_vector_gateway":
            return FakeVectorGateway()
        if attr_name == "HoloMemory":
            return FakeHoloMemory
        raise AssertionError(f"Unexpected loader request: {module_path}.{attr_name}")

    monkeypatch.setattr(server, "_load_cross_domain_attr", fake_loader)

    read_result = server.read_memory("bos://memory/std", "token")
    assert read_result["format_version"] == server.FORMAT_VERSION
    assert read_result["count"] == 1

    write_result = server.write_memory("bos://memory/std", "token", "payload")
    assert write_result["format_version"] == server.FORMAT_VERSION
    assert write_result["type"] == "standard"

    search_result = server.search_memory("bos://memory/vss", "token", "intent", 2)
    assert search_result["format_version"] == server.FORMAT_VERSION
    assert search_result["query"] == "intent"
    assert search_result["count"] == 1

    read_bos_result = server.read_bos_memory("bos://memory/workspace/demo/result")
    assert read_bos_result["format_version"] == server.FORMAT_VERSION
    assert read_bos_result["content"] == "artifact:bos://memory/workspace/demo/result"

    write_bos_result = server.write_bos_memory(
        "bos://memory/workspace/demo/result", "artifact-body"
    )
    assert write_bos_result == {
        "action": "write",
        "uri": "bos://memory/workspace/demo/result",
        "status": "success",
        "format_version": server.FORMAT_VERSION,
    }


def test_control_plane_tools_return_structured_payloads_with_format_version(
    monkeypatch: Any,
) -> None:
    class FakeOrchestrator:
        def submit_task(
            self,
            *,
            task_id: str,
            goal: str,
            domain: str,
            priority: int,
            context: str,
        ) -> None:
            self.last_submission = (task_id, goal, domain, priority, context)

    class FakeTaskStore:
        def get_task(self, task_id: str) -> dict[str, object]:
            return {"status": "done", "result": {"task_id": task_id}, "error": None}

    class FakeEnergyLedger:
        def get_balance(self) -> int:
            return 42

    class FakeImmunityGuard:
        def get_threat_score(self, source_id: str) -> dict[str, int]:
            return {"score": 55, "source_id": 55}

    class FakeMetricsFacade:
        def get_metrics(self) -> dict[str, int]:
            return {"queue_depth": 3}

    def fake_optional_loader(module_path: str, attr_name: str) -> object | None:
        mapping: dict[str, object] = {
            "AgentOrchestrator": FakeOrchestrator,
            "TaskStore": FakeTaskStore,
            "EnergyLedger": FakeEnergyLedger,
            "ImmunityGuard": FakeImmunityGuard,
            "UnifiedMetricsFacade": FakeMetricsFacade,
        }
        return mapping.get(attr_name)

    monkeypatch.setattr(server, "_load_optional_cross_domain_attr", fake_optional_loader)

    task_result = server.task_submit("summarise", domain="D-Execution", priority=7)
    assert task_result["format_version"] == server.FORMAT_VERSION
    assert task_result["status"] == "submitted"

    status_result = server.task_status_query("task-123")
    assert status_result["format_version"] == server.FORMAT_VERSION
    assert status_result["status"] == "done"

    balance_result = server.eu_balance("node-a")
    assert balance_result["format_version"] == server.FORMAT_VERSION
    assert balance_result["balance"] == 42

    threat_result = server.threat_scan("scanner")
    assert threat_result["format_version"] == server.FORMAT_VERSION
    assert threat_result["risk_level"] == "medium"

    pulse_result = server.monitoring_pulse()
    assert pulse_result["format_version"] == server.FORMAT_VERSION
    assert pulse_result["status"] == "ok"
