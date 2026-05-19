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
# Retrotranscription Pipeline ≡ Pipeline
# 内涵 ≝ {Retrotranscription, Pipeline}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RetrotranscriptionPipeline)}
# 功能 ⊢ {Retrotranscription_Pipeline, Init_Retrotranscription, Validate_Pipeline}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import hashlib
import importlib
import logging
import threading
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""

        def __init__(self) -> None:
            pass

        def get_status(self) -> dict[str, str]:
            return {"status": "active"}

        def health_check(self) -> bool:
            return True


__all__ = [
    "ExperienceRecord",
    "GenomeProposal",
    "PatternExtraction",
    "RetrotranscriptionPipeline",
    "TranscriptionItem",
    "TranscriptionStage",
]


class TranscriptionStage(Enum):
    CAPTURE = "capture"
    FILTER = "filter"
    TRANSFORM = "transform"
    INTEGRATE = "integrate"
    VERIFY = "verify"


_STAGE_ORDER = list(TranscriptionStage)


@dataclass
class TranscriptionItem:
    item_id: str
    source: str
    content: dict[str, Any]
    stage: TranscriptionStage = TranscriptionStage.CAPTURE
    processed: bool = False


@dataclass
class ExperienceRecord:
    """Record ingested by retrotranscription compatibility callers."""

    record_id: str
    source: str
    context: dict[str, Any] = field(default_factory=dict)
    outcome: str = "neutral"
    confidence: float = 0.5
    timestamp: float = field(default_factory=time.time)


@dataclass
class PatternExtraction:
    """A recurring pattern identified across multiple experiences."""

    pattern_id: str
    pattern_type: str
    description: str
    evidence: list[str]
    frequency: int
    significance: float


@dataclass
class GenomeProposal:
    """A proposed genome update derived from a retrotranscribed pattern."""

    proposal_id: str
    pattern_id: str
    target: str
    action: str
    content: dict[str, Any]
    confidence: float
    status: str = "proposed"
    applied_at: float | None = None


_PATTERN_PROPOSAL_MAP: dict[str, tuple[str, str]] = {
    "behavioral": ("archetype", "modify"),
    "structural": ("dna_template", "modify"),
    "error": ("constraint", "create"),
    "performance": ("axiom", "modify"),
}

_TARGET_TO_UPDATE_TYPE: dict[str, str] = {
    "archetype": "archetype",
    "dna_template": "dna_template",
    "axiom": "rule",
    "constraint": "rule",
}


