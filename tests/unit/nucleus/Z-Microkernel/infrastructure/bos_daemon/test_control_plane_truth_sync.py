from __future__ import annotations

"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: tests/AGENTS.md
Layer: L4
Domain: nucleus/Z-Microkernel/infrastructure/bos_daemon
---
"""

from types import SimpleNamespace

from nucleus.Z_Microkernel.infrastructure.bos_daemon import (
    control_plane_truth_sync as truth_sync,
)


class _TruthRouterStub:
    def __init__(self) -> None:
        self.requests: dict[str, SimpleNamespace] = {}
        self.submit_calls: list[dict[str, object]] = []
        self.route_calls: list[tuple[str, str]] = []
        self.decision_calls: list[dict[str, str]] = []
        self.next_request_id = "req-1"

    def get_request(self, request_id: str) -> SimpleNamespace | None:
        return self.requests.get(request_id)

    def submit_request(
        self,
        *,
        request_type: str,
        payload: dict[str, object],
        requester: str,
    ) -> SimpleNamespace:
        self.submit_calls.append(
            {
                "request_type": request_type,
                "payload": payload,
                "requester": requester,
            }
        )
        request = SimpleNamespace(id=self.next_request_id, status="pending")
        self.requests[str(request.id)] = request
        return request

    def route_to_committee(self, request_id: str, committee_id: str) -> bool:
        self.route_calls.append((request_id, committee_id))
        request = self.requests.get(request_id)
        if request is not None:
            request.status = "routed"
        return True

    def record_decision(
        self,
        *,
        request_id: str,
        decision: str,
        reason: str,
        approver: str,
    ) -> bool:
        self.decision_calls.append(
            {
                "request_id": request_id,
                "decision": decision,
                "reason": reason,
                "approver": approver,
            }
        )
        request = self.requests.get(request_id)
        if request is not None:
            request.status = decision
        return True


def test_truth_sync_public_surface_stays_narrow() -> None:
    assert truth_sync.__all__ == [
        "ensure_truth_request_id",
        "sync_truth_decision",
    ]


def test_ensure_truth_request_id_submits_and_routes_canonical_request() -> None:
    router = _TruthRouterStub()
    proposal = {
        "proposal_id": "proposal-1",
        "work_id": "gate:bos://execution/task",
        "requested_by": "operator@bos",
        "summary": "Approval required",
        "payload": {
            "uri": "bos://execution/task",
            "params": {"goal": "ship"},
            "approval_type": "operations",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": ["approval_receipt"],
            "ownership": {"runtime_owner": "control_plane.py"},
        },
    }

    request_id = truth_sync.ensure_truth_request_id(
        proposal,
        truth_router=router,
        committee_id="daemon-gate",
    )

    assert request_id == "req-1"
    assert proposal["payload"]["truth_request_id"] == "req-1"
    assert router.submit_calls == [
        {
            "request_type": "operations",
            "payload": {
                "proposal_id": "proposal-1",
                "work_id": "gate:bos://execution/task",
                "summary": "Approval required",
                "uri": "bos://execution/task",
                "params": {"goal": "ship"},
                "approval_type": "operations",
                "governance_scope": "cluster",
                "blast_radius": "cluster",
                "required_fields": ["approval_receipt"],
                "ownership": {"runtime_owner": "control_plane.py"},
            },
            "requester": "operator@bos",
        }
    ]
    assert router.route_calls == [("req-1", "daemon-gate")]


def test_sync_truth_decision_routes_pending_request_before_recording() -> None:
    router = _TruthRouterStub()
    router.requests["req-existing"] = SimpleNamespace(id="req-existing", status="pending")
    proposal = {
        "proposal_id": "proposal-2",
        "payload": {"truth_request_id": "req-existing"},
    }

    request_id = truth_sync.sync_truth_decision(
        proposal=proposal,
        decision="approve",
        approver="admin@bos",
        reason="looks good",
        truth_router=router,
        committee_id="daemon-gate",
    )

    assert request_id == "req-existing"
    assert router.submit_calls == []
    assert router.route_calls == [("req-existing", "daemon-gate")]
    assert router.decision_calls == [
        {
            "request_id": "req-existing",
            "decision": "approved",
            "reason": "looks good",
            "approver": "admin@bos",
        }
    ]
