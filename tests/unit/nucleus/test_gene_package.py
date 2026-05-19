"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L0
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Gene Package ≡ Test
# 内涵 ≝ {Test, Gene, Package}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGenePackage)}
# 功能 ⊢ {Test_Gene, Gene_Package, Package_Init}
# =============================================================================

import hashlib

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage


def test_gene_package_creation():
    """Verify that a GenePackage can be created with source and metadata."""
    source_code = "class TestGene: pass"
    metadata = {"utility": 0.95, "origin": "node-alpha"}

    package = GenePackage(source_code=source_code, metadata=metadata)

    assert package.source_code == source_code
    assert package.metadata == metadata
    assert package.checksum == hashlib.sha256(source_code.encode()).hexdigest()

def test_gene_package_serialization():
    """Verify serialization and deserialization cycle."""
    source_code = "def evolved_func(): return 42"
    metadata = {"type": "skill", "author": "SporeDistiller"}

    original = GenePackage(source_code=source_code, metadata=metadata)

    # Serialize
    data = original.serialize()
    assert isinstance(data, bytes)

    # Deserialize
    recovered = GenePackage.deserialize(data)

    assert recovered.source_code == original.source_code
    assert recovered.metadata == original.metadata
    assert recovered.checksum == original.checksum

def test_gene_package_integrity():
    """Verify that checksum validation works."""
    source_code = "print('hello')"
    package = GenePackage(source_code=source_code, metadata={})

    # Manually tamper with checksum
    package.checksum = "wrong-checksum"

    assert package.verify_integrity() is False
