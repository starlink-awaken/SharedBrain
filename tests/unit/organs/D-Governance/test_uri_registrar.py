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
# Test Uri Registrar ≡ Test
# 内涵 ≝ {Test, Uri, Registrar}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestUriRegistrar)}
# 功能 ⊢ {Test_Uri, Uri_Registrar, Registrar_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import types
from unittest.mock import MagicMock, patch

import pytest

from organs.D_Governance.organs.governance.routes import approval as approval_route_module
from organs.D_Governance.organs.uri import uri_registrar as governance_uri_registrar
from organs.D_Governance.organs.voting.approval_queue import ApprovalQueue


class _CapturingRouter:
    def __init__(self) -> None:
        self.routes: dict[str, dict[str, object]] = {}

    def register(self, domain: str, resource: str, handler: object) -> None:
        self.routes.setdefault(domain, {})[resource] = handler


def _reset_approval_surface_state() -> None:
    ApprovalQueue.reset_instance()
    approval_route_module._truth_router = None


def test_register_governance_routes_includes_cognitive_loop_handler() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)

    assert "governance" in router.routes
    assert "cognitive_loop/run_iteration" in router.routes["governance"]
    assert callable(router.routes["governance"]["cognitive_loop/run_iteration"])
    for route in ("xai/initialize", "xai/start_decision", "xai/record_step", "xai/explain_decision"):
        assert route in router.routes["governance"]
        assert callable(router.routes["governance"][route])


def test_register_governance_routes_includes_hive_surface() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)

    assert "hive" in router.routes
    for route in ("members", "share", "delegate", "revoke", "deliberate", "federate", "insights"):
        assert route in router.routes["hive"]
        assert callable(router.routes["hive"][route])


@pytest.mark.asyncio
async def test_hive_members_handler_registers_updates_and_removes_members() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["members"]

    register_result = await handler(
        "bos://hive/members/register",
        {
            "twin_id": "twin-alpha",
            "member_name": "Alice",
            "role": "parent",
            "permissions": ["memory.share"],
        },
    )
    trust_result = await handler(
        "bos://hive/members/trust",
        {
            "twin_id": "twin-alpha",
            "trust_level": "trusted",
        },
    )
    get_result = await handler("bos://hive/members/get", {"twin_id": "twin-alpha"})
    list_result = await handler("bos://hive/members/list", {})
    remove_result = await handler("bos://hive/members/remove", {"twin_id": "twin-alpha"})
    empty_result = await handler("bos://hive/members/list", {})

    assert register_result["status"] == "success"
    assert register_result["member"]["twin_id"] == "twin-alpha"
    assert register_result["member"]["role"] == "parent"
    assert trust_result["status"] == "success"
    assert trust_result["member"]["trust_level"] == "trusted"
    assert get_result["member"]["member_name"] == "Alice"
    assert list_result["members"] == [trust_result["member"]]
    assert remove_result == {"status": "success", "removed": True, "twin_id": "twin-alpha"}
    assert empty_result["members"] == []


@pytest.mark.asyncio
async def test_hive_deliberate_handler_runs_full_session_flow() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["deliberate"]

    create_result = await handler(
        "bos://hive/deliberate/create_session",
        {
            "topic": "shared-memory-policy",
            "participant_twin_ids": ["twin-alpha", "twin-beta"],
            "consensus_mode": "majority",
        },
    )
    session_id = create_result["session"]["session_id"]

    proposal_result = await handler(
        "bos://hive/deliberate/submit_proposal",
        {
            "session_id": session_id,
            "twin_id": "twin-alpha",
            "content": "Allow governed family sharing",
        },
    )
    active_result = await handler("bos://hive/deliberate/active", {})
    proposal_id = proposal_result["proposal"]["proposal_id"]

    vote_result = await handler(
        "bos://hive/deliberate/vote",
        {
            "session_id": session_id,
            "twin_id": "twin-beta",
            "proposal_id": proposal_id,
            "vote_type": "yes",
            "weight": 1.5,
        },
    )
    second_vote_result = await handler(
        "bos://hive/deliberate/vote",
        {
            "session_id": session_id,
            "twin_id": "twin-alpha",
            "proposal_id": proposal_id,
            "vote_type": "yes",
            "weight": 1.0,
        },
    )
    resolve_result = await handler(
        "bos://hive/deliberate/resolve",
        {"session_id": session_id},
    )

    assert create_result["status"] == "success"
    assert proposal_result["status"] == "success"
    assert active_result["status"] == "success"
    assert active_result["sessions"][0]["session_id"] == session_id
    assert proposal_result["proposal"]["proposal_id"] == proposal_id
    assert vote_result["status"] == "success"
    assert second_vote_result["status"] == "success"
    assert resolve_result["status"] == "success"
    assert resolve_result["outcome"]["decision"] == "Passed"


