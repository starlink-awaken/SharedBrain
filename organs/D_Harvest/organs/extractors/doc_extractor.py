# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

import logging
import re
from pathlib import Path

from .base_extractor import BaseExtractor, KnowledgeFact

logger = logging.getLogger(__name__)

_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
_LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")


class DocExtractor(BaseExtractor):
    """Extracts knowledge triples from Markdown / reStructuredText documents."""

    _EXTENSIONS = (".md", ".rst")

    def can_handle(self, source: str | Path) -> bool:
        return str(source).endswith(self._EXTENSIONS)

    def extract(self, source: str | Path) -> list[KnowledgeFact]:
        path = Path(source)
        if not path.is_file():
            return []

        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            logger.warning("Cannot read %s: %s", path, exc)
            return []

        doc_name = path.stem
        src = str(path)
        facts: list[KnowledgeFact] = []

        current_section: str | None = None

        for match in _HEADING_RE.finditer(text):
            heading = match.group(2).strip()
            facts.append(
                KnowledgeFact(
                    subject=doc_name,
                    predicate="has_section",
                    object=heading,
                    source_path=src,
                )
            )
            current_section = heading

        for match in _LINK_RE.finditer(text):
            url = match.group(2)
            section = current_section or doc_name
            facts.append(
                KnowledgeFact(
                    subject=section,
                    predicate="contains_link",
                    object=url,
                    source_path=src,
                )
            )

        return facts
