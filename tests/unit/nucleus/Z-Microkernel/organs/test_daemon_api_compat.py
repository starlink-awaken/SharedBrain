from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Daemon Api Compat ≡ Test
# 内涵 ≝ {Test, Daemon, Api, Compat}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDaemonApiCompat)}
# 功能 ⊢ {Test_Daemon, Daemon_Api, Api_Init}
# =============================================================================



import pytest

TestClient = pytest.importorskip("fastapi.testclient").TestClient

from nucleus.Z_Microkernel.infrastructure.bos_daemon import api as daemon_api
from nucleus.Z_Microkernel.infrastructure.bos_daemon import control_plane as daemon_control_plane
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from organs.D_Governance.organs.uri import uri_registrar as governance_uri_registrar


class _RouterStub:
    last_uri = None
    last_params = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = params
        return {"status": "success", "echo": {"uri": uri, "params": params or {}}}


class _CapturingRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


class _LiveGovernanceRouter:
    last_uri = None
    last_params = None

    @classmethod
    async def call(cls, uri: str, params: dict | None = None):
        cls.last_uri = uri
        cls.last_params = dict(params or {})

        router = _CapturingRouter()
        governance_uri_registrar.register_governance_routes(router)

        remainder = uri.split("://", 1)[1]
        domain, resource, *_ = remainder.split("/")
        handler = router.routes[domain][resource]
        return await handler(uri, params)

    @classmethod
    def reset(cls) -> None:
        cls.last_uri = None
        cls.last_params = None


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


def test_legacy_call_allowlisted_unresolved_route_uses_execution_fallback(monkeypatch):
    from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

    class _UnresolvedRouter:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            return {
                "status": "error",
                "code": "uri_unresolved",
                "message": "Resource 'swarm' not found",
                "detail": {
                    "reason": "route_unresolved",
                    "uri": uri,
                    "domain": "execution",
                    "resource": "swarm",
                    "action": "governance_action",
                },
            }

    async def _fake_fallback(uri: str, params: dict | None = None):
        return {
            "status": "success",
            "data": {
                "worker_id": params["worker_id"],
                "governance_status": "FROZEN",
            },
        }

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _UnresolvedRouter)
    monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _fake_fallback)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/call",
        json={
            "uri": "bos://execution/swarm/governance_action",
            "payload": {
                "worker_id": "worker-1",
                "action": "freeze",
                "actor_id": "governance-core",
                "reason": "manual freeze",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "success"
    assert payload["meta"]["dispatch_path"] == "execution_coordinator_fallback"
    assert payload["data"]["worker_id"] == "worker-1"


def test_legacy_call_allowlisted_unresolved_route_reports_fallback_unavailable(monkeypatch):
    from nucleus.Z_Microkernel.infrastructure.bos_daemon import rpc_dispatcher

    class _UnresolvedRouter:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            return {
                "status": "error",
                "code": "uri_unresolved",
                "message": "Resource 'swarm' not found",
                "detail": {
                    "reason": "route_unresolved",
                    "uri": uri,
                    "domain": "execution",
                    "resource": "swarm",
                    "action": "governance_action",
                },
            }

    async def _missing_fallback(uri: str, params: dict | None = None):
        assert uri == "bos://execution/swarm/governance_action"
        assert params["worker_id"] == "worker-1"
        return None

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _UnresolvedRouter)
    monkeypatch.setattr(rpc_dispatcher, "_fallback_execution_dispatch", _missing_fallback)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/call",
        json={
            "uri": "bos://execution/swarm/governance_action",
            "payload": {
                "worker_id": "worker-1",
                "action": "freeze",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "error"
    assert payload["code"] == "rpc_dispatch_error"
    assert payload["message"] == "Execution fallback unavailable for allowlisted URI"
    assert payload["detail"]["uri"] == "bos://execution/swarm/governance_action"
    assert payload["detail"]["fallback_allowed"] is True
    assert payload["detail"]["fallback_attempted"] is True
    assert payload["detail"]["dispatch_path"] == "execution_coordinator_fallback_unavailable"
    assert payload["detail"]["raw_result"]["code"] == "uri_unresolved"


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


def test_bos_rpc_execution_approval_persistence_failure_returns_error(monkeypatch):
    class _FailingProposalBridge(DurableMessageBridge):
        def stage_delivery(self, *, source_id, target_id, topic, payload, trace_id="", correlation_id=""):
            if source_id == "control-plane:daemon-gate" and topic == "control_plane.proposals":
                raise OSError("proposal store unavailable")
            return super().stage_delivery(
                source_id=source_id,
                target_id=target_id,
                topic=topic,
                payload=payload,
                trace_id=trace_id,
                correlation_id=correlation_id,
            )

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    bridge = _FailingProposalBridge(EventStore())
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
    assert response.status_code == 503
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "approval_persistence_error"
    assert "proposal_id" not in payload
    assert payload["error"]["detail"]["uri"] == "bos://execution/intent"
    assert _RouterStub.last_uri is None
    outbox = bridge.list_outbox(source_id="control-plane:daemon-gate")
    gate_records = [r for r in outbox if r["topic"] == "control_plane.gate.approval_required"]
    proposal_records = [r for r in outbox if r["topic"] == "control_plane.proposals"]
    assert len(gate_records) == 1
    assert proposal_records == []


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
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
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
    assert payload["ownership"]["truth_owner"].endswith("voting/approval_router.py")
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


def test_bos_rpc_execution_without_control_plane_is_rejected_in_default_deny_mode(monkeypatch):
    monkeypatch.setenv("BOS_CONTROL_PLANE_GATE_MODE", "default_deny")
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _RouterStub)
    _RouterStub.last_uri = None
    _RouterStub.last_params = None

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://execution/intent",
            "params": {"limit": 3},
        },
    )

    payload = response.json()
    assert response.status_code == 403
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "control_plane_required"
    assert payload["error"]["detail"]["uri"] == "bos://execution/intent"
    assert payload["error"]["detail"]["gate_mode"] == "default_deny"
    assert payload["error"]["detail"]["default_behavior_without_envelope"] == "deny"
    assert _RouterStub.last_uri is None


