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

"""D-Governance: B-OS meta-governance capability domain."""


# audit/
from organs.D_Governance.organs.audit.audit_query import (
    AuditEvent,
    AuditQueryEngine,
)
from organs.D_Governance.organs.audit.audit_trail import (
    AuditEntry,
    AuditSeverity,
    AuditTrail,
    ComplianceReport,
    OperationType,
)
from organs.D_Governance.organs.audit.reasoning_chain_auditor import (
    AuditEntry as ReasoningAuditEntry,
)
from organs.D_Governance.organs.audit.reasoning_chain_auditor import (
    ReasoningChainAuditor,
)
from organs.D_Governance.organs.cognitive.cognition_loop_bridge import (
    CognitionLoopBridge,
    CognitionLoopRecord,
)

# cognitive/
from organs.D_Governance.organs.cognitive.cognitive_loop import (
    CognitiveLoop,
    CognitiveLoopPhase,
    LoopIteration,
)
from organs.D_Governance.organs.cognitive.rl_cognitive_loop import (
    RLAction,
    RLCognitiveLoop,
    RLExperience,
    RLState,
)
from organs.D_Governance.organs.cognitive.self_contained_cognitive_loop import (
    LoopIteration as SelfLoopIteration,
)
from organs.D_Governance.organs.cognitive.self_contained_cognitive_loop import (
    SelfContainedCognitiveLoop,
    ThinkingMode,
    ThinkingPath,
    ThinkingStep,
)

# compliance/
from organs.D_Governance.organs.compliance.permission_matrix import (
    ActionType as PermActionType,
)
from organs.D_Governance.organs.compliance.permission_matrix import (
    Effect,
    Permission,
    PermissionConflict,
    PermissionMatrix,
    PermissionRule,
    RoleDefinition,
    RoleInheritance,
)
from organs.D_Governance.organs.compliance.policy_registry import (
    Policy,
    PolicyEvalResult,
    PolicyRegistry,
)
from organs.D_Governance.organs.compliance.risk_classifier import (
    ClassificationResult,
    RiskClassifier,
    RiskFactor,
)

# evolution/
from organs.D_Governance.organs.evolution.evolution_metrics import (
    EvolutionMetrics,
    EvolutionSnapshot,
)
from organs.D_Governance.organs.execution.action_rollback import (
    ActionRecord,
    ActionStatus,
    ActionType,
    RollbackManager,
    RollbackResult,
)

# execution/
from organs.D_Governance.organs.execution.execution_strategy import (
    AgileSprintStrategy,
    DebateCouncilStrategy,
    ExecutionConfig,
    ExecutionPlan,
    ExecutionStrategy,
    HarnessEvaluationStrategy,
    OrgForm,
    ParallelWorkstreamStrategy,
    StrategyContext,
    StrategyMode,
    StrategyResult,
    StrategySelector,
    StrategyType,
    SwarmStrategy,
    WaterfallStrategy,
)
from organs.D_Governance.organs.execution.rollback_decision_gates import (
    RollbackDecision,
    RollbackDecisionGates,
    RollbackGate,
)
from organs.D_Governance.organs.execution.workflow_engine import (
    GateReview,
    PhaseContext,
    WorkflowEngine,
    WorkflowPhase,
    WorkflowStatus,
)
from organs.D_Governance.organs.execution.workflow_engine import (
    Retrospective as WorkflowRetrospective,
)
from organs.D_Governance.organs.execution.workflow_engine import (
    WorkstreamSpec as WFWorkstreamSpec,
)

# governance/ai/
from organs.D_Governance.organs.governance.ai.thinking_paths import (
    ThinkingMode as TPThinkingMode,
)
from organs.D_Governance.organs.governance.ai.thinking_paths import (
    ThinkingPath as TPThinkingPath,
)
from organs.D_Governance.organs.governance.ai.thinking_paths import (
    ThinkingPathLibrary,
)
from organs.D_Governance.organs.governance.ai.thinking_paths import (
    ThinkingStep as TPThinkingStep,
)

# governance/collaboration/
from organs.D_Governance.organs.governance.collaboration.collab_protocol import (
    ADRRecord as CollabADRRecord,
)
from organs.D_Governance.organs.governance.collaboration.collab_protocol import (
    CollabArtifact,
    CollabProtocolRegistry,
    PhaseGateReview,
    PhaseHandoffProtocol,
    PhaseRetrospective,
    PrincipleExtractionProtocol,
    ProtocolStatus,
    ProtocolType,
    RetrospectiveProtocol,
    WorkstreamHandshakeProtocol,
)
from organs.D_Governance.organs.governance.collaboration.collective_mind import (
    DeliberationOutcome,
    DeliberationSession,
    EmergentInsight,
    EmergentIntelligence,
    FederatedRound,
    MultiTwinDeliberation,
    Proposal,
    SessionStatus,
    Vote,
)
from organs.D_Governance.organs.governance.collaboration.collective_mind import (
    FederatedLearning as CollectiveFederatedLearning,
)
from organs.D_Governance.organs.governance.collaboration.collective_mind import (
    VoteType as CMVoteType,
)

