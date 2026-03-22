import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class ValidationStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    UNKNOWN = "unknown"
    ERROR = "error"
    NOT_FOUND = "not_found"

@dataclass
class ValidationResult:
    is_valid: bool = ...
    score: float = ...
    issues: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    status: ValidationStatus = ...
    model_id: str = ...
    computed_hash: str = ...
    expected_hash: str | None = ...
    signature_valid: bool = ...
    message: str = ...
    timestamp: float = field(default_factory=time.time)
    def to_dict(self) -> dict[str, Any]: ...

class ModelValidator(BaseMembrane):
    mode: Incomplete
    cache_dir: Incomplete
    trusted_registry_url: Incomplete
    def __init__(
        self,
        mode: str = "strict",
        cache_dir: str | None = None,
        signature_verification: str | None = None,
        trusted_registry_url: str | None = None,
        **_: Any,
    ) -> None: ...
    def validate(
        self, model_path: str, model_id: str, expected_hash: str | None = None, **_: Any
    ) -> ValidationResult: ...
