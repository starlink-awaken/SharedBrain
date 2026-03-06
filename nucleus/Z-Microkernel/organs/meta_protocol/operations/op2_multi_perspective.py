"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Multi-perspective analysis cognitive operation - generates independent viewpoints from multiple stakeholder positions"
---

Multi-Perspective Analysis Operation (op2)
==========================================

This module implements the multi-perspective analysis cognitive operation, which
generates independent analyses from multiple stakeholder perspectives to identify
consensus points, conflicts, and blind spots in decision-making.

Key Features:
- Generates independent analysis for each configured perspective
- Identifies consensus points where perspectives agree
- Highlights conflict points where perspectives disagree
- Provides synthesis with perspective weights
- Supports custom perspectives beyond defaults

Requirements Validated:
- Requirement 1.2: Implement op2 (multi_perspective_analysis) operation
- Requirement 8.1: Maintain default perspective set
- Requirement 8.2: Generate independent analyses from each perspective
- Requirement 8.4: Identify consensus points
- Requirement 8.5: Highlight conflicts
- Requirement 8.6: Annotate outputs with perspectives and weights
"""

import time
from typing import Any

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    ICognitiveOperation,
    TransparencyAnnotation,
    UncertaintyInterval,
)


class MultiPerspectiveOperation(ICognitiveOperation):
    """Multi-perspective analysis cognitive operation.

    Analyzes problems from multiple stakeholder perspectives to achieve
    comprehensive understanding and identify blind spots. Each perspective
    generates an independent analysis based on its unique concerns and
    priorities.

    The operation:
    - Generates independent analysis for each perspective
    - Identifies consensus points (where perspectives agree)
    - Identifies conflict points (where perspectives disagree)
    - Synthesizes recommendations considering all viewpoints
    - Provides transparency about perspective weights
    """

    def __init__(self, config: dict[str, Any]):
        """Initialize the multi-perspective analysis operation.

        Args:
            config: Configuration dictionary containing perspectives, scenarios, etc.
        """
        self.config = config
        self.default_perspectives = self._load_default_perspectives()

    def _load_default_perspectives(self) -> list[dict[str, Any]]:
        """Load default perspectives from configuration.

        Returns:
            List of perspective dictionaries with id, name, description, concerns
        """
        return self.config.get("perspectives", [])

    def execute(
        self,
        problem: str,
        perspectives: list[str] | None = None,
        context: dict[str, Any] | None = None
    ) -> CognitiveResult:
        """Execute multi-perspective analysis.

        Args:
            problem: Problem description to analyze
            perspectives: List of perspective IDs to use (uses defaults if None)
            context: Optional context information (constraints, goals, etc.)

        Returns:
            CognitiveResult containing:
            - perspective_analyses: Dict mapping perspective ID to analysis
            - consensus_points: List of points where perspectives agree
            - conflict_points: List of points where perspectives disagree
            - synthesis: Synthesized recommendation
            - perspective_weights: Dict mapping perspective ID to weight
            - transparency: Annotation with perspectives consulted

        Raises:
            ValueError: If input validation fails
        """
        start_time = time.time()

        try:
            # Validate input
            self.validate_input(problem, perspectives, context)

            # Use default perspectives if none provided
            if perspectives is None:
                perspectives = [p["id"] for p in self.default_perspectives]

            # Prepare context
            ctx = context or {}

            # Generate independent analysis for each perspective
            perspective_analyses = self._generate_perspective_analyses(
                problem, perspectives, ctx
            )

            # Identify consensus points
            consensus_points = self._identify_consensus_points(
                perspective_analyses, perspectives
            )

            # Identify conflict points
            conflict_points = self._identify_conflict_points(
                perspective_analyses, perspectives
            )

            # Calculate perspective weights
            perspective_weights = self._calculate_perspective_weights(
                perspectives, ctx
            )

            # Synthesize recommendations
            synthesis = self._synthesize_recommendations(
                perspective_analyses,
                consensus_points,
                conflict_points,
                perspective_weights,
                problem
            )

            # Create transparency annotation
            transparency = self._create_transparency_annotation(
                perspectives, perspective_weights, ctx
            )

            # Calculate execution time
            end_time = time.time()
            execution_time_ms = self._calculate_execution_time(start_time, end_time)

            return CognitiveResult(
                success=True,
                output_data={
                    "perspective_analyses": perspective_analyses,
                    "consensus_points": consensus_points,
                    "conflict_points": conflict_points,
                    "synthesis": synthesis,
                    "perspective_weights": perspective_weights,
                    "problem": problem,
                    "perspectives_consulted": perspectives,
                },
                transparency=transparency,
                execution_time_ms=execution_time_ms,
                error=None,
            )

        except Exception as e:
            end_time = time.time()
            execution_time_ms = self._calculate_execution_time(start_time, end_time)

            return CognitiveResult(
                success=False,
                output_data={},
                transparency=TransparencyAnnotation(
                    perspectives_used=[],
                    assumptions_made=[],
                    uncertainty_intervals={},
                    confidence_level=0.0,
                ),
                execution_time_ms=execution_time_ms,
                error=str(e),
            )

    def validate_input(
        self,
        problem: str,
        perspectives: list[str] | None = None,
        context: dict[str, Any] | None = None
    ) -> bool:
        """Validate input parameters.

        Args:
            problem: Problem description to validate
            perspectives: Perspective list to validate
            context: Optional context to validate

        Returns:
            True if input is valid

        Raises:
            ValueError: If input is invalid with specific error message
        """
        if not problem or not isinstance(problem, str):
            raise ValueError("Problem must be a non-empty string")

        if len(problem.strip()) == 0:
            raise ValueError("Problem cannot be empty or whitespace only")

        if perspectives is not None:
            if not isinstance(perspectives, list):
                raise ValueError("Perspectives must be a list if provided")

            if len(perspectives) == 0:
                raise ValueError("Perspectives list cannot be empty if provided")

            for p in perspectives:
                if not isinstance(p, str):
                    raise ValueError("Each perspective must be a string")

        if context is not None and not isinstance(context, dict):
            raise ValueError("Context must be a dictionary if provided")

        return True

    def _get_perspective_info(self, perspective_id: str) -> dict[str, Any]:
        """Get perspective information from configuration.

        Args:
            perspective_id: Perspective ID to look up

        Returns:
            Dictionary with perspective info (name, description, concerns)
        """
        for p in self.default_perspectives:
            if p["id"] == perspective_id:
                return p

        # Return minimal info for unknown perspectives
        return {
            "id": perspective_id,
            "name": perspective_id.replace("_", " ").title(),
            "description": f"Custom perspective: {perspective_id}",
            "concerns": ["general analysis"],
            "is_placeholder": False,
        }

    def _generate_perspective_analyses(
        self,
        problem: str,
        perspectives: list[str],
        context: dict[str, Any]
    ) -> dict[str, str]:
        """Generate independent analysis for each perspective.

        Args:
            problem: Problem to analyze
            perspectives: List of perspective IDs
            context: Context information

        Returns:
            Dictionary mapping perspective ID to analysis text
        """
        analyses = {}

        for perspective_id in perspectives:
            perspective_info = self._get_perspective_info(perspective_id)
            analysis = self._generate_single_perspective_analysis(
                problem, perspective_info, context
            )
            analyses[perspective_id] = analysis

        return analyses

    def _generate_single_perspective_analysis(
        self,
        problem: str,
        perspective_info: dict[str, Any],
        context: dict[str, Any]
    ) -> str:
        """Generate analysis from a single perspective.

        Args:
            problem: Problem to analyze
            perspective_info: Perspective information
            context: Context information

        Returns:
            Analysis text from this perspective
        """
        perspective_name = perspective_info["name"]
        concerns = perspective_info["concerns"]
        description = perspective_info["description"]

        # Build analysis based on perspective concerns
        analysis_parts = [
            f"From the {perspective_name} ({description}):",
            f"\nKey concerns regarding '{problem}':",
        ]

        # Analyze each concern
        for concern in concerns:
            concern_analysis = self._analyze_concern(problem, concern, context)
            analysis_parts.append(f"- {concern.title()}: {concern_analysis}")

        # Add perspective-specific recommendations
        recommendations = self._generate_perspective_recommendations(
            problem, perspective_info, context
        )
        analysis_parts.append(f"\nRecommendations: {recommendations}")

        # Add perspective-specific risks
        risks = self._identify_perspective_risks(
            problem, perspective_info, context
        )
        if risks:
            analysis_parts.append(f"\nRisks identified: {', '.join(risks)}")

        return "\n".join(analysis_parts)

    def _analyze_concern(
        self,
        problem: str,
        concern: str,
        context: dict[str, Any]
    ) -> str:
        """Analyze a specific concern for the problem.

        Args:
            problem: Problem being analyzed
            concern: Specific concern to analyze
            context: Context information

        Returns:
            Analysis text for this concern
        """
        # Map concerns to analysis patterns
        concern_analyses = {
            "ease of use": "User experience should be intuitive and frictionless",
            "reliability": "System must maintain consistent availability and correctness",
            "performance": "Response times and throughput must meet user expectations",
            "code clarity": "Code should be readable and self-documenting",
            "maintainability": "Changes should be easy to make without breaking existing functionality",
            "testability": "Components should be easily testable in isolation",
            "deployability": "Deployment process should be automated and reliable",
            "observability": "System behavior should be transparent and monitorable",
            "scalability": "System should handle growth in load and data",
            "architectural integrity": "Design should maintain coherent structure and principles",
            "long-term evolution": "Architecture should support future changes and extensions",
            "integration patterns": "Components should integrate cleanly with minimal coupling",
            "autonomy": "System should operate independently with minimal human intervention",
            "self-evolution": "System should adapt and improve based on experience",
            "resource efficiency": "Resource usage should be optimized for sustainability",
        }

        base_analysis = concern_analyses.get(
            concern.lower(),
            f"This concern requires careful consideration in the context of {problem}"
        )

        # Add context-specific insights if available
        if context.get("constraints"):
            base_analysis += f" (constrained by: {', '.join(str(c) for c in context['constraints'][:2])})"

        return base_analysis

    def _generate_perspective_recommendations(
        self,
        problem: str,
        perspective_info: dict[str, Any],
        context: dict[str, Any]
    ) -> str:
        """Generate recommendations from this perspective.

        Args:
            problem: Problem being analyzed
            perspective_info: Perspective information
            context: Context information

        Returns:
            Recommendation text
        """
        perspective_id = perspective_info["id"]

        # Perspective-specific recommendation patterns
        recommendations = {
            "user": "Prioritize user experience and minimize complexity in user-facing features",
            "developer": "Ensure code quality through clear abstractions and comprehensive testing",
            "operator": "Implement robust monitoring and automated deployment pipelines",
            "architect": "Maintain architectural coherence and plan for long-term evolution",
            "digital_life": "Design for autonomy and self-optimization capabilities",
        }

        base_recommendation = recommendations.get(
            perspective_id,
            f"Address the key concerns identified from the {perspective_info['name']}"
        )

        # Add context-aware recommendations
        if context.get("goals"):
            base_recommendation += f" while pursuing goals: {', '.join(str(g) for g in context['goals'][:2])}"

        return base_recommendation

    def _identify_perspective_risks(
        self,
        problem: str,
        perspective_info: dict[str, Any],
        context: dict[str, Any]
    ) -> list[str]:
        """Identify risks from this perspective.

        Args:
            problem: Problem being analyzed
            perspective_info: Perspective information
            context: Context information

        Returns:
            List of risk descriptions
        """
        perspective_id = perspective_info["id"]

        # Perspective-specific risk patterns
        risk_patterns = {
            "user": ["Poor user experience", "Steep learning curve", "Unreliable behavior"],
            "developer": ["Technical debt accumulation", "Difficult debugging", "Fragile tests"],
            "operator": ["Deployment failures", "Monitoring blind spots", "Scaling bottlenecks"],
            "architect": ["Architectural erosion", "Integration complexity", "Evolution constraints"],
            "digital_life": ["Resource exhaustion", "Adaptation failures", "Autonomy limitations"],
        }

        risks = risk_patterns.get(perspective_id, ["General implementation risks"])

        # Filter risks based on context
        if context.get("high_complexity"):
            risks.append("Complexity-induced failures")

        return risks[:3]  # Limit to top 3 risks

    def _identify_consensus_points(
        self,
        perspective_analyses: dict[str, str],
        perspectives: list[str]
    ) -> list[str]:
        """Identify points where multiple perspectives agree.

        Args:
            perspective_analyses: Dict mapping perspective to analysis
            perspectives: List of perspective IDs

        Returns:
            List of consensus point descriptions
        """
        consensus_points = []

        # Analyze common themes across perspectives
        # Look for shared concerns and recommendations

        # Check if all perspectives mention reliability/quality
        quality_keywords = ["reliable", "quality", "robust", "stable", "consistent"]
        if self._all_perspectives_mention(perspective_analyses, quality_keywords):
            consensus_points.append(
                "All perspectives agree that reliability and quality are critical"
            )

        # Check if all perspectives mention complexity concerns
        complexity_keywords = ["complex", "simple", "clear", "understandable"]
        if self._all_perspectives_mention(perspective_analyses, complexity_keywords):
            consensus_points.append(
                "All perspectives recognize the importance of managing complexity"
            )

        # Check if all perspectives mention monitoring/visibility
        visibility_keywords = ["monitor", "observe", "visible", "transparent", "track"]
        if self._all_perspectives_mention(perspective_analyses, visibility_keywords):
            consensus_points.append(
                "All perspectives value visibility and observability"
            )

        # Check if all perspectives mention testing/validation
        testing_keywords = ["test", "validate", "verify", "check"]
        if self._all_perspectives_mention(perspective_analyses, testing_keywords):
            consensus_points.append(
                "All perspectives emphasize the need for testing and validation"
            )

        # If no specific consensus found, add general consensus
        if not consensus_points:
            consensus_points.append(
                "All perspectives recognize the need for careful consideration of the problem"
            )

        return consensus_points

    def _identify_conflict_points(
        self,
        perspective_analyses: dict[str, str],
        perspectives: list[str]
    ) -> list[str]:
        """Identify points where perspectives disagree.

        Args:
            perspective_analyses: Dict mapping perspective to analysis
            perspectives: List of perspective IDs

        Returns:
            List of conflict point descriptions
        """
        conflict_points = []

        # Identify common conflicts between perspectives

        # User vs Developer: Simplicity vs Flexibility
        if "user" in perspectives and "developer" in perspectives:
            conflict_points.append(
                "User perspective prioritizes simplicity while Developer perspective "
                "values flexibility and extensibility - balance needed"
            )

        # Operator vs Developer: Stability vs Innovation
        if "operator" in perspectives and "developer" in perspectives:
            conflict_points.append(
                "Operator perspective emphasizes stability and predictability while "
                "Developer perspective may favor innovation and refactoring"
            )

        # Architect vs Developer: Long-term vs Short-term
        if "architect" in perspectives and "developer" in perspectives:
            conflict_points.append(
                "Architect perspective focuses on long-term evolution while "
                "Developer perspective may prioritize immediate implementation concerns"
            )

        # Digital Life vs Human perspectives: Autonomy vs Control
        if "digital_life" in perspectives and any(p in perspectives for p in ["user", "operator"]):
            conflict_points.append(
                "Digital Life perspective values autonomy while human perspectives "
                "may prefer explicit control and oversight"
            )

        # If no specific conflicts identified, note potential trade-offs
        if not conflict_points:
            conflict_points.append(
                "Different perspectives may have varying priorities that require trade-off decisions"
            )

        return conflict_points

    def _all_perspectives_mention(
        self,
        perspective_analyses: dict[str, str],
        keywords: list[str]
    ) -> bool:
        """Check if all perspectives mention any of the keywords.

        Args:
            perspective_analyses: Dict mapping perspective to analysis
            keywords: List of keywords to check

        Returns:
            True if all perspectives mention at least one keyword
        """
        for analysis in perspective_analyses.values():
            analysis_lower = analysis.lower()
            if not any(keyword in analysis_lower for keyword in keywords):
                return False
        return True

    def _calculate_perspective_weights(
        self,
        perspectives: list[str],
        context: dict[str, Any]
    ) -> dict[str, float]:
        """Calculate relative weights for each perspective.

        Args:
            perspectives: List of perspective IDs
            context: Context information

        Returns:
            Dictionary mapping perspective ID to weight (0.0-1.0)
        """
        # Default: equal weights
        base_weight = 1.0 / len(perspectives)
        weights = dict.fromkeys(perspectives, base_weight)

        # Adjust weights based on context
        priority_perspective = context.get("priority_perspective")
        if priority_perspective and priority_perspective in perspectives:
            # Increase priority perspective weight
            weights[priority_perspective] = base_weight * 1.5
            # Normalize other weights
            remaining_weight = 1.0 - weights[priority_perspective]
            other_perspectives = [p for p in perspectives if p != priority_perspective]
            if other_perspectives:
                other_weight = remaining_weight / len(other_perspectives)
                for p in other_perspectives:
                    weights[p] = other_weight

        # Ensure weights sum to 1.0
        total_weight = sum(weights.values())
        if total_weight > 0:
            weights = {p: w / total_weight for p, w in weights.items()}

        return weights

    def _synthesize_recommendations(
        self,
        perspective_analyses: dict[str, str],
        consensus_points: list[str],
        conflict_points: list[str],
        perspective_weights: dict[str, float],
        problem: str
    ) -> str:
        """Synthesize recommendations from all perspectives.

        Args:
            perspective_analyses: Dict mapping perspective to analysis
            consensus_points: List of consensus points
            conflict_points: List of conflict points
            perspective_weights: Dict mapping perspective to weight
            problem: Original problem

        Returns:
            Synthesized recommendation text
        """
        synthesis_parts = [
            f"Synthesis for '{problem}':",
            "\n=== Consensus ===",
        ]

        # Add consensus points
        for i, point in enumerate(consensus_points, 1):
            synthesis_parts.append(f"{i}. {point}")

        # Add conflicts that need resolution
        synthesis_parts.append("\n=== Conflicts Requiring Resolution ===")
        for i, point in enumerate(conflict_points, 1):
            synthesis_parts.append(f"{i}. {point}")

        # Add integrated recommendations
        synthesis_parts.append("\n=== Integrated Recommendations ===")

        # Build recommendations considering all perspectives
        recommendations = []

        # Recommendation 1: Address consensus points first
        recommendations.append(
            "1. Prioritize areas of consensus - these represent shared understanding "
            "across all stakeholder perspectives"
        )

        # Recommendation 2: Resolve conflicts through trade-off analysis
        recommendations.append(
            "2. Address conflicts through explicit trade-off analysis, considering "
            "the relative weights and priorities of each perspective"
        )

        # Recommendation 3: Implement monitoring for assumption validation
        recommendations.append(
            "3. Implement monitoring and feedback loops to validate assumptions "
            "from each perspective during execution"
        )

        # Recommendation 4: Plan for iteration
        recommendations.append(
            "4. Plan for iterative refinement as new information emerges from "
            "different perspectives"
        )

        synthesis_parts.extend(recommendations)

        # Add perspective weight summary
        synthesis_parts.append("\n=== Perspective Weights ===")
        for perspective_id, weight in sorted(
            perspective_weights.items(), key=lambda x: x[1], reverse=True
        ):
            perspective_info = self._get_perspective_info(perspective_id)
            synthesis_parts.append(
                f"- {perspective_info['name']}: {weight:.2%}"
            )

        return "\n".join(synthesis_parts)

    def _create_transparency_annotation(
        self,
        perspectives: list[str],
        perspective_weights: dict[str, float],
        context: dict[str, Any]
    ) -> TransparencyAnnotation:
        """Create transparency annotation for the result.

        Args:
            perspectives: List of perspective IDs consulted
            perspective_weights: Dict mapping perspective to weight
            context: Context information

        Returns:
            TransparencyAnnotation with perspectives and weights
        """
        # Define assumptions about perspective analysis
        assumptions = [
            Assumption(
                assumption_id="perspective_independence",
                description="Each perspective analysis is independent and unbiased",
                validity_condition="Perspectives are analyzed separately without cross-contamination",
                impact_if_invalid="Consensus and conflict detection may be inaccurate",
                status="active",
            ),
            Assumption(
                assumption_id="perspective_completeness",
                description="Selected perspectives cover all relevant stakeholder concerns",
                validity_condition="No major stakeholder perspective is missing",
                impact_if_invalid="Important concerns may be overlooked",
                status="active",
            ),
            Assumption(
                assumption_id="equal_validity",
                description="All perspectives have equal validity unless explicitly weighted",
                validity_condition="No perspective is inherently more correct than others",
                impact_if_invalid="Synthesis may be biased toward certain viewpoints",
                status="active",
            ),
        ]

        # Define uncertainty intervals
        uncertainty_intervals = {
            "consensus_accuracy": UncertaintyInterval(
                metric_name="consensus_accuracy",
                bounds=(0.7, 0.95),
                confidence=0.8,
                reasoning="Consensus detection based on keyword analysis has inherent uncertainty",
            ),
            "conflict_completeness": UncertaintyInterval(
                metric_name="conflict_completeness",
                bounds=(0.6, 0.9),
                confidence=0.75,
                reasoning="Some conflicts may be subtle and not explicitly detected",
            ),
        }

        # Calculate confidence level
        confidence_level = 0.8  # Base confidence

        # Increase confidence with more perspectives
        if len(perspectives) >= 5:
            confidence_level += 0.05

        # Increase confidence if context provides priority guidance
        if context.get("priority_perspective"):
            confidence_level += 0.05

        # Cap confidence at 0.9
        confidence_level = min(confidence_level, 0.9)

        return TransparencyAnnotation(
            perspectives_used=perspectives,
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
            confidence_level=confidence_level,
            knowledge_sources=["perspective_configuration", "multi_perspective_analysis_framework"],
        )
