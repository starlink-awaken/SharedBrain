# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path


@dataclass
class KnowledgeFact:
    """A single knowledge triple extracted from a source."""

    subject: str
    predicate: str
    object: str
    confidence: float = 1.0
    source_path: str = ""
    extracted_at: float = field(default_factory=time.time)


class BaseExtractor(ABC):
    """Abstract base for all knowledge extractors."""

    @abstractmethod
    def extract(self, source: str | Path) -> list[KnowledgeFact]:
        """Extract knowledge facts from a source."""

    @abstractmethod
    def can_handle(self, source: str | Path) -> bool:
        """Check if this extractor can handle the source type."""
