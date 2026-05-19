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
# Test Control Plane E2e ≡ Test
# 内涵 ≝ {Test, Control, Plane, E2e}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestControlPlaneE2e)}
# 功能 ⊢ {Test_Control, Control_Plane, Plane_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: integration-test
# status: active
# milestone: 4
# ---

"""End-to-end integration tests for the control-plane flow.

Exercises the full path: RPC → RolePolicyGate → DecisionStateMachine →
DurableMessageBridge, confirming that allow / deny / approval-required
decisions propagate correctly through all layers and leave the expected
audit trail in the durable outbox.
"""


import pytest
from fastapi.testclient import TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.cross_domain_gate import CrossDomainGate
from nucleus.Z_Microkernel.syscall.decision_state_machine import (
    DecisionStateMachine,
    ProposalState,
)
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyDecision


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch, tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))


# ---------------------------------------------------------------------------
# Test doubles
# ---------------------------------------------------------------------------


class _RouterStub:
    """In-memory router that records the last call for assertion."""

    last_uri: str | None = None
    last_params: dict | None = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}

    @classmethod
    def reset(cls) -> None:
        cls.last_uri = None
        cls.last_params = None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_role_state(role_id: str = "execution-operator") -> dict:
    return {
        "role_id": role_id,
        "binding_strategy": "on_demand",
        "current_worker": "worker-1",
        "current_task_id": "task-1",
        "session_id": "session-integ-1",
        "last_active": "2026-03-16T00:00:00Z",
        "accumulated_load": 0.1,
        "version": 1,
    }


def _make_policy(
    effect: str,
    *,
    role_id: str = "execution-operator",
    resource: str = "bos://execution/*",
    action: str = "call",
    required_approval_type: str = "",
) -> dict:
    policy: dict = {
        "role_id": role_id,
        "resource": resource,
        "action": action,
        "effect": effect,
        "reason": f"integration test: {effect}",
    }
    if required_approval_type:
        policy["required_approval_type"] = required_approval_type
    return policy


def _control_plane_envelope(effect: str, **overrides) -> dict:
    envelope: dict = {
        "role_state": _make_role_state(),
        "policies": [_make_policy(effect)],
    }
    if effect == "require_approval":
        envelope["policies"][0]["required_approval_type"] = "operations"
    envelope.update(overrides)
    return envelope


def _fresh_bridge() -> DurableMessageBridge:
    return DurableMessageBridge(EventStore())


def _patch_daemon(monkeypatch, bridge: DurableMessageBridge | None = None):
    """Wire the daemon to use _RouterStub and an isolated bridge."""
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    if bridge is not None:
        monkeypatch.setattr(
            daemon_api,
            "_get_control_plane_bridge",
            lambda: bridge,
        )
    _RouterStub.reset()


# ===================================================================
# 1. RPC allow flow
# ===================================================================


def test_m4_rpc_allow_flow(monkeypatch):
    """RPC with an allowed role passes through the gate and reaches the router."""
    bridge = _fresh_bridge()
    _patch_daemon(monkeypatch, bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {
                "limit": 10,
                "_control_plane": _control_plane_envelope("allow"),
            },
        },
    )

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "success"

    # Router received the call with _control_plane stripped
    assert _RouterStub.last_uri == "bos://execution/task/list"
    assert _RouterStub.last_params == {"limit": 10}
    assert "_control_plane" not in (_RouterStub.last_params or {})

    # No deny/approval records in the outbox
    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    assert len(outbox) == 0


# ===================================================================
# 2. RPC deny flow
# ===================================================================


def test_m4_rpc_deny_flow(monkeypatch):
    """RPC with a denied role returns 403 and records a deny in the outbox."""
    bridge = _fresh_bridge()
    _patch_daemon(monkeypatch, bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": _control_plane_envelope("deny")},
        },
    )

    payload = response.json()
    assert response.status_code == 403
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "role_policy_denied"
    assert payload["error"]["detail"]["effect"] == "deny"

    # Router was never called
    assert _RouterStub.last_uri is None

    # Outbox carries exactly one deny record
    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    assert len(outbox) == 1
    record = outbox[0]
    assert record["topic"] == "control_plane.gate.denied"
    assert record["status"] == "queued"
    assert record["target_id"] == "role:execution-operator"
    assert record["payload"]["decision"]["effect"] == "deny"
    assert record["payload"]["uri"] == "bos://execution/task/list"


# ===================================================================
# 3. RPC approval-required flow
# ===================================================================


def test_m4_rpc_approval_required_flow(monkeypatch):
    """RPC requiring approval returns 202 with proposal + outbox records."""
    bridge = _fresh_bridge()
    _patch_daemon(monkeypatch, bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
            },
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    assert "proposal_id" in payload
    assert payload["approval_type"] == "operations"

    # Router was not called
    assert _RouterStub.last_uri is None

    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")

    # Gate record for approval_required
    gate_records = [r for r in outbox if r["topic"] == "control_plane.gate.approval_required"]
    assert len(gate_records) == 1
    assert gate_records[0]["target_id"] == "governance:approval-router"
    assert gate_records[0]["payload"]["decision"]["requires_approval"] is True
    assert gate_records[0]["payload"]["decision"]["approval_type"] == "operations"

    # Proposal record
    proposal_records = [r for r in outbox if r["topic"] == "control_plane.proposals"]
    assert len(proposal_records) == 1
    assert proposal_records[0]["payload"]["proposal_id"] == payload["proposal_id"]
    assert proposal_records[0]["payload"]["approval_required"] is True


