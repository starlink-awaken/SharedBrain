from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

REQUIRED_SECTIONS: Incomplete
REQUIRED_FRONTMATTER_KEYS: Incomplete
VALID_TYPES: Incomplete
VALID_LAYERS: Incomplete
REQUIRED_AGENTS_DIRS: Incomplete

@dataclass
class ValidationIssue:
    path: Path
    severity: str
    message: str

@dataclass
class AgentContextFile:
    path: Path
    frontmatter: dict[str, Any]
    sections: list[str]
    content_hash: str

@dataclass
class ValidationResult:
    issues: list[ValidationIssue] = field(default_factory=list)
    @property
    def is_valid(self) -> bool: ...
    @property
    def error_count(self) -> int: ...
    @property
    def warning_count(self) -> int: ...

def parse_agents_file(path: Path) -> AgentContextFile | None: ...
def validate_agents_file(path: Path) -> ValidationResult: ...
def find_missing_contexts(root: Path) -> list[Path]: ...
def check_all_contexts(root: Path) -> dict[Path, ValidationResult]: ...
def main() -> None: ...
