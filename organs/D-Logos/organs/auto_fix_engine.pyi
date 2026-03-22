from collections.abc import Callable as Callable
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from .quality_probe import QualityIssue as QualityIssue

class FixType(Enum):
    NAMING = "naming"
    FRONTMATTER = "frontmatter"
    FORMAL_SUMMARY = "formal_summary"
    AI_CONTEXT = "ai_context"
    AUTHORITY = "authority"

@dataclass
class AutoFixResult:
    file_path: Path
    fix_type: FixType
    success: bool
    before: str
    after: str
    confidence: float
    requires_review: bool
    duration_ms: float = ...
    error_message: str | None = ...
    def to_dict(self) -> dict: ...

class AutoFixEngine:
    config: Incomplete
    fix_strategies: dict[FixType, Callable]
    def __init__(self, config_path: str | None = None) -> None: ...
    def fix_metadata(
        self, path: Path, suggested_metadata: dict[str, Any], dry_run: bool = True
    ) -> AutoFixResult: ...
    def auto_fix(self, issue: QualityIssue, content: str | None = None) -> AutoFixResult: ...
    def fix_all(self, issues: list[QualityIssue], dry_run: bool = True) -> list[AutoFixResult]: ...

def main() -> None: ...