def test_bos_rpc_hive_approval_required_records_resume_proposal(monkeypatch):
    class _HiveApprovalRouter:
        last_uri = None
        last_params = None

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            return {
                "status": "approval_required",
                "proposal_id": "proposal-hive-1",
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    daemon_control_plane._approval_truth_router = None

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
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == payload["proposal_id"]
    ]
    assert len(proposal_records) == 1
    proposal_payload = proposal_records[0]["payload"]
    assert proposal_payload["payload"]["uri"] == "bos://hive/federate/init_round"
    assert proposal_payload["payload"]["params"]["participant_twin_ids"] == [
        "family-alpha",
        "family-beta",
    ]
    assert proposal_payload["payload"]["ownership"]["truth_owner"].endswith(
        "voting/approval_router.py"
    )
    assert proposal_payload["payload"]["ownership"]["ingress_surface"].endswith(
        "governance/routes/hive.py"
    )
    assert _HiveApprovalRouter.last_uri == "bos://hive/federate/init_round"


def test_bos_rpc_hive_live_route_records_resume_proposal(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _LiveGovernanceRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    _LiveGovernanceRouter.reset()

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
    assert payload["requested_by"] == "governance:hive-federation"
    assert payload["summary"] == "Approval required for bos://hive/federate/init_round (cluster)"
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == payload["proposal_id"]
    ]
    assert len(proposal_records) == 1
    proposal_payload = proposal_records[0]["payload"]
    assert proposal_payload["requested_by"] == "governance:hive-federation"
    assert proposal_payload["summary"] == "Approval required for bos://hive/federate/init_round (cluster)"
    assert proposal_payload["payload"]["uri"] == "bos://hive/federate/init_round"
    assert proposal_payload["payload"]["params"]["participant_twin_ids"] == [
        "family-alpha",
        "family-beta",
    ]
    assert proposal_payload["payload"]["required_fields"] == [
        "consent_acknowledged",
        "approval_receipt",
    ]
    assert _LiveGovernanceRouter.last_uri == "bos://hive/federate/init_round"
    assert _LiveGovernanceRouter.last_params == {
        "participant_twin_ids": ["family-alpha", "family-beta"],
        "governance_scope": "cluster",
        "consent_acknowledged": True,
    }


