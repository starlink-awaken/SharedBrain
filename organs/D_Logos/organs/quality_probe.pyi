from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

class Severity(Enum):
    CRITICAL = "critical"
    MAJOR = "major"
    MINOR = "minor"
    INFO = "info"

@dataclass
class QualityIssue:
    file_path: Path
    check_type: str
    severity: Severity
    message: str
    suggestion: str
    line_number: int | None = ...
    auto_fixable: bool = ...
    context: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class ScanResult:
    file_path: Path
    issues: list[QualityIssue]
    score: float
    scan_duration_ms: float
    timestamp: str = field(default_factory=Incomplete)
    def to_dict(self) -> dict[str, Any]: ...

class QualityProbe:
    config: Incomplete
    checks: Incomplete
    def __init__(self, config_path: str | None = None) -> None: ...
    def scan(self, path: Path, check_types: list[str] | None = None) -> ScanResult: ...
    def scan_directory(
        self, dir_path: Path, pattern: str = "**/*.md", exclude_patterns: list[str] | None = None
    ) -> list[ScanResult]: ...
    def calculate_score(self, issues: list[QualityIssue]) -> float: ...

def main() -> None: ...
