# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---
"""
Evolution Feedback Loop to FactGraph

Connects D-Genesis.Evolution → D-Memory.FactGraph by syncing approved
evolution results (patterns, rules, constraints) back to FactGraph.

This closes Breakpoint #3: evolution results must feed back into
knowledge representation for continuous learning.
"""

from __future__ import annotations

import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

logger = logging.getLogger(__name__)


@dataclass
class EvolutionFeedback:
    """Feedback item to sync to FactGraph."""

    feedback_id: str
    evolution_type: str  # "pattern", "rule", "constraint", "archetype"
    source_file: str
    content: str
    rationale: str
    accepted: bool
    fitness_score: float
    timestamp: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)


class EvolutionFeedbackBridge(BaseMembrane):
    """Bridges approved evolution results to FactGraph for persistent knowledge.

    Workflow:
        1. EvolutionLoop produces EvolutionResult (approved/rejected candidates)
        2. EvolutionFeedbackBridge.convert_result() → EvolutionFeedback
        3. EvolutionFeedbackBridge.sync_to_fact_graph() → writes triples
        4. FactGraph stores as queryable knowledge for future retrieval

    This ensures system learning is persistent and shareable across nodes.
    """

    NAMESPACE = "evolution"

    def __init__(self, fact_graph: FactGraph | None = None):
        super().__init__(metadata_path="organs/D-Genesis/organs/evolution_feedback_bridge.py")
        self._fact_graph = fact_graph
        self._feedback_count = 0
        self._sync_errors = 0

        if fact_graph is None:
            logger.warning("EvolutionFeedbackBridge initialized without FactGraph; sync disabled")
            return

        logger.info("EvolutionFeedbackBridge initialized with FactGraph")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def convert_result(self, evolution_result: dict[str, Any]) -> EvolutionFeedback | None:
        """Convert EvolutionResult dict to EvolutionFeedback for syncing.

        Args:
            evolution_result: Dict from EvolutionLoop.run_cycle() with keys:
                - candidate: EvolutionCandidate object
                - accepted: bool
                - audit_report: dict
                - timestamp: float

        Returns:
            EvolutionFeedback if conversion successful, None otherwise
        """
        try:
            candidate = evolution_result.get("candidate")
            if candidate is None:
                logger.warning("EvolutionResult missing 'candidate' field")
                return None

            # Handle both dict and object forms
            if isinstance(candidate, dict):
                source_file = candidate.get("source_file", "unknown")
                proposed_change = candidate.get("proposed_change", "")
                rationale = candidate.get("rationale", "")
                fitness_score = float(candidate.get("fitness_score", 0.0))
            else:
                source_file = getattr(candidate, "source_file", "unknown")
                proposed_change = getattr(candidate, "proposed_change", "")
                rationale = getattr(candidate, "rationale", "")
                fitness_score = float(getattr(candidate, "fitness_score", 0.0))

            accepted = evolution_result.get("accepted", False)
            timestamp = evolution_result.get("timestamp", time.time())
            audit_report = evolution_result.get("audit_report", {})

            # Infer evolution type from content
            evolution_type = self._infer_evolution_type(proposed_change, source_file)

            feedback = EvolutionFeedback(
                feedback_id=str(uuid.uuid4()),
                evolution_type=evolution_type,
                source_file=source_file,
                content=proposed_change,
                rationale=rationale,
                accepted=accepted,
                fitness_score=fitness_score,
                timestamp=timestamp,
                metadata={
                    "audit_report": audit_report,
                    "namespace": self.NAMESPACE,
                },
            )

            return feedback

        except (AttributeError, TypeError, ValueError, OSError) as e:
            logger.error(f"Failed to convert EvolutionResult: {e}")
            return None

    def sync_to_fact_graph(self, feedback: EvolutionFeedback) -> str | None:
        """Sync evolution feedback to FactGraph as persistent triples.

        Args:
            feedback: EvolutionFeedback object to sync

        Returns:
            Triple subject ID if sync successful, None otherwise
        """
        fact_graph = self._fact_graph
        if fact_graph is None:
            logger.warning("Cannot sync: FactGraph not configured")
            return None

        try:
            subject = f"{self.NAMESPACE}:{feedback.feedback_id}"

            # Core entity type
            fact_graph.add_fact(
                subject,
                "rdf:type",
                f"evolution:{feedback.evolution_type}",
                {"namespace": self.NAMESPACE},
            )

            # Source file
            fact_graph.add_fact(
                subject,
                "evolution:sourceFile",
                feedback.source_file,
                {"timestamp": str(feedback.timestamp)},
            )

            # Accepted status
            fact_graph.add_fact(
                subject,
                "evolution:accepted",
                str(feedback.accepted),
                {"timestamp": str(feedback.timestamp)},
            )

            # Fitness score
            fact_graph.add_fact(
                subject,
                "evolution:fitnessScore",
                str(feedback.fitness_score),
                {"timestamp": str(feedback.timestamp)},
            )

            # Rationale (truncated for storage)
            rationale_truncated = feedback.rationale[:500] if feedback.rationale else ""
            if rationale_truncated:
                fact_graph.add_fact(
                    subject,
                    "evolution:rationale",
                    rationale_truncated,
                    {},
                )

            # Content (store as artifact for large changes)
            if feedback.content:
                fact_graph.add_fact(
                    subject,
                    "evolution:hasContent",
                    f"{subject}:content",
                    {},
                )
                # Store content as artifact reference
                # Use getattr to avoid LSP issues - method exists at runtime
                record_artifact_fn = getattr(fact_graph, "record_artifact", None)
                if callable(record_artifact_fn):
                    record_artifact_fn(
                        f"{subject}:content",
                        "evolution_content",
                        feedback.content[:10000],  # Limit artifact size
                        worker_id="evolution_feedback_bridge",
                    )

            # Timestamp
            fact_graph.add_fact(
                subject,
                "dc:created",
                time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(feedback.timestamp)),
                {},
            )

            # Audit metadata if available
            if feedback.metadata.get("audit_report"):
                fact_graph.add_fact(
                    subject,
                    "evolution:hasAuditReport",
                    f"{subject}:audit",
                    {},
                )

            self._feedback_count += 1
            logger.info(
                f"Synced evolution feedback #{self._feedback_count}: "
                f"{feedback.evolution_type} accepted={feedback.accepted} "
                f"score={feedback.fitness_score:.2f}"
            )

            return subject

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            self._sync_errors += 1
            logger.error(f"Failed to sync feedback to FactGraph: {e}")
            return None

    def sync_batch(self, feedback_list: list[EvolutionFeedback]) -> dict[str, Any]:
        """Sync multiple feedback items in batch.

        Args:
            feedback_list: List of EvolutionFeedback objects

        Returns:
            Summary dict with counts and results
        """
        if self._fact_graph is None:
            return {"status": "error", "message": "FactGraph not configured"}

        results = {
            "total": len(feedback_list),
            "successful": 0,
            "failed": 0,
            "subject_ids": [],
        }

        for feedback in feedback_list:
            subject_id = self.sync_to_fact_graph(feedback)
            if subject_id:
                results["successful"] += 1
                results["subject_ids"].append(subject_id)
            else:
                results["failed"] += 1

        logger.info(
            f"Batch sync complete: {results['successful']}/{results['total']} successful, "
            f"{results['failed']} failed"
        )

        return results

    def query_evolution_history(
        self,
        evolution_type: str | None = None,
        accepted_only: bool = False,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Query evolution history from FactGraph.

        Args:
            evolution_type: Filter by type (pattern, rule, constraint, archetype)
            accepted_only: Only return accepted evolutions
            limit: Max results to return

        Returns:
            List of evolution history records
        """
        if self._fact_graph is None:
            logger.warning("Cannot query: FactGraph not configured")
            return []

        try:
            # Query base evolution entities
            if evolution_type:
                results = self._fact_graph.query(
                    pred="rdf:type", obj=f"evolution:{evolution_type}"
                )
            else:
                # Get all evolution types
                results = []
                for etype in ["pattern", "rule", "constraint", "archetype"]:
                    results.extend(
                        self._fact_graph.query(pred="rdf:type", obj=f"evolution:{etype}")
                    )

            # Build history records
            history = []
            for r in results[:limit]:
                subject = r.get("sub", "")
                if not subject.startswith(f"{self.NAMESPACE}:"):
                    continue

                # Get all facts for this subject
                facts = self._fact_graph.query(sub=subject)
                record = {"subject": subject}

                for fact in facts:
                    pred = fact.get("pred", "")
                    obj = fact.get("obj", "")

                    if pred == "evolution:sourceFile":
                        record["source_file"] = obj
                    elif pred == "evolution:accepted":
                        record["accepted"] = obj == "True"
                    elif pred == "evolution:fitnessScore":
                        record["fitness_score"] = float(obj)
                    elif pred == "dc:created":
                        record["timestamp"] = obj
                    elif pred == "evolution:rationale":
                        record["rationale"] = obj

                # Filter by acceptance if requested
                if accepted_only and not record.get("accepted", False):
                    continue

                history.append(record)

            logger.info(f"Queried evolution history: {len(history)} records")
            return history

        except (OSError, ValueError, KeyError, RuntimeError) as e:
            logger.error(f"Failed to query evolution history: {e}")
            return []

    def get_stats(self) -> dict[str, Any]:
        """Get bridge statistics."""
        return {
            "feedback_synced": self._feedback_count,
            "sync_errors": self._sync_errors,
            "fact_graph_configured": self._fact_graph is not None,
            "namespace": self.NAMESPACE,
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _infer_evolution_type(self, content: str, source_file: str) -> str:
        """Infer evolution type from content and context.

        Args:
            content: Proposed change content
            source_file: Source file path

        Returns:
            One of: pattern, rule, constraint, archetype
        """
        content_lower = content.lower()
        file_lower = source_file.lower()

        # Archetype: complete new component or role
        if "class " in content and ("def " in content or "async def" in content):
            if file_lower.endswith("py") and any(
                x in file_lower
                for x in ["archetype", "role", "agent", "worker", "skill"]
            ):
                return "archetype"

        # Constraint: validation, limits, guards
        if any(
            kw in content_lower
            for kw in [
                "constraint",
                "validate",
                "ensure",
                "limit",
                "guard",
                "check",
                "verify",
            ]
        ):
            return "constraint"

        # Rule: logic, behavior, transformation
        if any(kw in content_lower for kw in ["rule", "policy", "strategy", "logic"]):
            return "rule"

        # Default: pattern
        return "pattern"


# Singleton for easy access
_global_bridge: EvolutionFeedbackBridge | None = None


def get_evolution_feedback_bridge() -> EvolutionFeedbackBridge:
    """Get or create global EvolutionFeedbackBridge singleton."""
    global _global_bridge
    if _global_bridge is None:
        # Lazy-load FactGraph on first access
        try:
            from organs.D_Memory.organs.fact_graph import get_fact_graph

            fact_graph = get_fact_graph()
            _global_bridge = EvolutionFeedbackBridge(fact_graph)
        except (ImportError, OSError, RuntimeError) as e:
            logger.warning(f"Failed to initialize EvolutionFeedbackBridge: {e}")
            _global_bridge = EvolutionFeedbackBridge(None)

    return _global_bridge
