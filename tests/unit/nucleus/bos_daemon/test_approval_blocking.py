from __future__ import annotations

"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: TEST
Layer: L4
Domain: nucleus/bos_daemon
Keywords: [approval, blocking, gate, proposal, governance]
Summary: "Unit tests for approval-blocking in daemon control-plane gate"
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Approval Blocking ≡ Test
# 内涵 ≝ {Test, Approval, Blocking}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestApprovalBlocking)}
# 功能 ⊢ {Test_Approval, Approval_Blocking, Blocking_Init}
# =============================================================================



from fastapi.testclient import TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Microkernel.infrastructure.bos_daemon import control_plane as daemon_control_plane
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge


class _RouterStub:
    last_uri: str | None = None
    last_params: dict | None = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}


def _control_plane_envelope(effect: str) -> dict:
    envelope: dict = {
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
                "resource": "bos://execution/*",
                "action": "call",
                "effect": effect,
                "reason": "runtime policy decision",
            }
        ],
    }
    if effect == "require_approval":
        envelope["policies"][0]["required_approval_type"] = "operations"
    return envelope


def _setup(monkeypatch):
    """Patch router and bridge, return (TestClient, DurableMessageBridge)."""
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    daemon_control_plane._approval_truth_router = None
    _RouterStub.last_uri = None
    _RouterStub.last_params = None
    return TestClient(daemon_api.app), bridge


# ---- Gate blocking tests ----


def test_requires_approval_returns_202_with_proposal_id(monkeypatch):
    client, bridge = _setup(monkeypatch)

    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
                "goal": "test",
            },
        },
    )

    assert response.status_code == 202
    payload = response.json()
    assert payload["status"] == "approval_required"
    assert "proposal_id" in payload
    assert payload["approval_type"] == "operations"
    assert payload["required_fields"] == ["approval_receipt"]
    assert payload["ownership"]["truth_owner"].endswith("voting/approval_router.py")
    assert payload["ownership"]["runtime_owner"].endswith(
        "infrastructure/bos_daemon/control_plane.py"
    )
    assert payload["ownership"]["ingress_surface"].endswith(
        "infrastructure/bos_daemon/control_plane.py"
    )

    proposals = [
        r
        for r in bridge.list_outbox(source_id="control-plane:daemon-gate")
        if r["topic"] == "control_plane.proposals"
    ]
    assert len(proposals) == 1
    assert proposals[0]["payload"]["proposal_id"] == payload["proposal_id"]
    assert proposals[0]["payload"]["payload"]["required_fields"] == ["approval_receipt"]
    assert proposals[0]["payload"]["payload"]["ownership"] == payload["ownership"]
    assert _RouterStub.last_uri is None


def test_denied_request_returns_403(monkeypatch):
    client, _ = _setup(monkeypatch)

    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": _control_plane_envelope("deny")},
        },
    )

    assert response.status_code == 403
    payload = response.json()
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "role_policy_denied"
    assert payload["error"]["detail"]["effect"] == "deny"
    assert _RouterStub.last_uri is None


def test_execution_scope_alias_matches_nested_execution_uri(monkeypatch):
    client, _ = _setup(monkeypatch)

    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": _control_plane_envelope("allow")},
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/task/list"


def test_approval_required_exposes_governance_metrics_chain(monkeypatch):
    client, _ = _setup(monkeypatch)

    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
                "goal": "observe-metrics",
            },
        },
    )

    assert response.status_code == 202
    assert response.json()["status"] == "approval_required"

    snapshot_resp = client.get("/bos/metrics_snapshot")
    assert snapshot_resp.status_code == 200
    control_plane_gate = snapshot_resp.json()["control_plane"]["gate"]
    dispatch_metrics = snapshot_resp.json()["control_plane"]["dispatch"]
    assert control_plane_gate["decisions_total"] >= 1
    assert control_plane_gate["blocked_total"] >= 1
    assert control_plane_gate["approval_required_total"] >= 1
    assert control_plane_gate["block_rate"] > 0
    assert dispatch_metrics["gated_total"] >= 1

    metrics_text = client.get("/metrics").text
    assert "bos_control_plane_gate_decisions_total" in metrics_text
    assert 'outcome="approval_required"' in metrics_text


