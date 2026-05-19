from __future__ import annotations

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: GenePackage facade for L2 organs
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gene Package Facade ≡ Module
# 内涵 ≝ {Gene, Package, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GenePackageFacade)}
# 功能 ⊢ {Gene_Package, Package_Facade, Facade_Init}
# =============================================================================



import base64
import hashlib
import json
import logging
import zlib
from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


@runtime_checkable
class GenePackageLike(Protocol):
    source_code: str
    metadata: dict[str, Any]
    checksum: str

    def verify_integrity(self) -> bool:
        """Verify package integrity."""
        ...

    def serialize(self) -> bytes:
        """Serialize the package."""
        ...


@dataclass
class _FallbackGenePackage:
    source_code: str
    metadata: dict[str, Any] = field(default_factory=dict)
    checksum: str = ""

    def __post_init__(self) -> None:
        if not self.checksum:
            self.checksum = hashlib.sha256(self.source_code.encode()).hexdigest()

    def verify_integrity(self) -> bool:
        return self.checksum == hashlib.sha256(self.source_code.encode()).hexdigest()

    def serialize(self) -> bytes:
        payload = {
            "source_code": self.source_code,
            "metadata": self.metadata,
            "checksum": self.checksum,
        }
        return zlib.compress(json.dumps(payload).encode("utf-8"))

    @classmethod
    def deserialize(cls, data: bytes) -> _FallbackGenePackage:
        try:
            json_data = zlib.decompress(data).decode("utf-8")
            payload = json.loads(json_data)
        except (ValueError, zlib.error, json.JSONDecodeError) as exc:
            encoded = base64.b64encode(data).decode("ascii", errors="ignore")
            raise ValueError(
                f"Failed to deserialize GenePackage: {exc}; payload={encoded[:32]}..."
            ) from exc

        return cls(
            source_code=payload["source_code"],
            metadata=payload["metadata"],
            checksum=payload["checksum"],
        )


def get_gene_package_class() -> type[GenePackageLike]:
    """Load GenePackage lazily through a microkernel-safe facade."""
    try:
        from nucleus.Z_Core.L0_Genome.gene_package import GenePackage

        return GenePackage
    except (AttributeError, ImportError, OSError, RuntimeError, ValueError) as exc:
        logger.warning("GenePackage unavailable, using fallback: %s", exc)
        return _FallbackGenePackage


def create_gene_package(
    *,
    source_code: str,
    metadata: dict[str, Any] | None = None,
    checksum: str = "",
) -> GenePackageLike:
    gene_package_cls = get_gene_package_class()
    return gene_package_cls(
        source_code=source_code,
        metadata=metadata or {},
        checksum=checksum,
    )


def deserialize_gene_package(data: bytes) -> GenePackageLike:
    gene_package_cls = get_gene_package_class()
    return gene_package_cls.deserialize(data)