# governance/compliance/
from organs.D_Governance.organs.governance.compliance.capability_standardization import (
    CapabilityStandard,
    CapabilityStandardization,
    ComplianceResult,
)
from organs.D_Governance.organs.governance.compliance.ethical_governance import (
    AccountabilityTracker,
    EthicalGovernance,
    EthicalReview,
    FairnessMetric,
    FairnessReport,
    TransparencyEngine,
)
from organs.D_Governance.organs.governance.compliance.governance_observability_bridge import (
    AuditLogger,
    GovernanceEscalationRecord,
    GovernanceObservabilityBridge,
)
from organs.D_Governance.organs.governance.consensus.ai_assisted_committee import (
    AIAssistedCommittee,
    ProposalAnalysis,
    VoteRecommendation,
)
from organs.D_Governance.organs.governance.consensus.committee import (
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    DeliberationItem,
    DeliberationResult,
    RoleType,
)
from organs.D_Governance.organs.governance.consensus.committee_hall import (
    RFC,
    CommitteeHall,
    DecisionMode,
    RFCStatus,
)

# governance/consensus/
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    ConsensusMechanism as ConsensusMechanism2,
)
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    ConsensusProposal as ConsensusProposal2,
)
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    DecisionResult,
    DecisionStatus,
)
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    VoteTally as VoteTally2,
)
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    VoteType as VoteType2,
)

# governance/consolidation/
from organs.D_Governance.organs.governance.consolidation.consolidation_state_machine import (
    ConsolidationItem,
    ConsolidationState,
    ConsolidationStateMachine,
)

# governance/core/
from organs.D_Governance.organs.governance.core.governance_engine import (
    ConflictResolution,
    GovernanceEngine,
    GovernancePolicy,
    PolicyStatus,
    PolicyType,
    Priority,
)

# governance/delivery/
from organs.D_Governance.organs.governance.delivery.delivery_loop_bridge import (
    DeliveryLoopBridge,
    DeliveryLoopRecord,
    RewardDistributor,
)

# governance/emergency/
from organs.D_Governance.organs.governance.emergency.auto_executor import (
    AutoExecution,
    AutoExecutor,
    AutoTrigger,
    ExecutionResult,
    ExecutionStatus,
    TriggerCondition,
    TriggerType,
)
from organs.D_Governance.organs.governance.emergency.emergency_stop import (
    EmergencyStop,
    StopEvent,
    StopStatus,
)
from organs.D_Governance.organs.governance.emergency.human_in_the_loop import (
    ConfirmationRequest,
    HITLStatus,
    HumanInTheLoop,
)

# governance/federation/
from organs.D_Governance.organs.governance.federation.family_hive import (
    AccessLevel,
    CrossTwinMemory,
    DelegationChain,
    DelegationChainManager,
    FamilyHiveNetwork,
    FamilyHiveNode,
    TrustLevel,
)
from organs.D_Governance.organs.governance.federation.federated_learning import (
    DifferentialPrivacy,
    FederatedLearningPlatform,
    FLRole,
    GlobalModel,
    ModelUpdate,
    SecureAggregation,
)
from organs.D_Governance.organs.governance.federation.identity_federation_bridge import (
    FederatedIdentity,
    IdentityFederationBridge,
)

# governance/incentive/
from organs.D_Governance.organs.governance.incentive.incentive_alignment import (
    AlignmentScore,
    Incentive,
    IncentiveAlignmentEngine,
)
from organs.D_Governance.organs.governance.review.competency_tracker import (
    CompetencyLevel,
    CompetencyRecord,
    CompetencyTracker,
)
from organs.D_Governance.organs.governance.review.decision_receipt import (
    DecisionReceipt,
    DecisionReceiptManager,
)

# governance/review/
from organs.D_Governance.organs.governance.review.review_pipeline import (
    Review,
    ReviewPipeline,
    ReviewStage,
)
from organs.D_Governance.organs.governance.review.rfc_promotion_orchestrator import (
    RFCPromotionOrchestrator,
)
from organs.D_Governance.organs.governance.review.user_veto import (
    UserVeto,
    VetoableAction,
    VetoEntry,
    VetoStatus,
)
from organs.D_Governance.organs.lifecycle.cycle_runner import (
    CycleRunner,
    GateReviewResult,
)

