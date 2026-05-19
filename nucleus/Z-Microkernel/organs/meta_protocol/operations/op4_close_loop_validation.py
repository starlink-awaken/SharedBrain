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
# Op4 Close Loop Validation ≡ Module
# 内涵 ≝ {Op4, Close, Loop, Validation}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op4CloseLoopValidation)}
# 功能 ⊢ {Op4_Close, Close_Loop, Loop_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Close Loop Validation - compare predictions vs actuals and update assumptions"
---

Close Loop Validation Operation (op4)

Compares predictions against actual results to validate assumptions and
improve future decision-making.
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


class CloseLoopValidationOperation(ICognitiveOperation):
    """Close Loop Validation cognitive operation.

    Validates predictions against actual results and updates assumptions
    to improve future decision-making accuracy.
    """

    def validate_input(
        self, prediction: dict, actual_result: dict, assumptions: list[str], context: dict
    ) -> bool:
        """Validate input parameters.

        Args:
            prediction: Prediction dictionary
            actual_result: Actual result dictionary
            assumptions: List of assumptions
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not isinstance(prediction, dict):
            _log.error("Invalid prediction: must be dictionary")
            return False

        if not isinstance(actual_result, dict):
            _log.error("Invalid actual_result: must be dictionary")
            return False

        if not isinstance(assumptions, list):
            _log.error("Invalid assumptions: must be list")
            return False

        return True

    def execute(
        self, prediction: dict, actual_result: dict, assumptions: list[str], context: dict
    ) -> CognitiveResult:
        """Execute close loop validation.

        Args:
            prediction: Original prediction
            actual_result: Actual result
            assumptions: List of assumptions made
            context: Additional context information

        Returns:
            CognitiveResult with validation results
        """
        self._start_timer()

        try:
            if not self.validate_input(prediction, actual_result, assumptions, context):
                raise ValueError("Invalid input parameters")

            _log.info(
                f"Executing close loop validation: {len(assumptions)} assumptions to validate"
            )

            # Perform diff analysis
            diff_analysis = self._analyze_differences(prediction, actual_result)

            # Validate each assumption
            assumption_validation = self._validate_assumptions(
                assumptions, prediction, actual_result, diff_analysis
            )

            # Generate model update suggestions
            model_updates = self._generate_model_updates(diff_analysis, assumption_validation)

            # Create assumption objects
            assumption_objects = [
                Assumption(
                    assumption_id=f"closeloop_{i}",
                    description=assumption,
                    validity_condition="Validated against actual results",
                    impact_if_invalid="Model accuracy degraded",
                )
                for i, assumption in enumerate(assumptions)
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "prediction_accuracy": UncertaintyInterval(
                    metric_name="prediction_accuracy",
                    bounds=(0.6, 0.9),
                    confidence=0.8,
                    reasoning="Accuracy depends on assumption validity",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["validation", "learning"],
                assumptions_made=assumption_objects,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.85,
                timestamp=datetime.now(),
                knowledge_sources=["prediction_history", "actual_results"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "diff_analysis": diff_analysis,
                    "assumption_validation": assumption_validation,
                    "model_updates": model_updates,
                    "validation_summary": {
                        "total_assumptions": len(assumptions),
                        "valid_assumptions": sum(1 for v in assumption_validation if v["valid"]),
                        "invalid_assumptions": sum(
                            1 for v in assumption_validation if not v["valid"]
                        ),
                    },
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (KeyError, AttributeError) as e:
            _log.error(f"Close loop validation failed: {e}")
            return self._create_error_result(e)

    def _analyze_differences(self, prediction: dict, actual_result: dict) -> dict[str, Any]:
        """Analyze differences between prediction and actual result.

        Args:
            prediction: Prediction dictionary
            actual_result: Actual result dictionary

        Returns:
            Dict: Difference analysis
        """
        differences = []

        # Compare common keys
        common_keys = set(prediction.keys()) & set(actual_result.keys())
        for key in common_keys:
            pred_val = prediction[key]
            actual_val = actual_result[key]

            if pred_val != actual_val:
                differences.append(
                    {
                        "field": key,
                        "predicted": pred_val,
                        "actual": actual_val,
                        "deviation": self._calculate_deviation(pred_val, actual_val),
                    }
                )

        # Keys only in prediction
        only_predicted = set(prediction.keys()) - set(actual_result.keys())
        for key in only_predicted:
            differences.append(
                {
                    "field": key,
                    "predicted": prediction[key],
                    "actual": None,
                    "deviation": "missing_in_actual",
                }
            )

        # Keys only in actual
        only_actual = set(actual_result.keys()) - set(prediction.keys())
        for key in only_actual:
            differences.append(
                {
                    "field": key,
                    "predicted": None,
                    "actual": actual_result[key],
                    "deviation": "not_predicted",
                }
            )

        return {
            "differences": differences,
            "match_rate": 1.0 - (len(differences) / max(len(prediction), len(actual_result), 1)),
            "total_fields_compared": len(common_keys),
        }

    def _calculate_deviation(self, predicted: Any, actual: Any) -> Any:
        """Calculate deviation between predicted and actual values.

        Args:
            predicted: Predicted value
            actual: Actual value

        Returns:
            Deviation measure
        """
        if isinstance(predicted, (int, float)) and isinstance(actual, (int, float)):
            if predicted == 0:
                return "infinite" if actual != 0 else 0
            return abs((actual - predicted) / predicted)

        return "type_mismatch" if not isinstance(predicted, type(actual)) else "value_mismatch"

    def _validate_assumptions(
        self, assumptions: list[str], prediction: dict, actual_result: dict, diff_analysis: dict
    ) -> list[dict]:
        """Validate each assumption against actual results.

        Args:
            assumptions: List of assumptions
            prediction: Prediction dictionary
            actual_result: Actual result dictionary
            diff_analysis: Difference analysis

        Returns:
            List[Dict]: Validation results for each assumption
        """
        validations = []

        # Simple heuristic: assumptions are valid if match rate is high
        match_rate = diff_analysis.get("match_rate", 0.0)

        for i, assumption in enumerate(assumptions):
            valid = match_rate > 0.7  # Threshold for validity

            validations.append(
                {
                    "assumption_id": f"assumption_{i}",
                    "assumption": assumption,
                    "valid": valid,
                    "confidence": match_rate,
                    "reason": "High match rate" if valid else "Significant deviations detected",
                }
            )

        return validations

    def _generate_model_updates(
        self, diff_analysis: dict, assumption_validation: list[dict]
    ) -> list[dict]:
        """Generate model update suggestions based on validation results.

        Args:
            diff_analysis: Difference analysis
            assumption_validation: Assumption validation results

        Returns:
            List[Dict]: Model update suggestions
        """
        updates = []

        # Suggest updates for invalid assumptions
        invalid_assumptions = [v for v in assumption_validation if not v["valid"]]

        if invalid_assumptions:
            updates.append(
                {
                    "update_id": "revise_assumptions",
                    "type": "assumption_revision",
                    "description": f"Revise {len(invalid_assumptions)} invalid assumptions",
                    "priority": "high",
                }
            )

        # Suggest updates based on differences
        if diff_analysis.get("match_rate", 1.0) < 0.8:
            updates.append(
                {
                    "update_id": "improve_prediction_model",
                    "type": "model_improvement",
                    "description": "Improve prediction model to reduce deviations",
                    "priority": "medium",
                }
            )

        return updates
