"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L0
Summary: 'GenePackage: The P2P container for B-OS logic exchange.'
---
"""

from __future__ import annotations

import base64
import hashlib
import json
import zlib
from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class GenePackage:
    """
    [TRK-035] 基因包 (GenePackage)
    B-OS 跨节点共享逻辑的标准容器。
    包含源码、元数据以及用于验证完整性的校验和。
    """
    source_code: str
    metadata: dict[str, Any] = field(default_factory=dict)
    checksum: str = ""

    def __post_init__(self):
        if not self.checksum:
            self.checksum = self._calculate_checksum()

    def _calculate_checksum(self) -> str:
        """计算源码的 SHA-256 校验和。"""
        return hashlib.sha256(self.source_code.encode()).hexdigest()

    def verify_integrity(self) -> bool:
        """验证包的完整性。"""
        return self.checksum == self._calculate_checksum()

    def serialize(self) -> bytes:
        """
        序列化为压缩的字节流。
        Format: zlib(JSON(source, metadata, checksum))
        """
        payload = {
            "source_code": self.source_code,
            "metadata": self.metadata,
            "checksum": self.checksum
        }
        json_data = json.dumps(payload).encode('utf-8')
        return zlib.compress(json_data)

    @classmethod
    def deserialize(cls, data: bytes) -> GenePackage:
        """从压缩字节流还原基因包。"""
        try:
            json_data = zlib.decompress(data).decode('utf-8')
            payload = json.loads(json_data)
            return cls(
                source_code=payload["source_code"],
                metadata=payload["metadata"],
                checksum=payload["checksum"]
            )
        except (zlib.error, UnicodeDecodeError, json.JSONDecodeError, KeyError) as e:
            raise ValueError(f"Failed to deserialize GenePackage: {e}")
