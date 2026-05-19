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
# Base Extractor ≡ Module
# 内涵 ≝ {Base, Extractor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, BaseExtractor)}
# 功能 ⊢ {Base_Extractor, Init_Base, Validate_Extractor}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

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
