# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

import logging
from pathlib import Path

from .extractors.base_extractor import BaseExtractor, KnowledgeFact

logger = logging.getLogger(__name__)


class HarvestPipeline:
    """Orchestrates knowledge extraction from multiple sources."""

    def __init__(self) -> None:
        self._extractors: list[BaseExtractor] = []

    def register_extractor(self, extractor: BaseExtractor) -> None:
        self._extractors.append(extractor)

    @property
    def extractors(self) -> list[BaseExtractor]:
        return list(self._extractors)

    def harvest_file(self, file_path: str | Path) -> list[KnowledgeFact]:
        """Extract knowledge from a single file using the first matching extractor."""
        file_path = Path(file_path)
        for extractor in self._extractors:
            if extractor.can_handle(file_path):
                try:
                    return extractor.extract(file_path)
                except Exception:
                    logger.exception(
                        "Extractor %s failed on %s", type(extractor).__name__, file_path
                    )
        return []

    def harvest_path(self, path: str | Path) -> list[KnowledgeFact]:
        """Extract knowledge from all files under *path* (recursive)."""
        root = Path(path)
        facts: list[KnowledgeFact] = []

        if root.is_file():
            return self.harvest_file(root)

        for child in sorted(root.rglob("*")):
            if child.is_file():
                facts.extend(self.harvest_file(child))

        return facts