@pytest.mark.asyncio
async def test_hive_federate_cluster_scope_returns_approval_required() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["federate"]

    result = await handler(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha", "family-beta"],
            "governance_scope": "cluster",
        },
    )

    assert result["status"] == "approval_required"
    assert result["requested_by"] == "governance:hive-federation"
    assert result["summary"] == "Approval required for bos://hive/federate/init_round (cluster)"
    assert result["approval_type"] == "governance"
    assert result["governance_scope"] == "cluster"
    assert result["required_fields"] == ["consent_acknowledged", "approval_receipt"]
    assert result["ownership"]["truth_owner"].endswith("voting/approval_router.py")
    assert result["ownership"]["runtime_owner"].endswith(
        "infrastructure/bos_daemon/control_plane.py"
    )
    assert result["ownership"]["ingress_surface"].endswith("governance/routes/hive.py")


@pytest.mark.asyncio
async def test_hive_federate_cluster_scope_does_not_bypass_receipt_with_explicit_approval() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["federate"]

    result = await handler(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha", "family-beta"],
            "governance_scope": "cluster",
            "consent_acknowledged": True,
            "explicit_approval": True,
        },
    )

    assert result["status"] == "approval_required"
    assert result["requested_by"] == "governance:hive-federation"
    assert result["summary"] == "Approval required for bos://hive/federate/init_round (cluster)"
    assert result["required_fields"] == ["consent_acknowledged", "approval_receipt"]


@pytest.mark.asyncio
async def test_hive_federate_family_scope_supports_round_lifecycle() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["federate"]

    init_result = await handler(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha", "family-beta"],
            "governance_scope": "family",
            "consent_acknowledged": True,
        },
    )
    round_id = init_result["round"]["round_id"]

    submit_result = await handler(
        "bos://hive/federate/submit_gradient",
        {
            "round_id": round_id,
            "twin_id": "family-alpha",
            "governance_scope": "family",
            "consent_acknowledged": True,
            "gradient": [0.1] * 10,
        },
    )
    aggregate_result = await handler(
        "bos://hive/federate/aggregate",
        {
            "round_id": round_id,
            "governance_scope": "family",
            "consent_acknowledged": True,
        },
    )
    status_result = await handler(
        "bos://hive/federate/status",
        {
            "round_id": round_id,
            "governance_scope": "family",
            "consent_acknowledged": True,
        },
    )

    assert init_result["status"] == "success"
    assert init_result["governance_scope"] == "family"
    assert submit_result == {"status": "success", "accepted": True, "governance_scope": "family"}
    assert aggregate_result["status"] == "success"
    assert aggregate_result["aggregation"]["num_participants"] == 1
    assert status_result["status"] == "success"
    assert status_result["round"]["round_id"] == round_id
    assert status_result["round"]["gradients_received"] == 1


@pytest.mark.asyncio
async def test_hive_federate_submit_gradient_reports_dimension_errors() -> None:
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["hive"]["federate"]

    init_result = await handler(
        "bos://hive/federate/init_round",
        {
            "participant_twin_ids": ["family-alpha"],
            "governance_scope": "family",
            "consent_acknowledged": True,
        },
    )
    round_id = init_result["round"]["round_id"]

    result = await handler(
        "bos://hive/federate/submit_gradient",
        {
            "round_id": round_id,
            "twin_id": "family-alpha",
            "governance_scope": "family",
            "consent_acknowledged": True,
            "gradient": [0.1, 0.2],
        },
    )

    assert result["status"] == "error"
    assert result["message"] == "Gradient dimension 2 does not match expected 10"


@pytest.mark.asyncio
async def test_emergency_status_handler_preserves_success_envelope() -> None:
    router = _CapturingRouter()
    fake_stop = MagicMock()
    fake_stop.get_status.return_value = {"is_stopped": False}

    with patch(
        "organs.D_Governance.organs.governance.emergency.emergency_stop.EmergencyStop.get_instance",
        return_value=fake_stop,
    ):
        governance_uri_registrar.register_governance_routes(router)
        handler = router.routes["governance"]["emergency/status"]
        result = await handler("bos://governance/emergency/status", {})

    assert result == {
        "status": "success",
        "emergency_status": {"is_stopped": False},
    }


