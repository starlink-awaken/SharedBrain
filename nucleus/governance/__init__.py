"""B-OS Governance subsystem — dynamic committee + role generation.

This is the canonical Python source for all governance concepts.
conductor/*.py files are thin re-export facades.
"""
from __future__ import annotations

# Collaboration Protocol
from nucleus.governance.collab_protocol import (  # noqa: F401
    ADRRecord,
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

# Committee (existing)
from nucleus.governance.committee import (  # noqa: F401
    Committee,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    make_advisory_committee,
    make_execution_committee,
    make_product_committee,
)

# Execution Strategy
from nucleus.governance.execution_strategy import (  # noqa: F401
    AgileSprintStrategy,
    DebateCouncilStrategy,
    ExecutionConfig,
    ExecutionPlan,
    ExecutionStrategy,
    ExecutionStrategyLibrary,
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

# Thinking Paths
from nucleus.governance.thinking_paths import (  # noqa: F401
    ReasoningMode,
    ThinkingMode,
    ThinkingPath,
    ThinkingPathLibrary,
    ThinkingStep,
    adversarial_review_path,
    constraint_first_path,
    creative_divergence_path,
    first_principles_path,
    multi_perspective_path,
    retrospective_extraction_path,
    scientific_validation_path,
)
