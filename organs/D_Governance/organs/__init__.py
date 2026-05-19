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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""D-Governance organs — all governance and workflow primitives (SSOT)."""


# audit/
from .audit.audit_query import AuditEvent, AuditQueryEngine
from .audit.audit_trail import (
    AuditEntry,
    AuditSeverity,
    AuditTrail,
    ChangeDelta,
    ComplianceReport,
    DecisionResult,
    DecisionStatus,
    OperationType,
)
from .audit.reasoning_chain_auditor import AuditEntry as ReasoningAuditEntry
from .audit.reasoning_chain_auditor import ReasoningChainAuditor

# cognitive/
from .cognitive.cognition_loop_bridge import CognitionLoopBridge
from .cognitive.cognitive_loop import CognitiveLoop
from .cognitive.rl_cognitive_loop import RLCognitiveLoop
from .cognitive.self_contained_cognitive_loop import SelfContainedCognitiveLoop

# compliance/
from .compliance.permission_matrix import PermissionMatrix
from .compliance.policy_registry import PolicyRegistry
from .compliance.risk_classifier import RiskClassifier

# evolution/
from .evolution.evolution_metrics import EvolutionMetrics, EvolutionSnapshot

# execution/
from .execution.action_rollback import (
    ActionRecord,
    ActionStatus,
    ActionType,
    RollbackManager,
    RollbackResult,
)
from .execution.execution_strategy import ExecutionStrategy
from .execution.rollback_decision_gates import RollbackDecisionGates
from .execution.workflow_engine import WorkflowEngine

# governance/ai/
from .governance.ai.thinking_paths import (
    ThinkingMode,
    ThinkingPath,
    ThinkingPathLibrary,
    ThinkingStep,
)

# governance/collaboration/
from .governance.collaboration.collab_protocol import (
    ADRRecord as CollabADRRecord,
)
from .governance.collaboration.collab_protocol import (
    ChecklistItem,
    CollabArtifact,
    CollabProtocolRegistry,
    GateReviewProtocol,
    PhaseGateReview,
    PhaseHandoffProtocol,
    PhaseRetrospective,
    PrincipleExtractionProtocol,
    ProtocolStatus,
    ProtocolType,
    RetrospectiveProtocol,
    WorkstreamHandshakeProtocol,
)
from .governance.collaboration.collective_mind import (
    ConsensusMode,
    DeliberationOutcome,
    DeliberationSession,
    EmergentInsight,
    EmergentIntelligence,
    FederatedRound,
    MultiTwinDeliberation,
    Proposal,
    SessionStatus,
    Vote,
    VoteType,
)
from .governance.collaboration.collective_mind import (
    FederatedLearning as FederatedDeliberation,
)

# governance/compliance/
from .governance.compliance.capability_standardization import CapabilityStandardization
from .governance.compliance.ethical_governance import (
    AccountabilityTracker,
    EthicalGovernance,
    EthicalReview,
    FairnessMetric,
    FairnessReport,
    TransparencyEngine,
)
from .governance.compliance.governance_observability_bridge import GovernanceObservabilityBridge

# governance/consensus/
from .governance.consensus.ai_assisted_committee import AIAssistedCommittee
from .governance.consensus.committee import (
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    DeliberationItem,
    DeliberationResult,
    RoleType,
)
from .governance.consensus.committee_hall import CommitteeHall
from .governance.consensus.consensus_mechanism import ConsensusMechanism

# governance/consolidation/
from .governance.consolidation.consolidation_state_machine import (
    ConsolidationItem,
    ConsolidationState,
    ConsolidationStateMachine,
)

# governance/core/
from .governance.core.governance_engine import GovernanceEngine

# governance/delivery/
from .governance.delivery.delivery_loop_bridge import DeliveryLoopBridge
from .governance.emergency.auto_executor import (
    AutoExecution,
    AutoExecutor,
    AutoTrigger,
    ExecutionResult,
    ExecutionStatus,
    TriggerCondition,
    TriggerType,
)

# governance/emergency/
from .governance.emergency.emergency_stop import EmergencyStop, StopEvent, StopStatus
from .governance.emergency.human_in_the_loop import (
    ConfirmationRequest,
    HITLStatus,
    HumanInTheLoop,
)

# governance/federation/
from .governance.federation.family_hive import (
    AccessLevel,
    CrossTwinMemory,
    DelegationChain,
    DelegationChainManager,
    FamilyHiveNetwork,
    FamilyHiveNode,
    TrustLevel,
)
from .governance.federation.federated_learning import (
    DifferentialPrivacy,
    FederatedLearningPlatform,
    FLRole,
    GlobalModel,
    ModelUpdate,
    SecureAggregation,
)
from .governance.federation.identity_federation_bridge import (
    FederatedIdentity,
    IdentityFederationBridge,
)

# governance/incentive/
from .governance.incentive.incentive_alignment import IncentiveAlignmentEngine
from .governance.review.competency_tracker import (
    CompetencyLevel,
    CompetencyRecord,
    CompetencyTracker,
)
from .governance.review.decision_receipt import DecisionReceipt, DecisionReceiptManager

# governance/review/
from .governance.review.review_pipeline import ReviewPipeline, ReviewStage
from .governance.review.rfc_promotion_orchestrator import RFCPromotionOrchestrator
from .governance.review.user_veto import UserVeto, VetoableAction, VetoEntry, VetoStatus

# governance/routes/ (already well-organized)
from .governance.routes.approval import ApprovalRouter as ApprovalRouterRoute
from .governance.routes.committee import CommitteeRouter as CommitteeRouterRoute
from .governance.routes.emergency import EmergencyRouter as EmergencyRouterRoute
from .governance.routes.evolution import EvolutionRouter as EvolutionRouterRoute
from .governance.routes.hive import HiveRouter as HiveRouterRoute
from .governance.routes.registry import register_governance_routes as register_routes
from .governance.routes.veto import VetoRouter as VetoRouterRoute
from .governance.routes.xai import XAIRouter as XAIRouterRoute

# lifecycle/
from .lifecycle.cycle_runner import CycleRunner
from .lifecycle.phase_manager import PhaseManager
from .lifecycle.rfc_lifecycle_manager import RFCLifecycleManager

# registry/
from .registry.adr_storage import ADRRecord, SQLiteADRStorage
from .registry.harvest_scheduler import HarvestScheduler

# retrospective/
from .retrospective.decision_journal import DecisionJournal
from .retrospective.retrospective import RetrospectiveEngine, RetrospectiveEntry
from .retrospective.retrospective_automation import Retrospective, RetrospectiveAutomation

# role/
from .role.dynamic_role_assigner import DynamicRoleAssigner
from .role.role_hot_swap import RoleHotSwap
from .role.role_rbac import RoleRBAC
from .role.role_slo_registry import RoleSLORegistry

# uri/
from .uri.uri_registrar import register_governance_routes

# voting/
from .voting.approval_escalation_matrix import EscalationMatrix
from .voting.approval_queue import ApprovalItem, ApprovalQueue, ApprovalResult, RiskLevel
from .voting.approval_router import ApprovalRequest, ApprovalRouter, Decision
from .voting.approval_router import ApprovalResult as RouterApprovalResult
from .voting.voting_framework import VotingFramework

# xai/
from .xai.xai_framework import XAIFramework

__all__ = [
    # audit
    "AuditEntry",
    "AuditEvent",
    "AuditQueryEngine",
    "AuditSeverity",
    "AuditTrail",
    "ChangeDelta",
    "ComplianceReport",
    "DecisionResult",
    "DecisionStatus",
    "OperationType",
    "ReasoningAuditEntry",
    "ReasoningChainAuditor",
    # cognitive
    "CognitionLoopBridge",
    "CognitiveLoop",
    "RLCognitiveLoop",
    "SelfContainedCognitiveLoop",
    # compliance
    "PermissionMatrix",
    "PolicyRegistry",
    "RiskClassifier",
    # evolution
    "EvolutionMetrics",
    "EvolutionSnapshot",
    # execution
    "ActionRecord",
    "ActionStatus",
    "ActionType",
    "ExecutionStrategy",
    "RollbackDecisionGates",
    "RollbackManager",
    "RollbackResult",
    "WorkflowEngine",
    # governance/ai
    "ThinkingMode",
    "ThinkingPath",
    "ThinkingPathLibrary",
    "ThinkingStep",
    # governance/collaboration
    "ChecklistItem",
    "CollabADRRecord",
    "CollabArtifact",
    "CollabProtocolRegistry",
    "ConsensusMode",
    "DeliberationOutcome",
    "DeliberationSession",
    "EmergentInsight",
    "EmergentIntelligence",
    "FederatedDeliberation",
    "FederatedRound",
    "GateReviewProtocol",
    "MultiTwinDeliberation",
    "PhaseGateReview",
    "PhaseHandoffProtocol",
    "PhaseRetrospective",
    "PrincipleExtractionProtocol",
    "Proposal",
    "ProtocolStatus",
    "ProtocolType",
    "RetrospectiveProtocol",
    "SessionStatus",
    "Vote",
    "VoteType",
    "WorkstreamHandshakeProtocol",
    # governance/compliance
    "AccountabilityTracker",
    "CapabilityStandardization",
    "EthicalGovernance",
    "EthicalReview",
    "FairnessMetric",
    "FairnessReport",
    "GovernanceObservabilityBridge",
    "TransparencyEngine",
    # governance/consensus
    "AIAssistedCommittee",
    "Committee",
    "CommitteeCharter",
    "CommitteeFactory",
    "CommitteeHall",
    "CommitteeRole",
    "ConsensusMechanism",
    "DecisionAuthority",
    "DeliberationItem",
    "DeliberationResult",
    "RoleType",
    # governance/consolidation
    "ConsolidationItem",
    "ConsolidationState",
    "ConsolidationStateMachine",
    # governance/core
    "GovernanceEngine",
    # governance/delivery
    "AutoExecution",
    "AutoExecutor",
    "AutoTrigger",
    "DeliveryLoopBridge",
    "ExecutionResult",
    "ExecutionStatus",
    "TriggerCondition",
    "TriggerType",
    # governance/emergency
    "ConfirmationRequest",
    "EmergencyStop",
    "HITLStatus",
    "HumanInTheLoop",
    "StopEvent",
    "StopStatus",
    # governance/federation
    "AccessLevel",
    "CrossTwinMemory",
    "DelegationChain",
    "DelegationChainManager",
    "DifferentialPrivacy",
    "FLRole",
    "FamilyHiveNetwork",
    "FamilyHiveNode",
    "FederatedIdentity",
    "FederatedLearningPlatform",
    "GlobalModel",
    "IdentityFederationBridge",
    "ModelUpdate",
    "SecureAggregation",
    "TrustLevel",
    # governance/incentive
    "IncentiveAlignmentEngine",
    # governance/review
    "CompetencyLevel",
    "CompetencyRecord",
    "CompetencyTracker",
    "DecisionReceipt",
    "DecisionReceiptManager",
    "RFCPromotionOrchestrator",
    "ReviewPipeline",
    "ReviewStage",
    "UserVeto",
    "VetoEntry",
    "VetoStatus",
    "VetoableAction",
    # governance/routes
    "ApprovalRouterRoute",
    "CommitteeRouterRoute",
    "EmergencyRouterRoute",
    "EvolutionRouterRoute",
    "HiveRouterRoute",
    "VetoRouterRoute",
    "XAIRouterRoute",
    "register_routes",
    # lifecycle
    "CycleRunner",
    "PhaseManager",
    "RFCLifecycleManager",
    # registry
    "ADRRecord",
    "HarvestScheduler",
    "SQLiteADRStorage",
    # retrospective
    "DecisionJournal",
    "Retrospective",
    "RetrospectiveAutomation",
    "RetrospectiveEngine",
    "RetrospectiveEntry",
    # role
    "DynamicRoleAssigner",
    "RoleHotSwap",
    "RoleRBAC",
    "RoleSLORegistry",
    # uri
    "register_governance_routes",
    # voting
    "ApprovalItem",
    "ApprovalQueue",
    "ApprovalRequest",
    "ApprovalResult",
    "ApprovalRouter",
    "Decision",
    "EscalationMatrix",
    "RiskLevel",
    "RouterApprovalResult",
    "VotingFramework",
    # xai
    "XAIFramework",
]
