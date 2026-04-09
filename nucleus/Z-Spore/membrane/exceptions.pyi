from typing import Any

class MembraneException(Exception): ...

class MembraneViolationError(MembraneException):
    constraint_id: str | None
    severity: str
    details: dict[str, Any]
    message: str
    def __init__(
        self,
        message: str,
        constraint_id: str | None = None,
        severity: str = "error",
        details: dict[str, Any] | None = None,
    ) -> None: ...

class ConstraintViolationError(MembraneViolationError):
    constraint_name: str
    def __init__(
        self,
        constraint_id: str,
        constraint_name: str,
        message: str,
        details: dict[str, Any] | None = None,
    ) -> None: ...

class TriggerExecutionError(MembraneException):
    trigger_id: str
    cause: Exception | None
    def __init__(self, trigger_id: str, message: str, cause: Exception | None = None) -> None: ...

class InvalidSpecError(MembraneException):
    spec_path: str
    def __init__(self, spec_path: str, message: str) -> None: ...

class AccessDeniedError(MembraneViolationError):
    def __init__(self, source: str, target: str, reason: str) -> None: ...

class ResourceLimitExceededError(MembraneViolationError):
    def __init__(self, resource_type: str, current_value: float, limit: float) -> None: ...