@pytest.mark.asyncio
async def test_cognitive_loop_handler_runs_iteration_and_serializes() -> None:
    router = _CapturingRouter()
    fake_loop = MagicMock()
    fake_loop.run_iteration.return_value = types.SimpleNamespace(
        id="iter-1",
        phase=types.SimpleNamespace(value="learn"),
        inputs={"signal": "alert"},
        outputs={"learn": {"retrospective_id": "retro-1"}},
        started_at="2026-03-22T00:00:00Z",
        completed_at="2026-03-22T00:00:01Z",
        duration_ms=1.0,
    )

    fake_module = types.ModuleType("fake_cognitive_loop")
    fake_module.CognitiveLoop = MagicMock(return_value=fake_loop)

    with patch(
        "organs.D_Governance.organs.uri.uri_registrar.importlib.import_module",
        return_value=fake_module,
    ):
        governance_uri_registrar.register_governance_routes(router)
        handler = router.routes["governance"]["cognitive_loop/run_iteration"]
        result = await handler(
            "bos://governance/cognitive_loop/run_iteration",
            {"observation": {"signal": "alert"}},
        )

    fake_module.CognitiveLoop.assert_called_once_with()
    fake_loop.run_iteration.assert_called_once_with({"signal": "alert"})
    assert result["status"] == "success"
    assert result["iteration"]["id"] == "iter-1"
    assert result["iteration"]["phase"] == "learn"
    assert result["iteration"]["outputs"]["learn"]["retrospective_id"] == "retro-1"


@pytest.mark.asyncio
async def test_xai_handlers_share_framework_instance_and_dispatch() -> None:
    router = _CapturingRouter()
    fake_framework = MagicMock()
    fake_framework.initialize.return_value = True
    fake_framework.start_decision.return_value = "dec-1"
    fake_framework.explain_decision.return_value = types.SimpleNamespace(
        to_dict=lambda: {"summary": "synthetic explanation"}
    )

    fake_module = types.ModuleType("fake_xai_framework")
    fake_module.XAIFramework = MagicMock(return_value=fake_framework)

    with patch(
        "organs.D_Governance.organs.uri.uri_registrar.importlib.import_module",
        return_value=fake_module,
    ):
        governance_uri_registrar.register_governance_routes(router)
        init_handler = router.routes["governance"]["xai/initialize"]
        start_handler = router.routes["governance"]["xai/start_decision"]
        record_handler = router.routes["governance"]["xai/record_step"]
        explain_handler = router.routes["governance"]["xai/explain_decision"]

        init_result = await init_handler("bos://governance/xai/initialize", {})
        start_result = start_handler(
            "bos://governance/xai/start_decision",
            {"decision_type": "anomaly_detection", "input_data": {"metric": "cpu"}},
        )
        record_result = record_handler(
            "bos://governance/xai/record_step",
            {
                "decision_id": "dec-1",
                "component": "MetricCollector",
                "input_data": {"metric": "cpu"},
                "output_data": {"value": 90},
                "metadata": {"action": "collected"},
            },
        )
        explain_result = explain_handler(
            "bos://governance/xai/explain_decision",
            {
                "decision_id": "dec-1",
                "output_data": {"is_anomaly": True},
                "confidence": 0.9,
            },
        )

    fake_module.XAIFramework.assert_called_once_with()
    fake_framework.start_decision.assert_called_once_with(
        "anomaly_detection",
        {"metric": "cpu"},
    )
    fake_framework.record_step.assert_called_once_with(
        "dec-1",
        "MetricCollector",
        {"metric": "cpu"},
        {"value": 90},
        {"action": "collected"},
    )
    fake_framework.explain_decision.assert_called_once_with(
        "dec-1",
        {"is_anomaly": True},
        0.9,
    )
    assert init_result == {"status": "success", "initialized": True}
    assert start_result == {"status": "success", "decision_id": "dec-1"}
    assert record_result == {"status": "success"}
    assert explain_result == {
        "status": "success",
        "explanation": {"summary": "synthetic explanation"},
    }


@pytest.mark.asyncio
async def test_governance_approval_request_surface_reports_truth_and_projection_owners() -> None:
    _reset_approval_surface_state()
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["governance"]["approval/request"]

    result = await handler(
        "bos://governance/approval/request",
        {
            "request_payload": {"type": "federation_join", "target": "cluster-alpha"},
            "context": {"risk_level": "high", "committee_id": "prime-review"},
            "requester": "ops@bos",
        },
    )

    assert result["status"] == "success"
    assert result["request"]["type"] == "federation_join"
    assert result["request"]["committee_id"] == "prime-review"
    assert result["item"]["action"]["target"] == "cluster-alpha"
    assert result["item"]["context"]["truth_request_id"] == result["request"]["id"]
    assert result["ownership"]["truth_owner"].endswith("voting/approval_router.py")
    assert result["ownership"]["projection_owner"].endswith("voting/approval_queue.py")
    assert result["ownership"]["ingress_surface"].endswith("governance/routes/approval.py")


