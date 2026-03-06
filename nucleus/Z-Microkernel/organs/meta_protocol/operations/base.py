"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Base classes and data models for cognitive operations"
---

Base Cognitive Operation Classes
=================================

This module defines the abstract base class for cognitive operations and
the core data models used throughout the Meta-Protocol Engine.

Key Classes:
- ICognitiveOperation: Abstract base class for all cognitive operations
- CognitiveResult: Standard result format for operation execution
- TransparencyAnnotation: Metadata about perspectives, assumptions, and uncertainty
- Assumption: Explicit assumption tracking for critical decisions
- UncertaintyInterval: Quantified uncertainty bounds for metrics
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Assumption:
    """Explicit assumption for critical decisions.

    Assumptions are tracked to enable closed-loop validation when they
    become invalid or are violated.

    Attributes:
        assumption_id: Unique identifier for this assumption
        description: Human-readable description of the assumption
        validity_condition: Condition under which this assumption holds
        impact_if_invalid: Description of impact if assumption is violated
        status: Current status (active, validated, invalidated)
    """
    assumption_id: str
    description: str
    validity_condition: str
    impact_if_invalid: str
    status: str = "active"  # active, validated, invalidated


@dataclass
class UncertaintyInterval:
    """Quantified uncertainty bounds for a metric.

    Represents the range of possible values for a metric along with
    confidence level and reasoning.

    Attributes:
        metric_name: Name of the metric being quantified
        bounds: Tuple of (lower_bound, upper_bound)
        confidence: Confidence level (0.0-1.0)
        reasoning: Explanation of uncertainty source
    """
    metric_name: str
    bounds: tuple[float, float]
    confidence: float  # 0.0-1.0
    reasoning: str


@dataclass
class TransparencyAnnotation:
    """Transparency metadata for cognitive operation results.

    Provides full transparency about which perspectives were consulted,
    what assumptions were made, and what uncertainties exist in the result.

    Attributes:
        perspectives_used: List of perspective IDs consulted
        assumptions_made: List of explicit Assumption objects
        uncertainty_intervals: Dict mapping metric names to UncertaintyInterval objects
        confidence_level: Overall confidence in the result (0.0-1.0)
        timestamp: When this annotation was created (optional, defaults to now)
        knowledge_sources: List of knowledge sources consulted
    """
    perspectives_used: list[str]
    assumptions_made: list[Assumption]
    uncertainty_intervals: dict[str, UncertaintyInterval]
    confidence_level: float  # 0.0-1.0
    timestamp: datetime = field(default_factory=datetime.now)
    knowledge_sources: list[str] = field(default_factory=list)


@dataclass
class CognitiveResult:
    """Standard result format for cognitive operation execution.

    All cognitive operations (op1-op7) return results in this format,
    ensuring consistency and enabling composition of operations.

    Attributes:
        success: Whether the operation completed successfully
        output_data: Operation-specific output data
        transparency: Transparency annotation with metadata
        execution_time_ms: Execution time in milliseconds
        error: Error message if operation failed
    """
    success: bool
    output_data: dict[str, Any]
    transparency: TransparencyAnnotation
    execution_time_ms: float
    error: str | None = None


class ICognitiveOperation(ABC):
    """Abstract base class for all cognitive operations.

    All seven cognitive operations (op1-op7) implement this interface,
    ensuring consistent behavior and enabling polymorphic usage.

    Subclasses must implement:
    - execute(): Perform the cognitive operation
    - validate_input(): Validate input parameters before execution
    """

    @abstractmethod
    def execute(self, *args, **kwargs) -> CognitiveResult:
        """Execute the cognitive operation.

        Args:
            *args: Positional arguments specific to the operation
            **kwargs: Keyword arguments specific to the operation

        Returns:
            CognitiveResult containing operation output and metadata

        Raises:
            ValueError: If input validation fails
            OperationError: If operation execution fails
        """
        pass

    @abstractmethod
    def validate_input(self, *args, **kwargs) -> bool:
        """Validate input parameters before execution.

        Args:
            *args: Positional arguments to validate
            **kwargs: Keyword arguments to validate

        Returns:
            True if input is valid

        Raises:
            ValueError: If input is invalid with specific error message
        """
        pass

    def _calculate_execution_time(self, start_time: float, end_time: float) -> float:
        """Calculate execution time in milliseconds.

        Args:
            start_time: Start timestamp (from time.time())
            end_time: End timestamp (from time.time())

        Returns:
            Execution time in milliseconds
        """
        return (end_time - start_time) * 1000.0
