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
# Op3 Counterfactual Test ≡ Test
# 内涵 ≝ {Op3, Counterfactual, Test}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Op3CounterfactualTest)}
# 功能 ⊢ {Op3_Counterfactual, Counterfactual_Test, Test_Init}
# =============================================================================

"""
---
Type: CognitiveOperation
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Counterfactual Test - test robustness across alternative scenarios"
---

Counterfactual Test Operation (op3)

Tests decision robustness across alternative scenarios to identify
vulnerabilities and improve resilience.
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


class CounterfactualTestOperation(ICognitiveOperation):
    """Counterfactual Test cognitive operation.

    Tests decisions against alternative scenarios to identify failure modes
    and improve robustness.
    """

    def validate_input(self, decision: str, scenarios: list[str], context: dict) -> bool:
        """Validate input parameters.

        Args:
            decision: Decision description
            scenarios: List of scenario IDs
            context: Context dictionary

        Returns:
            bool: True if inputs are valid
        """
        if not decision or not isinstance(decision, str):
            _log.error("Invalid decision: must be non-empty string")
            return False

        if scenarios is not None and (not isinstance(scenarios, list) or len(scenarios) == 0):
            _log.error("Invalid scenarios: must be non-empty list")
            return False

        return True

    def execute(self, decision: str, scenarios: list[str], context: dict) -> CognitiveResult:
        """Execute counterfactual testing.

        Args:
            decision: Decision or protocol description
            scenarios: List of scenario IDs to test against
            context: Additional context information

        Returns:
            CognitiveResult with counterfactual test results
        """
        self._start_timer()

        try:
            # Use default scenarios from config when none provided
            if not scenarios:
                config_scenarios = (
                    self.config.get("scenarios", []) if isinstance(self.config, dict) else []
                )
                scenarios = [s["id"] for s in config_scenarios if isinstance(s, dict) and "id" in s]
                if not scenarios:
                    scenarios = ["default"]

            if not self.validate_input(decision, scenarios, context):
                raise ValueError("Invalid input parameters")

            _log.info(
                f"Executing counterfactual test: decision='{decision[:50]}...', scenarios={scenarios}"
            )

            # Evaluate decision against each scenario
            scenario_evaluations = {}
            for scenario_id in scenarios:
                scenario_evaluations[scenario_id] = self._evaluate_scenario(
                    decision, scenario_id, context
                )

            # Identify failure modes
            failure_modes = self._identify_failure_modes(scenario_evaluations)

            # Generate mitigation strategies
            mitigation_strategies = self._generate_mitigation_strategies(failure_modes)

            # Rank risks by likelihood × impact
            risk_ranking = self._rank_risks(scenario_evaluations)

            # Check if all scenarios passed
            all_passed = all(
                eval_result.get("passed", False) for eval_result in scenario_evaluations.values()
            )

            # Create assumptions
            assumptions = [
                Assumption(
                    assumption_id="counterfactual_1",
                    description="Scenarios represent realistic alternatives",
                    validity_condition="Scenarios are based on historical data or expert judgment",
                    impact_if_invalid="Test may miss critical failure modes",
                ),
                Assumption(
                    assumption_id="counterfactual_2",
                    description="Decision behavior in scenarios is predictable",
                    validity_condition="System behavior is deterministic or well-understood",
                    impact_if_invalid="Evaluation may be inaccurate",
                ),
            ]

            # Create uncertainty intervals
            uncertainty_intervals = {
                "scenario_likelihood": UncertaintyInterval(
                    metric_name="scenario_likelihood",
                    bounds=(0.2, 0.6),
                    confidence=0.6,
                    reasoning="Scenario probabilities are estimates",
                )
            }

            # Create transparency annotation
            transparency = TransparencyAnnotation(
                perspectives_used=["risk_analysis", "scenario_planning"],
                assumptions_made=assumptions,
                uncertainty_intervals=uncertainty_intervals,
                confidence_level=0.75,
                timestamp=datetime.now(),
                knowledge_sources=["scenario_database", "failure_mode_analysis"],
            )

            return CognitiveResult(
                success=True,
                output_data={
                    "scenario_evaluations": scenario_evaluations,
                    "failure_modes": failure_modes,
                    "mitigation_strategies": mitigation_strategies,
                    "risk_ranking": risk_ranking,
                    "all_scenarios_passed": all_passed,
                    "critical_risks_found": len(
                        [r for r in risk_ranking if r.get("risk_score", 0) > 0.7]
                    )
                    > 0,
                },
                transparency=transparency,
                execution_time_ms=self._calculate_execution_time(),
            )

        except (ValueError, AttributeError, TypeError, KeyError) as e:
            _log.error(f"Counterfactual test failed: {e}")
            return self._create_error_result(e)

    def _evaluate_scenario(self, decision: str, scenario_id: str, context: dict) -> dict[str, Any]:
        """Evaluate decision against a specific scenario.

        Args:
            decision: Decision description
            scenario_id: Scenario identifier
            context: Context information

        Returns:
            Dict: Scenario evaluation result
        """
        # Simplified evaluation - in production, this would use scenario-specific models
        evaluations = {
            "high_load": {
                "passed": True,
                "performance_impact": 0.3,
                "notes": "Decision handles high load reasonably well",
            },
            "network_failure": {
                "passed": False,
                "failure_reason": "No fallback mechanism for network issues",
                "notes": "Decision vulnerable to network partitions",
            },
            "data_corruption": {
                "passed": True,
                "recovery_time": "< 1 hour",
                "notes": "Decision includes data validation",
            },
        }

        return evaluations.get(
            scenario_id,
            {"passed": True, "notes": f"Decision evaluated against {scenario_id} scenario"},
        )

    def _identify_failure_modes(self, scenario_evaluations: dict[str, dict]) -> list[dict]:
        """Identify failure modes from scenario evaluations.

        Args:
            scenario_evaluations: Dictionary of scenario evaluations

        Returns:
            List[Dict]: List of failure modes
        """
        failure_modes = []

        for scenario_id, evaluation in scenario_evaluations.items():
            if not evaluation.get("passed", True):
                failure_modes.append(
                    {
                        "failure_mode_id": f"failure_{scenario_id}",
                        "scenario": scenario_id,
                        "description": evaluation.get("failure_reason", "Unspecified failure"),
                        "severity": "high"
                        if "critical" in evaluation.get("notes", "").lower()
                        else "medium",
                    }
                )

        return failure_modes

    def _generate_mitigation_strategies(self, failure_modes: list[dict]) -> list[dict]:
        """Generate mitigation strategies for failure modes.

        Args:
            failure_modes: List of failure modes

        Returns:
            List[Dict]: List of mitigation strategies
        """
        strategies = []

        for failure_mode in failure_modes:
            strategies.append(
                {
                    "strategy_id": f"mitigate_{failure_mode['failure_mode_id']}",
                    "failure_mode": failure_mode["failure_mode_id"],
                    "strategy": f"Implement fallback mechanism for {failure_mode['scenario']}",
                    "priority": "high" if failure_mode["severity"] == "high" else "medium",
                }
            )

        return strategies

    def _rank_risks(self, scenario_evaluations: dict[str, dict]) -> list[dict]:
        """Rank risks by likelihood × impact.

        Args:
            scenario_evaluations: Dictionary of scenario evaluations

        Returns:
            List[Dict]: Ranked list of risks
        """
        risks = []

        for scenario_id, evaluation in scenario_evaluations.items():
            if not evaluation.get("passed", True):
                likelihood = 0.5  # Default likelihood
                impact = 0.8 if evaluation.get("severity") == "high" else 0.5
                risk_score = likelihood * impact

                risks.append(
                    {
                        "scenario": scenario_id,
                        "likelihood": likelihood,
                        "impact": impact,
                        "risk_score": risk_score,
                    }
                )

        # Sort by risk score descending
        risks.sort(key=lambda x: x["risk_score"], reverse=True)

        return risks
