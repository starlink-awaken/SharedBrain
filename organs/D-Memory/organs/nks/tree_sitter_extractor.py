"""
---
Type: Module
Status: STUB
Layer: L4
Summary: 'Tree-sitter based AST code extractor stub — full implementation pending.'
---
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from pathlib import Path

_log = logging.getLogger(__name__)


@dataclass
class TreeSitterExtractionResult:
    """Result from tree-sitter AST extraction."""

    file_path: str
    language: str
    entities: list[dict] = field(default_factory=list)
    relations: list[dict] = field(default_factory=list)
    error: str | None = None

    @property
    def success(self) -> bool:
        return self.error is None


class TreeSitterExtractor:
    """Tree-sitter based code extractor stub.

    Full implementation requires the ``tree_sitter`` and language grammar
    packages.  This stub falls back to returning empty results so that the
    rest of the NKS pipeline can be exercised without native dependencies.
    """

    SUPPORTED_LANGUAGES = {"python", "go", "javascript", "typescript", "rust", "c", "cpp"}

    def __init__(self, *, languages: list[str] | None = None) -> None:
        self.languages = languages or list(self.SUPPORTED_LANGUAGES)
        _log.debug("TreeSitterExtractor initialised (stub mode)")

    def extract_file(self, file_path: str | Path) -> TreeSitterExtractionResult:
        """Extract entities/relations from a source file."""
        path = Path(file_path)
        suffix = path.suffix.lstrip(".")
        lang_map = {"py": "python", "go": "go", "js": "javascript",
                    "ts": "typescript", "rs": "rust", "c": "c", "cpp": "cpp"}
        language = lang_map.get(suffix, suffix)
        return TreeSitterExtractionResult(
            file_path=str(file_path),
            language=language,
        )

    def extract_batch(
        self, file_paths: list[str | Path]
    ) -> list[TreeSitterExtractionResult]:
        return [self.extract_file(p) for p in file_paths]

    def extract_source(
        self, source_code: str, language: str = "python"
    ) -> TreeSitterExtractionResult:
        return TreeSitterExtractionResult(file_path="<string>", language=language)
