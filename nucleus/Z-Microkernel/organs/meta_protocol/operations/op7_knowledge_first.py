from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Op7 Knowledge First ≡ Module
# 内涵 ≝ {Op7, Knowledge, First}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op7KnowledgeFirst)}
# 功能 ⊢ {Op7_Knowledge, Knowledge_First, First_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Knowledge First - retrieve trusted knowledge before generating content"
---

Knowledge First Operation (op7)

Retrieves knowledge from trusted sources before generating responses to
ensure grounding in established information.
"""

import logging
from datetime import datetime
from typing import Any

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    ICognitiveOperation,
    TransparencyAnnotation,
    UncertaintyInterval,
)

_log = logging.getLogger(__name__)


class KnowledgeRetrievalError(RuntimeError):
    """Raised when op7 cannot retrieve trusted knowledge."""


class KnowledgeFirstOperation(ICognitiveOperation):
    """Knowledge First cognitive operation.

    Retrieves knowledge from D-Memory before generating responses to ensure
    content is grounded in trusted information.
    """

    def __init__(self, config: Any, memory_api: Any = None):
        """Initialize with config and optional memory API.

        Args:
            config: Configuration object
            memory_api: D-Memory UnifiedMemoryAPI instance (optional)
        """
        super().__init__(config)
        self.memory_api = memory_api

    def validate_input(
        self, query: str, knowledge_sources: list[str] | None, context: dict
    ) -> bool:
        """Validate input parameters.

        Args:
            query: Query string
            knowledge_sources: Knowledge sources list
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not query or not isinstance(query, str):
            _log.error("Invalid query: must be non-empty string")
            return False

        return True

    def execute(
        self, query: str, knowledge_sources: list[str] | None, context: dict
    ) -> CognitiveResult:
        """Execute knowledge-first retrieval.

        Args:
            query: Query description
            knowledge_sources: Knowledge source list (optional)
            context: Additional context information

        Returns:
            CognitiveResult with retrieved knowledge and synthesized response
        """
        self._start_timer()

        try:
            if not self.validate_input(query, knowledge_sources, context):
                raise ValueError("Invalid input parameters")

            _log.info(f"Executing knowledge-first retrieval: query='{query[:50]}...'")

            # Retrieve knowledge from D-Memory
            retrieved_knowledge = self._retrieve_knowledge(query, knowledge_sources)

            # Synthesize response based on knowledge
            synthesized_response = self._synthesize_with_knowledge(query, retrieved_knowledge)

            # Track knowledge sources
            sources_used = [k.get("source", "unknown") for k in retrieved_knowledge]

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="knowledge_first_1",
                    description="Retrieved knowledge is trustworthy",
                    validity_condition="Knowledge sources are verified",
                    impact_if_invalid="Response may contain inaccurate information",
                ),
                Assumption(
                    assumption_id="knowledge_first_2",
                    description="Knowledge is up-to-date",
                    validity_condition="Knowledge base is regularly updated",
                    impact_if_invalid="Response may be outdated",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "knowledge_coverage": UncertaintyInterval(
                    metric_name="knowledge_coverage",
                    bounds=(0.5, 0.9),
                    confidence=0.7,
                    reasoning="Coverage depends on knowledge base completeness",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["knowledge_base"],
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.8,
                timestamp=datetime.now(),
                knowledge_sources=sources_used,
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "retrieved_knowledge": retrieved_knowledge,
                    "knowledge_sources": sources_used,
                    "synthesized_response": synthesized_response,
                    "retrieval_summary": {
                        "knowledge_items": len(retrieved_knowledge),
                        "sources_consulted": len(set(sources_used)),
                    },
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (KnowledgeRetrievalError, OSError, ValueError, AttributeError, TypeError) as e:
            _log.error(f"Knowledge-first retrieval failed: {e}")
            return self._create_error_result(e)

    def _retrieve_knowledge(
        self, query: str, knowledge_sources: list[str] | None
    ) -> list[dict[str, Any]]:
        """Retrieve knowledge from D-Memory.

        Args:
            query: Query string
            knowledge_sources: Optional list of source filters

        Returns:
            List[Dict]: Retrieved knowledge items
        """
        if self.memory_api is None:
            raise KnowledgeRetrievalError("D-Memory unavailable for op7 knowledge-first retrieval")

        import inspect

        try:
            if hasattr(self.memory_api, "query_sync"):
                knowledge = self.memory_api.query_sync(query)
            elif hasattr(self.memory_api, "query"):
                try:
                    knowledge = self.memory_api.query(query=query)
                except TypeError:
                    knowledge = self.memory_api.query(query)
            else:
                raise KnowledgeRetrievalError(
                    "D-Memory memory_api does not expose query_sync/query retrieval surface"
                )

            # Handle async returns gracefully (when called from sync context)
            if inspect.iscoroutine(knowledge):
                knowledge.close()
                raise KnowledgeRetrievalError(
                    "D-Memory returned async query result to sync op7 retrieval"
                )

            normalized = self._normalize_knowledge_items(knowledge)
            if knowledge_sources:
                normalized = [
                    item
                    for item in normalized
                    if isinstance(item.get("source"), str) and item["source"] in knowledge_sources
                ]
            return normalized

        except Exception as e:  # noqa: BLE001
            if isinstance(e, KnowledgeRetrievalError):
                raise

            raise KnowledgeRetrievalError(f"Knowledge retrieval failed: {e}") from e

    def _normalize_knowledge_items(self, knowledge: object) -> list[dict[str, Any]]:
        if hasattr(knowledge, "items") and isinstance(knowledge.items, list):
            raw_items = knowledge.items
        elif isinstance(knowledge, list):
            raw_items = knowledge
        elif knowledge:
            raw_items = [knowledge]
        else:
            raw_items = []

        normalized: list[dict[str, Any]] = []
        for item in raw_items:
            if isinstance(item, dict):
                content = item.get("content", item.get("description", "No content"))
                source = item.get("source", "unknown")
                relevance = item.get("relevance", item.get("score", 0.0))
                metadata = item.get("metadata")
            else:
                content = getattr(item, "content", getattr(item, "description", str(item)))
                source = getattr(item, "source", "unknown")
                relevance = getattr(item, "relevance", getattr(item, "score", 0.0))
                metadata = getattr(item, "metadata", None)

            payload: dict[str, Any] = {
                "content": content,
                "source": source,
                "relevance": relevance,
            }
            if metadata is not None:
                payload["metadata"] = metadata
            normalized.append(payload)
        return normalized

    def _synthesize_with_knowledge(
        self, query: str, retrieved_knowledge: list[dict[str, Any]]
    ) -> str:
        """Synthesize response based on retrieved knowledge.

        Args:
            query: Original query
            retrieved_knowledge: Retrieved knowledge items

        Returns:
            str: Synthesized response
        """
        if not retrieved_knowledge:
            return f"No knowledge base available. Response generated for query: {query}."

        # Simple synthesis - in production, this would be more sophisticated
        knowledge_summary = "\n".join(
            [
                f"- {k.get('content', k.get('description', 'No content'))}"
                for k in retrieved_knowledge[:5]  # Limit to top 5
            ]
        )

        response = (
            f"Based on {len(retrieved_knowledge)} knowledge items:\n"
            f"{knowledge_summary}\n\n"
            f"Synthesized response: The query '{query}' is addressed by the above knowledge."
        )

        return response
