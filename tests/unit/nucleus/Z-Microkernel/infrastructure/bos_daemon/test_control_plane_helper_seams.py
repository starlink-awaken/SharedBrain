# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path

from nucleus.Z_Microkernel.infrastructure.bos_daemon import (
    control_plane_approval_runtime as approval_runtime,
)
from nucleus.Z_Microkernel.infrastructure.bos_daemon import (
    control_plane_observability as observability,
)
from nucleus.Z_Microkernel.infrastructure.bos_daemon import (
    control_plane_policy as policy,
)
from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge

ROOT = Path(__file__).resolve().parents[6]


class _BridgeStub:
    def list_outbox(self, statuses: set[str] | None = None) -> list[dict[str, object]]:
        assert statuses == {"queued"}
        return [
            {
                "topic": "control_plane.proposals",
                "created_at": "2026-03-30T00:00:00+00:00",
            },
            {
                "topic": "control_plane.proposals",
                "created_at": "2026-03-30T00:00:10+00:00",
            },
            {
                "topic": "other.topic",
                "created_at": "2026-03-30T00:00:20+00:00",
            },
        ]

    def list_retries(self) -> list[dict[str, object]]:
        return [
            {"attempt_count": 1},
            {"attempt_count": 3},
        ]

    def list_dead_letters(self) -> list[dict[str, object]]:
        return [
            {"topic": "control_plane.proposals", "reason": "queue full: retry later"},
            {"topic": "control_plane.decisions", "reason": "queue full"},
            {"topic": "other.topic", "reason": "ignore"},
        ]


class _CollectorStub:
    def get_counter_sum(self, name: str) -> float:
        return {
            "bos_control_plane_gate_decisions_total": 10.0,
            "bos_control_plane_governance_blocks_total": 4.0,
        }[name]

    def get_value(self, name: str, *, labels: dict[str, str]) -> float:
        values = {
            ("bos_control_plane_governance_blocks_total", "approval_required"): 2.0,
            ("bos_control_plane_governance_blocks_total", "denied"): 1.0,
            ("bos_control_plane_governance_blocks_total", "missing_envelope"): 1.0,
            ("bos_control_plane_governance_blocks_total", "invalid_control_plane"): 0.0,
        }
        return values[(name, labels["block_type"])]


def test_control_plane_helper_modules_own_policy_and_observability_hotspots() -> None:
    control_plane_source = (
        ROOT / "nucleus" / "Z-Microkernel" / "infrastructure" / "bos_daemon" / "control_plane.py"
    ).read_text(encoding="utf-8")

    assert "from .control_plane_approval_runtime import (" in control_plane_source
    assert "build_approval_replay_request as _build_approval_replay_request" in control_plane_source
    assert "persist_approval_decision as _persist_approval_decision" in control_plane_source
    assert "proposal_has_decision as _proposal_has_decision" in control_plane_source
    assert "retrieve_proposal as _retrieve_proposal" in control_plane_source
    assert "retrieve_proposal_record as _retrieve_proposal_record" in control_plane_source
    assert "stage_router_approval_proposal as _stage_router_approval_proposal" in control_plane_source
    assert "from .control_plane_observability import build_control_plane_observability_snapshot" in control_plane_source
    assert "from .control_plane_policy import (" in control_plane_source
    assert "build_runtime_approval_proposal as _build_runtime_approval_proposal" in control_plane_source
    assert "build_router_approval_proposal as _build_router_approval_proposal" not in control_plane_source
    assert "apply_approval_decision_params as _apply_approval_decision_params" not in control_plane_source
    assert "build_approval_decision_record as _build_approval_decision_record" in control_plane_source
    assert "build_approval_resolution_payload as _build_approval_resolution_payload" in control_plane_source
    assert "def _normalize_required_fields(" not in control_plane_source
    assert "def _normalize_control_plane_policies(" not in control_plane_source
    assert "def _default_approval_ownership(" not in control_plane_source
    assert "def _default_router_approval_ingress_surface(" not in control_plane_source
    assert "def get_control_plane_observability(" not in control_plane_source


def test_approval_runtime_helper_public_surface_stays_narrow() -> None:
    assert approval_runtime.__all__ == [
        "build_approval_replay_request",
        "persist_approval_decision",
        "proposal_has_decision",
        "retrieve_proposal",
        "retrieve_proposal_record",
        "stage_router_approval_proposal",
    ]