class RetrotranscriptionPipeline(BaseMembrane):
    """Pipeline for retrotranscribing runtime insights back into the system genome."""

    PATTERN_MIN_FREQUENCY: int = 3
    PROPOSAL_MIN_CONFIDENCE: float = 0.7
    MAX_PROPOSALS_PER_CYCLE: int = 5

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        super().__init__()
        cfg = config or {}
        self._config = cfg
        self._workspace_root = Path(cfg.get("workspace_root", Path(__file__).resolve().parents[3]))
        self.PATTERN_MIN_FREQUENCY = int(
            cfg.get("pattern_min_frequency", self.PATTERN_MIN_FREQUENCY),
        )
        self.PROPOSAL_MIN_CONFIDENCE = float(
            cfg.get("proposal_min_confidence", self.PROPOSAL_MIN_CONFIDENCE),
        )
        self.MAX_PROPOSALS_PER_CYCLE = int(
            cfg.get("max_proposals_per_cycle", self.MAX_PROPOSALS_PER_CYCLE),
        )
        self._items: dict[str, TranscriptionItem] = {}
        self._records: list[ExperienceRecord] = []
        self._patterns: list[PatternExtraction] = []
        self._proposals: list[GenomeProposal] = []
        self._cycles_run: int = 0
        self._lock = threading.RLock()

    def capture(self, source: str, content: dict[str, Any]) -> TranscriptionItem:
        with self._lock:
            item_id = uuid.uuid4().hex[:12]
            item = TranscriptionItem(
                item_id=item_id,
                source=source,
                content=content,
                stage=TranscriptionStage.CAPTURE,
            )
            self._items[item_id] = item
        logger.info("Captured item %s from %s", item_id, source)
        return item

    def _advance_unlocked(
        self,
        item_id: str,
        expected: TranscriptionStage,
        target: TranscriptionStage,
    ) -> TranscriptionItem:
        item = self._items.get(item_id)
        if item is None:
            raise KeyError(f"Item {item_id} not found")
        if item.stage != expected:
            raise ValueError(
                f"Item is at stage '{item.stage.value}', expected '{expected.value}'",
            )
        item.stage = target
        return item

    def filter_item(self, item_id: str, passed: bool) -> None:
        with self._lock:
            item = self._advance_unlocked(
                item_id,
                TranscriptionStage.CAPTURE,
                TranscriptionStage.FILTER,
            )
            if not passed:
                item.processed = True
        logger.info("Filtered item %s (passed=%s)", item_id, passed)

    def transform(self, item_id: str, transformed: dict[str, Any]) -> None:
        with self._lock:
            item = self._advance_unlocked(
                item_id,
                TranscriptionStage.FILTER,
                TranscriptionStage.TRANSFORM,
            )
            item.content = transformed
        logger.info("Transformed item %s", item_id)

    def integrate(self, item_id: str) -> None:
        with self._lock:
            self._advance_unlocked(
                item_id,
                TranscriptionStage.TRANSFORM,
                TranscriptionStage.INTEGRATE,
            )
        logger.info("Integrated item %s", item_id)

    def verify(self, item_id: str, verified: bool) -> None:
        with self._lock:
            item = self._advance_unlocked(
                item_id,
                TranscriptionStage.INTEGRATE,
                TranscriptionStage.VERIFY,
            )
            item.processed = True
        if not verified:
            logger.warning("Item %s failed verification", item_id)
            return
        logger.info("Verified item %s", item_id)

    def get_item(self, item_id: str) -> TranscriptionItem | None:
        with self._lock:
            return self._items.get(item_id)

    def get_pipeline_status(self) -> dict[str, int]:
        with self._lock:
            counts: dict[str, int] = {stage.value: 0 for stage in TranscriptionStage}
            for item in self._items.values():
                counts[item.stage.value] += 1
        return counts

    def list_items(self, stage: TranscriptionStage | None = None) -> list[TranscriptionItem]:
        with self._lock:
            items = list(self._items.values())
            if stage is not None:
                items = [item for item in items if item.stage == stage]
        return items

    def get_throughput(self) -> dict[str, Any]:
        with self._lock:
            total = len(self._items)
            processed = sum(1 for item in self._items.values() if item.processed)
            per_stage: dict[str, int] = {stage.value: 0 for stage in TranscriptionStage}
            for item in self._items.values():
                idx = _STAGE_ORDER.index(item.stage)
                for stage in _STAGE_ORDER[: idx + 1]:
                    per_stage[stage.value] += 1
        return {"total": total, "processed": processed, "per_stage": per_stage}

    def ingest(self, record: ExperienceRecord) -> bool:
        """Ingest an experience record from retrotranscription callers."""
        if not isinstance(record, ExperienceRecord):
            logger.warning("Invalid record type: %s", type(record).__name__)
            return False
        if not 0.0 <= record.confidence <= 1.0:
            logger.warning("Confidence out of range for record %s", record.record_id)
            return False
        with self._lock:
            self._records.append(record)
            item = self.capture(record.source, record.context)
        logger.info("Ingested record %s as item %s", record.record_id, item.item_id)
        return True

    def ingest_batch(self, records: list[ExperienceRecord]) -> int:
        """Ingest multiple records. Returns the count successfully ingested."""
        return sum(1 for record in records if self.ingest(record))

    def extract_patterns(self) -> list[PatternExtraction]:
        with self._lock:
            return self._extract_patterns_unlocked()

    def _extract_patterns_unlocked(self) -> list[PatternExtraction]:
        groups: dict[str, list[ExperienceRecord]] = defaultdict(list)
        for record in self._records:
            groups[f"{record.source}:{record.outcome}"].append(record)

        patterns: list[PatternExtraction] = []
        for key, records in groups.items():
            if len(records) < self.PATTERN_MIN_FREQUENCY:
                continue
            source, outcome = key.split(":", 1)
            pattern = PatternExtraction(
                pattern_id=self._deterministic_id("pat", key),
                pattern_type=self._infer_pattern_type(source, outcome),
                description=(
                    f"Recurring {outcome} pattern from {source} "
                    f"({len(records)} occurrences)"
                ),
                evidence=[record.record_id for record in records],
                frequency=len(records),
                significance=self._calc_significance(records),
            )
            patterns.append(pattern)

        self._patterns = patterns
        logger.info(
            "Extracted %d patterns from %d experiences",
            len(patterns),
            len(self._records),
        )
        return list(patterns)

    def generate_proposals(self, patterns: list[PatternExtraction]) -> list[GenomeProposal]:
        with self._lock:
            return self._generate_proposals_unlocked(patterns)

    def _generate_proposals_unlocked(
        self,
        patterns: list[PatternExtraction],
    ) -> list[GenomeProposal]:
        proposals: list[GenomeProposal] = []
        for pattern in patterns:
            target, action = _PATTERN_PROPOSAL_MAP.get(
                pattern.pattern_type,
                ("archetype", "modify"),
            )
            proposals.append(
                GenomeProposal(
                    proposal_id=self._deterministic_id("prop", pattern.pattern_id),
                    pattern_id=pattern.pattern_id,
                    target=target,
                    action=action,
                    content={
                        "pattern_type": pattern.pattern_type,
                        "description": pattern.description,
                        "evidence_count": pattern.frequency,
                        "significance": pattern.significance,
                    },
                    confidence=pattern.significance,
                ),
            )

        self._proposals.extend(proposals)
        logger.info("Generated %d proposals", len(proposals))
        return proposals

    def approve_proposal(self, proposal: GenomeProposal) -> bool:
        with self._lock:
            return self._approve_proposal_unlocked(proposal)

    def _approve_proposal_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.confidence < self.PROPOSAL_MIN_CONFIDENCE:
            proposal.status = "rejected"
            logger.info(
                "Rejected proposal %s (confidence=%.2f < %.2f)",
                proposal.proposal_id,
                proposal.confidence,
                self.PROPOSAL_MIN_CONFIDENCE,
            )
            return False
        if not proposal.content:
            proposal.status = "rejected"
            logger.warning("Rejected proposal %s without content", proposal.proposal_id)
            return False
        proposal.status = "approved"
        logger.info("Approved proposal %s", proposal.proposal_id)
        return True

    def apply_proposal(self, proposal: GenomeProposal) -> bool:
        with self._lock:
            return self._apply_proposal_unlocked(proposal)

    def _apply_proposal_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.status != "approved":
            logger.warning(
                "Cannot apply non-approved proposal %s (status=%s)",
                proposal.proposal_id,
                proposal.status,
            )
            return False

        try:
            lc_mod = importlib.import_module("organs.D_Genesis.organs.life_compiler")
            genome_update_cls = lc_mod.GenomeUpdate
            life_compiler_cls = lc_mod.LifeCompiler
        except Exception:
            logger.exception(
                "Failed to import LifeCompiler for proposal %s",
                proposal.proposal_id,
            )
            return False

        update = genome_update_cls(
            source="evolution",
            update_type=_TARGET_TO_UPDATE_TYPE.get(proposal.target, "archetype"),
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
            compiler = self._build_life_compiler(life_compiler_cls)
            result = compiler.accept_genome_update(update)
        except Exception:
            logger.exception(
                "LifeCompiler failed for proposal %s",
                proposal.proposal_id,
            )
            proposal.status = "approved"
            return False

        if not result.accepted:
            logger.warning(
                "Genome update rejected for proposal %s: %s",
                proposal.proposal_id,
                getattr(result, "errors", []),
            )
            proposal.status = "approved"
            return False

        proposal.status = "applied"
        proposal.applied_at = time.time()
        logger.info(
            "Applied proposal %s → %s/%s (genome=%s, domains=%s)",
            proposal.proposal_id,
            proposal.target,
            proposal.action,
            getattr(result, "genome_version", ""),
            getattr(result, "affected_domains", []),
        )
        return True

    def _build_life_compiler(self, life_compiler_cls: type[object]) -> object:
        try:
            return life_compiler_cls(str(self._workspace_root))
        except TypeError:
            return life_compiler_cls()

    def verify_application(self, proposal: GenomeProposal) -> bool:
        with self._lock:
            return self._verify_application_unlocked(proposal)

    def _verify_application_unlocked(self, proposal: GenomeProposal) -> bool:
        if proposal.status != "applied":
            return False
        if not proposal.content:
            return False
        if proposal.applied_at is None:
            return False
        logger.info("Verified proposal %s", proposal.proposal_id)
        return True

    def run_cycle(self) -> list[GenomeProposal]:
        """Run the compatibility proposal cycle and return applied proposals."""
        with self._lock:
            patterns = self._extract_patterns_unlocked()
            proposals = self._generate_proposals_unlocked(patterns)

            applied: list[GenomeProposal] = []
            for proposal in proposals:
                if len(applied) >= self.MAX_PROPOSALS_PER_CYCLE:
                    break
                if not self._approve_proposal_unlocked(proposal):
                    continue
                if not self._apply_proposal_unlocked(proposal):
                    continue
                if self._verify_application_unlocked(proposal):
                    applied.append(proposal)
                    continue
                proposal.status = "rejected"
                logger.warning(
                    "Proposal %s failed verification after apply",
                    proposal.proposal_id,
                )

            self._cycles_run += 1
        logger.info(
            "Cycle %d complete — %d proposals applied",
            self._cycles_run,
            len(applied),
        )
        return applied

    def get_experiences(
        self,
        source: str | None = None,
        limit: int = 100,
    ) -> list[ExperienceRecord]:
        with self._lock:
            experiences = self._records
            if source is not None:
                experiences = [record for record in experiences if record.source == source]
            return list(experiences[:limit])

    def get_patterns(self) -> list[PatternExtraction]:
        with self._lock:
            return list(self._patterns)

    def get_proposals(self, status: str | None = None) -> list[GenomeProposal]:
        with self._lock:
            proposals = self._proposals
            if status is not None:
                proposals = [proposal for proposal in proposals if proposal.status == status]
            return list(proposals)

    def get_stats(self) -> dict[str, Any]:
        with self._lock:
            return {
                "total_experiences": len(self._records),
                "total_patterns": len(self._patterns),
                "total_proposals": len(self._proposals),
                "cycles_run": self._cycles_run,
                "proposals_by_status": self._count_by_status(),
            }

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
        avg_confidence = sum(record.confidence for record in records) / len(records)
        outcomes = {record.outcome for record in records}
        consistency = 1.0 if len(outcomes) <= 1 else 1.0 / len(outcomes)
        return round(min(avg_confidence * consistency, 1.0), 4)

    @staticmethod
    def _deterministic_id(prefix: str, key: str) -> str:
        digest = hashlib.sha256(key.encode()).hexdigest()[:12]
        return f"{prefix}-{digest}"

    def _count_by_status(self) -> dict[str, int]:
        counts: defaultdict[str, int] = defaultdict(int)
        for proposal in self._proposals:
            counts[proposal.status] += 1
        return dict(counts)
