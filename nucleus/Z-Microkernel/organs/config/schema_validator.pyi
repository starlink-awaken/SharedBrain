from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

class ValidationSeverity(Enum):
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"

@dataclass
class ValidationError:
    field: str
    message: str
    severity: ValidationSeverity
    rule: str | None = ...
    value: Any = ...

@dataclass
class ValidationResult:
    valid: bool
    errors: list[ValidationError] = field(default_factory=list)
    warnings: list[ValidationError] = field(default_factory=list)
    def add_error(self, field: str, message: str, rule: str = None, value: Any = None) -> None: ...
    def add_warning(
        self, field: str, message: str, rule: str = None, value: Any = None
    ) -> None: ...
    def merge(self, other: ValidationResult) -> None: ...
    def to_dict(self) -> dict: ...

class SchemaValidator:
    schema_path: Incomplete
    schema: Incomplete
    def __init__(self, schema_path: Path) -> None: ...
    def validate_config(self, config: dict, config_type: str) -> ValidationResult: ...
