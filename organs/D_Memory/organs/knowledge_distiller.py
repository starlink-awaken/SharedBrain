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
# Knowledge Distiller ≡ Module
# 内涵 ≝ {Knowledge, Distiller}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeDistiller)}
# 功能 ⊢ {Knowledge_Distiller, Init_Knowledge, Validate_Distiller}
# =============================================================================

"""Knowledge Distiller — synthesises experience into reusable memory.

---
Type: Organ
Layer: L4
Domain: D-Memory
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Authority: EC-7/PB-3
Keywords: [knowledge, distillation, learning, patterns, insights]
---

Transforms raw experience records into structured, reusable knowledge units
suitable for storage in FactGraph (as triples) and injection into LLM prompts.

Distillation dimensions:
- action_outcome: what happened as a result of the action
- context_prereq: preconditions that must hold for this knowledge to apply
- success_factor: conditions that contributed to a positive outcome
- failure_mode: conditions that led to a negative outcome

Usage::

    distiller = KnowledgeDistiller()
    result = distiller.distill({"task": "fix_auth", "outcome": "success", "steps": [...]})
    insight = distiller.extract_actionable_insight(result.knowledge_units[0])
    summary = distiller.summarize_pattern("retry_success", evidence_count=12)
"""


import logging
import os
import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")


# ---------------------------------------------------------------------------
# Distillation dimension enum
# ---------------------------------------------------------------------------


class DistillationDimension(StrEnum):
    """Dimensions along which raw experience is analysed during distillation."""

    ACTION_OUTCOME = "action_outcome"
    CONTEXT_PREREQ = "context_prereq"
    SUCCESS_FACTOR = "success_factor"
    FAILURE_MODE = "failure_mode"


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class KnowledgeUnit:
    """Raw knowledge extracted from a single experience record.

    Attributes
    ----------
    unit_id:
        Unique identifier for this knowledge unit.
    source_record_id:
        Identifier of the experience record this was extracted from.
    dimension:
        The distillation dimension this unit belongs to.
    content:
        The textual content of the knowledge unit.
    confidence:
        Confidence score (0.0–1.0) in the accuracy of this unit.
    created_at:
        When this unit was created (UTC).
    metadata:
        Arbitrary additional metadata attached to this unit.
    """

    unit_id: str
    source_record_id: str
    dimension: DistillationDimension
    content: str
    confidence: float = 0.8
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_triple(self) -> tuple[str, str, str]:
        """Return (subject, predicate, object) for FactGraph storage."""
        subject = f"knowledge_unit:{self.unit_id}"
        predicate = f"dimension:{self.dimension.value}"
        obj = self.content
        return subject, predicate, obj


@dataclass
class PatternSummary:
    """Summarises a recurring pattern with supporting evidence.

    Attributes
    ----------
    pattern_name:
        Human-readable name of the pattern.
    description:
        One-paragraph description of the pattern.
    evidence_count:
        Number of distinct experiences supporting this pattern.
    applicability:
        When this pattern applies (context boundary description).
    caveats:
        Known limitations or exceptions to the pattern.
    confidence:
        Confidence score (0.0–1.0) based on evidence count and consistency.
    """

    pattern_name: str
    description: str
    evidence_count: int
    applicability: str
    caveats: str = ""
    confidence: float = 0.5


