from dataclasses import dataclass
from pathlib import Path
from re import Pattern
from typing import Any

@dataclass
class FrontmatterBlock:
    start_line: int
    end_line: int
    start_char: int
    end_char: int
    content: str
    is_valid: bool
    parsed_data: dict[str, Any] | None = ...
    error_message: str | None = ...
    def to_dict(self) -> dict[str, Any]: ...


@dataclass
class DetectionResult:
    file_path: Path
    blocks: list[FrontmatterBlock]
    recommendation: str
    scan_duration_ms: float
    @property
    def status(self) -> str: ...
    def to_dict(self) -> dict[str, Any]: ...


class FrontmatterDetector:
    pattern: Pattern[str]
    def __init__(self) -> None: ...
    def detect(self, content: str) -> list[FrontmatterBlock]: ...
    def analyze(self, path: Path) -> DetectionResult: ...
    def scan_directory(self, dir_path: Path, pattern: str = "**/*.md") -> list[DetectionResult]: ...


def main() -> None: ...
