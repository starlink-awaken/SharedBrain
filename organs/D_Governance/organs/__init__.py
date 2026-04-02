"""D-Governance organs — all governance and workflow primitives (SSOT)."""

from __future__ import annotations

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
from .audit.reasoning_chain_auditor import AuditEntry as ReasoningAuditEntry, ReasoningChainAuditor

# voting/
from .voting.approval_escalation_matrix import EscalationMatrix
from .voting.approval_queue import ApprovalItem, ApprovalQueue, ApprovalResult, RiskLevel
from .voting.approval_router import ApprovalRequest, ApprovalResult, ApprovalRouter, Decision
from .voting.voting_framework import VotingFramework

# cognitive/
from .cognitive.cognition_loop_bridge import CognitionLoopBridge
from .cognitive.cognitive_loop import CognitiveLoop
from .cognitive.rl_cognitive_loop import RLCognitiveLoop
from .cognitive.self_contained_cognitive_loop import SelfContainedCognitiveLoop

# lifecycle/
from .lifecycle.cycle_runner import CycleRunner
from .lifecycle.phase_manager import PhaseManager
from .lifecycle.rfc_lifecycle_manager import RFCLifecycleManager

# execution/
from .execution.action_rollback import ActionRecord, ActionStatus, ActionType, RollbackManager, RollbackResult
from .execution.execution_strategy import ExecutionStrategy
from .execution.rollback_decision_gates import RollbackDecisionGates
from .execution.workflow_engine import WorkflowEngine

# compliance/
from .compliance.permission_matrix import PermissionMatrix
from .compliance.policy_registry import PolicyRegistry
from .compliance.risk_classifier import RiskClassifier

# retrospective/
from .retrospective.decision_journal import DecisionJournal
from .retrospective.retrospective import RetrospectiveEngine, RetrospectiveEntry
from .retrospective.retrospective_automation import Retrospective, RetrospectiveAutomation

# evolution/
from .evolution.evolution_metrics import EvolutionMetrics, EvolutionSnapshot

# role/
from .role.dynamic_role_assigner import DynamicRoleAssigner
from .role.role_hot_swap import RoleHotSwap
from .role.role_rbac import RoleRBAC
from .role.role_slo_registry import RoleSLORegistry

# uri/
from .uri.uri_registrar import register_governance_routes

# xai/
from .xai.xai_framework import XAIFramework

# governance/core/
from .governance.core.governance_engine import GovernanceEngine

# governance/consensus/
from .governance.consensus.ai_assisted_committee import AIAssistedCommittee
from .governance.consensus.committee import (
    Committee,
    CommitteeCharter,
    CommitteeFactory,
    CommitteeRole,
    DeliberationItem,
    DeliberationResult,
    DecisionAuthority,
    RoleType,
)
from .governance.consensus.committee_hall import CommitteeHall
from .governance.consensus.consensus_mechanism import ConsensusMechanism

# governance/collaboration/
from .governance.collaboration.collab_protocol import (
    ADRRecord as CollabADRRecord,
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
    FederatedLearning as FederatedDeliberation,
    FederatedRound,
    MultiTwinDeliberation,
    Proposal,
    SessionStatus,
    Vote,
    VoteType,
)

# governance/emergency/
from .governance.emergency.emergency_stop import EmergencyStop, StopEvent, StopStatus
from .governance.emergency.human_in_the_loop import (
    ConfirmationRequest,
    HITLStatus,
    HumanInTheLoop,
)
from .governance.emergency.auto_executor import (
    AutoExecutor,
    AutoExecution,
    AutoTrigger,
    ExecutionResult,
    ExecutionStatus,
    TriggerCondition,
    TriggerType,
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
    FLRole,
    FederatedLearningPlatform,
    GlobalModel,
    ModelUpdate,
    SecureAggregation,
)
from .governance.federation.identity_federation_bridge import FederatedIdentity, IdentityFederationBridge

# governance/compliance/
from .governance.compliance.capability_standardization import CapabilityStandardization
from .governance.compliance.governance_observability_bridge import GovernanceObservabilityBridge
from .governance.compliance.ethical_governance import (
    AccountabilityTracker,
    EthicalGovernance,
    EthicalReview,
    FairnessMetric,
    FairnessReport,
    TransparencyEngine,
)

# governance/incentive/
from .governance.incentive.incentive_alignment import IncentiveAlignmentEngine

# governance/delivery/
from .governance.delivery.delivery_loop_bridge import DeliveryLoopBridge

# governance/consolidation/
from .governance.consolidation.consolidation_state_machine import (
    ConsolidationItem,
    ConsolidationState,
    ConsolidationStateMachine,
)

# governance/review/
from .governance.review.review_pipeline import ReviewPipeline, ReviewStage
from .governance.review.decision_receipt import DecisionReceipt, DecisionReceiptManager
from .governance.review.competency_tracker import (
    CompetencyLevel,
    CompetencyRecord,
    CompetencyTracker,
)
from .governance.review.rfc_promotion_orchestrator import RFCPromotionOrchestrator
from .governance.review.user_veto import UserVeto, VetoableAction, VetoEntry, VetoStatus

# governance/ai/
from .governance.ai.thinking_paths import ThinkingMode, ThinkingPath, ThinkingPathLibrary, ThinkingStep

# governance/routes/ (already well-organized)
from .governance.routes.approval import ApprovalRouter as ApprovalRouterRoute
from .governance.routes.committee import CommitteeRouter as CommitteeRouterRoute
from .governance.routes.emergency import EmergencyRouter as EmergencyRouterRoute
from .governance.routes.evolution import EvolutionRouter as EvolutionRouterRoute
from .governance.routes.hive import HiveRouter as HiveRouterRoute
from .governance.routes.registry import register_governance_routes as register_routes
from .governance.routes.veto import VetoRouter as VetoRouterRoute
from .governance.routes.xai import XAIRouter as XAIRouterRoute

# registry/
from .registry.adr_storage import ADRRecord, SQLiteADRStorage
from .registry.harvest_scheduler import HarvestScheduler
