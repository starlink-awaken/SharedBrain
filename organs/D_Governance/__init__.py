"""D-Governance: B-OS meta-governance capability domain."""

from __future__ import annotations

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
    ReasoningChainAuditor,
)

# voting/
from organs.D_Governance.organs.voting.approval_queue import (
    ApprovalItem,
    ApprovalQueue,
    ApprovalResult,
    RiskLevel,
)
from organs.D_Governance.organs.voting.approval_escalation_matrix import (
    EscalationMatrix,
    EscalationRule,
)
from organs.D_Governance.organs.voting.approval_router import (
    ApprovalRequest,
    Decision,
    ApprovalResult as ApprovalResult2,
    ApprovalRouter,
)
from organs.D_Governance.organs.voting.voting_framework import (
    Ballot,
    Vote,
    VoteType,
    VotingFramework,
)

# cognitive/
from organs.D_Governance.organs.cognitive.cognitive_loop import (
    CognitiveLoop,
    CognitiveLoopPhase,
    LoopIteration,
)
from organs.D_Governance.organs.cognitive.cognition_loop_bridge import (
    CognitionLoopBridge,
    CognitionLoopRecord,
)
from organs.D_Governance.organs.cognitive.rl_cognitive_loop import (
    RLAction,
    RLExperience,
    RLCognitiveLoop,
    RLState,
)
from organs.D_Governance.organs.cognitive.self_contained_cognitive_loop import (
    LoopIteration as SelfLoopIteration,
    SelfContainedCognitiveLoop,
    ThinkingMode,
    ThinkingPath,
    ThinkingStep,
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
from organs.D_Governance.organs.lifecycle.cycle_runner import (
    CycleRunner,
    GateReviewResult,
)
from organs.D_Governance.organs.lifecycle.rfc_lifecycle_manager import (
    RFC,
    RFCLifecycleManager,
    RFCState,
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
    Retrospective as WorkflowRetrospective,
    WorkflowEngine,
    WorkflowPhase,
    WorkflowStatus,
    WorkstreamSpec as WFWorkstreamSpec,
)
from organs.D_Governance.organs.execution.action_rollback import (
    ActionRecord,
    ActionStatus,
    ActionType,
    RollbackManager,
    RollbackResult,
)

# compliance/
from organs.D_Governance.organs.compliance.permission_matrix import (
    ActionType as PermActionType,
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

# retrospective/
from organs.D_Governance.organs.retrospective.retrospective import (
    RetrospectiveEngine,
    RetrospectiveEntry,
)
from organs.D_Governance.organs.retrospective.decision_journal import (
    DecisionEntry,
    DecisionJournal,
)
from organs.D_Governance.organs.retrospective.retrospective_automation import (
    RetroItem,
    Retrospective,
    RetrospectiveAutomation,
)

# evolution/
from organs.D_Governance.organs.evolution.evolution_metrics import (
    EvolutionMetrics,
    EvolutionSnapshot,
)

# role/
from organs.D_Governance.organs.role.role_rbac import (
    AccessDecision,
    AuditEntry as RoleAuditEntry,
    Permission as RolePermission,
    RolePermissionSet,
    RoleRBAC,
)
from organs.D_Governance.organs.role.role_slo_registry import (
    RoleSLO,
    RoleSLOViolation,
    RoleSLORegistry,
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

# governance/core/
from organs.D_Governance.organs.governance.core.governance_engine import (
    ConflictResolution,
    GovernanceEngine,
    GovernancePolicy,
    PolicyStatus,
    PolicyType,
    Priority,
)

# governance/consensus/
from organs.D_Governance.organs.governance.consensus.consensus_mechanism import (
    ConsensusMechanism as ConsensusMechanism2,
    ConsensusProposal as ConsensusProposal2,
    DecisionResult,
    DecisionStatus,
    VoteTally as VoteTally2,
    VoteType as VoteType2,
)
from organs.D_Governance.organs.governance.consensus.committee import (
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DeliberationItem,
    DeliberationResult,
    DecisionAuthority,
    RoleType,
)
from organs.D_Governance.organs.governance.consensus.committee_hall import (
    CommitteeHall,
    DecisionMode,
    RFC,
    RFCStatus,
)
from organs.D_Governance.organs.governance.consensus.ai_assisted_committee import (
    AIAssistedCommittee,
    ProposalAnalysis,
    VoteRecommendation,
)

# governance/collaboration/
from organs.D_Governance.organs.governance.collaboration.collab_protocol import (
    ADRRecord as CollabADRRecord,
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
    FederatedLearning as CollectiveFederatedLearning,
    FederatedRound,
    MultiTwinDeliberation,
    Proposal,
    SessionStatus,
    Vote,
    VoteType as CMVoteType,
)

# governance/emergency/
from organs.D_Governance.organs.governance.emergency.auto_executor import (
    AutoExecutor,
    AutoExecution,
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
    FLRole,
    FederatedLearningPlatform,
    GlobalModel,
    ModelUpdate,
    SecureAggregation,
)
from organs.D_Governance.organs.governance.federation.identity_federation_bridge import (
    FederatedIdentity,
    IdentityFederationBridge,
)

# governance/compliance/
from organs.D_Governance.organs.governance.compliance.capability_standardization import (
    CapabilityStandard,
    CapabilityStandardization,
    ComplianceResult,
)
from organs.D_Governance.organs.governance.compliance.governance_observability_bridge import (
    AuditLogger,
    GovernanceEscalationRecord,
    GovernanceObservabilityBridge,
)
from organs.D_Governance.organs.governance.compliance.ethical_governance import (
    AccountabilityTracker,
    EthicalGovernance,
    EthicalReview,
    FairnessMetric,
    FairnessReport,
    TransparencyEngine,
)

# governance/incentive/
from organs.D_Governance.organs.governance.incentive.incentive_alignment import (
    AlignmentScore,
    Incentive,
    IncentiveAlignmentEngine,
)

# governance/delivery/
from organs.D_Governance.organs.governance.delivery.delivery_loop_bridge import (
    DeliveryLoopBridge,
    DeliveryLoopRecord,
    RewardDistributor,
)

# governance/consolidation/
from organs.D_Governance.organs.governance.consolidation.consolidation_state_machine import (
    ConsolidationItem,
    ConsolidationState,
    ConsolidationStateMachine,
)

# governance/review/
from organs.D_Governance.organs.governance.review.review_pipeline import (
    Review,
    ReviewPipeline,
    ReviewStage,
)
from organs.D_Governance.organs.governance.review.decision_receipt import (
    DecisionReceipt,
    DecisionReceiptManager,
)
from organs.D_Governance.organs.governance.review.competency_tracker import (
    CompetencyLevel,
    CompetencyRecord,
    CompetencyTracker,
)
from organs.D_Governance.organs.governance.review.rfc_promotion_orchestrator import (
    RFCPromotionOrchestrator,
)
from organs.D_Governance.organs.governance.review.user_veto import (
    UserVeto,
    VetoEntry,
    VetoStatus,
    VetoableAction,
)

# governance/ai/
from organs.D_Governance.organs.governance.ai.thinking_paths import (
    ThinkingMode as TPThinkingMode,
    ThinkingPath,
    ThinkingPathLibrary,
    ThinkingStep,
)

# registry/
from organs.D_Governance.organs.registry.harvest_scheduler import (
    HarvestEntry,
    HarvestScheduler,
    KnowledgeFreshness,
)
from organs.D_Governance.organs.registry.adr_storage import (
    ADRRecord,
    SQLiteADRStorage,
)

__all__ = [
    # audit
    "AuditEvent",
    "AuditQueryEngine",
    "AuditTrail",
    "AuditEntry",
    "OperationType",
    "AuditSeverity",
    "ComplianceReport",
    "ReasoningChainAuditor",
    # voting
    "ApprovalRouter",
    "ApprovalRequest",
    "Decision",
    "ApprovalQueue",
    "ApprovalItem",
    "ApprovalResult",
    "RiskLevel",
    "VotingFramework",
    "VoteType",
    "Ballot",
    "Vote",
    "EscalationMatrix",
    "EscalationRule",
    # cognitive
    "CognitiveLoop",
    "CognitiveLoopPhase",
    "LoopIteration",
    "CognitionLoopBridge",
    "RLCognitiveLoop",
    "SelfContainedCognitiveLoop",
    "ThinkingMode",
    "ThinkingPath",
    "ThinkingStep",
    # lifecycle
    "PhaseManager",
    "PhaseStatus",
    "PhasePlan",
    "ProjectPhase",
    "Milestone",
    "GateCriteria",
    "WorkstreamSpec",
    "WorkstreamStatus",
    "CycleRunner",
    "GateReviewResult",
    "RFCLifecycleManager",
    "RFC",
    "RFCState",
    # execution
    "ExecutionStrategy",
    "StrategyContext",
    "StrategyResult",
    "WorkflowEngine",
    "WorkflowPhase",
    "WorkflowStatus",
    "Retrospective",
    "RollbackDecisionGates",
    "RollbackManager",
    "ActionType",
    # compliance
    "PermissionMatrix",
    "Permission",
    "RoleInheritance",
    "Effect",
    "PolicyRegistry",
    "Policy",
    "RiskClassifier",
    "RiskFactor",
    # retrospective
    "RetrospectiveEngine",
    "DecisionJournal",
    "RetrospectiveAutomation",
    # evolution
    "EvolutionMetrics",
    "EvolutionSnapshot",
    # role
    "RoleRBAC",
    "RoleSLORegistry",
    "DynamicRoleAssigner",
    "RoleHotSwap",
    # governance (core)
    "GovernanceEngine",
    "GovernancePolicy",
    "PolicyType",
    "PolicyStatus",
    "Priority",
    "ConflictResolution",
    "ConsensusMechanism",
    "Committee",
    "CommitteeCharter",
    "CommitteeFactory",
    "AutoExecutor",
    "AutoTrigger",
    "EmergencyStop",
    "StopEvent",
    "StopStatus",
    "RFCPromotionOrchestrator",
    "UserVeto",
    "VetoEntry",
    "VetoStatus",
    "VetoableAction",
    "Retrospective",
    "PhaseManager",
    # registry
    "HarvestScheduler",
    "HarvestEntry",
    "KnowledgeFreshness",
    "ADRRecord",
    "SQLiteADRStorage",
]