def test_bos_rpc_memory_approval_required_records_resume_proposal(monkeypatch):
    class _MemoryApprovalRouter:
        last_uri = None
        last_params = None

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            return {
                "status": "approval_required",
                "proposal_id": "proposal-memory-1",
                "requested_by": "memory:legacy-continuity",
                "summary": "Approval required for restore on cluster-scope legacy continuity",
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                },
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://memory/restore",
            "params": {
                "archive_id": "archive-1",
                "blast_radius": "cluster",
            },
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    assert payload["approval_type"] == "legacy_continuity"
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == payload["proposal_id"]
    ]
    assert len(proposal_records) == 1
    proposal_payload = proposal_records[0]["payload"]
    assert proposal_payload["requested_by"] == "memory:legacy-continuity"
    assert proposal_payload["summary"] == "Approval required for restore on cluster-scope legacy continuity"
    assert proposal_payload["payload"]["uri"] == "bos://memory/restore"
    assert proposal_payload["payload"]["params"]["archive_id"] == "archive-1"
    assert proposal_payload["payload"]["params"]["blast_radius"] == "cluster"
    assert proposal_payload["payload"]["required_fields"] == ["approval_receipt"]
    assert proposal_payload["payload"]["ownership"]["ingress_surface"].endswith(
        "organs/D-Memory/organs/uri_registrar.py"
    )
    assert _MemoryApprovalRouter.last_uri == "bos://memory/restore"


def test_bos_rpc_memory_approval_required_falls_back_to_memory_ingress_surface(monkeypatch):
    class _MemoryApprovalRouter:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            return {
                "status": "approval_required",
                "proposal_id": "proposal-memory-fallback-1",
                "requested_by": "memory:legacy-continuity",
                "summary": "Approval required for restore on cluster-scope legacy continuity",
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://memory/restore",
            "params": {
                "archive_id": "archive-1",
                "blast_radius": "cluster",
            },
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == "proposal-memory-fallback-1"
    ]
    assert len(proposal_records) == 1
    ownership = proposal_records[0]["payload"]["payload"]["ownership"]
    assert ownership["truth_owner"].endswith("voting/approval_router.py")
    assert ownership["runtime_owner"].endswith("infrastructure/bos_daemon/control_plane.py")
    assert ownership["ingress_surface"].endswith("organs/D-Memory/organs/uri_registrar.py")


def test_bos_rpc_memory_cluster_approval_required_adds_receipt_field_when_missing(monkeypatch):
    class _MemoryApprovalRouter:
        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            return {
                "status": "approval_required",
                "proposal_id": "proposal-memory-missing-fields-1",
                "requested_by": "memory:legacy-continuity",
                "summary": "Approval required for restore on cluster-scope legacy continuity",
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": [],
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    response = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://memory/restore",
            "params": {
                "archive_id": "archive-1",
                "blast_radius": "cluster",
            },
        },
    )

    payload = response.json()
    assert response.status_code == 202
    assert payload["status"] == "approval_required"
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == "proposal-memory-missing-fields-1"
    ]
    assert len(proposal_records) == 1
    assert proposal_records[0]["payload"]["payload"]["required_fields"] == ["approval_receipt"]