@dataclass
class DistilledKnowledge:
    """Container for all knowledge units distilled from a single experience.

    Attributes
    ----------
    experience_id:
        Identifier of the source experience record.
    knowledge_units:
        List of individual knowledge units extracted across all dimensions.
    pattern_name:
        Optional name of a recurring pattern identified in this experience.
    raw_summary:
        Brief plain-text summary of the experience for LLM prompt injection.
    distilled_at:
        When distillation occurred (UTC).
    """

    experience_id: str
    knowledge_units: list[KnowledgeUnit]
    pattern_name: str | None = None
    raw_summary: str = ""
    distilled_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def to_llm_prompt_text(self) -> str:
        """Render all knowledge units as structured text for LLM injection."""
        lines = [
            f"## Experience: {self.experience_id}",
            f"Timestamp: {self.distilled_at.isoformat()}",
            "",
        ]
        if self.pattern_name:
            lines.append(f"Pattern: {self.pattern_name}")
        if self.raw_summary:
            lines.append(f"Summary: {self.raw_summary}")
        lines.append("")
        grouped: dict[DistillationDimension, list[KnowledgeUnit]] = {}
        for ku in self.knowledge_units:
            grouped.setdefault(ku.dimension, []).append(ku)
        for dim, units in grouped.items():
            lines.append(f"### {dim.value}")
            for ku in units:
                lines.append(f"- [{ku.confidence:.2f}] {ku.content}")
            lines.append("")
        return "\n".join(lines).strip()

    def to_fact_graph_triples(self) -> list[tuple[str, str, str]]:
        """Return all triples suitable for FactGraph ingestion."""
        return [ku.to_triple() for ku in self.knowledge_units]


# ---------------------------------------------------------------------------
# KnowledgeDistiller
# ---------------------------------------------------------------------------


