"""conductor -- B-OS Orchestration Engine.

Exports:
  Committee, CommitteeRole, CommitteeFactory, DecisionAuthority
  PhasePlan, WorkstreamSpec, GateCriteria, PhaseStatus, WorkstreamStatus
  CycleRunner, GateReviewResult, get_cycle_runner
  ThinkingPath, ThinkingPathLibrary, ThinkingStep, ReasoningMode
  ChecklistItem, GateReviewProtocol, RetrospectiveProtocol,
  PrincipleExtractionProtocol, PhaseHandoffProtocol, WorkstreamHandshakeProtocol
"""
from __future__ import annotations

from conductor.collaboration_protocol import (
    ChecklistItem,
    GateReviewProtocol,
    PhaseHandoffProtocol,
    PrincipleExtractionProtocol,
    RetrospectiveProtocol,
    WorkstreamHandshakeProtocol,
)
from conductor.committee import (
    Committee,
    CommitteeFactory,
    CommitteeRole,
    DecisionAuthority,
    make_advisory_committee,
    make_execution_committee,
    make_product_committee,
)
from conductor.cycle_runner import CycleRunner, GateReviewResult, get_cycle_runner
from conductor.phase_plan import (
    GateCriteria,
    PhasePlan,
    PhaseStatus,
    WorkstreamSpec,
    WorkstreamStatus,
)
from conductor.thinking_paths import (
    ReasoningMode,
    ThinkingPath,
    ThinkingPathLibrary,
    ThinkingStep,
)

__all__ = [
    # committee
    "Committee",
    "CommitteeFactory",
    "CommitteeRole",
    "DecisionAuthority",
    "make_advisory_committee",
    "make_execution_committee",
    "make_product_committee",
    # phase_plan
    "GateCriteria",
    "PhasePlan",
    "PhaseStatus",
    "WorkstreamSpec",
    "WorkstreamStatus",
    # cycle_runner
    "CycleRunner",
    "GateReviewResult",
    "get_cycle_runner",
    # thinking_paths
    "ReasoningMode",
    "ThinkingPath",
    "ThinkingPathLibrary",
    "ThinkingStep",
    # collaboration_protocol
    "ChecklistItem",
    "GateReviewProtocol",
    "PhaseHandoffProtocol",
    "PrincipleExtractionProtocol",
    "RetrospectiveProtocol",
    "WorkstreamHandshakeProtocol",
]