def test_bos_rpc_memory_cluster_routes_stage_approval_proposals(monkeypatch):
    class _MemoryApprovalRouter:
        last_uri = None
        last_params = None

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            summaries = {
                "bos://memory/export": "Approval required for export on cluster-scope legacy continuity",
                "bos://memory/transfer": (
                    "Approval required for transfer package creation on cluster-scope legacy continuity"
                ),
                "bos://memory/archive": (
                    "Approval required for archive creation on cluster-scope legacy continuity"
                ),
            }
            return {
                "status": "approval_required",
                "proposal_id": f"proposal-{uri.rsplit('/', 1)[-1]}-1",
                "requested_by": "memory:legacy-continuity",
                "summary": summaries[uri],
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                },
            }

    cases = [
        (
            "bos://memory/export",
            {
                "user_id": "user-1",
                "category": "knowledge",
                "format": "markdown",
                "blast_radius": "cluster",
            },
            "Approval required for export on cluster-scope legacy continuity",
        ),
        (
            "bos://memory/transfer",
            {
                "action": "create",
                "source_user_id": "source-user",
                "contents": {"memories": [{"memory_id": "m-1"}]},
                "blast_radius": "cluster",
            },
            "Approval required for transfer package creation on cluster-scope legacy continuity",
        ),
        (
            "bos://memory/archive",
            {
                "memory_id": "memory-1",
                "replication_factor": 5,
                "blast_radius": "cluster",
            },
            "Approval required for archive creation on cluster-scope legacy continuity",
        ),
    ]

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)

    for uri, params, expected_summary in cases:
        bridge = DurableMessageBridge(EventStore())
        monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda bridge=bridge: bridge)

        client = TestClient(daemon_api.app)
        response = client.post("/bos/rpc", json={"uri": uri, "params": params})

        payload = response.json()
        assert response.status_code == 202
        assert payload["status"] == "approval_required"
        assert payload["approval_type"] == "legacy_continuity"
        proposal_records = [
            record
            for record in bridge.list_outbox()
            if record["topic"] == "control_plane.proposals"
            and record["payload"]["proposal_id"] == payload["proposal_id"]
        ]
        assert len(proposal_records) == 1
        proposal_payload = proposal_records[0]["payload"]
        assert proposal_payload["requested_by"] == "memory:legacy-continuity"
        assert proposal_payload["summary"] == expected_summary
        assert proposal_payload["payload"]["uri"] == uri
        assert proposal_payload["payload"]["params"] == params
        assert proposal_payload["payload"]["required_fields"] == ["approval_receipt"]
        assert proposal_payload["payload"]["ownership"]["ingress_surface"].endswith(
            "organs/D-Memory/organs/uri_registrar.py"
        )
        assert _MemoryApprovalRouter.last_uri == uri
        assert _MemoryApprovalRouter.last_params == params