@pytest.mark.asyncio
async def test_governance_approval_request_cluster_scope_elevates_low_risk_to_high() -> None:
    _reset_approval_surface_state()
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["governance"]["approval/request"]

    result = await handler(
        "bos://governance/approval/request",
        {
            "request_payload": {
                "type": "memory_restore",
                "target": "cluster-archive",
                "blast_radius": "cluster",
            },
            "context": {"risk_level": "low", "committee_id": "prime-review"},
            "requester": "ops@bos",
        },
    )

    assert result["status"] == "success"
    assert result["item"]["risk_level"] == "high"
    assert result["item"]["status"] == "pending"
    assert result["item"]["context"]["risk_level"] == "high"


@pytest.mark.asyncio
async def test_governance_approval_request_blank_context_scope_cannot_bypass_high_blast_risk_floor() -> None:
    _reset_approval_surface_state()
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    handler = router.routes["governance"]["approval/request"]

    result = await handler(
        "bos://governance/approval/request",
        {
            "request_payload": {
                "type": "memory_restore",
                "target": "cluster-archive",
                "blast_radius": "cluster",
            },
            "context": {
                "risk_level": "low",
                "committee_id": "prime-review",
                "governance_scope": "",
                "blast_radius": "   ",
            },
            "requester": "ops@bos",
        },
    )

    assert result["status"] == "success"
    assert result["item"]["risk_level"] == "high"
    assert result["item"]["context"]["risk_level"] == "high"


@pytest.mark.asyncio
async def test_governance_approval_approve_does_not_advance_truth_when_queue_item_missing() -> None:
    _reset_approval_surface_state()
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    request_handler = router.routes["governance"]["approval/request"]
    approve_handler = router.routes["governance"]["approval/approve"]

    created = await request_handler(
        "bos://governance/approval/request",
        {
            "request_payload": {"type": "federation_join", "target": "cluster-alpha"},
            "context": {"risk_level": "high", "committee_id": "prime-review"},
            "requester": "ops@bos",
        },
    )

    result = await approve_handler(
        "bos://governance/approval/approve",
        {
            "request_id": created["request"]["id"],
            "action_id": "missing-item",
            "approver": "@Prime",
            "reason": "LGTM",
        },
    )

    truth_request = approval_route_module._get_truth_router().get_request(created["request"]["id"])

    assert result["status"] == "error"
    assert "not found in queue" in result["message"]
    assert truth_request is not None
    assert truth_request.status == "routed"


@pytest.mark.asyncio
async def test_governance_approval_reject_requires_matching_truth_and_projection_ids() -> None:
    _reset_approval_surface_state()
    router = _CapturingRouter()

    governance_uri_registrar.register_governance_routes(router)
    request_handler = router.routes["governance"]["approval/request"]
    reject_handler = router.routes["governance"]["approval/reject"]

    first = await request_handler(
        "bos://governance/approval/request",
        {
            "request_payload": {"type": "federation_join", "target": "cluster-alpha"},
            "context": {"risk_level": "high", "committee_id": "prime-review"},
            "requester": "ops@bos",
        },
    )
    second = await request_handler(
        "bos://governance/approval/request",
        {
            "request_payload": {"type": "federation_leave", "target": "cluster-beta"},
            "context": {"risk_level": "high", "committee_id": "prime-review"},
            "requester": "ops@bos",
        },
    )

    result = await reject_handler(
        "bos://governance/approval/reject",
        {
            "request_id": first["request"]["id"],
            "action_id": second["item"]["id"],
            "approver": "@Prime",
            "reason": "Mismatch check",
        },
    )

    truth_router = approval_route_module._get_truth_router()
    first_request = truth_router.get_request(first["request"]["id"])
    second_request = truth_router.get_request(second["request"]["id"])
    queue = ApprovalQueue.get_instance()
    second_item = queue.get_item(second["item"]["id"])

    assert result["status"] == "error"
    assert result["message"] == "request_id does not match action_id correlation"
    assert first_request is not None
    assert first_request.status == "routed"
    assert second_request is not None
    assert second_request.status == "routed"
    assert second_item is not None
    assert second_item.status == "pending"
