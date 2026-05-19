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
# Test Capability Standardization ≡ Test
# 内涵 ≝ {Test, Capability, Standardization}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestCapabilityStandardization)}
# 功能 ⊢ {Test_Capability, Capability_Standardization, Standardization_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---
"""Tests for CapabilityStandardization — interface compliance enforcement."""

from pathlib import Path

import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ROOT = Path(__file__).resolve().parents[4]

try:
    from organs.D_Governance.organs.capability_standardization import (
        CapabilityStandard,
        CapabilityStandardization,
        ComplianceResult,
    )

    _HAS_MODULE = True
except ImportError:
    _HAS_MODULE = False

pytestmark = pytest.mark.skipif(
    not _HAS_MODULE, reason="capability_standardization not importable"
)


@pytest.fixture
def cs() -> CapabilityStandardization:
    return CapabilityStandardization()


@pytest.fixture
def mcp_standard() -> CapabilityStandard:
    return CapabilityStandard(
        standard_id="mcp-v1",
        name="MCP v1",
        description="Minimum MCP compliance",
        required_interfaces=["tool_call", "list_tools"],
    )


class TestDefineStandard:
    def test_define_and_get(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        got = cs.get_standard("mcp-v1")
        assert got is not None
        assert got.name == "MCP v1"

    def test_list_standards(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        assert len(cs.list_standards()) == 1

    def test_unknown_standard_returns_none(self, cs: CapabilityStandardization) -> None:
        assert cs.get_standard("nope") is None


class TestCheckCompliance:
    def test_fully_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call", "list_tools", "extra"], "mcp-v1")
        assert result.compliant is True
        assert result.missing == []
        assert result.extra == ["extra"]

    def test_non_compliant_missing(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call"], "mcp-v1")
        assert result.compliant is False
        assert "list_tools" in result.missing

    def test_unknown_standard_raises(self, cs: CapabilityStandardization) -> None:
        with pytest.raises(KeyError):
            cs.check_compliance("agent-1", [], "unknown")

    def test_result_is_dataclass(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        result = cs.check_compliance("agent-1", ["tool_call", "list_tools"], "mcp-v1")
        assert isinstance(result, ComplianceResult)


class TestCompliantEntities:
    def test_get_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        cs.check_compliance("a1", ["tool_call", "list_tools"], "mcp-v1")
        cs.check_compliance("a2", ["tool_call"], "mcp-v1")
        assert cs.get_compliant_entities("mcp-v1") == ["a1"]

    def test_get_non_compliant(self, cs: CapabilityStandardization, mcp_standard: CapabilityStandard) -> None:
        cs.define_standard(mcp_standard)
        cs.check_compliance("a1", ["tool_call", "list_tools"], "mcp-v1")
        cs.check_compliance("a2", ["tool_call"], "mcp-v1")
        assert cs.get_non_compliant_entities("mcp-v1") == ["a2"]


class TestComplianceMatrix:
    def test_matrix_structure(self, cs: CapabilityStandardization) -> None:
        s1 = CapabilityStandard("s1", "S1", "desc", ["a"])
        s2 = CapabilityStandard("s2", "S2", "desc", ["a", "b"])
        cs.define_standard(s1)
        cs.define_standard(s2)
        cs.check_compliance("e1", ["a"], "s1")
        cs.check_compliance("e1", ["a"], "s2")
        matrix = cs.get_compliance_matrix()
        assert matrix["e1"]["s1"] is True
        assert matrix["e1"]["s2"] is False

    def test_empty_matrix(self, cs: CapabilityStandardization) -> None:
        assert cs.get_compliance_matrix() == {}