def test_approval_submit_replays_hive_federation_with_decision_receipt(monkeypatch):
    class _HiveApprovalRouter:
        last_uri = None
        last_params = None
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-hive-1",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            return {
                "status": "success",
                "params": dict(params or {}),
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    daemon_control_plane._approval_truth_router = None

    client = TestClient(daemon_api.app)
    initial = client.post(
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
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]
    proposal_record = next(
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == proposal_id
    )
    truth_request_id = proposal_record["payload"]["payload"]["truth_request_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )

    body = approval.json()
    assert approval.status_code == 200
    assert body["status"] == "approved"
    assert body["proposal_id"] == proposal_id
    assert body["result"]["status"] == "success"
    assert body["result"]["params"]["consent_acknowledged"] is True
    assert body["result"]["params"]["approval_receipt"] == body["decision_id"]
    assert _HiveApprovalRouter.last_uri == "bos://hive/federate/init_round"
    truth_request = daemon_control_plane._get_approval_truth_router().get_request(truth_request_id)
    assert truth_request is not None
    assert truth_request.status == "approved"


def test_approval_submit_replays_live_hive_federation_with_decision_receipt(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _LiveGovernanceRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    _LiveGovernanceRouter.reset()

    client = TestClient(daemon_api.app)
    initial = client.post(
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
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )

    body = approval.json()
    assert approval.status_code == 200
    assert body["status"] == "approved"
    assert body["proposal_id"] == proposal_id
    assert body["result"]["status"] == "success"
    assert body["result"]["governance_scope"] == "cluster"
    assert body["result"]["round"]["participants"] == ["family-alpha", "family-beta"]
    assert body["result"]["round"]["gradients_received"] == 0
    assert body["result"]["round"]["round_id"]
    assert _LiveGovernanceRouter.last_uri == "bos://hive/federate/init_round"
    assert _LiveGovernanceRouter.last_params["consent_acknowledged"] is True
    assert _LiveGovernanceRouter.last_params["approval_receipt"] == body["decision_id"]


def test_approval_submit_replays_memory_restore_with_decision_receipt(monkeypatch):
    class _MemoryApprovalRouter:
        last_uri = None
        last_params = None
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-memory-1",
                    "approval_type": "legacy_continuity",
                    "governance_scope": "cluster",
                    "blast_radius": "cluster",
                    "required_fields": ["approval_receipt"],
                    "ownership": {
                        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                        "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                    },
                }
            return {
                "status": "success",
                "params": dict(params or {}),
            }

    bridge = DurableMessageBridge(EventStore())
    continuity_signals: list[str] = []
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    monkeypatch.setattr(
        daemon_control_plane,
        "_record_continuity_signal",
        continuity_signals.append,
    )

    client = TestClient(daemon_api.app)
    initial = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://memory/restore",
            "params": {
                "archive_id": "archive-1",
                "blast_radius": "cluster",
            },
        },
    )
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster restore approved",
        },
    )

    body = approval.json()
    assert approval.status_code == 200
    assert body["status"] == "approved"
    assert body["proposal_id"] == proposal_id
    assert body["result"]["status"] == "success"
    assert body["result"]["params"]["archive_id"] == "archive-1"
    assert body["result"]["params"]["blast_radius"] == "cluster"
    assert body["result"]["params"]["approval_receipt"] == body["decision_id"]
    assert _MemoryApprovalRouter.last_uri == "bos://memory/restore"
    assert continuity_signals == ["proposal_staged", "dispatch_succeeded"]


def test_approval_submit_replays_memory_cluster_routes_with_decision_receipt(monkeypatch):
    class _MemoryApprovalRouter:
        last_uri = None
        last_params = None
        call_counts: dict[str, int] = {}

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_counts[uri] = cls.call_counts.get(uri, 0) + 1
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            if cls.call_counts[uri] == 1:
                proposal_suffix = uri.rsplit("/", 1)[-1]
                if proposal_suffix == "transfer":
                    action = str((params or {}).get("action", "create"))
                    proposal_suffix = f"{proposal_suffix}-{action}"
                return {
                    "status": "approval_required",
                    "proposal_id": f"proposal-{proposal_suffix}-1",
                    "requested_by": "memory:legacy-continuity",
                    "summary": f"Approval required for {uri}",
                    "approval_type": "legacy_continuity",
                    "governance_scope": "cluster",
                    "blast_radius": "cluster",
                    "required_fields": ["approval_receipt"],
                    "ownership": {
                        "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                        "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                        "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                    },
                }
            return {"status": "success", "params": dict(params or {})}

    cases = [
        (
            "bos://memory/export",
            {
                "user_id": "user-1",
                "category": "knowledge",
                "format": "markdown",
                "blast_radius": "cluster",
            },
        ),
        (
            "bos://memory/transfer",
            {
                "action": "create",
                "source_user_id": "source-user",
                "contents": {"memories": [{"memory_id": "m-1"}]},
                "blast_radius": "cluster",
            },
        ),
        (
            "bos://memory/transfer",
            {
                "action": "apply",
                "package_id": "pkg-1",
                "target_user_id": "target-user",
                "blast_radius": "cluster",
            },
        ),
        (
            "bos://memory/archive",
            {
                "memory_id": "memory-1",
                "replication_factor": 5,
                "blast_radius": "cluster",
            },
        ),
    ]

    monkeypatch.setattr(daemon_api, "_get_router", lambda: _MemoryApprovalRouter)

    for uri, params in cases:
        _MemoryApprovalRouter.last_uri = None
        _MemoryApprovalRouter.last_params = None
        _MemoryApprovalRouter.call_counts = {}
        bridge = DurableMessageBridge(EventStore())
        monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda bridge=bridge: bridge)

        client = TestClient(daemon_api.app)
        initial = client.post("/bos/rpc", json={"uri": uri, "params": params})
        assert initial.status_code == 202
        proposal_id = initial.json()["proposal_id"]

        approval = client.post(
            "/approval/submit",
            json={
                "proposal_id": proposal_id,
                "decision": "approve",
                "approver": "ops@bos",
                "reason": "Cluster memory action approved",
            },
        )

        body = approval.json()
        assert approval.status_code == 200
        assert body["status"] == "approved"
        assert body["proposal_id"] == proposal_id
        assert body["result"]["status"] == "success"
        assert body["result"]["params"]["approval_receipt"] == body["decision_id"]
        for key, value in params.items():
            assert body["result"]["params"][key] == value
        assert _MemoryApprovalRouter.last_uri == uri


