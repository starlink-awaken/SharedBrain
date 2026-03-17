"""
内容提取器接口
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, TYPE_CHECKING
from datetime import datetime, timezone

if TYPE_CHECKING:
    from ..sources.connectors import RawContent

utc = datetime.now(timezone.utc)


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
    async def extract(self, content: 'RawContent') -> List[StructuredKnowledge]:
        """提取结构化知识"""
        pass
