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
# Base ≡ Module
# 内涵 ≝ {Base}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Base)}
# 功能 ⊢ {Init_Base, Execute_Base, Validate_Base}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
内容提取器接口
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..sources.connectors import RawContent

utc = datetime.now(UTC)


@dataclass
class StructuredKnowledge:
    """结构化知识"""

    title: str
    body: str
    uri: str
    metadata: dict = field(default_factory=dict)
    visibility: str = "private"  # private, federated
    harvested_at: str = field(default_factory=lambda: utc.isoformat())


class IContentExtractor(ABC):
    """内容提取器接口"""

    @abstractmethod
    async def extract(self, content: RawContent) -> list[StructuredKnowledge]:
        """提取结构化知识"""
        pass