def test_approval_submit_sets_hive_consent_true_on_approved_replay(monkeypatch):
    class _HiveApprovalRouter:
        last_uri = None
        last_params = None
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            cls.last_uri = uri
            cls.last_params = dict(params or {})
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-hive-1",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            return {"status": "success", "params": dict(params or {})}

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    daemon_control_plane._approval_truth_router = None

    client = TestClient(daemon_api.app)
    initial = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://hive/federate/init_round",
            "params": {
                "participant_twin_ids": ["family-alpha", "family-beta"],
                "governance_scope": "cluster",
                "consent_acknowledged": False,
            },
        },
    )
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]
    proposal_record = next(
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == proposal_id
    )
    truth_request_id = proposal_record["payload"]["payload"]["truth_request_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )

    body = approval.json()
    assert approval.status_code == 200
    assert body["result"]["params"]["consent_acknowledged"] is True
    assert body["result"]["params"]["approval_receipt"] == body["decision_id"]
    truth_request = daemon_control_plane._get_approval_truth_router().get_request(truth_request_id)
    assert truth_request is not None
    assert truth_request.status == "approved"


def test_approval_submit_sets_live_hive_consent_true_on_approved_replay(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _LiveGovernanceRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)
    _LiveGovernanceRouter.reset()

    client = TestClient(daemon_api.app)
    initial = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://hive/federate/init_round",
            "params": {
                "participant_twin_ids": ["family-alpha", "family-beta"],
                "governance_scope": "cluster",
                "consent_acknowledged": False,
            },
        },
    )
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )

    body = approval.json()
    assert approval.status_code == 200
    assert body["status"] == "approved"
    assert body["result"]["status"] == "success"
    assert body["result"]["governance_scope"] == "cluster"
    assert body["result"]["round"]["participants"] == ["family-alpha", "family-beta"]
    assert _LiveGovernanceRouter.last_params["consent_acknowledged"] is True
    assert _LiveGovernanceRouter.last_params["approval_receipt"] == body["decision_id"]


def test_approval_submit_rejects_duplicate_hive_decisions(monkeypatch):
    class _HiveApprovalRouter:
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-hive-1",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            return {"status": "success", "params": dict(params or {})}

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    initial = client.post(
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
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    first = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )
    assert first.status_code == 200

    second = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Retry should fail",
        },
    )

    payload = second.json()
    assert second.status_code == 409
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "proposal_already_decided"
    assert _HiveApprovalRouter.call_count == 2


def test_approval_submit_returns_nested_approval_required_and_restages_proposal(monkeypatch):
    class _HiveApprovalRouter:
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-hive-1",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "requested_by": "governance:hive-federation",
                    "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            return {
                "status": "approval_required",
                "proposal_id": "proposal-hive-2",
                "approval_type": "governance",
                "governance_scope": "cluster",
                "requested_by": "governance:hive-federation",
                "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    initial = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://hive/federate/init_round",
            "params": {
                "participant_twin_ids": ["family-alpha", "family-beta"],
                "governance_scope": "cluster",
            },
        },
    )
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Escalate to next approval tier",
        },
    )

    payload = approval.json()
    assert approval.status_code == 202
    assert payload["status"] == "approval_required"
    assert payload["proposal_id"] == "proposal-hive-2"
    proposal_records = [
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == "proposal-hive-2"
    ]
    assert len(proposal_records) == 1
    assert proposal_records[0]["payload"]["payload"]["uri"] == "bos://hive/federate/init_round"


