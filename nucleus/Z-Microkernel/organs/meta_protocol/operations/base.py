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
# Base ≡ Module
# 内涵 ≝ {Base}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Base)}
# 功能 ⊢ {Init_Base, Execute_Base, Validate_Base}
# =============================================================================

"""
---
Type: DataModel
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Base classes and data models for cognitive operations"
---

Base classes and data structures for Meta-Protocol cognitive operations.
"""

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class Assumption:
    """Represents an assumption made during cognitive operations.

    Attributes:
        assumption_id: Unique identifier for the assumption
        description: Human-readable description of the assumption
        validity_condition: Condition under which the assumption holds
        impact_if_invalid: Description of impact if assumption is violated
        status: Current status of the assumption (default: "active")
    """

    assumption_id: str
    description: str
    validity_condition: str
    impact_if_invalid: str
    status: str = "active"


@dataclass
class UncertaintyInterval:
    """Represents uncertainty bounds for a metric.

    Attributes:
        metric_name: Name of the metric
        bounds: Tuple of (lower_bound, upper_bound)
        confidence: Confidence level (0.0-1.0)
        reasoning: Explanation for the uncertainty interval
    """

    metric_name: str
    bounds: tuple[float, float]
    confidence: float
    reasoning: str


@dataclass
class TransparencyAnnotation:
    """Transparency metadata for cognitive operation results.

    Provides reflexive information about how a decision was made,
    including perspectives consulted, assumptions made, and uncertainty.

    Attributes:
        perspectives_used: List of perspective IDs consulted
        assumptions_made: List of assumptions made during operation
        uncertainty_intervals: Dict mapping metric names to uncertainty intervals
        confidence_level: Overall confidence in the result (0.0-1.0)
        timestamp: When the annotation was created
        knowledge_sources: List of knowledge sources consulted
    """

    perspectives_used: list[str]
    assumptions_made: list[Assumption]
    uncertainty_intervals: dict[str, UncertaintyInterval]
    confidence_level: float
    timestamp: datetime = field(default_factory=datetime.now)
    knowledge_sources: list[str] = field(default_factory=list)


@dataclass
class CognitiveResult:
    """Result structure for all cognitive operations.

    Provides a standardized return format with success status,
    output data, transparency annotation, and execution metrics.

    Attributes:
        success: Whether the operation completed successfully
        output_data: Dictionary containing operation-specific results
        transparency: Transparency annotation for the operation
        execution_time_ms: Execution time in milliseconds
        error: Optional error message if operation failed
    """

    success: bool
    output_data: dict[str, Any]
    transparency: TransparencyAnnotation
    execution_time_ms: float
    error: str | None = None


class ICognitiveOperation(ABC):
    """Abstract base class for cognitive operations.

    All cognitive operations (op1-op7) must implement this interface
    to ensure consistent behavior and error handling.
    """

    def __init__(self, config: Any):
        """Initialize the cognitive operation.

        Args:
            config: Configuration object containing operation settings
        """
        self.config = config
        self._start_time: float | None = None

    @abstractmethod
    def execute(self, *args, **kwargs) -> CognitiveResult:
        """Execute the cognitive operation.

        This method must be implemented by all concrete operations.

        Returns:
            CognitiveResult: Structured result with transparency annotation
        """
        pass

    @abstractmethod
    def validate_input(self, *args, **kwargs) -> bool:
        """Validate input parameters before execution.

        Returns:
            bool: True if inputs are valid, False otherwise
        """
        pass

    def _start_timer(self) -> None:
        """Start execution timer."""
        self._start_time = time.time()

    def _calculate_execution_time(
        self, start_time: float | None = None, end_time: float | None = None
    ) -> float:
        """Calculate execution time in milliseconds.

        Can be called with explicit start/end times, or using the internal _start_time timer.

        Args:
            start_time: Optional start time from time.time()
            end_time: Optional end time from time.time()

        Returns:
            float: Execution time in milliseconds
        """
        if start_time is not None and end_time is not None:
            return (end_time - start_time) * 1000.0
        if self._start_time is None:
            return 0.0
        return (time.time() - self._start_time) * 1000.0

    def _create_error_result(self, error: Exception) -> CognitiveResult:
        """Create a CognitiveResult for an error condition.

        Args:
            error: The exception that occurred

        Returns:
            CognitiveResult: Result indicating failure
        """
        return CognitiveResult(
            success=False,
            output_data={},
            transparency=TransparencyAnnotation(
                perspectives_used=[],
                assumptions_made=[],
                uncertainty_intervals={},
                confidence_level=0.0,
            ),
            execution_time_ms=(time.time() - self._start_time) * 1000.0
            if self._start_time
            else 0.0,
            error=str(error),
        )


@dataclass
class OperationContext:
    """Context information for operation execution.

    Provides shared context that can be passed between operations
    in a workflow.

    Attributes:
        audit_id: Unique identifier linking all operations in a flow
        perspectives: List of perspective IDs to use
        scenarios: List of scenario IDs to use
        parent_operation: Name of parent operation if nested
        execution_depth: Depth of nested operation calls
        metadata: Additional context-specific metadata
    """

    audit_id: str
    perspectives: list[str]
    scenarios: list[str]
    parent_operation: str | None = None
    execution_depth: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)
