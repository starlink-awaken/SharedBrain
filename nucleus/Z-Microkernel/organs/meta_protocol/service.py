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
# Service ≡ Service
# 内涵 ≝ {Service}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Service)}
# 功能 ⊢ {Init_Service, Execute_Service, Validate_Service}
# =============================================================================

"""
---
Type: Service
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "MetaProtocolService singleton - provides 7 cognitive operations for all organs"
---

Meta-Protocol Service

Singleton service providing cognitive enhancement capabilities to all SharedBrain B-OS organs.
Implements 7 core cognitive operations as a Z-Microkernel layer service.
"""

import logging
import threading
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry

import yaml

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    CognitiveResult,
    TransparencyAnnotation,
)

_log = logging.getLogger(__name__)


class MetaProtocolService:
    """Meta-Protocol cognitive enhancement service.

    Singleton service providing 7 core cognitive operations:
    - op1: Future Lookback
    - op2: Multi-Perspective Analysis
    - op3: Counterfactual Test
    - op4: Close Loop Validation
    - op5: Process Audit
    - op6: Self Evolution
    - op7: Knowledge First

    All domain organs can call these operations to enhance their decision-making.
    """

    _instance: MetaProtocolService | None = None
    _lock = threading.Lock()

    @classmethod
    def get_instance(cls) -> MetaProtocolService:
        """Get the singleton instance of MetaProtocolService.

        Thread-safe lazy initialization.

        Returns:
            MetaProtocolService: The singleton instance
        """
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
                    _log.info("MetaProtocolService singleton initialized")
        return cls._instance

    def __init__(self):
        """Initialize the Meta-Protocol service.

        Private constructor - use get_instance() instead.
        """
        if MetaProtocolService._instance is not None:
            raise RuntimeError(
                "Use MetaProtocolService.get_instance() instead of direct instantiation"
            )

        _log.info("Initializing MetaProtocolService")

        # Load configuration
        self.config = self._load_config()
        _log.info(f"Loaded configuration version {self.config.get('version', 'unknown')}")

        # Lazy-initialized private attributes
        self._operations: dict[str, Any] | None = None
        self._memory = None
        self._governance_engine = None

        _log.info("MetaProtocolService initialization complete")

    def _load_config(self) -> dict[str, Any]:
        """Load configuration from YAML file.

        Returns:
            Dict: Configuration dictionary

        Raises:
            FileNotFoundError: If the config file does not exist
            yaml.YAMLError: If the config file contains invalid YAML
        """
        config_path = Path("nucleus/Z-Spore/dna/meta_protocol_config.yaml")

        if not config_path.exists():
            raise FileNotFoundError(f"Meta-protocol configuration file not found: {config_path}")

        with open(config_path) as f:
            config = yaml.safe_load(f)
            return config.get("meta_protocol", {})

    def _get_default_config(self) -> dict[str, Any]:
        """Get default configuration.

        Returns:
            Dict: Default configuration
        """
        return {
            "version": "2.0.0",
            "perspectives": [
                {"id": "user", "name": "User Perspective"},
                {"id": "developer", "name": "Developer Perspective"},
            ],
            "scenarios": [
                {"id": "high_load", "name": "High Load Scenario"},
            ],
            "boundary_protocols": {
                "dead_loop_threshold": 3,
                "escalation_required": True,
                "atomic_commits": True,
            },
            "performance": {
                "max_concurrent_operations": 10,
                "cache_enabled": True,
            },
        }

    @property
    def operations(self) -> dict[str, Any]:
        """Lazy-initialize and return all 7 cognitive operations.

        Returns:
            Dict mapping operation IDs to operation instances
        """
        if self._operations is None:
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op1_future_lookback import (
                FutureLookbackOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op2_multi_perspective import (
                MultiPerspectiveOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op3_counterfactual_test import (
                CounterfactualTestOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op4_close_loop_validation import (
                CloseLoopValidationOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op5_process_audit import (
                ProcessAuditOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op6_self_evolution import (
                SelfEvolutionOperation,
            )
            from nucleus.Z_Microkernel.organs.meta_protocol.operations.op7_knowledge_first import (
                KnowledgeFirstOperation,
            )

            self._operations = {
                "op1": FutureLookbackOperation(self.config),
                "op2": MultiPerspectiveOperation(self.config),
                "op3": CounterfactualTestOperation(self.config),
                "op4": CloseLoopValidationOperation(self.config),
                "op5": ProcessAuditOperation(self.config),
                "op6": SelfEvolutionOperation(self.config, self.governance_engine),
                "op7": KnowledgeFirstOperation(self.config, self.memory),
            }
            _log.info("Initialized all 7 cognitive operations")
        return self._operations

    @property
    def governance_engine(self):
        """Lazy-load D-Governance GovernanceEngine.

        Returns:
            GovernanceEngine instance or None if not available
        """
        if self._governance_engine is None:
            try:
                from nucleus.Z_Microkernel.facades.governance_organs_facade import GovernanceEngine
                self._governance_engine = GovernanceEngine()
                _log.info("GovernanceEngine initialized for MetaProtocolService")
            except ImportError:
                _log.warning("D-Governance not available, op6 thresholds will use defaults")
        return self._governance_engine

    @property
    def memory(self):
        """Lazy-load D-Memory UnifiedMemoryAPI.

        Returns:
            UnifiedMemoryAPI instance or None if not available
        """
        if self._memory is None:
            try:
                get_api = DomainRegistry.get_symbol("get_default_unified_memory_api")
                if get_api is not None:
                    self._memory = get_api()
                else:
                    _log.warning("D-Memory API not registered in DomainRegistry")
            except Exception:
                _log.warning("D-Memory not available, knowledge operations will be limited")
        return self._memory

    # === Core Cognitive Operations ===

    def op1_future_lookback(
        self, decision: str, timepoint: str, context: dict | None = None
    ) -> CognitiveResult:
        """Evaluate current decision from a future perspective.

        Args:
            decision: Description of the decision being evaluated
            timepoint: Future time point (e.g., "3 years later", "10 years later")
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - future_perspective: Future viewpoint evaluation
            - risks: List of potential risks
            - long_term_value: Long-term value analysis
            - transparency: Transparency annotation
        """
        return self.operations["op1"].execute(decision, timepoint, context or {})

    def op2_multi_perspective_analysis(
        self, problem: str, perspectives: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult:
        """Analyze problem from multiple stakeholder perspectives.

        Args:
            problem: Problem description
            perspectives: List of perspective IDs (optional, uses config defaults)
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - perspective_analyses: Analysis from each perspective
            - consensus_points: Points where perspectives agree
            - conflict_points: Points where perspectives disagree
            - synthesis: Synthesized recommendation
            - transparency: Transparency annotation
        """
        if perspectives is None:
            perspectives = [p["id"] for p in self.config.get("perspectives", [])]

        return self.operations["op2"].execute(problem, perspectives, context or {})

    def op3_counterfactual_test(
        self, decision: str, scenarios: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult:
        """Test decision robustness across alternative scenarios.

        Args:
            decision: Decision or protocol description
            scenarios: List of scenario IDs (optional, uses config defaults)
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - scenario_evaluations: Evaluation for each scenario
            - failure_modes: List of failure modes
            - mitigation_strategies: Mitigation strategies
            - risk_ranking: Risk ranking by likelihood × impact
            - transparency: Transparency annotation
        """
        if scenarios is None:
            scenarios = [s["id"] for s in self.config.get("scenarios", [])]

        return self.operations["op3"].execute(decision, scenarios, context or {})

    def op4_close_loop_validation(
        self,
        prediction: dict,
        actual_result: dict,
        assumptions: list[str],
        context: dict | None = None,
    ) -> CognitiveResult:
        """Validate predictions against actual results and update assumptions.

        Args:
            prediction: Original prediction
            actual_result: Actual result
            assumptions: List of assumptions made
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - diff_analysis: Difference analysis
            - assumption_validation: Assumption validation results
            - model_updates: Model update suggestions
            - transparency: Transparency annotation
        """
        return self.operations["op4"].execute(prediction, actual_result, assumptions, context or {})

    def op5_process_audit(
        self,
        process_trace: dict,
        quality_standards: dict | None = None,
        context: dict | None = None,
    ) -> CognitiveResult:
        """Audit the quality of thinking and execution processes.

        Args:
            process_trace: Execution trace record
            quality_standards: Quality standards (optional)
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - quality_assessment: Quality assessment
            - improvement_suggestions: Improvement suggestions
            - lessons_extracted: Extracted lessons
            - transparency: Transparency annotation
        """
        return self.operations["op5"].execute(process_trace, quality_standards, context or {})

    def op6_self_evolution(
        self,
        historical_data: dict,
        optimization_goals: list[str] | None = None,
        context: dict | None = None,
        dry_run: bool = False,
    ) -> CognitiveResult:
        """Propose system optimizations based on historical data.

        Args:
            historical_data: Historical execution data
            optimization_goals: Optimization goals (optional)
            context: Optional context information
            dry_run: If True, skip ApprovalQueue submission (report only).
                     If False, high-impact suggestions (impact > 0.3) are routed
                     through the ApprovalQueue per docs/archive/root_cleanup_20260428/SOUL.md S6 requirements.

        Returns:
            CognitiveResult containing:
            - optimization_suggestions: List of optimization suggestions
            - pattern_analysis: Pattern analysis
            - priority_ranking: Priority ranking
            - approval_submitted_ids: IDs of proposals submitted to ApprovalQueue
            - approval_gate_active: True when approval gate is enforced
        """
        return self.operations["op6"].execute(
            historical_data, optimization_goals, context or {}, dry_run=dry_run
        )

    def op7_knowledge_first(
        self, query: str, knowledge_sources: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult:
        """Retrieve knowledge before generating responses.

        Args:
            query: Query description
            knowledge_sources: Knowledge source list (optional)
            context: Optional context information

        Returns:
            CognitiveResult containing:
            - retrieved_knowledge: Retrieved knowledge
            - knowledge_sources: Knowledge sources
            - synthesized_response: Knowledge-based response
            - transparency: Transparency annotation
        """
        return self.operations["op7"].execute(query, knowledge_sources, context or {})

    # === Transparency Annotation ===

    def annotate_transparency(
        self,
        result: dict,
        perspectives_used: list[str],
        assumptions_made: list[str],
        uncertainty_intervals: dict | None = None,
    ) -> TransparencyAnnotation:
        """Add transparency annotation to any result.

        Args:
            result: Original result
            perspectives_used: Perspectives consulted
            assumptions_made: Assumptions made
            uncertainty_intervals: Uncertainty intervals (optional) - values can be
                plain tuples (lower, upper) or UncertaintyInterval objects

        Returns:
            TransparencyAnnotation object
        """
        from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
            Assumption,
            UncertaintyInterval,
        )

        # Convert string assumptions to Assumption objects
        assumption_objects = [
            Assumption(
                assumption_id=f"assumption_{i}",
                description=assumption,
                validity_condition="To be determined",
                impact_if_invalid="To be assessed",
            )
            for i, assumption in enumerate(assumptions_made)
        ]

        # Convert tuple uncertainty intervals to UncertaintyInterval objects
        converted_intervals: dict = {}
        if uncertainty_intervals:
            for metric_name, value in uncertainty_intervals.items():
                if isinstance(value, tuple):
                    converted_intervals[metric_name] = UncertaintyInterval(
                        metric_name=metric_name,
                        bounds=value,
                        confidence=0.7,
                        reasoning=f"Uncertainty bounds for {metric_name}",
                    )
                else:
                    # Already a UncertaintyInterval object or compatible type
                    converted_intervals[metric_name] = value

        # Calculate confidence level based on result consistency
        confidence_level = self._calculate_confidence(result)

        return TransparencyAnnotation(
            perspectives_used=perspectives_used,
            assumptions_made=assumption_objects,
            uncertainty_intervals=converted_intervals,
            confidence_level=confidence_level,
        )

    def _calculate_confidence(self, result: dict) -> float:
        """Calculate confidence level based on result characteristics.

        Args:
            result: Result dictionary

        Returns:
            float: Confidence level (0.0-1.0)
        """
        # Simple heuristic: more complete results have higher confidence
        if not result:
            return 0.5

        # Count non-empty fields
        non_empty = sum(1 for v in result.values() if v)
        total = len(result)

        if total == 0:
            return 0.5

        return min(1.0, 0.5 + (non_empty / total) * 0.5)
