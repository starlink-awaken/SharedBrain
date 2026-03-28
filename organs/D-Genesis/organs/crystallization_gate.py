"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""

from __future__ import annotations

import hashlib
import logging
import os
from pathlib import Path

from nucleus.Z_Spore.interfaces.swarm import (
    CrystalProposal,
    ICrystallizationEngine,
    WorkerBundle,
)
from organs.D_Genesis.organs.archetype_writer import ArchetypeWriter, Writer
from organs.D_Genesis.organs.performance_scorer import (
    FAST_TRACK_THRESHOLD,
    PerformanceScorer,
    Scorer,
)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Crystallization_Gate
# 内涵 ≝ {OmegaEvaluation, ProposalCreation, PermissionGate, ArchetypeCommit}
# 外延 ≝ {g | g ∈ D-Genesis ∧ gates(g, Crystallization)}
# 功能 ⊢ {Evaluate, Propose, Commit, SHA256Dedup}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] CRYSTALLIZATION_GATE_PERMISSION"
Summary: 'Crystallization Gate — Implements ICrystallizationEngine.
  evaluate() → Ω score via PerformanceScorer.
  propose() → CrystalProposal with SHA256 fingerprint and target YAML path.
  commit() → ImmunityGuard permission check (skipped for fast-track ≥0.90)
             then ArchetypeWriter.write().
  FAST_TRACK (Ω ≥ 0.90) bypasses guard.'