def test_approval_submit_denial_returns_operator_context(monkeypatch):
    class _HiveApprovalRouter:
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            return {
                "status": "approval_required",
                "proposal_id": "proposal-hive-1",
                "approval_type": "governance",
                "governance_scope": "cluster",
                "requested_by": "governance:hive-federation",
                "summary": "Approval required for bos://hive/federate/init_round (cluster)",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            }

    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    initial = client.post(
        "/bos/rpc",
        json={
            "uri": "bos://hive/federate/init_round",
            "params": {
                "participant_twin_ids": ["family-alpha", "family-beta"],
                "governance_scope": "cluster",
            },
        },
    )
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]
    proposal_record = next(
        record
        for record in bridge.list_outbox()
        if record["topic"] == "control_plane.proposals"
        and record["payload"]["proposal_id"] == proposal_id
    )
    truth_request_id = proposal_record["payload"]["payload"]["truth_request_id"]

    denial = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "deny",
            "approver": "ops@bos",
            "reason": "Insufficient stakeholder consensus",
        },
    )

    payload = denial.json()
    assert denial.status_code == 200
    assert payload["status"] == "denied"
    assert payload["proposal_id"] == proposal_id
    assert payload["approver"] == "ops@bos"
    assert payload["reason"] == "Insufficient stakeholder consensus"
    truth_request = daemon_control_plane._get_approval_truth_router().get_request(truth_request_id)
    assert truth_request is not None
    assert truth_request.status == "rejected"


def test_approval_submit_aborts_when_decision_persistence_fails(monkeypatch):
    class _HiveApprovalRouter:
        call_count = 0

        @classmethod
        async def call(cls, uri: str, params: dict | None = None):
            cls.call_count += 1
            if cls.call_count == 1:
                return {
                    "status": "approval_required",
                    "proposal_id": "proposal-hive-1",
                    "approval_type": "governance",
                    "governance_scope": "cluster",
                    "required_fields": ["consent_acknowledged", "approval_receipt"],
                }
            return {"status": "success", "params": dict(params or {})}

    class _FailingDecisionBridge(DurableMessageBridge):
        def stage_delivery(self, *, source_id, target_id, topic, payload, trace_id="", correlation_id=""):
            if source_id.startswith("approver:"):
                raise OSError("decision store unavailable")
            return super().stage_delivery(
                source_id=source_id,
                target_id=target_id,
                topic=topic,
                payload=payload,
                trace_id=trace_id,
                correlation_id=correlation_id,
            )

    bridge = _FailingDecisionBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_router", lambda: _HiveApprovalRouter)
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    client = TestClient(daemon_api.app)
    initial = client.post(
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
    assert initial.status_code == 202
    proposal_id = initial.json()["proposal_id"]

    approval = client.post(
        "/approval/submit",
        json={
            "proposal_id": proposal_id,
            "decision": "approve",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
        },
    )

    payload = approval.json()
    assert approval.status_code == 503
    assert payload["status"] == "error"
    assert payload["error"]["code"] == "approval_persistence_error"
    assert _HiveApprovalRouter.call_count == 1


def test_approval_pending_lists_queued_proposals(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-hive-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://hive/federate/init_round",
                "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            },
            "approval_required": True,
        },
    )
    bridge.stage_delivery(
        source_id="control-plane:daemon-gate",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-runtime-2",
            "work_id": "gate:bos://execution/task/kill",
            "requested_by": "worker-ops",
            "summary": "Approval required for execution kill",
            "created_at": "2026-03-30T00:01:00+00:00",
            "payload": {
                "uri": "bos://execution/task/kill",
                "params": {"task_id": "task-2"},
                "approval_type": "governance",
            },
            "approval_required": True,
        },
    )

    client = TestClient(daemon_api.app)
    response = client.get("/approval/pending")

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "success"
    assert payload["count"] == 2
    proposal_ids = [item["proposal_id"] for item in payload["approvals"]]
    assert proposal_ids == ["proposal-hive-1", "proposal-runtime-2"]
    assert payload["approvals"][0]["uri"] == "bos://hive/federate/init_round"
    assert payload["approvals"][0]["governance_scope"] == "cluster"