def test_approval_runtime_helper_stages_router_proposal_and_marks_continuity() -> None:
    bridge = DurableMessageBridge(EventStore())
    truth_request_ids: list[str] = []
    continuity_signals: list[str] = []

    def _ensure_truth_request_id(proposal: dict[str, object]) -> str:
        proposal["payload"]["truth_request_id"] = "truth-memory-1"
        truth_request_ids.append(str(proposal["proposal_id"]))
        return "truth-memory-1"

    approval_runtime.stage_router_approval_proposal(
        bridge=bridge,
        uri="bos://memory/restore",
        params={"archive_id": "archive-1", "blast_radius": "cluster"},
        approval_result={
            "proposal_id": "proposal-memory-1",
            "approval_type": "legacy_continuity",
            "requested_by": "memory:legacy-continuity",
            "summary": "Approval required for restore on cluster-scope legacy continuity",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": ["approval_receipt"],
            "ownership": {
                "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
            },
        },
        ensure_truth_request_id=_ensure_truth_request_id,
        record_continuity_signal=continuity_signals.append,
        now="2026-03-30T00:00:00+00:00",
    )

    proposal_record = approval_runtime.retrieve_proposal_record(bridge, "proposal-memory-1")

    assert truth_request_ids == ["proposal-memory-1"]
    assert continuity_signals == ["proposal_staged"]
    assert proposal_record is not None
    assert proposal_record["payload"]["payload"]["truth_request_id"] == "truth-memory-1"
    assert proposal_record["payload"]["payload"]["uri"] == "bos://memory/restore"


def test_approval_runtime_helper_retrieves_pending_proposal_and_detects_decisions() -> None:
    bridge = DurableMessageBridge(EventStore())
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
                "required_fields": ["consent_acknowledged", "approval_receipt"],
            },
            "approval_required": True,
        },
    )

    proposal = approval_runtime.retrieve_proposal(bridge, "proposal-hive-1")

    assert proposal == {
        "proposal_id": "proposal-hive-1",
        "work_id": "gate:bos://hive/federate/init_round",
        "requested_by": "governance:hive-federation",
        "summary": "Approval required for bos://hive/federate/init_round (cluster)",
        "created_at": "2026-03-30T00:00:00+00:00",
        "payload": {
            "uri": "bos://hive/federate/init_round",
            "params": {"participant_twin_ids": ["family-alpha", "family-beta"]},
            "approval_type": "governance",
            "required_fields": ["consent_acknowledged", "approval_receipt"],
        },
        "approval_required": True,
    }
    assert approval_runtime.proposal_has_decision(bridge, "proposal-hive-1") is False

    approval_runtime.persist_approval_decision(
        bridge,
        approver="ops@bos",
        decision_record={
            "decision_id": "decision-1",
            "proposal_id": "proposal-hive-1",
            "work_id": "truth-1",
            "outcome": "approved",
            "approver": "ops@bos",
            "reason": "Cluster federation approved",
            "decided_at": "2026-03-30T00:01:00+00:00",
        },
    )

    assert approval_runtime.proposal_has_decision(bridge, "proposal-hive-1") is True


def test_approval_runtime_helper_builds_replay_request_without_mutating_payload() -> None:
    params = {
        "participant_twin_ids": ["family-alpha", "family-beta"],
        "consent_acknowledged": False,
    }
    proposal = {
        "payload": {
            "uri": "bos://hive/federate/init_round",
            "params": params,
            "required_fields": ["consent_acknowledged", "approval_receipt"],
        }
    }

    uri, replay_params = approval_runtime.build_approval_replay_request(
        proposal,
        decision_id="decision-1",
    )

    assert uri == "bos://hive/federate/init_round"
    assert replay_params == {
        "participant_twin_ids": ["family-alpha", "family-beta"],
        "consent_acknowledged": True,
        "approval_receipt": "decision-1",
    }
    assert params == {
        "participant_twin_ids": ["family-alpha", "family-beta"],
        "consent_acknowledged": False,
    }


def test_policy_helper_preserves_execution_alias_and_high_blast_contracts() -> None:
    policies = [
        {
            "role_id": "role-governor",
            "resource": "bos://execution/*",
            "action": "call",
            "effect": "require_approval",
        },
        {
            "role_id": "role-governor",
            "resource": "bos://memory/query",
            "action": "call",
            "effect": "allow",
        },
    ]

    normalized = policy.normalize_control_plane_policies(
        policies,
        uri="bos://execution/task/kill",
    )

    assert normalized[0]["resource"] == "bos://execution/task/kill"
    assert normalized[1]["resource"] == "bos://memory/query"
    assert policy.is_high_blast_operation(governance_scope="cluster", blast_radius="local") is True
    assert policy.is_high_blast_operation(governance_scope="team", blast_radius="system") is True
    assert policy.normalize_required_fields(
        ["approval_receipt"],
        high_blast=True,
        require_consent_ack=True,
    ) == ["approval_receipt", "consent_acknowledged"]


