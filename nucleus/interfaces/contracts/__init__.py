from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Interface
Layer: L2
Domain: nucleus
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Keywords: [contracts, api, interface, specification]
---

B-OS API Contracts — authoritative interface specifications for public B-OS APIs.

Each contract defines:
- Method signatures with exact parameter names and types
- Return types and field names
- Status/enum values that are valid
- Error behavior
"""


from nucleus.interfaces.contracts.control_plane_events import (
    ControlPlaneEventContract,
    EventEnvelope,
    EventEnvelopeRequired,
)
from nucleus.interfaces.contracts.control_plane_messaging import (
    ControlPlaneMessagingContract,
    DeadLetterRecord,
    InboxRecord,
    OutboxRecord,
    RetryRecord,
)
from nucleus.interfaces.contracts.control_plane_roles import (
    CapabilityMatrixRecord,
    ControlPlaneRoleContract,
    RoleBindingStateRecord,
    RoleCapabilityRecord,
    RolePolicyRecord,
    RoleProfileRecord,
)
from nucleus.interfaces.contracts.control_plane_work_items import (
    ControlPlaneWorkItemContract,
    DecisionProposalRecord,
    DecisionRecord,
    DeliverableRecord,
    RemediationItem,
    VerificationRecord,
    WorkItemRecord,
)
from nucleus.interfaces.contracts.governance import GovernanceContract
from nucleus.interfaces.contracts.monitoring import MonitoringContract
from nucleus.interfaces.contracts.storage import StorageContract

__all__ = [
    "ControlPlaneEventContract",
    "ControlPlaneMessagingContract",
    "ControlPlaneRoleContract",
    "ControlPlaneWorkItemContract",
    "CapabilityMatrixRecord",
    "DeadLetterRecord",
    "DecisionProposalRecord",
    "DecisionRecord",
    "DeliverableRecord",
    "EventEnvelope",
    "EventEnvelopeRequired",
    "GovernanceContract",
    "InboxRecord",
    "MonitoringContract",
    "OutboxRecord",
    "RemediationItem",
    "RoleBindingStateRecord",
    "RoleCapabilityRecord",
    "RolePolicyRecord",
    "RoleProfileRecord",
    "RetryRecord",
    "StorageContract",
    "VerificationRecord",
    "WorkItemRecord",
]
