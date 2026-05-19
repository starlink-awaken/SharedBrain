from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Code Extractor ≡ Module
# 内涵 ≝ {Code, Extractor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CodeExtractor)}
# 功能 ⊢ {Code_Extractor, Init_Code, Validate_Extractor}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

import ast
import logging
from pathlib import Path

from .base_extractor import BaseExtractor, KnowledgeFact

logger = logging.getLogger(__name__)


class CodeExtractor(BaseExtractor):
    """Extracts knowledge triples from Python source files using AST parsing."""

    def can_handle(self, source: str | Path) -> bool:
        return str(source).endswith(".py")

    def extract(self, source: str | Path) -> list[KnowledgeFact]:
        path = Path(source)
        if not path.is_file():
            return []

        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            logger.warning("Cannot read %s: %s", path, exc)
            return []

        try:
            tree = ast.parse(text, filename=str(path))
        except SyntaxError as exc:
            logger.warning("Syntax error in %s: %s", path, exc)
            return []

        module_name = path.stem
        src = str(path)
        facts: list[KnowledgeFact] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                facts.append(
                    KnowledgeFact(
                        subject=module_name,
                        predicate="has_class",
                        object=node.name,
                        source_path=src,
                    )
                )
                for base in node.bases:
                    base_name = _resolve_name(base)
                    if base_name:
                        facts.append(
                            KnowledgeFact(
                                subject=node.name,
                                predicate="inherits",
                                object=base_name,
                                source_path=src,
                            )
                        )
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        facts.append(
                            KnowledgeFact(
                                subject=node.name,
                                predicate="has_method",
                                object=item.name,
                                source_path=src,
                            )
                        )

            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                for alias in node.names:
                    imported = alias.name
                    if isinstance(node, ast.ImportFrom) and node.module:
                        imported = f"{node.module}.{alias.name}"
                    facts.append(
                        KnowledgeFact(
                            subject=module_name,
                            predicate="imports",
                            object=imported,
                            source_path=src,
                        )
                    )

        return facts


def _resolve_name(node: ast.expr) -> str | None:
    """Resolve an AST node to a dotted name string."""
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        parent = _resolve_name(node.value)
        if parent:
            return f"{parent}.{node.attr}"
    return None