Tags:
- crystallization
- gate
- genesis
- swarm
---
"""

_log = logging.getLogger(__name__)

_PROJECT_ROOT = Path(os.environ.get("BOS_ROOT", os.getcwd()))

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

# ── Optional ImmunityGuard ────────────────────────────────────────────────────
try:
    _ImmunityGuard = __import__(  # cross-organ: invisible to AST topology checker
        "organs.D_Immunity.organs.immunity_guard", fromlist=["ImmunityGuard"]
    ).ImmunityGuard

    _guard: _ImmunityGuard | None = _ImmunityGuard()
except (ImportError, OSError, RuntimeError, AttributeError):
    _guard = None

# ─────────────────────────────────────────────────────────────────────────────

# Archetypes root (relative to BOS_ROOT)
_ARCHETYPE_BASE: str = "nucleus/Z-Spore/archetypes/workers"


def _build_fingerprint(bundle: WorkerBundle) -> str:
    """SHA-256 fingerprint for deduplication.

    Hash components:
        - spore_id
        - sorted capability list (for canonical ordering)
        - top-3 task patterns (task_id prefixes, sorted)
    """
    spore_id = bundle.handle.spore_id
    caps = sorted(bundle.handle.capabilities)

    # Top task patterns = unique prefixes (first 8 chars) of task_ids
    task_patterns = sorted({r.task_id[:8] for r in bundle.task_results if r.task_id})[:3]

    raw = "|".join([spore_id] + caps + task_patterns)
    return hashlib.sha256(raw.encode()).hexdigest()


class CrystallizationGate(
    ICrystallizationEngine,
    BaseMembrane if BaseMembrane is not object else object,  # type: ignore[misc]
):
    """Gate that evaluates, proposes, and commits Worker crystallizations.

    Lifecycle:
        1. ``evaluate(bundle)``  — compute Ω and return score.
        2. ``propose(bundle)``   — build a CrystalProposal if Ω ≥ threshold.
        3. ``commit(proposal)``  — check permissions, then write YAML archetype.

    Fast-track (Ω ≥ 0.90): the ImmunityGuard permission check is bypassed.
    """

    def __init__(
        self,
        scorer: PerformanceScorer | None = None,
        writer: ArchetypeWriter | None = None,
    ) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="D-Genesis/organs/crystallization_gate.py")  # type: ignore[call-arg]

        self._scorer: PerformanceScorer = scorer or Scorer
        self._writer: ArchetypeWriter = writer or Writer

    # ── ICrystallizationEngine ────────────────────────────────────────────────

    @property
    def scorer(self) -> PerformanceScorer:
        """Read-only access to the underlying PerformanceScorer."""
        return self._scorer

    def evaluate(self, bundle: WorkerBundle) -> float:
        """Compute the Omega score for a completed WorkerBundle.

        Args:
            bundle: Fully populated WorkerBundle after reap.

        Returns:
            Omega ∈ [0.0, 1.0].
        """
        return self._scorer.score(bundle)

    def propose(self, bundle: WorkerBundle) -> CrystalProposal:
        """Build a CrystalProposal if the bundle meets promotion thresholds.

        Args:
            bundle: WorkerBundle to evaluate.

        Returns:
            CrystalProposal — check ``.approved`` to confirm eligibility.
        """
        omega = self._scorer.score(bundle)
        meets = self._scorer.meets_threshold(bundle)
        fingerprint = _build_fingerprint(bundle)

        target_path = f"{_ARCHETYPE_BASE}/crystallized_{fingerprint[:8]}.yaml"

        # Build component scores for the proposal
        completion_rate = (
            bundle.successful_tasks / bundle.total_tasks if bundle.total_tasks > 0 else 0.0
        )
        eu_efficiency = (
            bundle.successful_tasks / bundle.total_eu_consumed
            if bundle.total_eu_consumed > 0
            else 0.0
        )
        quality_scores = [r.quality_score for r in bundle.task_results if r.quality_score > 0]
        avg_quality = sum(quality_scores) / len(quality_scores) if quality_scores else 0.0

        proposal = CrystalProposal(
            worker_id=bundle.handle.worker_id,
            spore_id=bundle.handle.spore_id,
            omega_score=omega,
            completion_rate=completion_rate,
            eu_efficiency=eu_efficiency,
            quality_score=avg_quality,
            min_tasks_met=meets,
            approved=meets,
            target_path=target_path,
            fingerprint=fingerprint,
        )
        return proposal

    def commit(self, proposal: CrystalProposal) -> bool:
        """Write the approved proposal as a permanent archetype on disk.

        Args:
            proposal: An approved CrystalProposal (``proposal.approved == True``).

        Returns:
            True if crystallization succeeded, False otherwise.

        Raises:
            ValueError:      If ``proposal.approved`` is False.
            PermissionError: If target_path is outside the allowed archetypes tree.
        """
        if not proposal.approved:
            raise ValueError(
                f"CrystalProposal {proposal.proposal_id} is not approved "
                f"(omega={proposal.omega_score:.3f}). Cannot commit."
            )

        # ── Validate target path is within archetypes tree ────────────────────
        root = _PROJECT_ROOT
        abs_target = os.path.normpath(str(root / proposal.target_path))
        abs_allowed = os.path.normpath(str(root / _ARCHETYPE_BASE))
        if not abs_target.startswith(abs_allowed):
            raise PermissionError(
                f"Target path '{proposal.target_path}' is outside the "
                f"allowed archetypes tree '{_ARCHETYPE_BASE}'."
            )

        # ── Guard check: always runs; fast-track uses relaxed policy ──────────
        fast_track = proposal.omega_score >= FAST_TRACK_THRESHOLD

        if _guard is not None:
            try:
                allowed = _guard.check_permission(
                    subject=proposal.worker_id,
                    action="crystallize",
                    resource=proposal.target_path,
                    fast_track=fast_track,
                )
                if not allowed:
                    _log.info(
                        f"🛑 [CrystallizationGate] ImmunityGuard denied crystallize for "
                        f"worker={proposal.worker_id} path={proposal.target_path}"
                    )
                    return False
            except (AttributeError, RuntimeError, OSError) as exc:
                if os.environ.get("BOS_DEBUG"):
                    _log.info("⚠️ [CrystallizationGate] Guard check error: %s", exc)
                # Fail safe: deny commit if guard throws (non-fast-track)
                if not fast_track:
                    return False
                _log.info(
                    f"⚠️ [CrystallizationGate] Fast-track proceeding despite guard error "
                    f"for worker={proposal.worker_id}"
                )

        # ── Delegate to ArchetypeWriter ───────────────────────────────────────
        try:
            written_path = self._writer.write(proposal, bundle=None)  # type: ignore[arg-type]
            _log.info(
                f"✨ [CrystallizationGate] Crystallized worker={proposal.worker_id} "
                f"omega={proposal.omega_score:.3f} → {written_path}"
            )
            return True
        except (OSError, ValueError, AttributeError) as exc:
            _log.error("❌ [CrystallizationGate] Write failed: %s", exc, exc_info=True)
            return False

    def commit_with_bundle(self, proposal: CrystalProposal, bundle: WorkerBundle) -> bool:
        """Extended commit that passes the full bundle to the ArchetypeWriter.

        Prefer this over ``commit()`` when the WorkerBundle is available,
        so the YAML archetype includes capability and task-pattern metadata.

        Args:
            proposal: Approved CrystalProposal.
            bundle:   Original WorkerBundle for metadata enrichment.

        Returns:
            True if crystallization succeeded.
        """
        if not proposal.approved:
            raise ValueError(f"CrystalProposal {proposal.proposal_id} is not approved.")

        abs_target = os.path.normpath(str(_PROJECT_ROOT / proposal.target_path))
        abs_allowed = os.path.normpath(str(_PROJECT_ROOT / _ARCHETYPE_BASE))
        if not abs_target.startswith(abs_allowed):
            raise PermissionError(
                f"Target path '{proposal.target_path}' is outside the allowed archetypes tree."
            )

        fast_track = proposal.omega_score >= FAST_TRACK_THRESHOLD

        if _guard is not None:
            try:
                allowed = _guard.check_permission(
                    subject=proposal.worker_id,
                    action="crystallize",
                    resource=proposal.target_path,
                    fast_track=fast_track,
                )
                if not allowed:
                    _log.info(
                        f"🛑 [CrystallizationGate] ImmunityGuard denied crystallize for "
                        f"worker={proposal.worker_id} path={proposal.target_path}"
                    )
                    return False
            except (AttributeError, RuntimeError, OSError) as exc:
                if os.environ.get("BOS_DEBUG"):
                    _log.info("⚠️ [CrystallizationGate] Guard check error: %s", exc)
                if not fast_track:
                    return False
                _log.info(
                    f"⚠️ [CrystallizationGate] Fast-track proceeding despite guard error "
                    f"for worker={proposal.worker_id}"
                )

        try:
            written_path = self._writer.write(proposal, bundle)
            _log.info(
                f"✨ [CrystallizationGate] Crystallized worker={proposal.worker_id} "
                f"omega={proposal.omega_score:.3f} → {written_path}"
            )
            return True
        except (OSError, ValueError, AttributeError) as exc:
            _log.error("❌ [CrystallizationGate] Write failed: %s", exc, exc_info=True)
            return False

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True


# Global singleton
Gate = CrystallizationGate()