# lifecycle/
from organs.D_Governance.organs.lifecycle.phase_manager import (
    GateCriteria,
    Milestone,
    PhaseManager,
    PhasePlan,
    PhaseStatus,
    ProjectPhase,
    WorkstreamSpec,
    WorkstreamStatus,
)
from organs.D_Governance.organs.lifecycle.rfc_lifecycle_manager import (
    RFC as LifecycleRFC,
)
from organs.D_Governance.organs.lifecycle.rfc_lifecycle_manager import (
    RFCLifecycleManager,
    RFCState,
)
from organs.D_Governance.organs.registry.adr_storage import (
    ADRRecord,
    SQLiteADRStorage,
)

# registry/
from organs.D_Governance.organs.registry.harvest_scheduler import (
    HarvestEntry,
    HarvestScheduler,
    KnowledgeFreshness,
)
from organs.D_Governance.organs.retrospective.decision_journal import (
    DecisionEntry,
    DecisionJournal,
)

# retrospective/
from organs.D_Governance.organs.retrospective.retrospective import (
    RetrospectiveEngine,
    RetrospectiveEntry,
)
from organs.D_Governance.organs.retrospective.retrospective_automation import (
    RetroItem,
    Retrospective,
    RetrospectiveAutomation,
)
from organs.D_Governance.organs.role.dynamic_role_assigner import (
    DynamicRoleAssigner,
    RoleAssignment,
)
from organs.D_Governance.organs.role.role_hot_swap import (
    BindingRecord,
    BindingResult,
    HistoryEntry,
    RoleHotSwap,
)

# role/
from organs.D_Governance.organs.role.role_rbac import (
    AccessDecision,
    RolePermissionSet,
    RoleRBAC,
)
from organs.D_Governance.organs.role.role_rbac import (
    AuditEntry as RoleAuditEntry,
)
from organs.D_Governance.organs.role.role_rbac import (
    Permission as RolePermission,
)
from organs.D_Governance.organs.role.role_slo_registry import (
    RoleSLO,
    RoleSLORegistry,
    RoleSLOViolation,
)
from organs.D_Governance.organs.voting.approval_escalation_matrix import (
    EscalationMatrix,
    EscalationRule,
)

# voting/
from organs.D_Governance.organs.voting.approval_queue import (
    ApprovalItem,
    ApprovalQueue,
    ApprovalResult,
    RiskLevel,
)
from organs.D_Governance.organs.voting.approval_router import (
    ApprovalRequest,
    ApprovalRouter,
    Decision,
)
from organs.D_Governance.organs.voting.approval_router import (
    ApprovalResult as RouterApprovalResult,
)
from organs.D_Governance.organs.voting.voting_framework import (
    Ballot,
    VoteType,
    VotingFramework,
)
from organs.D_Governance.organs.voting.voting_framework import (
    Vote as FrameworkVote,
)

