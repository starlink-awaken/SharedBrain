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
- Ranks scenarios by likelihood × impact for risk prioritization
- Supports custom scenarios beyond defaults
- Provides transparency about scenario parameters and assumptions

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
    - Provides transparency about scenario parameters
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
            - scenario_evaluations: Dict mapping scenario ID to evaluation results
            - failure_modes: List of potential failure modes across all scenarios
            - mitigation_strategies: List of mitigation strategies
            - risk_ranking: List of scenarios ranked by risk (likelihood × impact)
            - transparency: Annotation with scenario parameters and assumptions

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
                scenario_evaluations, decision
            )

            # Generate mitigation strategies
            mitigation_strategies = self._generate_mitigation_strategies(
                scenario_evaluations, failure_modes, decision
            )

            # Rank scenarios by risk (likelihood × impact)
            risk_ranking = self._rank_scenarios_by_risk(
                scenario_evaluations, scenarios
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
                    perspectives_used=["counterfactual"],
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
            "likelihood": 0.3,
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
            Dictionary mapping scenario ID to evaluation results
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
            Evaluation results dictionary
        """
        scenario_name = scenario_info["name"]
        scenario_desc = scenario_info["description"]
        parameters = scenario_info["parameters"]
        likelihood = scenario_info["likelihood"]
        impact = scenario_info["impact"]

        # Analyze how decision performs under this scenario
        performance_analysis = self._analyze_scenario_performance(
            decision, scenario_info, context
        )

        # Identify failure modes specific to this scenario
        failure_modes = self._identify_scenario_failure_modes(
            decision, scenario_info, context
        )

        # Calculate risk score (likelihood × impact)
        risk_score = likelihood * impact

        # Determine if decision passes this scenario
        passes = self._determine_scenario_pass(
            performance_analysis, failure_modes, risk_score
        )

        return {
            "scenario_name": scenario_name,
            "scenario_description": scenario_desc,
            "parameters": parameters,
            "likelihood": likelihood,
            "impact": impact,
            "risk_score": risk_score,
            "performance_analysis": performance_analysis,
            "failure_modes": failure_modes,
            "passes": passes,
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

        # Build performance analysis based on scenario type
        analysis_parts = [
            f"Under {scenario_name} conditions:",
        ]

        # Scenario-specific performance analysis
        if scenario_id == "high_load":
            load_multiplier = parameters.get("load_multiplier", 10)
            analysis_parts.append(
                f"- Decision '{decision}' would face {load_multiplier}x normal load"
            )
            analysis_parts.append(
                "- Response times may degrade significantly"
            )
            analysis_parts.append(
                "- Resource contention could cause cascading failures"
            )

        elif scenario_id == "network_failure":
            failure_type = parameters.get("failure_type", "partition")
            duration = parameters.get("duration_seconds", 300)
            analysis_parts.append(
                f"- Decision '{decision}' must handle {failure_type} for {duration}s"
            )
            analysis_parts.append(
                "- Distributed components may become inconsistent"
            )
            analysis_parts.append(
                "- Recovery mechanisms would be critical"
            )

        elif scenario_id == "data_corruption":
            corruption_rate = parameters.get("corruption_rate", 0.01)
            affected = parameters.get("affected_components", [])
            analysis_parts.append(
                f"- Decision '{decision}' must detect {corruption_rate*100}% corruption"
            )
            analysis_parts.append(
                f"- Affected components: {', '.join(affected)}"
            )
            analysis_parts.append(
                "- Data integrity validation becomes essential"
            )

        elif scenario_id == "resource_exhaustion":
            resource_type = parameters.get("resource_type", "memory")
            threshold = parameters.get("threshold_percent", 95)
            analysis_parts.append(
                f"- Decision '{decision}' operates with {threshold}% {resource_type} usage"
            )
            analysis_parts.append(
                "- System may become unresponsive or crash"
            )
            analysis_parts.append(
                "- Graceful degradation mechanisms needed"
            )

        else:
            # Generic analysis for custom scenarios
            analysis_parts.append(
                f"- Decision '{decision}' faces alternative conditions"
            )
            if parameters:
                analysis_parts.append(
                    f"- Scenario parameters: {', '.join(f'{k}={v}' for k, v in parameters.items())}"
                )
            analysis_parts.append(
                "- Robustness depends on adaptability to changed conditions"
            )

        # Add context-aware insights
        current_state = context.get("current_system_state", {})
        if current_state:
            analysis_parts.append(
                "- Current system state may amplify or mitigate scenario effects"
            )

        return "\n".join(analysis_parts)

    def _identify_scenario_failure_modes(
        self,
        decision: str,
        scenario_info: dict[str, Any],
        context: dict[str, Any]
    ) -> list[str]:
        """Identify failure modes specific to this scenario.

        Args:
            decision: Decision being tested
            scenario_info: Scenario information
            context: Context information

        Returns:
            List of failure mode descriptions
        """
        scenario_id = scenario_info["id"]
        failure_modes = []

        # Scenario-specific failure modes
        failure_mode_patterns = {
            "high_load": [
                "Request queue overflow leading to dropped requests",
                "Thread pool exhaustion causing deadlock",
                "Memory pressure triggering OOM kills",
                "Database connection pool saturation",
            ],
            "network_failure": [
                "Split-brain scenario with inconsistent state",
                "Timeout cascades across dependent services",
                "Message loss during partition",
                "Stale data served after partition heals",
            ],
            "data_corruption": [
                "Silent data corruption propagating through system",
                "Checksum validation failures blocking operations",
                "Corrupted indices causing incorrect query results",
                "Backup restoration revealing data loss",
            ],
            "resource_exhaustion": [
                "Out-of-memory errors causing process crashes",
                "Disk full preventing log writes and data persistence",
                "CPU saturation causing request timeouts",
                "File descriptor exhaustion blocking new connections",
            ],
        }

        # Get failure modes for this scenario
        modes = failure_mode_patterns.get(scenario_id, [
            "Unexpected behavior under alternative conditions",
            "Assumption violations leading to incorrect results",
            "Performance degradation beyond acceptable thresholds",
        ])

        # Select top failure modes (limit to 3-4)
        failure_modes = modes[:4]

        # Add context-specific failure modes
        if context.get("distributed_system"):
            failure_modes.append("Distributed coordination failures")

        if context.get("stateful"):
            failure_modes.append("State inconsistency or loss")

        return failure_modes[:4]  # Limit to top 4

    def _determine_scenario_pass(
        self,
        performance_analysis: str,
        failure_modes: list[str],
        risk_score: float
    ) -> bool:
        """Determine if decision passes this scenario test.

        Args:
            performance_analysis: Performance analysis text
            failure_modes: List of failure modes
            risk_score: Risk score (likelihood × impact)

        Returns:
            True if decision passes, False otherwise
        """
        # Decision passes if:
        # 1. Risk score is low (< 0.3)
        # 2. OR failure modes are limited (< 3) AND risk is moderate (< 0.5)

        if risk_score < 0.3:
            return True

        if len(failure_modes) < 3 and risk_score < 0.5:
            return True

        # Otherwise, decision needs improvement for this scenario
        return False

    def _extract_failure_modes(
        self,
        scenario_evaluations: dict[str, dict[str, Any]],
        decision: str
    ) -> list[dict[str, Any]]:
        """Extract and consolidate failure modes from all scenarios.

        Args:
            scenario_evaluations: Dict mapping scenario to evaluation
            decision: Decision being tested

        Returns:
            List of failure mode dictionaries with description, scenarios, severity
        """
        # Collect all failure modes with their scenarios
        failure_mode_map: dict[str, list[str]] = {}

        for _scenario_id, evaluation in scenario_evaluations.items():
            scenario_name = evaluation["scenario_name"]
            for mode in evaluation["failure_modes"]:
                if mode not in failure_mode_map:
                    failure_mode_map[mode] = []
                failure_mode_map[mode].append(scenario_name)

        # Convert to structured list
        failure_modes = []
        for mode, scenarios in failure_mode_map.items():
            # Calculate severity based on number of scenarios and their risk
            severity = self._calculate_failure_mode_severity(
                mode, scenarios, scenario_evaluations
            )

            failure_modes.append({
                "description": mode,
                "affected_scenarios": scenarios,
                "severity": severity,
                "decision": decision,
            })

        # Sort by severity (highest first)
        failure_modes.sort(key=lambda x: x["severity"], reverse=True)

        return failure_modes

    def _calculate_failure_mode_severity(
        self,
        mode: str,
        scenarios: list[str],
        scenario_evaluations: dict[str, dict[str, Any]]
    ) -> float:
        """Calculate severity of a failure mode.

        Args:
            mode: Failure mode description
            scenarios: List of scenario names where this mode appears
            scenario_evaluations: All scenario evaluations

        Returns:
            Severity score (0.0-1.0)
        """
        # Base severity on number of scenarios affected
        base_severity = min(len(scenarios) / len(scenario_evaluations), 1.0)

        # Adjust based on average risk score of affected scenarios
        total_risk = 0.0
        count = 0
        for _scenario_id, evaluation in scenario_evaluations.items():
            if evaluation["scenario_name"] in scenarios:
                total_risk += evaluation["risk_score"]
                count += 1

        avg_risk = total_risk / count if count > 0 else 0.5

        # Combine base severity and average risk
        severity = (base_severity * 0.6) + (avg_risk * 0.4)

        return min(severity, 1.0)

    def _generate_mitigation_strategies(
        self,
        scenario_evaluations: dict[str, dict[str, Any]],
        failure_modes: list[dict[str, Any]],
        decision: str
    ) -> list[dict[str, Any]]:
        """Generate mitigation strategies for identified risks.

        Args:
            scenario_evaluations: Dict mapping scenario to evaluation
            failure_modes: List of failure modes
            decision: Decision being tested

        Returns:
            List of mitigation strategy dictionaries
        """
        strategies = []

        # Generate strategies for high-severity failure modes
        for failure_mode in failure_modes:
            if failure_mode["severity"] >= 0.5:
                strategy = self._generate_failure_mode_mitigation(
                    failure_mode, scenario_evaluations, decision
                )
                strategies.append(strategy)

        # Generate scenario-specific strategies
        for scenario_id, evaluation in scenario_evaluations.items():
            if not evaluation["passes"]:
                strategy = self._generate_scenario_mitigation(
                    scenario_id, evaluation, decision
                )
                strategies.append(strategy)

        # Deduplicate and prioritize strategies
        strategies = self._deduplicate_strategies(strategies)

        # Sort by priority (highest first)
        strategies.sort(key=lambda x: x["priority"], reverse=True)

        return strategies[:10]  # Limit to top 10 strategies

    def _generate_failure_mode_mitigation(
        self,
        failure_mode: dict[str, Any],
        scenario_evaluations: dict[str, dict[str, Any]],
        decision: str
    ) -> dict[str, Any]:
        """Generate mitigation strategy for a specific failure mode.

        Args:
            failure_mode: Failure mode dictionary
            scenario_evaluations: All scenario evaluations
            decision: Decision being tested

        Returns:
            Mitigation strategy dictionary
        """
        mode_desc = failure_mode["description"]
        severity = failure_mode["severity"]

        # Map failure modes to mitigation strategies
        mitigation_map = {
            "overflow": "Implement backpressure and rate limiting",
            "exhaustion": "Add resource pooling and circuit breakers",
            "deadlock": "Use timeout-based resource acquisition",
            "corruption": "Implement checksums and validation",
            "partition": "Design for eventual consistency",
            "timeout": "Add retry logic with exponential backoff",
            "crash": "Implement graceful degradation",
            "loss": "Add redundancy and replication",
            "inconsistent": "Use distributed consensus protocols",
        }

        # Find matching mitigation
        mitigation = "Implement defensive programming and monitoring"
        for keyword, strategy in mitigation_map.items():
            if keyword in mode_desc.lower():
                mitigation = strategy
                break

        return {
            "strategy": mitigation,
            "target_failure_mode": mode_desc,
            "priority": severity,
            "implementation_complexity": "medium",
            "expected_risk_reduction": severity * 0.7,
        }

    def _generate_scenario_mitigation(
        self,
        scenario_id: str,
        evaluation: dict[str, Any],
        decision: str
    ) -> dict[str, Any]:
        """Generate mitigation strategy for a failing scenario.

        Args:
            scenario_id: Scenario ID
            evaluation: Scenario evaluation results
            decision: Decision being tested

        Returns:
            Mitigation strategy dictionary
        """
        scenario_name = evaluation["scenario_name"]
        risk_score = evaluation["risk_score"]

        # Scenario-specific mitigation strategies
        scenario_mitigations = {
            "high_load": "Implement horizontal scaling and load balancing",
            "network_failure": "Add retry logic and fallback mechanisms",
            "data_corruption": "Implement data validation and backup strategies",
            "resource_exhaustion": "Add resource monitoring and auto-scaling",
        }

        mitigation = scenario_mitigations.get(
            scenario_id,
            f"Design for robustness under {scenario_name} conditions"
        )

        return {
            "strategy": mitigation,
            "target_scenario": scenario_name,
            "priority": risk_score,
            "implementation_complexity": "high" if risk_score > 0.7 else "medium",
            "expected_risk_reduction": risk_score * 0.6,
        }

    def _deduplicate_strategies(
        self,
        strategies: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Remove duplicate mitigation strategies.

        Args:
            strategies: List of strategy dictionaries

        Returns:
            Deduplicated list of strategies
        """
        seen_strategies = set()
        unique_strategies = []

        for strategy in strategies:
            strategy_key = strategy["strategy"]
            if strategy_key not in seen_strategies:
                seen_strategies.add(strategy_key)
                unique_strategies.append(strategy)

        return unique_strategies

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
            List of scenario rankings sorted by risk (highest first)
        """
        rankings = []

        for scenario_id in scenarios:
            evaluation = scenario_evaluations[scenario_id]
            rankings.append({
                "scenario_id": scenario_id,
                "scenario_name": evaluation["scenario_name"],
                "likelihood": evaluation["likelihood"],
                "impact": evaluation["impact"],
                "risk_score": evaluation["risk_score"],
                "passes": evaluation["passes"],
            })

        # Sort by risk score (highest first)
        rankings.sort(key=lambda x: x["risk_score"], reverse=True)

        return rankings

    def _create_transparency_annotation(
        self,
        scenarios: list[str],
        scenario_evaluations: dict[str, dict[str, Any]],
        context: dict[str, Any]
    ) -> TransparencyAnnotation:
        """Create transparency annotation for the result.

        Args:
            scenarios: List of scenario IDs tested
            scenario_evaluations: All scenario evaluations
            context: Context information

        Returns:
            TransparencyAnnotation with scenario parameters and assumptions
        """
        # Define assumptions about counterfactual testing
        assumptions = [
            Assumption(
                assumption_id="scenario_independence",
                description="Scenarios are evaluated independently without interaction effects",
                validity_condition="Scenarios do not compound or interfere with each other",
                impact_if_invalid="Risk scores may underestimate combined scenario effects",
                status="active",
            ),
            Assumption(
                assumption_id="scenario_completeness",
                description="Selected scenarios cover major risk categories",
                validity_condition="No critical risk scenarios are missing",
                impact_if_invalid="Important vulnerabilities may be overlooked",
                status="active",
            ),
            Assumption(
                assumption_id="likelihood_accuracy",
                description="Scenario likelihood estimates are reasonably accurate",
                validity_condition="Historical data or expert judgment supports likelihood values",
                impact_if_invalid="Risk prioritization may be incorrect",
                status="active",
            ),
        ]

        # Define uncertainty intervals
        uncertainty_intervals = {
            "risk_score": UncertaintyInterval(
                metric_name="risk_score",
                bounds=(0.1, 0.9),
                confidence=0.7,
                reasoning="Risk scores depend on likelihood and impact estimates with inherent uncertainty",
            ),
            "failure_mode_severity": UncertaintyInterval(
                metric_name="failure_mode_severity",
                bounds=(0.2, 0.95),
                confidence=0.65,
                reasoning="Severity assessment based on heuristics may not capture all factors",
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

        # Cap confidence at 0.85 (counterfactual testing has inherent uncertainty)
        confidence_level = min(confidence_level, 0.85)

        # Collect scenario parameters as knowledge sources
        knowledge_sources = [
            f"scenario_{scenario_id}" for scenario_id in scenarios
        ]
        knowledge_sources.append("counterfactual_testing_framework")

        return TransparencyAnnotation(
            perspectives_used=["counterfactual"] + scenarios,
            assumptions_made=assumptions,
            uncertainty_intervals=uncertainty_intervals,
            confidence_level=confidence_level,
            knowledge_sources=knowledge_sources,
        )
