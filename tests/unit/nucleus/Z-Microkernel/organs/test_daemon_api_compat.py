"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

import os

from fastapi.testclient import TestClient

os.environ.setdefault("BOS_ROOT", "/tmp/sharedbrain-test")

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge


class _RouterStub:
    last_uri = None
    last_params = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}


def _control_plane_envelope(effect: str, resource: str = "bos://execution/*") -> dict:
    envelope = {
        "role_state": {
            "role_id": "execution-operator",
            "binding_strategy": "on_demand",
            "current_worker": "worker-1",
            "current_task_id": "task-1",
            "session_id": "session-1",
            "last_active": "2026-03-16T00:00:00Z",
            "accumulated_load": 0.1,
            "version": 1,
        },
        "policies": [
            {
                "role_id": "execution-operator",
                "resource": resource,
                "action": "call",
                "effect": effect,
                "reason": "runtime policy decision",
            }
        ],
    }
    if effect == "require_approval":
        envelope["policies"][0]["required_approval_type"] = "operations"
    return envelope


def test_legacy_call_endpoint_accepts_payload(monkeypatch):
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/call",
        json={"uri": "bos://execution/intent/digest", "payload": {"goal": "test compat"}},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/intent/digest"
    assert _RouterStub.last_params == {"goal": "test compat"}


def test_bos_rpc_endpoint_still_accepts_params(monkeypatch):
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={"uri": "bos://execution/status", "params": {"limit": 5}},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/status"
    assert _RouterStub.last_params == {"limit": 5}


def test_bos_rpc_error_payload_is_normalized(monkeypatch):
    class _FailingRouter:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            raise ValueError("Invalid URI supplied")

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _FailingRouter)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={"uri": "bad://uri", "params": {}},
    )

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "rpc_dispatch_error"
    assert payload["error"]["component"] == "bos_daemon.rpc"
    assert payload["message"] == "Invalid URI supplied"


def test_bos_rpc_execution_denied_by_control_plane_gate(monkeypatch):
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    _RouterStub.last_uri = None
    _RouterStub.last_params = None

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/intent",
            "params": {"_control_plane": _control_plane_envelope("deny")},
        },
    )

    payload = response.json()
    assert response.status_code == 403
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "role_policy_denied"
    assert payload["error"]["detail"]["effect"] == "deny"
    assert _RouterStub.last_uri is None
    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    assert len(outbox) == 1
    assert outbox[0]["topic"] == "control_plane.gate.denied"
    assert outbox[0]["payload"]["decision"]["effect"] == "deny"


def test_bos_rpc_execution_returns_approval_required(monkeypatch):
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    _RouterStub.last_uri = None
    _RouterStub.last_params = None

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/intent",
            "params": {"_control_plane": _control_plane_envelope("require_approval")},
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    assert "proposal_id" in payload
    assert payload["approval_type"] == "operations"
    assert _RouterStub.last_uri is None
    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    gate_records = [r for r in outbox if r["topic"] == "control_plane.gate.approval_required"]
    proposal_records = [r for r in outbox if r["topic"] == "control_plane.proposals"]
    assert len(gate_records) == 1
    assert gate_records[0]["payload"]["decision"]["approval_type"] == "operations"
    assert len(proposal_records) == 1
    assert proposal_records[0]["payload"]["proposal_id"] == payload["proposal_id"]


def test_bos_rpc_passes_through_router_approval_required(monkeypatch):
    class _ApprovalRequiredRouter:
        last_uri = None
        last_params = None

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.last_uri = uri
            cls.last_params = params
            return {
                "status": "approval_required",
                "proposal_id": "proposal-hive-1",
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            }

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _ApprovalRequiredRouter)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://hive/federate/init_round",
            "params": {
                "participant_twin_ids": ["family-alpha", "family-beta"],
                "governance_scope": "cluster",
                "consent_acknowledged": True,
            },
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    assert payload["approval_type"] == "governance"
    assert payload["governance_scope"] == "cluster"
    assert payload["required_fields"] == ["consent_acknowledged", "approval_receipt"]
    assert _ApprovalRequiredRouter.last_uri == "bos://hive/federate/init_round"


def test_bos_rpc_execution_allows_and_strips_control_plane_metadata(monkeypatch):
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    _RouterStub.last_uri = None
    _RouterStub.last_params = None

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/intent",
            "params": {
                "limit": 3,
                "_control_plane": _control_plane_envelope("allow"),
            },
        },
    )

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/intent"
    assert _RouterStub.last_params == {"limit": 3}
