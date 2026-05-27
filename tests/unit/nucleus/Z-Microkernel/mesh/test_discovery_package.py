from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Package import hygiene coverage for mesh.discovery.
Tags:
  - tests
  - nucleus
  - mesh
  - discovery
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Discovery Package ≡ Test
# 内涵 ≝ {Test, Discovery, Package}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDiscoveryPackage)}
# 功能 ⊢ {Test_Discovery, Discovery_Package, Package_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def test_mesh_discovery_package_exports_canonical_capability_registry() -> None:
    from nucleus.Z_Microkernel.mesh.discovery import CapabilityRegistry  # noqa: PLC0415
    from nucleus.Z_Microkernel.organs.capability_registry import (  # noqa: PLC0415
        CapabilityRegistry as CanonicalCapabilityRegistry,
    )

    assert CapabilityRegistry is CanonicalCapabilityRegistry


def test_mesh_discovery_package_source_prefers_local_capability_registry() -> None:
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/mesh/discovery/__init__.py").read_text(
        encoding="utf-8"
    )

    assert (
        "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry"
        in source
    )
    assert "from nucleus.Z_Spore.engine.capability_registry import CapabilityRegistry" not in source
    assert "from nucleus.Z_Microkernel.mesh.discovery.capability_registry" not in source