def test_policy_helper_builds_runtime_and_router_approval_proposals() -> None:
    runtime_proposal = policy.build_runtime_approval_proposal(
        uri="bos://execution/task/kill",
        params={"task_id": "task-7"},
        action="call",
        role_state={"current_worker": "worker-1"},
        proposal_id="proposal-runtime-1",
        created_at="2026-03-30T00:00:00+00:00",
    )

    assert runtime_proposal == {
        "proposal_id": "proposal-runtime-1",
        "work_id": "gate:bos://execution/task/kill",
        "requested_by": "worker-1",
        "summary": "Approval required for call on bos://execution/task/kill",
        "created_at": "2026-03-30T00:00:00+00:00",
        "payload": {
            "uri": "bos://execution/task/kill",
            "params": {"task_id": "task-7"},
            "action": "call",
            "role_state": {"current_worker": "worker-1"},
            "required_fields": ["approval_receipt"],
            "ownership": {
                "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                "ingress_surface": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
            },
        },
        "approval_required": True,
    }

    router_proposal = policy.build_router_approval_proposal(
        uri="bos://memory/continuity/repair",
        params={"scope": "legacy"},
        approval_result={
            "proposal_id": "proposal-memory-1",
            "approval_type": "operations",
            "requested_by": "memory:legacy-continuity",
        },
        created_at="2026-03-30T00:00:00+00:00",
    )

    assert router_proposal == {
        "proposal_id": "proposal-memory-1",
        "work_id": "gate:bos://memory/continuity/repair",
        "requested_by": "memory:legacy-continuity",
        "summary": "Approval required for bos://memory/continuity/repair",
        "created_at": "2026-03-30T00:00:00+00:00",
        "payload": {
            "uri": "bos://memory/continuity/repair",
            "params": {"scope": "legacy"},
            "approval_type": "operations",
            "governance_scope": "",
            "blast_radius": "",
            "required_fields": [],
            "ownership": {
                "truth_owner": "organs/D-Governance/organs/voting/approval_router.py",
                "runtime_owner": "nucleus/Z-Microkernel/infrastructure/bos_daemon/control_plane.py",
                "ingress_surface": "organs/D-Memory/organs/uri_registrar.py",
            },
        },
        "approval_required": True,
    }


def test_policy_helper_applies_approval_decision_params_without_mutating_input() -> None:
    params = {"task_id": "task-7"}

    resumed = policy.apply_approval_decision_params(
        params=params,
        required_fields=["consent_acknowledged", "approval_receipt", "", 1],
        decision_id="decision-1",
    )

    assert resumed == {
        "task_id": "task-7",
        "consent_acknowledged": True,
        "approval_receipt": "decision-1",
    }
    assert params == {"task_id": "task-7"}


def test_policy_helper_builds_decision_record_and_resolution_payloads() -> None:
    decision_record = policy.build_approval_decision_record(
        proposal_id="proposal-1",
        work_id="gate:bos://execution/task",
        decision="approve",
        approver="admin@bos",
        reason="looks good",
        decided_at="2026-03-30T00:00:00+00:00",
        decision_id="decision-1",
        truth_request_id="truth-1",
    )

    assert decision_record == {
        "decision_id": "decision-1",
        "proposal_id": "proposal-1",
        "work_id": "truth-1",
        "outcome": "approved",
        "approver": "admin@bos",
        "reason": "looks good",
        "decided_at": "2026-03-30T00:00:00+00:00",
    }

    approved_payload = policy.build_approval_resolution_payload(
        decision="approve",
        proposal_id="proposal-1",
        decision_id="decision-1",
        approver="admin@bos",
        reason="looks good",
        result={"status": "success"},
    )
    denied_payload = policy.build_approval_resolution_payload(
        decision="deny",
        proposal_id="proposal-1",
        decision_id="decision-1",
        approver="admin@bos",
        reason="policy violation",
    )
    raw_payload = policy.build_approval_resolution_payload(
        decision="approve",
        proposal_id="proposal-1",
        decision_id="decision-1",
        approver="admin@bos",
        reason="looks good",
        result="raw-result",
    )

    assert approved_payload == {
        "status": "approved",
        "proposal_id": "proposal-1",
        "decision_id": "decision-1",
        "result": {"status": "success"},
    }
    assert denied_payload == {
        "status": "denied",
        "proposal_id": "proposal-1",
        "decision_id": "decision-1",
        "approver": "admin@bos",
        "reason": "policy violation",
    }
    assert raw_payload == {
        "status": "approved",
        "proposal_id": "proposal-1",
        "decision_id": "decision-1",
        "result": {"raw": "raw-result"},
    }


def test_observability_helper_builds_queue_retry_failure_and_gate_snapshot() -> None:
    snapshot = observability.build_control_plane_observability_snapshot(
        bridge=_BridgeStub(),
        collector=_CollectorStub(),
        now=datetime(2026, 3, 30, 0, 1, 10, tzinfo=UTC),
    )

    assert snapshot["queue"] == {
        "pending_proposals": 2,
        "oldest_pending_age_seconds": 70.0,
        "avg_pending_age_seconds": 65.0,
    }
    assert snapshot["retries"] == {
        "total": 2,
        "max_attempt_count": 3,
    }
    assert snapshot["failures"] == {
        "total_dead_letters": 2,
        "classes": {"queue_full": 2},
    }
    assert snapshot["gate"] == {
        "decisions_total": 10.0,
        "blocked_total": 4.0,
        "approval_required_total": 2.0,
        "denied_total": 1.0,
        "missing_envelope_total": 1.0,
        "invalid_control_plane_total": 0.0,
        "block_rate": 0.4,
    }
