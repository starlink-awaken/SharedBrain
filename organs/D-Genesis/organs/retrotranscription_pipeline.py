# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""Retrotranscription Pipeline — experience → pattern → archetype → DNA → genome.

Reverses the normal genome→behavior flow: runtime experiences are collected,
recurring patterns extracted, genome update proposals generated, validated,
applied, and verified.  This closes the evolutionary feedback loop.
"""

from __future__ import annotations

import hashlib
import importlib
import logging
import threading
import time
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

_log = logging.getLogger(__name__)

__all__ = [
    "ExperienceRecord",
    "GenomeProposal",
    "PatternExtraction",
    "RetrotranscriptionPipeline",
]

# ── Data models ────────────────────────────────────────────────────────────────


@dataclass
class ExperienceRecord:
    """A single runtime experience captured for evolutionary analysis."""

    record_id: str
    source: str  # "task_success", "task_failure", "user_feedback", "metric_improvement", "anomaly"
    context: dict[str, Any]
    outcome: str  # "positive", "negative", "neutral"
    confidence: float  # 0-1
    timestamp: float = field(default_factory=time.time)


@dataclass
class PatternExtraction:
    """A recurring pattern identified across multiple experiences."""

    pattern_id: str
    pattern_type: str  # "behavioral", "structural", "performance", "error"
    description: str
    evidence: list[str]  # record_ids that support this pattern
    frequency: int
    significance: float  # 0-1


@dataclass
class GenomeProposal:
    """A proposed update to the genome derived from an extracted pattern."""

    proposal_id: str
    pattern_id: str
    target: str  # "archetype", "dna_template", "axiom", "constraint"
    action: str  # "create", "modify", "deprecate"
    content: dict[str, Any]
    confidence: float
    status: str = "proposed"  # proposed, approved, applied, rejected
    applied_at: float | None = None


# ── Pattern type → proposal target/action mapping ─────────────────────────────

_PATTERN_PROPOSAL_MAP: dict[str, tuple[str, str]] = {
    "behavioral": ("archetype", "modify"),
    "structural": ("dna_template", "modify"),
    "error": ("constraint", "create"),
    "performance": ("axiom", "modify"),
}

# GenomeProposal.target → GenomeUpdate.update_type
_TARGET_TO_UPDATE_TYPE: dict[str, str] = {
    "archetype": "archetype",
    "dna_template": "dna_template",
    "axiom": "rule",
    "constraint": "rule",
}

# ── Pipeline ───────────────────────────────────────────────────────────────────


class RetrotranscriptionPipeline:
    """End-to-end pipeline: Experience → Pattern → Archetype → DNA → Genome.

    Phases:
    1. INGEST:   Collect experience records
    2. EXTRACT:  Identify recurring patterns from experiences
    3. PROPOSE:  Generate genome update proposals from patterns
    4. APPROVE:  Validate proposals (confidence + consistency checks)
    5. APPLY:    Update archetypes / DNA / genome
    6. VERIFY:   Confirm genome update is valid
    """

    PATTERN_MIN_FREQUENCY: int = 3
    PROPOSAL_MIN_CONFIDENCE: float = 0.7
    MAX_PROPOSALS_PER_CYCLE: int = 5

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        cfg = config or {}
        self.PATTERN_MIN_FREQUENCY = int(
            cfg.get("pattern_min_frequency", self.PATTERN_MIN_FREQUENCY),
        )
        self.PROPOSAL_MIN_CONFIDENCE = float(
            cfg.get("proposal_min_confidence", self.PROPOSAL_MIN_CONFIDENCE),
        )
        self.MAX_PROPOSALS_PER_CYCLE = int(
            cfg.get("max_proposals_per_cycle", self.MAX_PROPOSALS_PER_CYCLE),
        )

        self._experiences: list[ExperienceRecord] = []
        self._patterns: list[PatternExtraction] = []
        self._proposals: list[GenomeProposal] = []
        self._lock = threading.Lock()
        self._cycles_run: int = 0
        default_workspace_root = PathResolver.get_runtime_dir() / "workspaces" / "retrotranscription_pipeline"
        configured_workspace_root = cfg.get("workspace_root")
        self._workspace_root = Path(configured_workspace_root) if configured_workspace_root else default_workspace_root
        self._workspace_root.mkdir(parents=True, exist_ok=True)

        _log.info("🧬 [RetrotranscriptionPipeline] Initialized")

    # ── Full pipeline ──────────────────────────────────────────────────────

    def run_cycle(self) -> list[GenomeProposal]:
        """Run a complete retrotranscription cycle. Returns applied proposals."""
        with self._lock:
            patterns = self._extract_patterns_unlocked()
            proposals = self._generate_proposals_unlocked(patterns)

            applied: list[GenomeProposal] = []
            for proposal in proposals:
                if len(applied) >= self.MAX_PROPOSALS_PER_CYCLE:
                    break
                if self._approve_proposal_unlocked(proposal):
                    if self._apply_proposal_unlocked(proposal):
                        if self._verify_application_unlocked(proposal):
                            applied.append(proposal)
                        else:
                            proposal.status = "rejected"
                            _log.warning(
                                "🧬 [RetrotranscriptionPipeline] Proposal %s failed verification",
                                proposal.proposal_id,
                            )

            self._cycles_run += 1
            _log.info(
                "🧬 [RetrotranscriptionPipeline] Cycle %d complete — %d proposals applied",
                self._cycles_run,
                len(applied),
            )
            return applied

    # ── Phase 1: Ingest ────────────────────────────────────────────────────

    def ingest(self, record: ExperienceRecord) -> bool:
        """Add a single experience record to the pipeline."""
        if not isinstance(record, ExperienceRecord):
            _log.warning("🧬 [RetrotranscriptionPipeline] Invalid record type")
            return False
        if not (0.0 <= record.confidence <= 1.0):
            _log.warning("🧬 [RetrotranscriptionPipeline] Confidence out of range")
            return False
        with self._lock:
            self._experiences.append(record)
        _log.debug("🧬 [RetrotranscriptionPipeline] Ingested record %s", record.record_id)
        return True

    def ingest_batch(self, records: list[ExperienceRecord]) -> int:
        """Ingest multiple records. Returns count successfully ingested."""
        count = 0
        for rec in records:
            if self.ingest(rec):
                count += 1
        return count

    # ── Phase 2: Extract ───────────────────────────────────────────────────

    def extract_patterns(self) -> list[PatternExtraction]:
        """Analyze accumulated experiences and extract patterns."""
        with self._lock:
            return self._extract_patterns_unlocked()

    def _extract_patterns_unlocked(self) -> list[PatternExtraction]:
        groups: dict[str, list[ExperienceRecord]] = defaultdict(list)
        for exp in self._experiences:
            key = f"{exp.source}:{exp.outcome}"
            groups[key].append(exp)

        new_patterns: list[PatternExtraction] = []
        for key, records in groups.items():
            if len(records) < self.PATTERN_MIN_FREQUENCY:
                continue

            source, outcome = key.split(":", 1)
            pattern_type = self._infer_pattern_type(source, outcome)
            significance = self._calc_significance(records)
            evidence = [r.record_id for r in records]
            pid = self._deterministic_id("pat", key)

            pat = PatternExtraction(
                pattern_id=pid,
                pattern_type=pattern_type,
                description=f"Recurring {outcome} pattern from {source} ({len(records)} occurrences)",
                evidence=evidence,
                frequency=len(records),
                significance=significance,
            )
            new_patterns.append(pat)

        self._patterns = new_patterns
        _log.info(
            "🧬 [RetrotranscriptionPipeline] Extracted %d patterns from %d experiences",
            len(new_patterns),
            len(self._experiences),
        )
        return list(new_patterns)

    # ── Phase 3: Propose ───────────────────────────────────────────────────

    def generate_proposals(self, patterns: list[PatternExtraction]) -> list[GenomeProposal]:
        """Create genome update proposals from extracted patterns."""
        with self._lock:
            return self._generate_proposals_unlocked(patterns)

    def _generate_proposals_unlocked(
        self,
        patterns: list[PatternExtraction],
    ) -> list[GenomeProposal]:
        proposals: list[GenomeProposal] = []
        for pat in patterns:
            target, action = _PATTERN_PROPOSAL_MAP.get(
                pat.pattern_type,
                ("archetype", "modify"),
            )
            pid = self._deterministic_id("prop", pat.pattern_id)
            proposal = GenomeProposal(
                proposal_id=pid,
                pattern_id=pat.pattern_id,
                target=target,
                action=action,
                content={
                    "pattern_type": pat.pattern_type,
                    "description": pat.description,
                    "evidence_count": pat.frequency,
                    "significance": pat.significance,
                },
                confidence=pat.significance,
            )
            proposals.append(proposal)

        self._proposals.extend(proposals)
        _log.info(
            "🧬 [RetrotranscriptionPipeline] Generated %d proposals",
            len(proposals),
        )
        return proposals

    # ── Phase 4: Approve ───────────────────────────────────────────────────

    def approve_proposal(self, proposal: GenomeProposal) -> bool:
        """Check whether a proposal meets confidence threshold and consistency rules."""
        with self._lock:
            return self._approve_proposal_unlocked(proposal)

    def _approve_proposal_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.confidence < self.PROPOSAL_MIN_CONFIDENCE:
            proposal.status = "rejected"
            _log.info(
                "🧬 [RetrotranscriptionPipeline] Rejected proposal %s (confidence=%.2f < %.2f)",
                proposal.proposal_id,
                proposal.confidence,
                self.PROPOSAL_MIN_CONFIDENCE,
            )
            return False
        if not proposal.content:
            proposal.status = "rejected"
            return False
        proposal.status = "approved"
        _log.info(
            "🧬 [RetrotranscriptionPipeline] Approved proposal %s",
            proposal.proposal_id,
        )
        return True

    # ── Phase 5: Apply ─────────────────────────────────────────────────────

    def apply_proposal(self, proposal: GenomeProposal) -> bool:
        """Apply an approved proposal to the genome."""
        with self._lock:
            return self._apply_proposal_unlocked(proposal)

    def _apply_proposal_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.status != "approved":
            _log.warning(
                "🧬 [RetrotranscriptionPipeline] Cannot apply non-approved proposal %s (status=%s)",
                proposal.proposal_id,
                proposal.status,
            )
            return False

        # Import LifeCompiler via importlib (cross-organ import rule)
        try:
            lc_mod = importlib.import_module("organs.D_Genesis.organs.life_compiler")
        except Exception:  # noqa: BLE001
            _log.exception(
                "🧬 [RetrotranscriptionPipeline] Failed to import LifeCompiler for proposal %s",
                proposal.proposal_id,
            )
            return False

        GenomeUpdate = lc_mod.GenomeUpdate  # noqa: N806
        LifeCompiler = lc_mod.LifeCompiler  # noqa: N806

        update_type = _TARGET_TO_UPDATE_TYPE.get(proposal.target, "archetype")
        update = GenomeUpdate(
            source="evolution",
            update_type=update_type,
            content={
                "target": proposal.target,
                "action": proposal.action,
                "payload": proposal.content,
                "fitness_delta": proposal.confidence,
            },
            author=getattr(proposal, "author", "retrotranscription_pipeline")
            or "retrotranscription_pipeline",
        )

        try:
            compiler = LifeCompiler(self._workspace_root)
            result = compiler.accept_genome_update(update)
        except Exception:  # noqa: BLE001
            _log.exception(
                "🧬 [RetrotranscriptionPipeline] LifeCompiler failed for proposal %s",
                proposal.proposal_id,
            )
            proposal.status = "approved"
            return False

        if not result.accepted:
            _log.warning(
                "🧬 [RetrotranscriptionPipeline] Genome update rejected for proposal %s: %s",
                proposal.proposal_id,
                result.errors,
            )
            proposal.status = "approved"
            return False

        proposal.status = "applied"
        proposal.applied_at = time.time()
        _log.info(
            "🧬 [RetrotranscriptionPipeline] Applied proposal %s → %s/%s (genome=%s, domains=%s)",
            proposal.proposal_id,
            proposal.target,
            proposal.action,
            result.genome_version,
            result.affected_domains,
        )
        return True

    # ── Phase 6: Verify ────────────────────────────────────────────────────

    def verify_application(self, proposal: GenomeProposal) -> bool:
        """Verify the genome update is valid after application."""
        with self._lock:
            return self._verify_application_unlocked(proposal)

    def _verify_application_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.status != "applied":
            return False
        if not proposal.content:
            return False
        if proposal.applied_at is None:
            return False
        _log.info(
            "🧬 [RetrotranscriptionPipeline] Verified proposal %s",
            proposal.proposal_id,
        )
        return True

    # ── Query helpers ──────────────────────────────────────────────────────

    def get_experiences(
        self,
        source: str | None = None,
        limit: int = 100,
    ) -> list[ExperienceRecord]:
        """Return ingested experiences, optionally filtered by source."""
        with self._lock:
            exps = self._experiences
            if source is not None:
                exps = [e for e in exps if e.source == source]
            return list(exps[:limit])

    def get_patterns(self) -> list[PatternExtraction]:
        """Return most recently extracted patterns."""
        with self._lock:
            return list(self._patterns)

    def get_proposals(self, status: str | None = None) -> list[GenomeProposal]:
        """Return proposals, optionally filtered by status."""
        with self._lock:
            props = self._proposals
            if status is not None:
                props = [p for p in props if p.status == status]
            return list(props)

    def get_stats(self) -> dict[str, Any]:
        """Return pipeline statistics."""
        with self._lock:
            return {
                "total_experiences": len(self._experiences),
                "total_patterns": len(self._patterns),
                "total_proposals": len(self._proposals),
                "cycles_run": self._cycles_run,
                "proposals_by_status": self._count_by_status(),
            }

    # ── Internal helpers ───────────────────────────────────────────────────

    @staticmethod
    def _infer_pattern_type(source: str, outcome: str) -> str:
        if "error" in source or "failure" in source or "anomaly" in source:
            return "error"
        if "metric" in source or "performance" in source:
            return "performance"
        if outcome == "negative":
            return "behavioral"
        if "struct" in source:
            return "structural"
        return "behavioral"

    @staticmethod
    def _calc_significance(records: list[ExperienceRecord]) -> float:
        if not records:
            return 0.0
        avg_confidence = sum(r.confidence for r in records) / len(records)
        consistency = 1.0
        outcomes = {r.outcome for r in records}
        if len(outcomes) > 1:
            consistency = 1.0 / len(outcomes)
        return round(min(avg_confidence * consistency, 1.0), 4)

    @staticmethod
    def _deterministic_id(prefix: str, key: str) -> str:
        digest = hashlib.sha256(key.encode()).hexdigest()[:12]
        return f"{prefix}-{digest}"

    def _count_by_status(self) -> dict[str, int]:
        counts: dict[str, int] = defaultdict(int)
        for p in self._proposals:
            counts[p.status] += 1
        return dict(counts)
