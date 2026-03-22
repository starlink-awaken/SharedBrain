"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Op6 Self Evolution ≡ Module
# 内涵 ≝ {Op6, Self, Evolution}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op6SelfEvolution)}
# 功能 ⊢ {Op6_Self, Self_Evolution, Evolution_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Self Evolution - propose system optimizations from historical data"
---

Self Evolution Operation (op6)

Analyzes historical data to identify patterns and propose system optimizations
for continuous improvement.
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


class SelfEvolutionOperation(ICognitiveOperation):
    """Self Evolution cognitive operation.

    Proposes system optimizations based on analysis of historical execution
    data and identified patterns.
    """

    def validate_input(
        self, historical_data: dict, optimization_goals: list[str] | None, context: dict
    ) -> bool:
        """Validate input parameters.

        Args:
            historical_data: Historical data dictionary
            optimization_goals: Optimization goals list
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not isinstance(historical_data, dict):
            _log.error("Invalid historical_data: must be dictionary")
            return False

        return True

    def execute(
        self, historical_data: dict, optimization_goals: list[str] | None, context: dict
    ) -> CognitiveResult:
        """Execute self evolution analysis.

        Args:
            historical_data: Historical execution data
            optimization_goals: Optimization goals (optional)
            context: Additional context information

        Returns:
            CognitiveResult with evolution suggestions
        """
        self._start_timer()

        try:
            if not self.validate_input(historical_data, optimization_goals, context):
                raise ValueError("Invalid input parameters")

            _log.info("Executing self evolution analysis")

            # Use default goals if not provided
            if optimization_goals is None:
                optimization_goals = ["performance", "reliability", "maintainability"]

            # Analyze patterns in historical data
            pattern_analysis = self._analyze_patterns(historical_data)

            # Generate optimization suggestions
            optimization_suggestions = self._generate_optimizations(
                historical_data, pattern_analysis, optimization_goals
            )

            # Rank suggestions by priority
            priority_ranking = self._rank_by_priority(optimization_suggestions)

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="self_evolution_1",
                    description="Historical patterns predict future behavior",
                    validity_condition="System behavior is relatively stable",
                    impact_if_invalid="Optimizations may not be effective",
                ),
                Assumption(
                    assumption_id="self_evolution_2",
                    description="Optimization goals remain relevant",
                    validity_condition="Goals align with current priorities",
                    impact_if_invalid="Suggestions may be misaligned",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "optimization_impact": UncertaintyInterval(
                    metric_name="optimization_impact",
                    bounds=(0.1, 0.5),
                    confidence=0.6,
                    reasoning="Actual impact depends on implementation and context",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["evolution", "optimization"],
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.75,
                timestamp=datetime.now(),
                knowledge_sources=["historical_data", "pattern_analysis"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "optimization_suggestions": optimization_suggestions,
                    "pattern_analysis": pattern_analysis,
                    "priority_ranking": priority_ranking,
                    "evolution_summary": {
                        "patterns_detected": len(pattern_analysis.get("patterns", [])),
                        "suggestions_generated": len(optimization_suggestions),
                        "high_priority_count": len(
                            [s for s in optimization_suggestions if s.get("priority") == "high"]
                        ),
                    },
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:
            _log.error(f"Self evolution failed: {e}")
            return self._create_error_result(e)

    def _analyze_patterns(self, historical_data: dict) -> dict[str, Any]:
        """Analyze patterns in historical data.

        Args:
            historical_data: Historical data dictionary

        Returns:
            Dict: Pattern analysis results
        """
        patterns = []

        # Detect recurring issues
        if "errors" in historical_data:
            error_count = len(historical_data["errors"])
            if error_count > 5:
                patterns.append(
                    {
                        "pattern_id": "recurring_errors",
                        "pattern_type": "error_pattern",
                        "description": f"Recurring errors detected ({error_count} instances)",
                        "frequency": error_count,
                        "severity": "high" if error_count > 10 else "medium",
                    }
                )

        # Detect performance patterns
        if "execution_times" in historical_data:
            avg_time = sum(historical_data["execution_times"]) / len(
                historical_data["execution_times"]
            )
            if avg_time > 1000:  # > 1 second
                patterns.append(
                    {
                        "pattern_id": "slow_execution",
                        "pattern_type": "performance_pattern",
                        "description": f"Slow execution detected (avg {avg_time:.0f}ms)",
                        "frequency": len(historical_data["execution_times"]),
                        "severity": "medium",
                    }
                )

        return {
            "patterns": patterns,
            "analysis_date": datetime.now().isoformat(),
            "data_points_analyzed": len(historical_data),
        }

    def _generate_optimizations(
        self, historical_data: dict, pattern_analysis: dict, optimization_goals: list[str]
    ) -> list[dict]:
        """Generate optimization suggestions.

        Args:
            historical_data: Historical data
            pattern_analysis: Pattern analysis results
            optimization_goals: Optimization goals

        Returns:
            List[Dict]: Optimization suggestions
        """
        suggestions = []

        # Generate suggestions based on patterns
        for pattern in pattern_analysis.get("patterns", []):
            if pattern["pattern_type"] == "error_pattern":
                suggestions.append(
                    {
                        "suggestion_id": f"optimize_{pattern['pattern_id']}",
                        "category": "reliability",
                        "title": "Reduce recurring errors",
                        "description": f"Address {pattern['description']}",
                        "priority": "high" if pattern["severity"] == "high" else "medium",
                        "estimated_impact": 0.3,
                        "implementation_steps": [
                            "Analyze error root causes",
                            "Implement error prevention mechanisms",
                            "Add monitoring and alerts",
                        ],
                    }
                )

            elif pattern["pattern_type"] == "performance_pattern":
                suggestions.append(
                    {
                        "suggestion_id": f"optimize_{pattern['pattern_id']}",
                        "category": "performance",
                        "title": "Improve execution speed",
                        "description": f"Address {pattern['description']}",
                        "priority": "medium",
                        "estimated_impact": 0.2,
                        "implementation_steps": [
                            "Profile slow operations",
                            "Optimize critical paths",
                            "Add caching where appropriate",
                        ],
                    }
                )

        # Add general suggestions based on goals
        if "maintainability" in optimization_goals:
            suggestions.append(
                {
                    "suggestion_id": "improve_maintainability",
                    "category": "maintainability",
                    "title": "Improve code maintainability",
                    "description": "Refactor complex components for better maintainability",
                    "priority": "low",
                    "estimated_impact": 0.15,
                    "implementation_steps": [
                        "Identify complex components",
                        "Refactor for clarity",
                        "Add documentation",
                    ],
                }
            )

        return suggestions

    def _rank_by_priority(self, optimization_suggestions: list[dict]) -> list[dict]:
        """Rank optimization suggestions by priority.

        Args:
            optimization_suggestions: List of suggestions

        Returns:
            List[Dict]: Ranked suggestions
        """
        # Define priority order
        priority_order = {"high": 3, "medium": 2, "low": 1}

        # Sort by priority and estimated impact
        ranked = sorted(
            optimization_suggestions,
            key=lambda s: (
                priority_order.get(s.get("priority", "low"), 0),
                s.get("estimated_impact", 0),
            ),
            reverse=True,
        )

        # Add rank numbers
        for i, suggestion in enumerate(ranked):
            suggestion["rank"] = i + 1

        return ranked
