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
# Test Capability Matrix ≡ Test
# 内涵 ≝ {Test, Capability, Matrix}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCapabilityMatrix)}
# 功能 ⊢ {Test_Capability, Capability_Matrix, Matrix_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Microkernel.organs.capability_matrix import (
    Capability,
    CapabilityMatrix,
)


@pytest.fixture()
def matrix() -> CapabilityMatrix:
    return CapabilityMatrix()


def _cap(
    cid: str = "cap-a",
    name: str = "Alpha",
    version: str = "1.0",
    provider: str = "provA",
    requires: list[str] | None = None,
) -> Capability:
    return Capability(
        cap_id=cid,
        name=name,
        version=version,
        provider=provider,
        requires=requires or [],
    )


class TestCapabilityMatrix:
    def test_register_and_has(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap())
        assert matrix.has_capability("cap-a")
        assert not matrix.has_capability("cap-b")

    def test_get_capabilities_by_provider(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("c1", provider="p1"))
        matrix.register_capability(_cap("c2", provider="p1"))
        matrix.register_capability(_cap("c3", provider="p2"))
        assert len(matrix.get_capabilities("p1")) == 2
        assert len(matrix.get_capabilities("p2")) == 1

    def test_check_requirements_satisfied(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("base"))
        matrix.register_capability(_cap("derived", requires=["base"]))
        satisfied, missing = matrix.check_requirements("derived")
        assert satisfied
        assert missing == []

    def test_check_requirements_missing(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("derived", requires=["base"]))
        satisfied, missing = matrix.check_requirements("derived")
        assert not satisfied
        assert "base" in missing

    def test_check_requirements_unknown_cap(self, matrix: CapabilityMatrix) -> None:
        satisfied, missing = matrix.check_requirements("nope")
        assert not satisfied
        assert "nope" in missing

    def test_get_providers_for(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("cap-x", provider="p1"))
        providers = matrix.get_providers_for("cap-x")
        assert providers == ["p1"]

    def test_find_gaps(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("a", requires=["b", "c"]))
        matrix.register_capability(_cap("b"))
        gaps = matrix.find_gaps()
        assert gaps == ["c"]

    def test_find_gaps_none(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("a", requires=["b"]))
        matrix.register_capability(_cap("b"))
        assert matrix.find_gaps() == []

    def test_dependency_chain(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("a", requires=["b"]))
        matrix.register_capability(_cap("b", requires=["c"]))
        matrix.register_capability(_cap("c"))
        chain = matrix.get_dependency_chain("a")
        assert chain == ["c", "b", "a"]

    def test_export_matrix(self, matrix: CapabilityMatrix) -> None:
        matrix.register_capability(_cap("cap-1", name="One", version="1.0", provider="px"))
        export = matrix.export_matrix()
        assert "cap-1" in export
        assert export["cap-1"]["name"] == "One"
        assert export["cap-1"]["provider"] == "px"
