"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Counterfactual test cognitive operation - tests solution robustness across alternative scenarios"
---

Counterfactual Test Operation (op3)
====================================

This module implements the counterfactual test cognitive operation, which
evaluates decisions and protocols against alternative scenarios to assess
robustness and identify potential failure modes.

Key Features:
- Evaluates decisions against configured counterfactual scenarios
- Generates scenario-specific failure modes and mitigation strategies
- Ranks scenarios by likelihood × impact to prioritize risk mitigation
- Supports custom scenarios beyond defaults
- Provides transparency about scenarios tested

Requirements Validated:
- Requirement 1.3: Implement op3 (counterfactual_test) operation
- Requirement 9.1: Maintain default scenario set
- Requirement 9.2: Evaluate decision against each configured scenario
- Requirement 9.4: Generate scenario-specific failure modes and mitigation strategies
- Requirement 9.5: Rank scenarios by likelihood and impact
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


class CounterfactualTestOperation(ICognitiveOperation):
    """Counterfactual test cognitive operation.

    Tests decisions and protocols against alternative scenarios to identify
    vulnerabilities and improve robustness. Each scenario represents a
    "what if" situation that could challenge the decision.

    The operation:
    - Evaluates decision against each configured scenario
    - Generates failure modes specific to each scenario
    - Proposes mitigation strategies for identified risks
    - Ranks scenarios by risk (likelihood × impact)
    - Provides transparency about scenarios tested
    """

    def __init__(self, config: dict[str, Any]):
        """Initialize the counterfactual test operation.

        Args:
            config: Configuration dictionary containing scenarios, perspectives, etc.
        """
        self.config = config
        self.default_scenarios = self._load_default_scenarios()

    def _load_default_scenarios(self) -> list[dict[str, Any]]:
        """Load default scenarios from configuration.

        Returns:
            List of scenario dictionaries with id, name, description, parameters, likelihood, impact
        """
        return self.config.get("scenarios", [])

    def execute(
        self,
        decision: str,
        scenarios: list[str] | None = None,
        context: dict[str, Any] | None = None
    ) -> CognitiveResult:
        """Execute counterfactual test analysis.

        Args:
            decision: Decision or protocol description to test
            scenarios: List of scenario IDs to test against (uses defaults if None)
            context: Optional context information (current_system_state, constraints, etc.)

        Returns:
            CognitiveResult containing:
            - scenario_evaluations: Dict mapping scenario ID to evaluation result
            - failure_modes: List of potential failure modes across all scenarios
            - mitigation_strategies: List of mitigation strategies
            - risk_ranking: List of scenarios ranked by risk (likelihood × impact)
            - all_scenarios_passed: Boolean indicating if decision is robust
            - transparency: Annotation with scenarios tested

        Raises:
            ValueError: If input validation fails
        """
        start_time = time.time()

        try:
            # Validate input
            self.validate_input(decision, scenarios, context)

            # Use default scenarios if none provided
            if scenarios is None:
                scenarios = [s["id"] for s in self.default_scenarios]

            # Prepare context
            ctx = context or {}

            # Evaluate decision against each scenario
            scenario_evaluations = self._evaluate_scenarios(
                decision, scenarios, ctx
            )

            # Extract failure modes from all scenarios
            failure_modes = self._extract_failure_modes(
                scenario_evaluations, scenarios
            )

            # Generate mitigation strategies
            mitigation_strategies = self._generate_mitigation_strategies(
                failure_modes, scenario_evaluations, decision
            )

            # Rank scenarios by risk (likelihood × impact)
            risk_ranking = self._rank_scenarios_by_risk(
                scenario_evaluations, scenarios
            )

            # Determine if all scenarios passed
            all_scenarios_passed = self._check_all_scenarios_passed(
                scenario_evaluations
            )

            # Create transparency annotation
            transparency = self._create_transparency_annotation(
                scenarios, scenario_evaluations, ctx
            )

            # Calculate execution time
            end_time = time.time()
            execution_time_ms = self._calculate_execution_time(start_time, end_time)

            return CognitiveResult(
                success=True,
                output_data={
                    "scenario_evaluations": scenario_evaluations,
                    "failure_modes": failure_modes,
                    "mitigation_strategies": mitigation_strategies,
                    "risk_ranking": risk_ranking,
                    "all_scenarios_passed": all_scenarios_passed,
                    "decision": decision,
                    "scenarios_tested": scenarios,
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
        decision: str,
        scenarios: list[str] | None = None,
        context: dict[str, Any] | None = None
    ) -> bool:
        """Validate input parameters.

        Args:
            decision: Decision description to validate
            scenarios: Scenario list to validate
            context: Optional context to validate

        Returns:
            True if input is valid

        Raises:
            ValueError: If input is invalid with specific error message
        """
        if not decision or not isinstance(decision, str):
            raise ValueError("Decision must be a non-empty string")

        if len(decision.strip()) == 0:
            raise ValueError("Decision cannot be empty or whitespace only")

        if scenarios is not None:
            if not isinstance(scenarios, list):
                raise ValueError("Scenarios must be a list if provided")

            if len(scenarios) == 0:
                raise ValueError("Scenarios list cannot be empty if provided")

            for s in scenarios:
                if not isinstance(s, str):
                    raise ValueError("Each scenario must be a string")

        if context is not None and not isinstance(context, dict):
            raise ValueError("Context must be a dictionary if provided")

        return True

    def _get_scenario_info(self, scenario_id: str) -> dict[str, Any]:
        """Get scenario information from configuration.

        Args:
            scenario_id: Scenario ID to look up

        Returns:
            Dictionary with scenario info (name, description, parameters, likelihood, impact)
        """
        for s in self.default_scenarios:
            if s["id"] == scenario_id:
                return s

        # Return minimal info for unknown scenarios
        return {
            "id": scenario_id,
            "name": scenario_id.replace("_", " ").title(),
            "description": f"Custom scenario: {scenario_id}",
            "parameters": {},
            "likelihood": 0.5,
            "impact": 0.5,
        }

    def _evaluate_scenarios(
        self,
        decision: str,
        scenarios: list[str],
        context: dict[str, Any]
    ) -> dict[str, dict[str, Any]]:
        """Evaluate decision against each scenario.

        Args:
            decision: Decision to test
            scenarios: List of scenario IDs
            context: Context information

        Returns:
            Dictionary mapping scenario ID to evaluation result
        """
        evaluations = {}

        for scenario_id in scenarios:
            scenario_info = self._get_scenario_info(scenario_id)
            evaluation = self._evaluate_single_scenario(
                decision, scenario_info, context
            )
            evaluations[scenario_id] = evaluation

        return evaluations

    def _evaluate_single_scenario(
        self,
        decision: str,
        scenario_info: dict[str, Any],
        context: dict[str, Any]
    ) -> dict[str, Any]:
        """Evaluate decision against a single scenario.

        Args:
            decision: Decision to test
            scenario_info: Scenario information
            context: Context information

        Returns:
            Evaluation result dictionary
        """
        scenario_name = scenario_info["name"]
        scenario_description = scenario_info["description"]
        parameters = scenario_info["parameters"]
        likelihood = scenario_info["likelihood"]
        impact = scenario_info["impact"]

        # Analyze how decision performs under this scenario
        performance_analysis = self._analyze_scenario_performance(
            decision, scenario_info, context
        )

        # Identify failure modes for this scenario
        failure_modes = self._identify_scenario_failure_modes(
            decision, scenario_info, context
        )

        # Calculate robustness score (0.0-1.0)
        robustness_score = self._calculate_robustness_score(
            performance_analysis, failure_modes, scenario_info
        )

        # Determine if scenario passed (robustness > 0.6)
        passed = robustness_score > 0.6

        # Calculate risk score (likelihood × impact)
        risk_score = likelihood * impact

        return {
            "scenario_name": scenario_name,
            "scenario_description": scenario_description,
            "parameters": parameters,
            "likelihood": likelihood,
            "impact": impact,
            "risk_score": risk_score,
            "performance_analysis": performance_analysis,
            "failure_modes": failure_modes,
            "robustness_score": robustness_score,
            "passed": passed,
        }

    def _analyze_scenario_performance(
        self,
        decision: str,
        scenario_info: dict[str, Any],
        context: dict[str, Any]
    ) -> str:
        """Analyze how decision performs under scenario conditions.

        Args:
            decision: Decision being tested
            scenario_info: Scenario information
            context: Context information

        Returns:
            Performance analysis text
        """
        scenario_id = scenario_info["id"]
        scenario_name = scenario_info["name"]
        parameters = scenario_info["parameters"]

        # Scenario-specific performance analysis
        analysis_patterns = {
            "high_load": (
                f"Under {scenario_name} conditions with {parameters.get('load_multiplier', 10)}x load, "
                f"the decision '{decision}' may experience performance degradation. "
                f"Response times could increase significantly, and resource contention may occur."
            ),
            "network_failure": (
                f"During {scenario_name} with {parameters.get('failure_type', 'partition')} failures, "
                f"the decision '{decision}' must handle network partitions gracefully. "
                f"Data consistency and availability trade-offs become critical."
            ),
            "data_corruption": (
                f"In {scenario_name} with {parameters.get('corruption_rate', 0.01)*100}% corruption rate, "
                f"the decision '{decision}' must detect and recover from corrupted data. "
                f"Data validation and integrity checks are essential."
            ),
            "resource_exhaustion": (
                f"When facing {scenario_name} with {parameters.get('resource_type', 'memory')} at "
                f"{parameters.get('threshold_percent', 95)}% capacity, "
                f"the decision '{decision}' must degrade gracefully and avoid cascading failures."
            ),
        }

        base_analysis = analysis_patterns.get(
            scenario_id,
            f"Under {scenario_name} conditions, the decision '{decision}' "
            f"must maintain acceptable behavior despite adverse circumstances."
        )

        # Add context-specific insights
        if context.get("current_system_state"):
            base_analysis += (
                f" Current system state ({context['current_system_state']}) "
                f"may affect resilience to this scenario."
            )

        return base_analysis

    def _identify_scenario_failure_modes(
        self,
        decision: str,
        scenario_info: dict[str, Any],
        context: dict[str, Any]
    ) -> list[str]:
        """Identify potential failure modes for this scenario.

        Args:
            decision: Decision being tested
            scenario_info: Scenario information
            context: Context information

        Returns:
            List of failure mode descriptions
        """
        scenario_id = scenario_info["id"]

        # Scenario-specific failure modes
        failure_mode_patterns = {
            "high_load": [
                "Request timeout due to queue saturation",
                "Memory exhaustion from buffering",
                "Thread pool exhaustion",
                "Database connection pool depletion",
            ],
            "network_failure": [
                "Split-brain scenario with inconsistent state",
                "Request loss during partition",
                "Timeout cascades across services",
                "Stale data served after partition heals",
            ],
            "data_corruption": [
                "Silent data corruption propagation",
                "Checksum validation failures",
                "Index corruption causing query failures",
                "Backup restoration failures",
            ],
            "resource_exhaustion": [
                "Out-of-memory crashes",
                "Disk full preventing writes",
                "CPU starvation of critical tasks",
                "Swap thrashing degrading performance",
            ],
        }

        failure_modes = failure_mode_patterns.get(
            scenario_id,
            [
                "Unexpected behavior under scenario conditions",
                "Degraded performance or availability",
                "Data inconsistency or loss",
            ]
        )

        # Add context-specific failure modes
        if context.get("high_complexity"):
            failure_modes.append("Complexity-induced failure cascades")

        if context.get("distributed_system"):
            failure_modes.append("Distributed coordination failures")

        return failure_modes[:4]  # Limit to top 4 failure modes

    def _calculate_robustness_score(
        self,
        performance_analysis: str,
        failure_modes: list[str],
        scenario_info: dict[str, Any]
    ) -> float:
        """Calculate robustness score for scenario.

        Args:
            performance_analysis: Performance analysis text
            failure_modes: List of failure modes
            scenario_info: Scenario information

        Returns:
            Robustness score (0.0-1.0)
        """
        # Base score starts at 0.7 (moderately robust)
        score = 0.7

        # Reduce score based on number of failure modes
        failure_mode_penalty = len(failure_modes) * 0.05
        score -= failure_mode_penalty

        # Adjust based on scenario impact
        impact = scenario_info["impact"]
        if impact > 0.8:
            score -= 0.1  # High impact scenarios are harder to handle robustly

        # Adjust based on scenario likelihood
        likelihood = scenario_info["likelihood"]
        if likelihood > 0.5:
            score -= 0.05  # Common scenarios require better robustness

        # Ensure score is in valid range
        score = max(0.0, min(1.0, score))

        return score

    def _extract_failure_modes(
        self,
        scenario_evaluations: dict[str, dict[str, Any]],
        scenarios: list[str]
    ) -> list[dict[str, Any]]:
        """Extract all failure modes from scenario evaluations.

        Args:
            scenario_evaluations: Dict mapping scenario to evaluation
            scenarios: List of scenario IDs

        Returns:
            List of failure mode dictionaries with description, scenarios, severity
        """
        failure_modes = []

        # Collect all unique failure modes across scenarios
        failure_mode_map = {}

        for _scenario_id, evaluation in scenario_evaluations.items():
            scenario_name = evaluation["scenario_name"]
            for failure_mode in evaluation["failure_modes"]:
                # Use failure mode as key to deduplicate
                if failure_mode not in failure_mode_map:
                    failure_mode_map[failure_mode] = {
                        "description": failure_mode,
                        "scenarios": [],
                        "severity": 0.0,
                    }

                # Add scenario to this failure mode
                failure_mode_map[failure_mode]["scenarios"].append(scenario_name)

                # Update severity based on scenario risk
                risk_score = evaluation["risk_score"]
                failure_mode_map[failure_mode]["severity"] = max(
                    failure_mode_map[failure_mode]["severity"],
                    risk_score
                )

        # Convert to list and sort by severity
        failure_modes = list(failure_mode_map.values())
        failure_modes.sort(key=lambda x: x["severity"], reverse=True)

        return failure_modes

    def _generate_mitigation_strategies(
        self,
        failure_modes: list[dict[str, Any]],
        scenario_evaluations: dict[str, dict[str, Any]],
        decision: str
    ) -> list[dict[str, Any]]:
        """Generate mitigation strategies for identified failure modes.

        Args:
            failure_modes: List of failure modes
            scenario_evaluations: Dict mapping scenario to evaluation
            decision: Original decision

        Returns:
            List of mitigation strategy dictionaries
        """
        strategies = []

        # Generate strategies for top failure modes
        for failure_mode in failure_modes[:5]:  # Top 5 failure modes
            strategy = self._generate_single_mitigation_strategy(
                failure_mode, scenario_evaluations, decision
            )
            strategies.append(strategy)

        # Add general robustness strategies
        strategies.append({
            "strategy": "Implement comprehensive monitoring and alerting",
            "rationale": "Early detection of scenario conditions enables proactive response",
            "priority": "high",
            "effort": "medium",
            "failure_modes_addressed": [fm["description"] for fm in failure_modes[:3]],
        })

        strategies.append({
            "strategy": "Design for graceful degradation",
            "rationale": "System should maintain core functionality even under adverse conditions",
            "priority": "high",
            "effort": "high",
            "failure_modes_addressed": [fm["description"] for fm in failure_modes],
        })

        return strategies

    def _generate_single_mitigation_strategy(
        self,
        failure_mode: dict[str, Any],
        scenario_evaluations: dict[str, dict[str, Any]],
        decision: str
    ) -> dict[str, Any]:
        """Generate mitigation strategy for a single failure mode.

        Args:
            failure_mode: Failure mode dictionary
            scenario_evaluations: Dict mapping scenario to evaluation
            decision: Original decision

        Returns:
            Mitigation strategy dictionary
        """
        description = failure_mode["description"]
        severity = failure_mode["severity"]

        # Map failure mode patterns to mitigation strategies
        if "timeout" in description.lower():
            strategy = "Implement timeout handling with exponential backoff and circuit breakers"
            rationale = "Prevents cascade failures and allows system recovery"
        elif "memory" in description.lower() or "exhaustion" in description.lower():
            strategy = "Implement resource limits and memory management with backpressure"
            rationale = "Prevents resource exhaustion and maintains system stability"
        elif "corruption" in description.lower():
            strategy = "Implement data validation, checksums, and automated recovery procedures"
            rationale = "Detects and recovers from data integrity issues"
        elif "partition" in description.lower() or "split" in description.lower():
            strategy = "Implement consensus protocols and partition tolerance mechanisms"
            rationale = "Maintains consistency and availability during network issues"
        else:
            strategy = f"Implement defensive measures for: {description}"
            rationale = "Reduces likelihood and impact of failure mode"

        # Determine priority based on severity
        if severity > 0.7:
            priority = "critical"
        elif severity > 0.5:
            priority = "high"
        elif severity > 0.3:
            priority = "medium"
        else:
            priority = "low"

        # Estimate effort
        effort = "high" if severity > 0.6 else "medium"

        return {
            "strategy": strategy,
            "rationale": rationale,
            "priority": priority,
            "effort": effort,
            "failure_modes_addressed": [description],
            "severity": severity,
        }

    def _rank_scenarios_by_risk(
        self,
        scenario_evaluations: dict[str, dict[str, Any]],
        scenarios: list[str]
    ) -> list[dict[str, Any]]:
        """Rank scenarios by risk (likelihood × impact).

        Args:
            scenario_evaluations: Dict mapping scenario to evaluation
            scenarios: List of scenario IDs

        Returns:
            List of scenario rankings sorted by risk score (highest first)
        """
        rankings = []

        for scenario_id, evaluation in scenario_evaluations.items():
            rankings.append({
                "scenario_id": scenario_id,
                "scenario_name": evaluation["scenario_name"],
                "likelihood": evaluation["likelihood"],
                "impact": evaluation["impact"],
                "risk_score": evaluation["risk_score"],
                "robustness_score": evaluation["robustness_score"],
                "passed": evaluation["passed"],
            })

        # Sort by risk score (highest first)
        rankings.sort(key=lambda x: x["risk_score"], reverse=True)

        return rankings

    def _check_all_scenarios_passed(
        self,
        scenario_evaluations: dict[str, dict[str, Any]]
    ) -> bool:
        """Check if decision passed all scenarios.

        Args:
            scenario_evaluations: Dict mapping scenario to evaluation

        Returns:
            True if all scenarios passed (robustness > 0.6)
        """
        return all(
            evaluation["passed"]
            for evaluation in scenario_evaluations.values()
        )

    def _create_transparency_annotation(
        self,
        scenarios: list[str],
        scenario_evaluations: dict[str, dict[str, Any]],
        context: dict[str, Any]
    ) -> TransparencyAnnotation:
        """Create transparency annotation for the result.

        Args:
            scenarios: List of scenario IDs tested
            scenario_evaluations: Dict mapping scenario to evaluation
            context: Context information

        Returns:
            TransparencyAnnotation with scenarios tested
        """
        # Define assumptions about counterfactual testing
        assumptions = [
            Assumption(
                assumption_id="scenario_representativeness",
                description="Selected scenarios represent realistic alternative conditions",
                validity_condition="Scenarios are based on historical data or expert judgment",
                impact_if_invalid="Risk assessment may miss important failure modes",
                status="active",
            ),
            Assumption(
                assumption_id="scenario_independence",
                description="Scenarios are evaluated independently without interaction effects",
                validity_condition="Scenarios do not compound or interact in unexpected ways",
                impact_if_invalid="Combined scenario effects may be underestimated",
                status="active",
            ),
            Assumption(
                assumption_id="robustness_threshold",
                description="Robustness score > 0.6 indicates acceptable resilience",
                validity_condition="Threshold is appropriate for system criticality",
                impact_if_invalid="Pass/fail determination may be incorrect",
                status="active",
            ),
        ]

        # Define uncertainty intervals
        uncertainty_intervals = {
            "robustness_score": UncertaintyInterval(
                metric_name="robustness_score",
                bounds=(0.5, 0.9),
                confidence=0.7,
                reasoning="Robustness estimation involves subjective judgment about failure modes",
            ),
            "risk_score": UncertaintyInterval(
                metric_name="risk_score",
                bounds=(0.3, 0.8),
                confidence=0.75,
                reasoning="Likelihood and impact estimates have inherent uncertainty",
            ),
        }

        # Calculate confidence level
        confidence_level = 0.75  # Base confidence

        # Increase confidence with more scenarios tested
        if len(scenarios) >= 4:
            confidence_level += 0.05

        # Increase confidence if context provides system state
        if context.get("current_system_state"):
            confidence_level += 0.05

        # Cap confidence at 0.85
        confidence_level = min(confidence_level, 0.85)

        return TransparencyAnnotation(
            perspectives_used=["counterfactual", "risk_analysis"],
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
            confidence_level=confidence_level,
            knowledge_sources=["scenario_configuration", "counterfactual_testing_framework"],
        )
