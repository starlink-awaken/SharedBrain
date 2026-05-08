# ---
# domain: workflows
# layer: test
# status: active
# ---
"""Rollout contract tests for dashboard monitor entrypoint and failure boundaries."""
from __future__ import annotations

from fastapi.testclient import TestClient

from workflows.dashboard import monitor


def test_api_status_contract(monkeypatch) -> None:
    """Status endpoint should return the rollout contract envelope."""

    monkeypatch.setattr(
        monitor,
        "_get_counts",
        lambda: {
            "total_facts": 10,
            "high_confidence": 7,
            "resolved_conflicts": 3,
            "entities": 4,
        },
    )
    monkeypatch.setattr(monitor, "_get_last_pipeline", lambda: {"goal": "ship wave-3"})

    with TestClient(monitor.app) as client:
        response = client.get("/api/status")

    assert response.status_code == 200
    body = response.json()
    assert body["counts"] == {
        "total_facts": 10,
        "high_confidence": 7,
        "resolved_conflicts": 3,
        "entities": 4,
    }
    assert body["last_pipeline"] == {"goal": "ship wave-3"}
    assert body["timestamp"]


def test_ws_ping_contract(monkeypatch) -> None:
    """WebSocket ping should return a bounded pong payload."""

    monkeypatch.setattr(
        monitor,
        "_get_counts",
        lambda: {
            "total_facts": 1,
            "high_confidence": 1,
            "resolved_conflicts": 0,
            "entities": 1,
        },
    )

    with TestClient(monitor.app) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_text("ping")
            payload = ws.receive_json()

    assert payload["type"] == "pong"
    assert payload["counts"]["total_facts"] == 1
    assert payload["timestamp"]


def test_disconnect_is_idempotent() -> None:
    """Disconnect should be safe even when connection already dropped."""

    manager = monitor.ConnectionManager()
    manager.disconnect(object())


def test_last_pipeline_invalid_json_returns_empty(tmp_path, monkeypatch) -> None:
    """Malformed last-result file should degrade to empty payload."""

    result_file = tmp_path / "last_result.json"
    result_file.write_text("{invalid-json", encoding="utf-8")
    monkeypatch.setattr(monitor, "RESULT_PATH", result_file)

    assert monitor._get_last_pipeline() == {}