# ---- Approval submission tests ----


def test_approve_submission_executes_original_request(monkeypatch):
    client, bridge = _setup(monkeypatch)

    rpc_resp = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
                "goal": "approved-test",
            },
        },
    )
    assert rpc_resp.status_code == 202
    proposal_id = rpc_resp.json()["proposal_id"]
    proposal_record = next(
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == proposal_id
    )
    truth_request_id = proposal_record["payload"]["payload"]["truth_request_id"]

    approval_resp = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "admin@bos",
            "reason": "Looks good",
        },
    )

    assert approval_resp.status_code == 200
    body = approval_resp.json()
    assert body["status"] == "approved"
    assert body["proposal_id"] == proposal_id
    assert "decision_id" in body
    assert "result" in body
    assert _RouterStub.last_uri == "bos://execution/task"
    assert isinstance(_RouterStub.last_params, dict)
    assert _RouterStub.last_params.get("goal") == "approved-test"

    decisions = [
        r
        for r in bridge.list_outbox(source_id="approver:admin@bos")
        if r["topic"] == "control_plane.decisions"
    ]
    assert len(decisions) == 1
    assert decisions[0]["payload"]["outcome"] == "approved"
    truth_request = daemon_control_plane._get_approval_truth_router().get_request(truth_request_id)
    assert truth_request is not None
    assert truth_request.status == "approved"
    snapshot_resp = client.get("/bos/metrics_snapshot")
    control_plane_metrics = snapshot_resp.json()["control_plane"]
    assert control_plane_metrics["approval"]["submissions_total"] >= 1
    assert control_plane_metrics["approval"]["approved_total"] >= 1
    assert control_plane_metrics["approval"]["latest_decision_latency_seconds"] >= 0


def test_deny_submission_records_denial(monkeypatch):
    client, bridge = _setup(monkeypatch)

    rpc_resp = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
                "goal": "deny-test",
            },
        },
    )
    assert rpc_resp.status_code == 202
    proposal_id = rpc_resp.json()["proposal_id"]
    proposal_record = next(
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == proposal_id
    )
    truth_request_id = proposal_record["payload"]["payload"]["truth_request_id"]

    denial_resp = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "deny",
            "approver": "security@bos",
            "reason": "Policy violation",
        },
    )

    assert denial_resp.status_code == 200
    body = denial_resp.json()
    assert body["status"] == "denied"
    assert body["proposal_id"] == proposal_id
    assert "decision_id" in body
    assert _RouterStub.last_uri is None

    decisions = [
        r
        for r in bridge.list_outbox(source_id="approver:security@bos")
        if r["topic"] == "control_plane.decisions"
    ]
    assert len(decisions) == 1
    assert decisions[0]["payload"]["outcome"] == "rejected"
    truth_request = daemon_control_plane._get_approval_truth_router().get_request(truth_request_id)
    assert truth_request is not None
    assert truth_request.status == "rejected"
    snapshot_resp = client.get("/bos/metrics_snapshot")
    control_plane_metrics = snapshot_resp.json()["control_plane"]
    assert control_plane_metrics["approval"]["submissions_total"] >= 1
    assert control_plane_metrics["approval"]["denied_total"] >= 1


def test_memory_continuity_proposal_records_continuity_signal(monkeypatch):
    client, _ = _setup(monkeypatch)

    async def _router_call(uri: str, params: dict | None = None):
        if uri.startswith("bos://memory/"):
            return {
                "status": "approval_required",
                "proposal_id": "continuity-proposal-1",
                "approval_type": "operations",
                "requested_by": "memory:legacy-continuity",
            }
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}

    monkeypatch.setattr(_RouterStub, "call", classmethod(lambda cls, uri, params=None: _router_call(uri, params)))

    response = client.post(
        "/bos/rpc",
        json={"uri": "bos://memory/continuity/repair", "params": {"scope": "legacy"}},
    )
    assert response.status_code == 202

    snapshot_resp = client.get("/bos/metrics_snapshot")
    control_plane_metrics = snapshot_resp.json()["control_plane"]
    assert control_plane_metrics["continuity"]["proposal_staged_total"] >= 1
    assert control_plane_metrics["dispatch"]["total"] >= 1