__all__ = [
    # audit
    "AuditEvent",
    "AuditQueryEngine",
    "AuditTrail",
    "AuditEntry",
    "AuditSeverity",
    "ComplianceReport",
    "OperationType",
    "ReasoningAuditEntry",
    "ReasoningChainAuditor",
    # cognitive
    "CognitionLoopBridge",
    "CognitionLoopRecord",
    "CognitiveLoop",
    "CognitiveLoopPhase",
    "LoopIteration",
    "RLAction",
    "RLCognitiveLoop",
    "RLExperience",
    "RLState",
    "SelfContainedCognitiveLoop",
    "SelfLoopIteration",
    "ThinkingMode",
    "ThinkingPath",
    "ThinkingStep",
    # compliance
    "ClassificationResult",
    "Effect",
    "PermActionType",
    "Permission",
    "PermissionConflict",
    "PermissionMatrix",
    "PermissionRule",
    "Policy",
    "PolicyEvalResult",
    "PolicyRegistry",
    "RiskClassifier",
    "RiskFactor",
    "RoleDefinition",
    "RoleInheritance",
    # evolution
    "EvolutionMetrics",
    "EvolutionSnapshot",
    # execution
    "ActionRecord",
    "ActionStatus",
    "ActionType",
    "AgileSprintStrategy",
    "DebateCouncilStrategy",
    "ExecutionConfig",
    "ExecutionPlan",
    "ExecutionStrategy",
    "GateReview",
    "HarnessEvaluationStrategy",
    "OrgForm",
    "ParallelWorkstreamStrategy",
    "PhaseContext",
    "RollbackDecision",
    "RollbackDecisionGates",
    "RollbackGate",
    "RollbackManager",
    "RollbackResult",
    "StrategyContext",
    "StrategyMode",
    "StrategyResult",
    "StrategySelector",
    "StrategyType",
    "SwarmStrategy",
    "WFWorkstreamSpec",
    "WaterfallStrategy",
    "WorkflowEngine",
    "WorkflowPhase",
    "WorkflowRetrospective",
    "WorkflowStatus",
    # governance/ai
    "TPThinkingMode",
    "TPThinkingPath",
    "TPThinkingStep",
    "ThinkingPathLibrary",
    # governance/collaboration
    "CMVoteType",
    "CollabADRRecord",
    "CollabArtifact",
    "CollabProtocolRegistry",
    "CollectiveFederatedLearning",
    "DeliberationOutcome",
    "DeliberationSession",
    "EmergentInsight",
    "EmergentIntelligence",
    "FederatedRound",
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
    "WorkstreamHandshakeProtocol",
    # governance/compliance
    "AccountabilityTracker",
    "AuditLogger",
    "CapabilityStandard",
    "CapabilityStandardization",
    "ComplianceResult",
    "EthicalGovernance",
    "EthicalReview",
    "FairnessMetric",
    "FairnessReport",
    "GovernanceEscalationRecord",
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
    "ConsensusMechanism2",
    "ConsensusProposal2",
    "DecisionAuthority",
    "DecisionMode",
    "DecisionResult",
    "DecisionStatus",
    "DeliberationItem",
    "DeliberationResult",
    "ProposalAnalysis",
    "RFC",
    "RFCStatus",
    "RoleType",
    "VoteRecommendation",
    "VoteTally2",
    "VoteType2",
    # governance/consolidation
    "ConsolidationItem",
    "ConsolidationState",
    "ConsolidationStateMachine",
    # governance/core
    "ConflictResolution",
    "GovernanceEngine",
    "GovernancePolicy",
    "PolicyStatus",
    "PolicyType",
    "Priority",
    # governance/delivery
    "DeliveryLoopBridge",
    "DeliveryLoopRecord",
    "RewardDistributor",
    # governance/emergency
    "AutoExecution",
    "AutoExecutor",
    "AutoTrigger",
    "ConfirmationRequest",
    "EmergencyStop",
    "ExecutionResult",
    "ExecutionStatus",
    "HITLStatus",
    "HumanInTheLoop",
    "StopEvent",
    "StopStatus",
    "TriggerCondition",
    "TriggerType",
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
    "AlignmentScore",
    "Incentive",
    "IncentiveAlignmentEngine",
    # governance/review
    "CompetencyLevel",
    "CompetencyRecord",
    "CompetencyTracker",
    "DecisionReceipt",
    "DecisionReceiptManager",
    "RFCPromotionOrchestrator",
    "Review",
    "ReviewPipeline",
    "ReviewStage",
    "UserVeto",
    "VetoEntry",
    "VetoStatus",
    "VetoableAction",
    # lifecycle
    "CycleRunner",
    "GateCriteria",
    "GateReviewResult",
    "LifecycleRFC",
    "Milestone",
    "PhaseManager",
    "PhasePlan",
    "PhaseStatus",
    "ProjectPhase",
    "RFCLifecycleManager",
    "RFCState",
    "WorkstreamSpec",
    "WorkstreamStatus",
    # registry
    "ADRRecord",
    "HarvestEntry",
    "HarvestScheduler",
    "KnowledgeFreshness",
    "SQLiteADRStorage",
    # retrospective
    "DecisionEntry",
    "DecisionJournal",
    "RetroItem",
    "Retrospective",
    "RetrospectiveAutomation",
    "RetrospectiveEngine",
    "RetrospectiveEntry",
    # role
    "AccessDecision",
    "BindingRecord",
    "BindingResult",
    "DynamicRoleAssigner",
    "HistoryEntry",
    "RoleAssignment",
    "RoleAuditEntry",
    "RoleHotSwap",
    "RolePermission",
    "RolePermissionSet",
    "RoleRBAC",
    "RoleSLO",
    "RoleSLORegistry",
    "RoleSLOViolation",
    # voting
    "ApprovalItem",
    "ApprovalQueue",
    "ApprovalRequest",
    "ApprovalResult",
    "ApprovalRouter",
    "Ballot",
    "Decision",
    "EscalationMatrix",
    "EscalationRule",
    "FrameworkVote",
    "RiskLevel",
    "RouterApprovalResult",
    "Vote",
    "VoteType",
    "VotingFramework",
]
