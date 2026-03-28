from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

class ValidationStatus(Enum):
    VALID = "valid"
    INVALID = "invalid"
    UNKNOWN = "unknown"
    ERROR = "error"
    NOT_FOUND = "not_found"

class ValidationSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

@dataclass
class ValidationResult:
    status: ValidationStatus
    model_id: str
    computed_hash: str
    expected_hash: str | None = ...
    signature_valid: bool = ...
    message: str = ...
    details: dict[str, Any] = field(default_factory=dict)
    severity: ValidationSeverity = ...
    timestamp: float = field(default_factory=Incomplete)

@dataclass
class ModelMetadata:
    model_id: str
    version: str
    signature: str
    hash_algorithm: str = ...
    signed_by: str | None = ...
    signing_date: str | None = ...
    certificate_chain: list[str] = field(default_factory=list)
    dependencies: list[dict[str, str]] = field(default_factory=list)
    sbom_hash: str | None = ...

class SecurityManager(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    trusted_registry_url: Incomplete
    signature_verification: Incomplete
    hash_algorithm: Incomplete
    timeout_seconds: Incomplete
    cache_dir: Incomplete
    def __init__(
        self,
        trusted_registry_url: str | None = None,
        signature_verification: str = "strict",
        hash_algorithm: str = "sha256",
        cache_dir: str | Path | None = None,
        timeout_seconds: int = 30,
    ) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def validate(
        self,
        artifact_path: str | Path,
        artifact_id: str,
        expected_hash: str | None = None,
        skip_cache: bool = False,
    ) -> ValidationResult: ...
    def batch_validate(self, artifacts: list[tuple[str | Path, str]]) -> list[ValidationResult]: ...
    def compute_hash_only(self, file_path: str | Path) -> str: ...
    def add_trusted_hash(self, artifact_id: str, hash_value: str) -> None: ...
    def get_trusted_hash(self, artifact_id: str) -> str | None: ...
    def clear_cache(self) -> None: ...
    def get_cache_stats(self) -> dict[str, int]: ...

def get_security_manager(
    trusted_registry_url: str | None = None,
    signature_verification: str = "strict",
    hash_algorithm: str = "sha256",
    cache_dir: str | Path | None = None,
    timeout_seconds: int = 30,
) -> SecurityManager: ...
