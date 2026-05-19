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
# Op5 Process Audit ≡ Module
# 内涵 ≝ {Op5, Process, Audit}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op5ProcessAudit)}
# 功能 ⊢ {Op5_Process, Process_Audit, Audit_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Process Audit - reflect on thinking and execution quality"
---

Process Audit Operation (op5)

Reflects on the quality of thinking and execution processes to extract
lessons and identify improvements.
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


class ProcessAuditOperation(ICognitiveOperation):
    """Process Audit cognitive operation.

    Audits the quality of thinking and execution processes to identify
    lessons and improvement opportunities.
    """

    def validate_input(
        self, process_trace: dict, quality_standards: dict | None, context: dict
    ) -> bool:
        """Validate input parameters.

        Args:
            process_trace: Process trace dictionary
            quality_standards: Quality standards dictionary
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not isinstance(process_trace, dict):
            _log.error("Invalid process_trace: must be dictionary")
            return False

        return True

    def execute(
        self, process_trace: dict, quality_standards: dict | None, context: dict
    ) -> CognitiveResult:
        """Execute process audit.

        Args:
            process_trace: Execution trace record
            quality_standards: Quality standards (optional)
            context: Additional context information

        Returns:
            CognitiveResult with audit results
        """
        self._start_timer()

        try:
            if not self.validate_input(process_trace, quality_standards, context):
                raise ValueError("Invalid input parameters")

            _log.info("Executing process audit")

            # Use default quality standards if not provided
            if quality_standards is None:
                quality_standards = self._get_default_quality_standards()

            # Assess quality against standards
            quality_assessment = self._assess_quality(process_trace, quality_standards)

            # Extract lessons
            lessons_extracted = self._extract_lessons(process_trace, quality_assessment)

            # Generate improvement suggestions
            improvement_suggestions = self._generate_improvements(
                quality_assessment, lessons_extracted
            )

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="process_audit_1",
                    description="Process trace is complete and accurate",
                    validity_condition="All execution steps are recorded",
                    impact_if_invalid="Audit may miss important issues",
                ),
                Assumption(
                    assumption_id="process_audit_2",
                    description="Quality standards are appropriate",
                    validity_condition="Standards reflect best practices",
                    impact_if_invalid="Assessment may be misaligned",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "quality_score": UncertaintyInterval(
                    metric_name="quality_score",
                    bounds=(0.6, 0.9),
                    confidence=0.75,
                    reasoning="Quality assessment involves subjective judgment",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["quality_assurance", "process_improvement"],
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.8,
                timestamp=datetime.now(),
                knowledge_sources=["process_trace", "quality_standards"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "quality_assessment": quality_assessment,
                    "improvement_suggestions": improvement_suggestions,
                    "lessons_extracted": lessons_extracted,
                    "audit_summary": {
                        "overall_quality": quality_assessment.get("overall_score", 0.0),
                        "lessons_count": len(lessons_extracted),
                        "improvements_count": len(improvement_suggestions),
                    },
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:
            _log.error(f"Process audit failed: {e}")
            return self._create_error_result(e)

    def _get_default_quality_standards(self) -> dict[str, float]:
        """Get default quality standards.

        Returns:
            Dict: Default quality standards
        """
        return {"completeness": 0.9, "accuracy": 0.95, "efficiency": 0.8, "clarity": 0.85}

    def _assess_quality(self, process_trace: dict, quality_standards: dict) -> dict[str, Any]:
        """Assess process quality against standards.

        Args:
            process_trace: Process trace dictionary
            quality_standards: Quality standards

        Returns:
            Dict: Quality assessment
        """
        assessment = {}

        # Assess completeness
        completeness = self._assess_completeness(process_trace)
        assessment["completeness"] = {
            "score": completeness,
            "standard": quality_standards.get("completeness", 0.9),
            "meets_standard": completeness >= quality_standards.get("completeness", 0.9),
        }

        # Assess accuracy
        accuracy = self._assess_accuracy(process_trace)
        assessment["accuracy"] = {
            "score": accuracy,
            "standard": quality_standards.get("accuracy", 0.95),
            "meets_standard": accuracy >= quality_standards.get("accuracy", 0.95),
        }

        # Assess efficiency
        efficiency = self._assess_efficiency(process_trace)
        assessment["efficiency"] = {
            "score": efficiency,
            "standard": quality_standards.get("efficiency", 0.8),
            "meets_standard": efficiency >= quality_standards.get("efficiency", 0.8),
        }

        # Calculate overall score
        overall_score = (completeness + accuracy + efficiency) / 3
        assessment["overall_score"] = overall_score
        assessment["meets_all_standards"] = all(
            metric["meets_standard"]
            for metric in assessment.values()
            if isinstance(metric, dict) and "meets_standard" in metric
        )

        return assessment

    def _assess_completeness(self, process_trace: dict) -> float:
        """Assess process completeness.

        Args:
            process_trace: Process trace dictionary

        Returns:
            float: Completeness score (0.0-1.0)
        """
        # Simple heuristic: more fields = more complete
        expected_fields = ["operation", "input", "output", "timestamp"]
        present_fields = sum(1 for field in expected_fields if field in process_trace)
        return present_fields / len(expected_fields)

    def _assess_accuracy(self, process_trace: dict) -> float:
        """Assess process accuracy.

        Args:
            process_trace: Process trace dictionary

        Returns:
            float: Accuracy score (0.0-1.0)
        """
        # Simplified: assume high accuracy if no errors reported
        if "error" in process_trace and process_trace["error"]:
            return 0.5
        return 0.9

    def _assess_efficiency(self, process_trace: dict) -> float:
        """Assess process efficiency.

        Args:
            process_trace: Process trace dictionary

        Returns:
            float: Efficiency score (0.0-1.0)
        """
        # Simplified: based on execution time if available
        execution_time = process_trace.get("execution_time_ms", 1000)

        # Assume < 1000ms is efficient
        if execution_time < 1000:
            return 0.9
        elif execution_time < 5000:
            return 0.7
        else:
            return 0.5

    def _extract_lessons(self, process_trace: dict, quality_assessment: dict) -> list[dict]:
        """Extract lessons from process execution.

        Args:
            process_trace: Process trace dictionary
            quality_assessment: Quality assessment

        Returns:
            List[Dict]: Extracted lessons
        """
        lessons = []

        # Extract lessons from quality issues
        for metric_name, metric_data in quality_assessment.items():
            if isinstance(metric_data, dict) and not metric_data.get("meets_standard", True):
                lessons.append(
                    {
                        "lesson_id": f"lesson_{metric_name}",
                        "domain": "process_quality",
                        "problem": f"{metric_name.capitalize()} below standard",
                        "cause": f"Score {metric_data['score']:.2f} < {metric_data['standard']:.2f}",
                        "impact_scope": "process_improvement",
                        "reproduction_steps": [
                            "Execute similar process",
                            "Measure quality metrics",
                        ],
                        "correction": [f"Improve {metric_name} through targeted interventions"],
                        "status": "identified",
                    }
                )

        return lessons

    def _generate_improvements(
        self, quality_assessment: dict, lessons_extracted: list[dict]
    ) -> list[dict]:
        """Generate improvement suggestions.

        Args:
            quality_assessment: Quality assessment
            lessons_extracted: Extracted lessons

        Returns:
            List[Dict]: Improvement suggestions
        """
        improvements = []

        # Generate improvements for each lesson
        for lesson in lessons_extracted:
            improvements.append(
                {
                    "improvement_id": f"improve_{lesson['lesson_id']}",
                    "related_lesson": lesson["lesson_id"],
                    "suggestion": f"Address {lesson['problem']}",
                    "priority": "high"
                    if quality_assessment.get("overall_score", 1.0) < 0.7
                    else "medium",
                    "expected_impact": "Improve overall process quality",
                }
            )

        return improvements
