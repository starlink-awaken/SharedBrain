"""D-Governance: B-OS meta-governance capability domain."""

from __future__ import annotations

from organs.D_Governance.organs.audit_query import AuditEvent as AuditEvent
from organs.D_Governance.organs.audit_query import AuditQueryEngine as AuditQueryEngine
from organs.D_Governance.organs.audit_trail import (
    AuditEntry,
    AuditSeverity,
    AuditTrail,
    ComplianceReport,
    OperationType,
)
from organs.D_Governance.organs.auto_executor import (
    AutoExecution,
    AutoExecutor,
    AutoTrigger,
    ExecutionResult,
)
from organs.D_Governance.organs.cognitive_loop import (
    CognitiveLoop,
    CognitiveLoopPhase,
    LoopIteration,
)
from organs.D_Governance.organs.consensus_mechanism import (
    ConsensusMechanism,
    ConsensusProposal,
    ProposalStatus,
    VoteTally,
    VoteType,
)
from organs.D_Governance.organs.governance_engine import (
    ConflictResolution,
    GovernanceEngine,
    GovernancePolicy,
    PolicyStatus,
    PolicyType,
    Priority,
)
from organs.D_Governance.organs.harvest_scheduler import HarvestEntry as HarvestEntry
from organs.D_Governance.organs.harvest_scheduler import HarvestScheduler as HarvestScheduler
from organs.D_Governance.organs.harvest_scheduler import KnowledgeFreshness as KnowledgeFreshness
from organs.D_Governance.organs.permission_matrix import (
    ActionType,
    Effect,
    Permission,
    PermissionConflict,
    PermissionMatrix,
    RoleInheritance,
)
from organs.D_Governance.organs.retrospective import (
    RetrospectiveEngine,
    RetrospectiveEntry,
)

__all__ = [
    # Existing
    "CognitiveLoop",
    "CognitiveLoopPhase",
    "LoopIteration",
    "RetrospectiveEngine",
    "RetrospectiveEntry",
    # New: GovernanceEngine
    "GovernanceEngine",
    "GovernancePolicy",
    "PolicyType",
    "PolicyStatus",
    "Priority",
    "ConflictResolution",
    # New: ConsensusMechanism
    "ConsensusMechanism",
    "ConsensusProposal",
    "ProposalStatus",
    "VoteTally",
    "VoteType",
    # New: PermissionMatrix
    "PermissionMatrix",
    "Permission",
    "RoleInheritance",
    "Effect",
    "ActionType",
    "PermissionConflict",
    # New: AuditTrail
    "AuditTrail",
    "AuditEntry",
    "OperationType",
    "AuditSeverity",
    "ComplianceReport",
    # New: AutoExecutor
    "AutoExecutor",
    "AutoTrigger",
    "AutoExecution",
    "ExecutionResult",
]
