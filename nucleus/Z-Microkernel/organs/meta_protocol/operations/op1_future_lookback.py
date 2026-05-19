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
# Op1 Future Lookback ≡ Module
# 内涵 ≝ {Op1, Future, Lookback}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op1FutureLookback)}
# 功能 ⊢ {Op1_Future, Future_Lookback, Lookback_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Future Lookback - evaluate decisions from future perspective"
---

Future Lookback Operation (op1)

Evaluates current decisions from a specified future time point to assess
long-term impact and identify potential risks.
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


class FutureLookbackOperation(ICognitiveOperation):
    """Future Lookback cognitive operation.

    Evaluates decisions from a future perspective to identify long-term
    consequences and risks that may not be apparent in the present.
    """

    def validate_input(self, decision: str, timepoint: str, context=None) -> bool:
        """Validate input parameters.

        Args:
            decision: Decision description
            timepoint: Future time point
            context: Context dictionary (optional)

        Returns:
            bool: True if inputs are valid

        Raises:
            ValueError: If any input is invalid
        """
        if not decision or not isinstance(decision, str):
            raise ValueError("Decision must be a non-empty string")

        if len(decision.strip()) == 0:
            raise ValueError("Decision cannot be empty or whitespace only")

        if not timepoint or not isinstance(timepoint, str):
            raise ValueError("Timepoint must be a non-empty string")

        if len(timepoint.strip()) == 0:
            raise ValueError("Timepoint cannot be empty or whitespace only")

        if context is not None and not isinstance(context, dict):
            raise ValueError("Context must be a dictionary if provided")

        return True

    def execute(self, decision: str, timepoint: str, context=None) -> CognitiveResult:
        """Execute future lookback analysis.

        Args:
            decision: Current decision description
            timepoint: Future time point (e.g., "3 years later", "10 years later")
            context: Additional context information

        Returns:
            CognitiveResult with future perspective analysis
        """
        self._start_timer()

        try:
            ctx = context or {}
            self.validate_input(decision, timepoint, context)

            _log.info(
                f"Executing future lookback: decision='{decision[:50]}', timepoint='{timepoint}'"
            )

            # Analyze decision from future perspective
            future_perspective = self._analyze_from_future(decision, timepoint, ctx)

            # Identify potential risks
            risks = self._identify_risks(decision, timepoint, ctx)

            # Assess long-term value
            long_term_value = self._assess_long_term_value(decision, timepoint, ctx)

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="future_stability",
                    description=f"Assumes relative stability of context by {timepoint}",
                    validity_condition="No major disruptive events occur",
                    impact_if_invalid="Risk assessments may be significantly underestimated",
                    status="active",
                ),
                Assumption(
                    assumption_id="linear_progression",
                    description="Assumes roughly linear progression of trends",
                    validity_condition="Current trends continue without major disruptions",
                    impact_if_invalid="Future perspective may be inaccurate",
                    status="active",
                ),
                Assumption(
                    assumption_id="information_completeness",
                    description="Assumes current information is reasonably complete",
                    validity_condition="No major unknown factors exist",
                    impact_if_invalid="Analysis may miss critical considerations",
                    status="active",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "risk_likelihood": UncertaintyInterval(
                    metric_name="risk_likelihood",
                    bounds=(0.2, 0.8),
                    confidence=0.6,
                    reasoning="Risk likelihood estimates have inherent uncertainty over long time horizons",
                ),
                "value_score": UncertaintyInterval(
                    metric_name="value_score",
                    bounds=(0.3, 0.9),
                    confidence=0.7,
                    reasoning="Long-term value depends on many evolving factors",
                ),
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["future", timepoint],
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.7,
                timestamp=datetime.now(),
                knowledge_sources=["temporal_analysis", "risk_assessment"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "future_perspective": future_perspective,
                    "risks": risks,
                    "long_term_value": long_term_value,
                    "timepoint": timepoint,
                    "decision": decision,
                    "risk_acceptable": len([r for r in risks if r.get("severity", "") == "high"])
                    == 0,
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:
            _log.error(f"Future lookback failed: {e}")
            return self._create_error_result(e)

    def _analyze_from_future(self, decision: str, timepoint: str, context: dict) -> str:
        """Analyze decision from future perspective.

        Args:
            decision: Decision description
            timepoint: Future time point
            context: Context information

        Returns:
            str: Future perspective analysis
        """
        current_state = context.get("current_state", "unknown")
        constraints = context.get("constraints", [])
        goals = context.get("goals", [])

        analysis = (
            f"Looking back from {timepoint}, the decision to '{decision}' "
            f"appears in the context of: "
        )

        if current_state != "unknown":
            analysis += f"Current state: {current_state}. "

        if constraints:
            analysis += f"Constraints considered: {', '.join(str(c) for c in constraints)}. "

        if goals:
            analysis += f"Goals pursued: {', '.join(str(g) for g in goals)}. "

        analysis += (
            "From this future vantage point, we can evaluate whether the decision "
            "achieved its intended outcomes, what unexpected consequences emerged, "
            "and how well it adapted to changing circumstances."
        )

        return analysis

    def _identify_risks(self, decision: str, timepoint: str, context: dict) -> list:
        """Identify potential risks from future perspective.

        Args:
            decision: Decision description
            timepoint: Future time point
            context: Context information

        Returns:
            list: List of risk dictionaries
        """
        risks = [
            {
                "type": "assumption_invalidation",
                "description": (
                    f"Assumptions made when deciding '{decision}' may become invalid "
                    f"by {timepoint} due to changing circumstances"
                ),
                "likelihood": 0.4,
                "impact": 0.7,
                "mitigation": "Implement closed-loop validation to detect assumption failures",
            },
            {
                "type": "technology_evolution",
                "description": (
                    f"Technology landscape may evolve significantly by {timepoint}, "
                    f"making the decision obsolete or suboptimal"
                ),
                "likelihood": 0.5,
                "impact": 0.6,
                "mitigation": "Design for adaptability and periodic reassessment",
            },
            {
                "type": "unintended_consequences",
                "description": (
                    f"The decision may have unforeseen side effects that only become "
                    f"apparent over time leading up to {timepoint}"
                ),
                "likelihood": 0.3,
                "impact": 0.8,
                "mitigation": "Establish monitoring and feedback loops for early detection",
            },
        ]

        # Context-specific risks
        if "high_complexity" in context.get("characteristics", []):
            risks.append(
                {
                    "type": "complexity_accumulation",
                    "description": (
                        f"High complexity in '{decision}' may compound over time, "
                        f"making maintenance difficult by {timepoint}"
                    ),
                    "likelihood": 0.6,
                    "impact": 0.7,
                    "mitigation": "Prioritize simplicity and regular refactoring",
                }
            )

        return risks

    def _assess_long_term_value(
        self, decision: str, timepoint: str, context: dict
    ) -> dict[str, Any]:
        """Assess long-term value of the decision.

        Args:
            decision: Decision description
            timepoint: Future time point
            context: Context information

        Returns:
            Dict: Long-term value assessment with overall_score, assessment, recommendation
        """
        strategic_alignment = context.get("strategic_alignment", 0.5)
        sustainability = context.get("sustainability", 0.5)
        adaptability = context.get("adaptability", 0.5)

        overall_score = strategic_alignment * 0.4 + sustainability * 0.3 + adaptability * 0.3

        if overall_score >= 0.7:
            assessment = (
                f"The decision '{decision}' demonstrates strong long-term value. "
                f"By {timepoint}, it is likely to have created lasting positive impact "
                f"with good strategic alignment and sustainability."
            )
            recommendation = "Proceed with confidence, but maintain monitoring"
        elif overall_score >= 0.4:
            assessment = (
                f"The decision '{decision}' shows moderate long-term value. "
                f"By {timepoint}, it may provide benefits but with some limitations "
                f"in strategic alignment or sustainability."
            )
            recommendation = "Proceed with caution, implement safeguards and review points"
        else:
            assessment = (
                f"The decision '{decision}' has questionable long-term value. "
                f"By {timepoint}, it may not deliver sufficient lasting benefits "
                f"and could require significant revision or replacement."
            )
            recommendation = "Reconsider decision, explore alternatives with better long-term value"

        return {
            "overall_score": overall_score,
            "strategic_alignment": strategic_alignment,
            "sustainability": sustainability,
            "adaptability": adaptability,
            "assessment": assessment,
            "recommendation": recommendation,
        }