def test_approval_pending_show_returns_specific_proposal(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-hive-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://hive/federate/init_round",
                "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Governance/organs/governance/routes/hive.py",
                },
            },
            "approval_required": True,
        },
    )

    client = TestClient(daemon_api.app)
    response = client.get("/approval/pending/proposal-hive-1")

    payload = response.json()
    assert response.status_code == 200
    assert payload["status"] == "success"
    assert payload["proposal"]["proposal_id"] == "proposal-hive-1"
    assert payload["proposal"]["uri"] == "bos://hive/federate/init_round"
    assert payload["proposal"]["required_fields"] == [
        "consent_acknowledged",
        "approval_receipt",
    ]
    assert payload["proposal"]["ownership"]["truth_owner"].endswith("voting/approval_router.py")
    assert payload["proposal"]["ownership"]["runtime_owner"].endswith(
        "infrastructure/bos_daemon/control_plane.py"
    )


def test_approval_pending_show_ignores_non_queued_and_non_proposal_records(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    queued_record, _ = bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-hidden-1",
            "work_id": "gate:bos://hive/federate/init_round",
            "requested_by": "governance:hive-federation",
            "summary": "Approval required for bos://hive/federate/init_round (cluster)",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://hive/federate/init_round",
                "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
                "approval_type": "governance",
                "governance_scope": "cluster",
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            },
            "approval_required": True,
        },
    )
    bridge.ack_delivery(
        message_id=queued_record["message_id"],
        target_id="governance:approval-router",
    )
    bridge.stage_delivery(
        source_id="governance:hive-federation",
        target_id="governance:approval-router",
        topic="control_plane.decisions",
        payload={
            "proposal_id": "proposal-hidden-1",
            "outcome": "approved",
        },
    )

    client = TestClient(daemon_api.app)
    response = client.get("/approval/pending/proposal-hidden-1")

    payload = response.json()
    assert response.status_code == 404
    assert payload["error"]["code"] == "proposal_not_found"


def test_approval_pending_lists_memory_proposal_metadata(monkeypatch):
    bridge = DurableMessageBridge(EventStore())
    monkeypatch.setattr(daemon_api, "_get_control_plane_bridge", lambda: bridge)

    bridge.stage_delivery(
        source_id="memory:legacy-continuity",
        target_id="governance:approval-router",
        topic="control_plane.proposals",
        payload={
            "proposal_id": "proposal-memory-1",
            "work_id": "gate:bos://memory/restore",
            "requested_by": "memory:legacy-continuity",
            "summary": "Approval required for restore on cluster-scope legacy continuity",
            "created_at": "2026-03-30T00:00:00+00:00",
            "payload": {
                "uri": "bos://memory/restore",
                "params": {"archive_id": "archive-1", "blast_radius": "cluster"},
                "approval_type": "legacy_continuity",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
                "ownership": {
                    "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                    "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                    "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
                },
            },
            "approval_required": True,
        },
    )

    client = TestClient(daemon_api.app)
    response = client.get("/approval/pending/proposal-memory-1")

    payload = response.json()
    assert response.status_code == 200
    assert payload["proposal"]["proposal_id"] == "proposal-memory-1"
    assert payload["proposal"]["requested_by"] == "memory:legacy-continuity"
    assert payload["proposal"]["approval_type"] == "legacy_continuity"
    assert payload["proposal"]["blast_radius"] == "cluster"
    assert payload["proposal"]["required_fields"] == ["approval_receipt"]
    assert payload["proposal"]["ownership"]["ingress_surface"].endswith(
        "organs/D-Memory/organs/uri_registrar.py"
    )
