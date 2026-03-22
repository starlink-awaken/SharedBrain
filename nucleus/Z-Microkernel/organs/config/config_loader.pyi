from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

__all__ = [
    "ConfigLoader",
    "ConfigSchema",
    "ConfigValidationError",
    "Config",
    "FileConfigLoader",
    "ValidationError",
    "ValidationResult",
]

class ConfigValidationError(Exception):
    errors: list[str]
    def __init__(self, message: str, errors: list[str] | None = None) -> None: ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class ConfigSchema:
    key: str
    type: type
    default: Any
    description: str
    required: bool = ...

class ConfigLoader:
    def __init__(self) -> None: ...
    @classmethod
    def get_instance(cls) -> ConfigLoader: ...
    def register_schema(self, schema: ConfigSchema) -> None: ...
    def get(
        self, key: str, default: Any = None, required: bool = False, cast: type | None = None
    ) -> Any: ...
    def validate(self) -> list[str]: ...
    def get_all(self) -> dict[str, Any]: ...

@dataclass
class Config:
    path: Path
    data: dict
    checksum: str
    loaded_at: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)
    @classmethod
    def from_file(cls, path: Path) -> Config: ...
    def get(self, key: str, default: Any = None) -> Any: ...
    def __getitem__(self, key: str) -> Any: ...

@dataclass
class ValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    def to_dict(self) -> dict: ...

class FileConfigLoader:
    root_dir: Incomplete
    schema_dir: Incomplete
    def __init__(self, root_dir: Path | None = None, schema_dir: Path | None = None) -> None: ...
    def load_config(self, path: str, config_type: str, force_reload: bool = False) -> Config: ...
    def validate_config(self, config: dict, config_type: str) -> ValidationResult: ...
    def hot_reload(self) -> bool: ...
    def get_cached_config(self, path: str) -> Config | None: ...
    def clear_cache(self) -> None: ...
    def list_loaded_configs(self) -> list[dict]: ...

class ValidationError(ConfigValidationError):
    def __init__(self, message: str, errors: list[str] | None = None) -> None: ...
    def to_dict(self) -> dict: ...
