from __future__ import annotations

"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: Holo-Swarm Architecture Interfaces — Worker lifecycle, metabolic monitoring, crystallization, and nectar reward contracts
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Swarm ≡ Module
# 内涵 ≝ {Swarm}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Swarm)}
# 功能 ⊢ {Init_Swarm, Execute_Swarm, Validate_Swarm}
# =============================================================================
# ─────────────────────────────────────────────────────────────────────────────
# nucleus/interfaces/swarm.py
# Pure interface definitions (ABC + dataclasses). NO implementation here.
# ─────────────────────────────────────────────────────────────────────────────
import logging
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)
# ─── Enumerations ─────────────────────────────────────────────────────────────


# ─── Enumerations ─────────────────────────────────────────────────────────────


class WorkerState(Enum):
    """Lifecycle state machine for a Swarm Worker."""

    SPORE = "SPORE"  # Template only — not yet hatched
    HATCHING = "HATCHING"  # Process launch in progress
    ACTIVE = "ACTIVE"  # Running, healthy, within budget
    STARVING = "STARVING"  # EU < 10% — degraded mode
    REAPED = "REAPED"  # Terminated, post-mortem filed
    CRYSTALLIZING = "CRYSTALLIZING"  # Omega evaluation in progress


# ─── Data Transfer Objects ────────────────────────────────────────────────────


@dataclass
class WorkerHandle:
    """Live handle to a hatched Swarm Worker process."""

    worker_id: str
    spore_id: str
    pid: int
    state: WorkerState
    eu_budget: float
    eu_consumed: float = 0.0
    started_at: float = field(default_factory=time.time)
    last_heartbeat: float = field(default_factory=time.time)
    capabilities: list[str] = field(default_factory=list)
    process: Any = field(default=None, repr=False)  # subprocess.Popen — excluded from repr
    context_file: str = ""  # Path to .bos_worker_*.json (agent_cli workers only)

    @property
    def eu_remaining(self) -> float:
        return max(0.0, self.eu_budget - self.eu_consumed)

    @property
    def eu_pct_remaining(self) -> float:
        """Return EU remaining as a fraction [0.0, 1.0]."""
        if self.eu_budget <= 0:
            return 0.0
        return self.eu_remaining / self.eu_budget


@dataclass
class TaskResult:
    """Result of a single task executed by a Swarm Worker."""

    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0
    error: str = ""
    orchestration_id: str = ""
    orchestration_target: str = ""
    orchestration_goal: str = ""
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    governance_status: str = ""
    governance_history: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class WorkerBundle:
    """Aggregated lifecycle bundle collected at reap time."""

    handle: WorkerHandle
    task_results: list[TaskResult] = field(default_factory=list)
    total_eu_consumed: float = 0.0
    total_tasks: int = 0
    successful_tasks: int = 0
    nectar_earned: float = 0.0


@dataclass
class CrystalProposal:
    """Proposal to crystallize a Worker's learned patterns into a permanent role."""

    proposal_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    worker_id: str = ""
    spore_id: str = ""
    omega_score: float = 0.0
    completion_rate: float = 0.0
    eu_efficiency: float = 0.0
    quality_score: float = 0.0
    min_tasks_met: bool = False
    approved: bool = False
    target_path: str = ""
    fingerprint: str = ""


@dataclass
class MetabolicReport:
    """Point-in-time metabolic snapshot of a live Worker."""

    worker_id: str
    eu_budget: float
    eu_consumed: float
    eu_remaining: float
    eu_rate_per_s: float
    state: WorkerState
    estimated_ttl_s: float  # -1 = unknown / infinite


# ─── Abstract Interfaces ──────────────────────────────────────────────────────