class KnowledgeDistiller(BaseMembrane):
    """Synthesises raw experience records into structured, reusable knowledge.

    BOS-URI endpoints
    -----------------
    ``bos://memory/distill/experience``  — distill a single experience
    ``bos://memory/distill/insight``    — extract actionable insight
    ``bos://memory/distill/pattern``    — summarise a recurring pattern
    ``bos://memory/distill/llm_prompt`` — render distilled knowledge for LLM
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/knowledge_distiller.py")
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.output_dir = self.root / "data/organs/memory/distilled"
        os.makedirs(self.output_dir, exist_ok=True)
        _log.info("KnowledgeDistiller initialised")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def distill(self, experience_record: dict[str, Any]) -> DistilledKnowledge:
        """Distil a raw experience record into structured knowledge units.

        Parameters
        ----------
        experience_record:
            Dict describing an experience. Expected keys::

                - id (str): unique experience identifier
                - task (str): description of the task or goal
                - outcome (str): "success" | "failure" | "partial"
                - steps (list[str]): ordered list of steps taken
                - context (dict): additional contextual information
                - pattern_hint (str, optional): suggested pattern name

        Returns
        -------
        DistilledKnowledge
            A container holding knowledge units for each distillation
            dimension, plus an LLM-prompt-compatible text rendering.
        """
        exp_id = experience_record.get("id", str(uuid.uuid4()))
        task = experience_record.get("task", "")
        outcome = experience_record.get("outcome", "partial")
        steps = experience_record.get("steps", [])
        context = experience_record.get("context", {})
        pattern_hint = experience_record.get("pattern_hint")

        units: list[KnowledgeUnit] = []

        # action_outcome
        units.append(
            KnowledgeUnit(
                unit_id=str(uuid.uuid4()),
                source_record_id=exp_id,
                dimension=DistillationDimension.ACTION_OUTCOME,
                content=(
                    f"Task '{task}' resulted in '{outcome}' "
                    f"after {len(steps)} steps."
                ),
                confidence=0.95,
                metadata={"outcome": outcome},
            )
        )

        # context_prereq
        prereqs = "; ".join(f"{k}={v}" for k, v in context.items() if v)
        if prereqs:
            units.append(
                KnowledgeUnit(
                    unit_id=str(uuid.uuid4()),
                    source_record_id=exp_id,
                    dimension=DistillationDimension.CONTEXT_PREREQ,
                    content=f"Preconditions for '{task}': {prereqs}.",
                    confidence=0.8,
                    metadata={"context_keys": list(context.keys())},
                )
            )

        # success_factor / failure_mode
        if outcome == "success":
            units.append(
                KnowledgeUnit(
                    unit_id=str(uuid.uuid4()),
                    source_record_id=exp_id,
                    dimension=DistillationDimension.SUCCESS_FACTOR,
                    content=f"Success attributed to: {steps[0] if steps else 'unknown step'}.",
                    confidence=0.75,
                    metadata={"step_count": len(steps)},
                )
            )
        else:
            units.append(
                KnowledgeUnit(
                    unit_id=str(uuid.uuid4()),
                    source_record_id=exp_id,
                    dimension=DistillationDimension.FAILURE_MODE,
                    content=(
                        f"Failure in task '{task}'. "
                        f"Last step attempted: {steps[-1] if steps else 'none'}. "
                        f"Review context: {list(context.keys())}."
                    ),
                    confidence=0.7,
                    metadata={"failed_step": len(steps)},
                )
            )

        result = DistilledKnowledge(
            experience_id=exp_id,
            knowledge_units=units,
            pattern_name=pattern_hint,
            raw_summary=(
                f"Experience '{exp_id}': {task} — outcome={outcome}, "
                f"{len(steps)} steps, context={list(context.keys())}."
            ),
        )

        _log.info(
            "[KnowledgeDistiller] distilled experience=%s outcome=%s units=%d",
            exp_id, outcome, len(units),
        )
        return result

    def extract_actionable_insight(self, knowledge_unit: KnowledgeUnit) -> str:
        """Convert a knowledge unit into a concise, actionable insight string.

        Parameters
        ----------
        knowledge_unit:
            The KnowledgeUnit to summarise.

        Returns
        -------
        str
            A single-sentence actionable insight suitable for an LLM system prompt.
        """
        templates: dict[DistillationDimension, str] = {
            DistillationDimension.ACTION_OUTCOME: "Insight: {c} — apply this "
            "outcome pattern when similar tasks arise.",
            DistillationDimension.CONTEXT_PREREQ: "Remember: {c} — "
            "verify these preconditions before attempting this class of task.",
            DistillationDimension.SUCCESS_FACTOR: "Do: {c} — "
            "replicate these success conditions in future similar tasks.",
            DistillationDimension.FAILURE_MODE: "Avoid: {c} — "
            "ensure these failure conditions are mitigated or absent.",
        }
        template = templates.get(knowledge_unit.dimension, "Note: {c}")
        return template.format(c=knowledge_unit.content)

    def summarize_pattern(
        self,
        pattern: str,
        evidence_count: int,
    ) -> PatternSummary:
        """Produce a PatternSummary from a pattern name and evidence count.

        Parameters
        ----------
        pattern:
            The name/identifier of the recurring pattern.
        evidence_count:
            Number of distinct experiences that exhibited this pattern.

        Returns
        -------
        PatternSummary
            A structured summary with confidence based on evidence count
            (>=10 experiences → high confidence).
        """
        confidence = (
            0.9 if evidence_count >= 10
            else 0.75 if evidence_count >= 5
            else 0.6 if evidence_count >= 2
            else 0.4
        )

        applicability_map = {
            "retry": "Applies when an operation fails transiently and can be safely retried.",
            "fallback": "Applies when a primary resource is unavailable and a secondary is configured.",
            "auth": "Applies when verifying user identity or permissions.",
            "write": "Applies when persisting data to a durable store.",
            "delete": "Applies when removing data that may be irrecoverable.",
        }
        applicability = next(
            (v for k, v in applicability_map.items() if k in pattern.lower()),
            f"Pattern '{pattern}' observed in {evidence_count} experiences.",
        )

        description = (
            f"Pattern '{pattern}' was identified across {evidence_count} "
            f"independent experience records. "
            f"{'High confidence — consistently observed.' if confidence >= 0.75 else 'Moderate confidence — verify in additional contexts.'}"
        )

        _log.info(
            "[KnowledgeDistiller] pattern=%s evidence=%d confidence=%.2f",
            pattern, evidence_count, confidence,
        )

        return PatternSummary(
            pattern_name=pattern,
            description=description,
            evidence_count=evidence_count,
            applicability=applicability,
            caveats="Cross-validate with diverse environments before treating as universal.",
            confidence=confidence,
        )

    def validate_internal_state(self) -> bool:
        """Return True when core runtime attributes are initialized."""
        return hasattr(self, "root") and hasattr(self, "output_dir")


Distiller = KnowledgeDistiller()
