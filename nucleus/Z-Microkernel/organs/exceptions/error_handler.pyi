import logging
from collections.abc import Callable as Callable
from datetime import datetime

from _typeshed import Incomplete

from .exceptions import ErrorCategory as ErrorCategory
from .exceptions import ErrorSeverity as ErrorSeverity
from .exceptions import InsufficientEnergyError as InsufficientEnergyError
from .exceptions import OptimisticLockError as OptimisticLockError
from .exceptions import QueueFullError as QueueFullError
from .exceptions import SharedBrainException as SharedBrainException

class RecoveryStatus:
    SUCCESS: str
    PARTIAL: str
    FAILED: str
    NOT_ATTEMPTED: str

class RecoveryResult:
    status: Incomplete
    message: Incomplete
    actions_taken: Incomplete
    remaining_issues: Incomplete
    retry_after: Incomplete
    def __init__(
        self,
        status: str,
        message: str,
        actions_taken: list = None,
        remaining_issues: list = None,
        retry_after: float | None = None,
    ) -> None: ...
    @property
    def is_success(self) -> bool: ...
    @property
    def can_retry(self) -> bool: ...

class ErrorResponse:
    error_id: Incomplete
    error_code: Incomplete
    error_type: Incomplete
    message: Incomplete
    timestamp: Incomplete
    severity: Incomplete
    category: Incomplete
    component: Incomplete
    operation: Incomplete
    details: Incomplete
    recovery_suggestions: Incomplete
    correlation_id: Incomplete
    stack_trace: Incomplete
    def __init__(
        self,
        error_id: str,
        error_code: str,
        error_type: str,
        message: str,
        timestamp: datetime,
        severity: ErrorSeverity,
        category: ErrorCategory,
        component: str,
        operation: str,
        details: dict = None,
        recovery_suggestions: list = None,
        correlation_id: str = None,
        stack_trace: str = None,
    ) -> None: ...
    def to_dict(self) -> dict: ...
    def to_json(self) -> str: ...

class ErrorHandler:
    def __init__(self, logger: logging.Logger | None = None) -> None: ...
    def handle(self, exception: SharedBrainException) -> ErrorResponse: ...
    def recover(self, exception: SharedBrainException) -> RecoveryResult: ...
    def log(self, exception: SharedBrainException, context: dict = None): ...
    def register_recovery_strategy(
        self, exception_type: type, strategy: Callable[[SharedBrainException], RecoveryResult]
    ): ...
