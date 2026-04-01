from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: Incomplete
    status: str
    energy_consumed: float
    def __init__(self, metadata_path: str = "unknown") -> None: ...

STATUS_PENDING: str
STATUS_ROUTED: str
STATUS_APPROVED: str
STATUS_REJECTED: str
STATUS_CANCELLED: str

@dataclass
class ApprovalRequest:
    id: str
    type: str
    payload: dict[str, Any]
    requester: str
    status: str = ...
    committee_id: str | None = ...
    created_at: datetime = field(default_factory=Incomplete)
    updated_at: datetime = field(default_factory=Incomplete)
    def is_terminal(self) -> bool: ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class Decision:
    id: str
    request_id: str
    decision: str
    reason: str
    approver: str
    created_at: datetime = field(default_factory=Incomplete)
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class ApprovalResult:
    approved: bool
    reason: str
    request_id: str = ...

class ApprovalRouter(BaseMembrane):
    status: str
    def __init__(
        self,
        db_path: str | None = None,
        metadata_path: str = "organs/D_Governance/organs/approval_router.py",
    ) -> None: ...
    def submit_request(
        self, request_type: str, payload: dict[str, Any], requester: str
    ) -> ApprovalRequest: ...
    def route_to_committee(self, request_id: str, committee_id: str) -> bool: ...
    def record_decision(
        self, request_id: str, decision: str, reason: str, approver: str
    ) -> bool: ...
    def get_pending_requests(self, domain: str | None = None) -> list[ApprovalRequest]: ...
    def get_decision_history(self, request_id: str) -> list[Decision]: ...
    def get_request(self, request_id: str) -> ApprovalRequest | None: ...
    def cancel_request(self, request_id: str, reason: str, approver: str) -> bool: ...
    def request_approval(
        self, task_id: str, plan: dict[str, Any], requester: str = "system"
    ) -> ApprovalResult: ...
    def close(self) -> None: ...