# ===================================================================
# 4. Decision state transitions
# ===================================================================


def test_m4_decision_state_transitions():
    """Proposal pending → approved persisted through DecisionStateMachine."""
    bridge = _fresh_bridge()
    sm = DecisionStateMachine(bridge=bridge)

    gate_decision = RolePolicyDecision(
        allowed=False,
        effect="require_approval",
        reason="needs ops sign-off",
        requires_approval=True,
        approval_type="operations",
    )

    # Create proposal — starts in pending
    proposal_id = sm.create_proposal(
        request_context={"work_id": "integ-task-42", "uri": "bos://execution/task/run"},
        gate_decision=gate_decision,
    )
    assert proposal_id.startswith("proposal:")

    proposal = sm.get_proposal(proposal_id)
    assert proposal is not None
    assert proposal["state"] == ProposalState.pending.value
    assert proposal["requires_approval"] is True

    # Appears in pending list
    pending = sm.list_pending()
    assert any(p["proposal_id"] == proposal_id for p in pending)

    # Submit approval
    decision_record = sm.submit_decision(
        proposal_id=proposal_id,
        decision="approved",
        approver="ops-lead",
        reason="looks good",
    )
    assert decision_record["outcome"] == "approved"
    assert decision_record["approver"] == "ops-lead"
    assert decision_record["proposal_id"] == proposal_id

    # Proposal is now approved
    updated = sm.get_proposal(proposal_id)
    assert updated is not None
    assert updated["state"] == ProposalState.approved.value

    # No longer in pending list
    pending_after = sm.list_pending()
    assert not any(p["proposal_id"] == proposal_id for p in pending_after)


def test_m4_decision_state_deny_transition():
    """Proposal pending → denied produces a 'rejected' outcome record."""
    bridge = _fresh_bridge()
    sm = DecisionStateMachine(bridge=bridge)

    gate_decision = RolePolicyDecision(
        allowed=False,
        effect="require_approval",
        reason="high-risk action",
        requires_approval=True,
        approval_type="security",
    )

    proposal_id = sm.create_proposal(
        request_context={"work_id": "integ-task-99"},
        gate_decision=gate_decision,
    )
    decision_record = sm.submit_decision(
        proposal_id=proposal_id,
        decision="denied",
        approver="sec-officer",
        reason="policy violation",
    )
    assert decision_record["outcome"] == "rejected"

    proposal = sm.get_proposal(proposal_id)
    assert proposal is not None
    assert proposal["state"] == ProposalState.denied.value


# ===================================================================
# 5. CrossDomainGate integration
# ===================================================================


def test_m4_cross_domain_gate_integration():
    """CrossDomainGate enforces policy for cross-organ calls and records audit."""
    bridge = _fresh_bridge()
    role_state = _make_role_state(role_id="memory-reader")

    allow_policy = _make_policy(
        "allow",
        role_id="memory-reader",
        resource="bos://D-Memory",
        action="read",
    )
    deny_policy = _make_policy(
        "deny",
        role_id="memory-reader",
        resource="bos://D-Execution",
        action="*",
    )

    gate = CrossDomainGate(
        bridge=bridge,
        policies=[allow_policy, deny_policy],
    )

    # Allowed cross-domain call
    decision_allow = gate.evaluate_cross_domain(
        source_domain="D-Gateway",
        target_domain="D-Memory",
        action="read",
        role_state=role_state,
    )
    assert decision_allow.allowed is True
    assert decision_allow.effect == "allow"

    # Denied cross-domain call
    decision_deny = gate.evaluate_cross_domain(
        source_domain="D-Gateway",
        target_domain="D-Execution",
        action="write",
        role_state=role_state,
    )
    assert decision_deny.allowed is False
    assert decision_deny.effect == "deny"

    # Audit trail recorded
    audit_events = bridge.event_store.replay(CrossDomainGate.AUDIT_TOPIC)
    assert len(audit_events) == 2

    allow_audit = audit_events[0].payload
    assert allow_audit["kind"] == "cross_domain"
    assert allow_audit["source_domain"] == "D-Gateway"
    assert allow_audit["target_domain"] == "D-Memory"
    assert allow_audit["allowed"] is True

    deny_audit = audit_events[1].payload
    assert deny_audit["kind"] == "cross_domain"
    assert deny_audit["target_domain"] == "D-Execution"
    assert deny_audit["allowed"] is False


