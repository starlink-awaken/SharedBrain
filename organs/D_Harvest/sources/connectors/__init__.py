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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
数据源连接器接口
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class RawContent:
    """原始内容"""

    uri: str
    data: str | bytes
    content_type: str
    metadata: dict = None

    def __post_init__(self) -> None:
        if self.metadata is None:
            self.metadata = {}


class ISourceConnector(ABC):
    """数据源连接器接口"""

    @abstractmethod
    async def fetch(self) -> RawContent:
        """获取原始内容"""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """健康检查"""
        pass

    @property
    @abstractmethod
    def source_id(self) -> str:
        """数据源ID"""
        pass