class ISwarmLifecycle(ABC):
    """Controls the hatch → active → reap lifecycle of Swarm Workers."""

    @abstractmethod
    def hatch(self, spore_id: str, task_prompt: str, eu_budget: float) -> WorkerHandle:
        """Spawn a new worker from a spore template.

        Args:
            spore_id:    ID of the spore template to instantiate.
            task_prompt: Initial task description injected into the worker.
            eu_budget:   Maximum EU this worker is allowed to consume.

        Returns:
            A live WorkerHandle with state == ACTIVE.

        Raises:
            RuntimeError: If the worker fails to start within the hatch timeout.
            ValueError:   If spore_id is unknown.
        """
        ...

    @abstractmethod
    def reap(self, handle: WorkerHandle, reason: str) -> WorkerBundle:
        """Terminate a worker and collect its execution bundle.

        Args:
            handle: Live WorkerHandle to terminate.
            reason: Human-readable reason for reaping (e.g., "EU_EXHAUSTED").

        Returns:
            WorkerBundle containing all task results and aggregate metrics.
        """
        ...

    @abstractmethod
    def list_active(self) -> list[WorkerHandle]:
        """Return all workers currently in ACTIVE or STARVING state."""
        ...


class IMetabolicMonitor(ABC):
    """Watches EU consumption and heartbeats for live Workers."""

    @abstractmethod
    def watch(self, handle: WorkerHandle) -> None:
        """Begin monitoring a WorkerHandle. Idempotent.

        Args:
            handle: WorkerHandle to track (must be in ACTIVE state).
        """
        ...

    @abstractmethod
    def unwatch(self, worker_id: str) -> None:
        """Stop monitoring a worker and discard its tracking state.

        Args:
            worker_id: ID of the worker to stop watching.
        """
        ...

    @abstractmethod
    def report(self, worker_id: str) -> MetabolicReport:
        """Return the latest metabolic snapshot for a worker.

        Args:
            worker_id: ID of the worker to report on.

        Returns:
            MetabolicReport with current EU state and estimated TTL.

        Raises:
            KeyError: If worker_id is not being watched.
        """
        ...


class ICrystallizationEngine(ABC):
    """Evaluates Workers for crystallization (promotion to permanent role)."""

    @abstractmethod
    def evaluate(self, bundle: WorkerBundle) -> float:
        """Compute the Omega score for a completed WorkerBundle.

        Args:
            bundle: Fully populated WorkerBundle after reap.

        Returns:
            Omega score in [0.0, 1.0]. Higher = better candidate for promotion.
        """
        ...

    @abstractmethod
    def propose(self, bundle: WorkerBundle) -> CrystalProposal:
        """Build a CrystalProposal if the bundle meets promotion thresholds.

        Args:
            bundle: WorkerBundle to evaluate.

        Returns:
            CrystalProposal (check .approved to confirm eligibility).
        """
        ...

    @abstractmethod
    def commit(self, proposal: CrystalProposal) -> bool:
        """Write the approved proposal as a permanent archetype on disk.

        Args:
            proposal: An approved CrystalProposal (proposal.approved == True).

        Returns:
            True if crystallization succeeded, False otherwise.

        Raises:
            PermissionError: If target_path is outside the allowed archetypes tree.
            ValueError:      If proposal.approved is False.
        """
        ...


class INectarEngine(ABC):
    """Calculates and distributes Nectar rewards to Workers."""

    @abstractmethod
    def calculate_reward(self, result: TaskResult, task_budget: float) -> float:
        """Compute Nectar reward for a completed task.

        Args:
            result:       Completed TaskResult (must have success=True for positive reward).
            task_budget:  Original EU budget allocated to this task.

        Returns:
            Nectar reward in EU units (≥ 0.0).
        """
        ...

    @abstractmethod
    def distribute(self, worker_id: str, nectar: float) -> None:
        """Credit Nectar to a worker's ledger account.

        Args:
            worker_id: Recipient worker identifier.
            nectar:    Amount of Nectar (EU) to credit.

        Raises:
            ValueError: If nectar < 0.
        """
        ...