def test_m4_cross_domain_gate_worker_spawn():
    """CrossDomainGate evaluates worker spawn requests."""
    bridge = _fresh_bridge()
    role_state = _make_role_state(role_id="orchestrator")

    spawn_policy = _make_policy(
        "allow",
        role_id="orchestrator",
        resource="bos://workers/*",
        action="spawn",
    )

    gate = CrossDomainGate(bridge=bridge, policies=[spawn_policy])

    decision = gate.evaluate_worker_spawn(
        parent_task_id="task-root-1",
        worker_type="research-agent",
        role_state=role_state,
    )
    assert decision.allowed is True
    assert decision.effect == "allow"

    audit_events = bridge.event_store.replay(CrossDomainGate.AUDIT_TOPIC)
    assert len(audit_events) == 1
    assert audit_events[0].payload["kind"] == "worker_spawn"
    assert audit_events[0].payload["worker_type"] == "research-agent"


def test_m4_cross_domain_gate_missing_role_state():
    """CrossDomainGate denies when role_state is None."""
    bridge = _fresh_bridge()
    gate = CrossDomainGate(
        bridge=bridge,
        policies=[_make_policy("allow", resource="bos://D-Memory", action="*")],
    )

    decision = gate.evaluate_cross_domain(
        source_domain="D-Gateway",
        target_domain="D-Memory",
        action="read",
        role_state=None,
    )
    assert decision.allowed is False
    assert decision.reason == "missing role runtime state"


# ===================================================================
# 6. Control-plane envelope auto-derivation
# ===================================================================


def test_m4_control_plane_envelope_auto_derivation(monkeypatch):
    """_control_plane is consumed only for bos://execution/* URIs; other URIs pass through."""
    _patch_daemon(monkeypatch)

    client = TestClient(daemon_api.app)

    # Non-execution URI with _control_plane — gate does NOT intercept
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://memory/store",
            "params": {
                "key": "test",
                "_control_plane": _control_plane_envelope("deny"),
            },
        },
    )
    # The gate returns None for non-execution URIs, so the router is invoked
    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "success"
    assert _RouterStub.last_uri == "bos://memory/store"

    _RouterStub.reset()

    # Execution URI WITHOUT _control_plane — passes through ungated
    response2 = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/status",
            "params": {"verbose": True},
        },
    )
    payload2 = response2.json()
    assert response2.status_code == 200
    assert payload2["status"] == "success"
    assert _RouterStub.last_uri == "bos://execution/status"
    assert _RouterStub.last_params == {"verbose": True}


def test_m4_control_plane_envelope_validation(monkeypatch):
    """Malformed _control_plane payloads are rejected with structured errors."""
    _patch_daemon(monkeypatch)

    client = TestClient(daemon_api.app)

    # _control_plane is not a dict
    resp1 = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": "not-a-dict"},
        },
    )
    assert resp1.status_code == 200
    body1 = resp1.json()
    assert body1["status"] == "error"
    assert body1["error"]["code"] == "control_plane_invalid"

    # Missing role_state
    resp2 = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/list",
            "params": {"_control_plane": {"policies": []}},
        },
    )
    assert resp2.status_code == 200
    body2 = resp2.json()
    assert body2["status"] == "error"
    assert body2["error"]["code"] == "control_plane_invalid"


# ===================================================================
# 7. Full-pipeline: RPC → Gate → StateMachine → Bridge round-trip
# ===================================================================


def test_m4_full_pipeline_approval_then_decision(monkeypatch):
    """Complete round-trip: RPC triggers approval, then DecisionStateMachine
    records the decision, all persisted via DurableMessageBridge."""
    bridge = _fresh_bridge()
    _patch_daemon(monkeypatch, bridge)

    client = TestClient(daemon_api.app)

    # Step 1: RPC triggers approval_required
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/task/run",
            "params": {
                "_control_plane": _control_plane_envelope("require_approval"),
            },
        },
    )
    assert response.status_code == 202
    proposal_id_from_rpc = response.json()["proposal_id"]

    # Step 2: Feed the gate decision into DecisionStateMachine
    sm = DecisionStateMachine(bridge=bridge)
    gate_decision = RolePolicyDecision(
        allowed=False,
        effect="require_approval",
        reason="integration test: require_approval",
        requires_approval=True,
        approval_type="operations",
    )
    sm_proposal_id = sm.create_proposal(
        request_context={
            "work_id": f"gate:{proposal_id_from_rpc}",
            "uri": "bos://execution/task/run",
        },
        gate_decision=gate_decision,
    )

    # Step 3: Approve via state machine
    dr = sm.submit_decision(
        proposal_id=sm_proposal_id,
        decision="approved",
        approver="ops-lead",
        reason="verified safe",
    )
    assert dr["outcome"] == "approved"

    # Step 4: Verify full outbox trail
    all_outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    topics = {r["topic"] for r in all_outbox}
    assert "control_plane.gate.approval_required" in topics
    assert "control_plane.proposals" in topics

    # DecisionStateMachine published via event_store, not stage_delivery,
    # so proposals/decisions live on their own topics
    sm_proposals = bridge.event_store.replay(DecisionStateMachine.PROPOSAL_TOPIC)
    assert len(sm_proposals) >= 2  # create + state update
    sm_decisions = bridge.event_store.replay(DecisionStateMachine.DECISION_TOPIC)
    assert len(sm_decisions) >= 1
    assert sm_decisions[0].payload["outcome"] == "approved"
