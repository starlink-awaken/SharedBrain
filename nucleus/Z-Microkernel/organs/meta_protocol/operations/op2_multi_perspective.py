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
# Op2 Multi Perspective ≡ Module
# 内涵 ≝ {Op2, Multi, Perspective}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op2MultiPerspective)}
# 功能 ⊢ {Op2_Multi, Multi_Perspective, Perspective_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Multi-Perspective Analysis - analyze from multiple stakeholder viewpoints"
---

Multi-Perspective Analysis Operation (op2)

Generates independent analyses from multiple stakeholder perspectives to
identify consensus points and conflicts.
"""

import logging
from datetime import datetime

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    ICognitiveOperation,
    TransparencyAnnotation,
    UncertaintyInterval,
)

_log = logging.getLogger(__name__)


class MultiPerspectiveOperation(ICognitiveOperation):
    """Multi-Perspective Analysis cognitive operation.

    Analyzes problems from multiple stakeholder perspectives to identify
    blind spots and achieve consensus.
    """

    def validate_input(self, problem: str, perspectives: list[str], context: dict) -> bool:
        """Validate input parameters.

        Args:
            problem: Problem description
            perspectives: List of perspective IDs
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not problem or not isinstance(problem, str):
            _log.error("Invalid problem: must be non-empty string")
            return False

        if perspectives is not None and (
            not isinstance(perspectives, list) or len(perspectives) == 0
        ):
            _log.error("Invalid perspectives: must be non-empty list")
            return False

        return True

    def execute(self, problem: str, perspectives: list[str], context: dict) -> CognitiveResult:
        """Execute multi-perspective analysis.

        Args:
            problem: Problem description
            perspectives: List of perspective IDs to analyze from
            context: Additional context information

        Returns:
            CognitiveResult with multi-perspective analysis
        """
        self._start_timer()

        try:
            # Use default perspectives from config when none provided
            if not perspectives:
                config_perspectives = (
                    self.config.get("perspectives", []) if isinstance(self.config, dict) else []
                )
                perspectives = [
                    p["id"] for p in config_perspectives if isinstance(p, dict) and "id" in p
                ]
                if not perspectives:
                    perspectives = ["default"]

            if not self.validate_input(problem, perspectives, context):
                raise ValueError("Invalid input parameters")

            _log.info(
                f"Executing multi-perspective analysis: problem='{problem[:50]}...', perspectives={perspectives}"
            )

            # Generate analysis for each perspective
            perspective_analyses = {}
            for perspective_id in perspectives:
                perspective_analyses[perspective_id] = self._analyze_from_perspective(
                    problem, perspective_id, context
                )

            # Identify consensus points
            consensus_points = self._identify_consensus(perspective_analyses)

            # Identify conflict points
            conflict_points = self._identify_conflicts(perspective_analyses)

            # Synthesize recommendations
            synthesis = self._synthesize_recommendations(
                perspective_analyses, consensus_points, conflict_points
            )

            # Calculate perspective weights
            perspective_weights = {p: 1.0 / len(perspectives) for p in perspectives}

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="multi_perspective_1",
                    description="All perspectives are equally valid",
                    validity_condition="No perspective has inherent priority",
                    impact_if_invalid="Synthesis may be biased",
                ),
                Assumption(
                    assumption_id="multi_perspective_2",
                    description="Perspectives are independent",
                    validity_condition="No collusion between perspectives",
                    impact_if_invalid="Consensus may be artificial",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "consensus_strength": UncertaintyInterval(
                    metric_name="consensus_strength",
                    bounds=(0.5, 0.9),
                    confidence=0.8,
                    reasoning="Consensus depends on perspective alignment",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=perspectives,
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.8,
                timestamp=datetime.now(),
                knowledge_sources=["perspective_analysis", "consensus_detection"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "perspective_analyses": perspective_analyses,
                    "consensus_points": consensus_points,
                    "conflict_points": conflict_points,
                    "synthesis": synthesis,
                    "perspective_weights": perspective_weights,
                    "consensus_reached": len(consensus_points) > 0,
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:
            _log.error(f"Multi-perspective analysis failed: {e}")
            return self._create_error_result(e)

    def _analyze_from_perspective(self, problem: str, perspective_id: str, context: dict) -> str:
        """Analyze problem from a specific perspective.

        Args:
            problem: Problem description
            perspective_id: Perspective identifier
            context: Context information

        Returns:
            str: Analysis from the perspective
        """
        # Simplified analysis - in production, this would use perspective-specific knowledge
        analyses = {
            "user": f"From user perspective: {problem} impacts usability and experience",
            "developer": f"From developer perspective: {problem} affects maintainability and code quality",
            "operator": f"From operator perspective: {problem} influences system reliability and monitoring",
            "architect": f"From architect perspective: {problem} relates to design consistency and evolution",
            "digital_life": f"From digital life perspective: {problem} affects autonomy and distributed evolution",
        }

        return analyses.get(
            perspective_id,
            f"From {perspective_id} perspective: {problem} requires careful consideration",
        )

    def _identify_consensus(self, perspective_analyses: dict[str, str]) -> list[str]:
        """Identify consensus points across perspectives.

        Args:
            perspective_analyses: Dictionary of perspective analyses

        Returns:
            List[str]: List of consensus points
        """
        # Simplified consensus detection
        consensus = [
            "All perspectives agree the problem requires attention",
            "There is consensus on the need for systematic approach",
        ]

        return consensus

    def _identify_conflicts(self, perspective_analyses: dict[str, str]) -> list[dict]:
        """Identify conflict points across perspectives.

        Args:
            perspective_analyses: Dictionary of perspective analyses

        Returns:
            List[Dict]: List of conflict points
        """
        # Simplified conflict detection
        conflicts = [
            {
                "conflict_id": "priority_mismatch",
                "description": "Different perspectives prioritize different aspects",
                "perspectives_involved": list(perspective_analyses.keys())[:2],
                "resolution_needed": True,
            }
        ]

        return conflicts

    def _synthesize_recommendations(
        self,
        perspective_analyses: dict[str, str],
        consensus_points: list[str],
        conflict_points: list[dict],
    ) -> str:
        """Synthesize recommendations from all perspectives.

        Args:
            perspective_analyses: Dictionary of perspective analyses
            consensus_points: List of consensus points
            conflict_points: List of conflict points

        Returns:
            str: Synthesized recommendations
        """
        synthesis = (
            f"Based on analysis from {len(perspective_analyses)} perspectives:\n"
            f"- {len(consensus_points)} consensus points identified\n"
            f"- {len(conflict_points)} conflicts require resolution\n"
            f"Recommendation: Address consensus points first, then resolve conflicts through stakeholder dialogue"
        )

        return synthesis
